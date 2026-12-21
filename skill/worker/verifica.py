"""Verifica che una richiesta venga davvero da Alexa per questa skill.  # R010 R015

Regole di Amazon per le skill ospitate su un proprio servizio web (non Lambda):
1. l'indirizzo del certificato (intestazione SignatureCertChainUrl) è https su s3.amazonaws.com, porta 443,
   percorso che comincia con /echo.api/ (maiuscole contano nel percorso, non nell'host);
2. il certificato è valido oggi, è per echo-api.amazon.com e risale a un'autorità riconosciuta;
3. l'intestazione Signature-256 è la firma SHA-256 RSA del corpo esatto della richiesta;
4. l'orario della richiesta dista al massimo 150 secondi da adesso;
5. (nostra) la richiesta è per la nostra skill (applicationId).
Ogni funzione solleva RichiestaNonValida con il motivo; non salva né registra dati personali.
"""
from __future__ import annotations

import base64
import binascii
import posixpath
import warnings
from datetime import datetime, timezone
from urllib.parse import urlsplit

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.utils import CryptographyDeprecationWarning
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.verification import PolicyBuilder, Store, VerificationError

HOST_CERTIFICATO = "s3.amazonaws.com"
PERCORSO_CERTIFICATO = "/echo.api/"
NOME_ALEXA = "echo-api.amazon.com"
TOLLERANZA_SECONDI = 150
# Un certificato con la sua catena sta in pochi KB: oltre è un errore o un abuso.
MAX_BYTE_CERTIFICATO = 64 * 1024


class RichiestaNonValida(Exception):
    """La richiesta va rifiutata (HTTP 400)."""


def controlla_url_certificato(url: object) -> str:
    """Restituisce l'indirizzo se rispetta la regola 1, altrimenti solleva."""
    if not isinstance(url, str) or not url:
        raise RichiestaNonValida("manca SignatureCertChainUrl")
    try:
        parti = urlsplit(url)
        porta = parti.port
    except ValueError as e:
        raise RichiestaNonValida(f"indirizzo del certificato non valido: {e}") from None
    percorso = posixpath.normpath(parti.path) if parti.path else ""
    if (parti.scheme.lower() != "https" or (parti.hostname or "").lower() != HOST_CERTIFICATO
            or porta not in (None, 443) or not percorso.startswith(PERCORSO_CERTIFICATO)):
        raise RichiestaNonValida("indirizzo del certificato non ammesso")
    return url


def radici_di_sistema() -> list[x509.Certificate]:
    """Autorità riconosciute (elenco di certifi)."""
    import certifi

    with open(certifi.where(), "rb") as f:
        blocchi = f.read().split(b"-----END CERTIFICATE-----")
    radici = []
    for blocco in blocchi:
        if b"-----BEGIN CERTIFICATE-----" not in blocco:
            continue
        with warnings.catch_warnings():  # qualche radice vecchia ha un numero di serie non conforme
            warnings.simplefilter("ignore", CryptographyDeprecationWarning)
            try:
                radici.append(x509.load_pem_x509_certificate(blocco + b"-----END CERTIFICATE-----\n"))
            except ValueError:  # le versioni future la rifiuteranno: non serve per Amazon
                continue
    return radici


def chiave_dal_certificato(pem: bytes, adesso: datetime, radici: list[x509.Certificate]) -> rsa.RSAPublicKey:
    """Regola 2: chiave pubblica del certificato di Alexa, dopo aver controllato catena, date e nome."""
    if not pem or len(pem) > MAX_BYTE_CERTIFICATO:
        raise RichiestaNonValida("certificato vuoto o troppo grande")
    try:
        catena = x509.load_pem_x509_certificates(pem)
    except ValueError:
        raise RichiestaNonValida("certificato illeggibile") from None
    foglia, intermedi = catena[0], catena[1:]
    verificatore = (PolicyBuilder().store(Store(radici)).time(adesso)
                    .build_server_verifier(x509.DNSName(NOME_ALEXA)))
    try:
        verificatore.verify(foglia, intermedi)
    except VerificationError as e:
        raise RichiestaNonValida(f"certificato non valido: {e}") from None
    chiave = foglia.public_key()
    if not isinstance(chiave, rsa.RSAPublicKey):
        raise RichiestaNonValida("il certificato non ha una chiave RSA")
    return chiave


def controlla_firma(chiave: rsa.RSAPublicKey, firma_b64: object, corpo: bytes) -> None:
    """Regola 3."""
    if not isinstance(firma_b64, str) or not firma_b64:
        raise RichiestaNonValida("manca Signature-256")
    try:
        firma = base64.b64decode(firma_b64, validate=True)
        chiave.verify(firma, corpo, padding.PKCS1v15(), hashes.SHA256())
    except (binascii.Error, ValueError, InvalidSignature):
        raise RichiestaNonValida("firma non valida") from None


def controlla_evento(evento: object, adesso: datetime, id_skill: str) -> None:
    """Regole 4 e 5 sul corpo già letto come JSON."""
    try:
        quando = datetime.fromisoformat(evento["request"]["timestamp"])
        app = evento["context"]["System"]["application"]["applicationId"]
    except (TypeError, KeyError, ValueError):
        raise RichiestaNonValida("richiesta senza orario o senza skill") from None
    if quando.tzinfo is None:
        quando = quando.replace(tzinfo=timezone.utc)
    if abs((adesso - quando).total_seconds()) > TOLLERANZA_SECONDI:
        raise RichiestaNonValida("richiesta fuori tempo")
    if not id_skill or app != id_skill:
        raise RichiestaNonValida("richiesta per un'altra skill")
