"""Verifica delle richieste di Alexa nel Worker (R010 R015): catena di certificati finta + uno vero di Amazon."""
import base64
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import Encoding
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skill" / "worker"))
import verifica as V  # noqa: E402

ADESSO = datetime(2026, 12, 21, 19, 30, tzinfo=timezone.utc)
URL = "https://s3.amazonaws.com/echo.api/echo-api-cert-99.pem"
SKILL = "amzn1.ask.skill.prova"


def _cert(soggetto, chiave, emittente=None, chiave_emittente=None, ca=False, nomi=(), dal=None, al=None):
    nome = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, soggetto)])
    b = (x509.CertificateBuilder().subject_name(nome).issuer_name(emittente or nome)
         .public_key(chiave.public_key()).serial_number(x509.random_serial_number())
         .not_valid_before(dal or ADESSO - timedelta(days=30)).not_valid_after(al or ADESSO + timedelta(days=300))
         .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(chiave.public_key()), critical=False))
    if ca:
        b = b.add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
    else:
        b = (b.add_extension(x509.SubjectAlternativeName([x509.DNSName(n) for n in nomi]), critical=False)
             .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
             .add_extension(x509.KeyUsage(True, False, True, False, False, False, False, False, False), critical=True))
    firmatario = chiave_emittente or chiave
    b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(firmatario.public_key()), critical=False)
    return b.sign(firmatario, hashes.SHA256())


@pytest.fixture(scope="module")
def pki():
    k_radice, k_inter, k_foglia = (rsa.generate_private_key(public_exponent=65537, key_size=2048) for _ in range(3))
    radice = _cert("Radice di prova", k_radice, ca=True)
    inter = _cert("Intermedia di prova", k_inter, radice.subject, k_radice, ca=True)

    def catena(nomi=(V.NOME_ALEXA,), **date):
        foglia = _cert("echo-api", k_foglia, inter.subject, k_inter, nomi=nomi, **date)
        return foglia.public_bytes(Encoding.PEM) + inter.public_bytes(Encoding.PEM)

    def firma(corpo: bytes) -> str:
        return base64.b64encode(k_foglia.sign(corpo, padding.PKCS1v15(), hashes.SHA256())).decode()

    return {"radici": [radice], "catena": catena, "firma": firma}


def evento(quando=ADESSO, skill=SKILL):
    return {"request": {"timestamp": quando.strftime("%Y-%m-%dT%H:%M:%SZ")},
            "context": {"System": {"application": {"applicationId": skill}}}}


def test_richiesta_valida_passa(pki):
    corpo = json.dumps(evento()).encode()
    chiave = V.chiave_dal_certificato(pki["catena"](), ADESSO, pki["radici"])
    V.controlla_firma(chiave, pki["firma"](corpo), corpo)
    V.controlla_evento(json.loads(corpo), ADESSO, SKILL)


@pytest.mark.parametrize("url", [
    "https://s3.amazonaws.com/echo.api/echo-api-cert.pem", "https://s3.amazonaws.com:443/echo.api/echo-api-cert.pem",
    "HTTPS://s3.AMAZONAWS.com/echo.api/echo-api-cert.pem", "https://s3.amazonaws.com/echo.api/../echo.api/c.pem"])
def test_url_ammessi(url):
    # Esempi validi della documentazione di Amazon (host e schema senza maiuscole obbligatorie).
    assert V.controlla_url_certificato(url) == url


@pytest.mark.parametrize("url", [
    None, "", "http://s3.amazonaws.com/echo.api/c.pem", "https://notamazon.com/echo.api/c.pem",
    "https://s3.amazonaws.com/EcHo.aPi/c.pem", "https://s3.amazonaws.com/invalid.path/c.pem",
    "https://s3.amazonaws.com:563/echo.api/c.pem", "https://s3.amazonaws.com/echo.api/../evil/c.pem",
    "https://s3.amazonaws.com.evil.it/echo.api/c.pem", "https://s3.amazonaws.com:99999/echo.api/c.pem"])
def test_url_rifiutati(url):
    # Invariante (R015): il certificato si scarica solo dall'indirizzo di Amazon (esempi non validi della documentazione).
    with pytest.raises(V.RichiestaNonValida):
        V.controlla_url_certificato(url)


def test_certificato_di_altro_nome_rifiutato(pki):
    with pytest.raises(V.RichiestaNonValida):
        V.chiave_dal_certificato(pki["catena"](nomi=("altro.example.com",)), ADESSO, pki["radici"])


def test_certificato_scaduto_rifiutato(pki):
    catena = pki["catena"](dal=ADESSO - timedelta(days=60), al=ADESSO - timedelta(days=1))
    with pytest.raises(V.RichiestaNonValida):
        V.chiave_dal_certificato(catena, ADESSO, pki["radici"])


def test_autorita_sconosciuta_rifiutata(pki):
    # Invariante (R015): una catena valida ma non riconosciuta (qui: nessuna radice nota) non basta.
    with pytest.raises(V.RichiestaNonValida):
        V.chiave_dal_certificato(pki["catena"](), ADESSO, V.radici_di_sistema())


@pytest.mark.parametrize("pem", [b"", b"non un certificato", b"x" * (V.MAX_BYTE_CERTIFICATO + 1)])
def test_certificato_illeggibile_rifiutato(pki, pem):
    with pytest.raises(V.RichiestaNonValida):
        V.chiave_dal_certificato(pem, ADESSO, pki["radici"])


def test_corpo_alterato_rifiutato(pki):
    # Invariante (R015): la firma vale solo per il corpo esatto ricevuto.
    corpo = json.dumps(evento()).encode()
    chiave = V.chiave_dal_certificato(pki["catena"](), ADESSO, pki["radici"])
    for firma in (pki["firma"](corpo + b" "), None, "", "non-base64!!", "AAAA"):
        with pytest.raises(V.RichiestaNonValida):
            V.controlla_firma(chiave, firma, corpo)


@pytest.mark.parametrize("ev", [evento(ADESSO - timedelta(seconds=151)), evento(ADESSO + timedelta(seconds=151)),
                                evento(skill="amzn1.ask.skill.altra"), {}, None, {"request": {"timestamp": "ieri"}}])
def test_evento_fuori_tempo_o_altra_skill(ev):
    with pytest.raises(V.RichiestaNonValida):
        V.controlla_evento(ev, ADESSO, SKILL)


def test_evento_entro_150_secondi_passa():
    V.controlla_evento(evento(ADESSO - timedelta(seconds=150)), ADESSO, SKILL)


def test_skill_id_non_impostato_rifiuta_tutto():
    # Invariante: con SKILL_ID vuoto (configurazione dimenticata) il Worker non risponde a nessuno.
    with pytest.raises(V.RichiestaNonValida):
        V.controlla_evento(evento(), ADESSO, "")


def test_certificato_vero_di_amazon_con_autorita_vere():
    # Certificato pubblico di Alexa (echo-api-cert-12, scaduto il 23/12/2023): valido nel 2023, rifiutato oggi.
    pem = (Path(__file__).resolve().parent / "dati" / "echo-api-cert-12.pem").read_bytes()
    radici = V.radici_di_sistema()
    assert V.chiave_dal_certificato(pem, datetime(2023, 6, 1, tzinfo=timezone.utc), radici)
    with pytest.raises(V.RichiestaNonValida):
        V.chiave_dal_certificato(pem, ADESSO, radici)
