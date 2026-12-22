"""Prove dei gestori della skill con richieste Alexa simulate (R003 R008 R009 R010)."""
import importlib
import sys
from pathlib import Path

import pytest
from ask_sdk_core.attributes_manager import AbstractPersistenceAdapter

LAMBDA = Path(__file__).resolve().parent.parent / "skill" / "lambda"
sys.path.insert(0, str(LAMBDA))
lf = importlib.import_module("lambda_function")


class Memoria(AbstractPersistenceAdapter):
    """Attributi persistenti in memoria, per utente (al posto di DynamoDB)."""

    def __init__(self):
        self.dati = {}

    def get_attributes(self, request_envelope):
        return dict(self.dati.get(request_envelope.context.system.user.user_id, {}))

    def save_attributes(self, request_envelope, attributes):
        self.dati[request_envelope.context.system.user.user_id] = dict(attributes)

    def delete_attributes(self, request_envelope):
        self.dati.pop(request_envelope.context.system.user.user_id, None)


def richiesta(tipo="IntentRequest", intento=None, slots=None, nuova=True, utente="amzn1.ask.account.PROVA"):
    req = {"type": tipo, "requestId": "r1", "timestamp": "2026-12-21T19:30:00Z", "locale": "it-IT"}
    if intento:
        req["intent"] = {"name": intento, "confirmationStatus": "NONE",
                         "slots": {k: {"name": k, "value": v, "confirmationStatus": "NONE"} for k, v in (slots or {}).items()}}
    app = {"applicationId": "amzn1.ask.skill.prova"}
    return {"version": "1.0",
            "session": {"new": nuova, "sessionId": "s1", "application": app, "attributes": {}, "user": {"userId": utente}},
            "context": {"System": {"application": app, "user": {"userId": utente},
                                   "device": {"deviceId": "d1", "supportedInterfaces": {}},
                                   "apiEndpoint": "https://api.eu.amazonalexa.com"}},
            "request": req}


def parlato(risposta):
    return risposta["response"]["outputSpeech"]["ssml"]


@pytest.fixture
def memoria(monkeypatch):
    m = Memoria()
    monkeypatch.setattr(lf.sb, "persistence_adapter", m)
    return m


def chiama(evento):
    return lf.lambda_handler(evento, None)


def test_avvio_non_ufficiale_e_resta_in_ascolto():
    # Invariante (R009): l'avvio dichiara il servizio non ufficiale e aspetta una domanda.
    r = chiama(richiesta("LaunchRequest"))
    assert "non ufficiale" in parlato(r) and r["response"]["shouldEndSession"] is False


@pytest.mark.parametrize("intento,slots,atteso", [
    ("CosaRitiranoIntent", {"giorno": "2026-12-25"}, "festa"),
    ("CosaRitiranoIntent", {"giorno": "2026-W52"}, "si ritira"),  # settimana: si risponde per il prossimo ritiro
    ("QuandoPassaIntent", {"rifiuto": "la carta"}, "passano"),
    ("QuandoPassaIntent", {"rifiuto": "l'olio"}, "non passa porta a porta"),
    ("DoveLoButtoIntent", {"oggetto": "lo spazzolino"}, "secco"),
    ("ContattiIntent", {}, "800 134 089"),
])
def test_intenti(intento, slots, atteso):
    assert atteso in parlato(chiama(richiesta(intento=intento, slots=slots)))


def test_comune_ricordato_tra_sessioni(memoria):
    # Invariante (R008): il comune detto una volta vale anche nelle sessioni successive.
    chiama(richiesta(intento="ImpostaComuneIntent", slots={"comune": "Ossi"}))
    r = chiama(richiesta(intento="EcocentroIntent", slots={}, nuova=True))
    assert "Ossi" in parlato(r)


def test_ecocentro_senza_comune_lo_chiede(memoria):
    r = chiama(richiesta(intento="EcocentroIntent", slots={}, utente="amzn1.ask.account.NUOVO"))
    assert "quale comune" in parlato(r) and r["response"]["shouldEndSession"] is False


def test_errore_interno_risposta_di_cortesia(monkeypatch):
    # Invariante (R010): un errore nei dati non lascia Alexa muta: risponde col numero verde.
    def rotto(*a, **k):
        raise RuntimeError("dati rotti")
    monkeypatch.setattr(lf, "carica_dati", rotto)
    assert "800 134 089" in parlato(chiama(richiesta(intento="CosaRitiranoIntent", slots={})))


def test_intento_sconosciuto_non_crasha():
    assert "800 134 089" in parlato(chiama(richiesta(intento="IntentoInventato")))


def test_dati_remoti_non_validi_usano_la_copia_locale(monkeypatch):
    # Invariante (R011): se l'indirizzo pubblico dà dati rotti, si usa la copia nel pacchetto.
    monkeypatch.setenv("DATI_URL", "https://esempio.invalid/dati")
    monkeypatch.setattr(lf, "_leggi_url", lambda base, nome: {"rotto": True})
    monkeypatch.setitem(lf._cache, "dati", None)
    d = lf.carica_dati(adesso=1.0)
    assert d.calendario.rifiuti


def test_dopo_il_comune_la_conversazione_resta_aperta(memoria):
    # Bug del 22/12/2026 (simulatore): la sessione si chiudeva e la domanda dopo andava ad Alexa, non alla skill.
    r = chiama(richiesta(intento="ImpostaComuneIntent", slots={"comune": "Ossi"}))
    assert "Ossi. Cosa vuoi sapere?" in parlato(r) and r["response"]["shouldEndSession"] is False


def test_a_skill_aperta_si_possono_fare_piu_domande(memoria):
    # Bug del 22/12/2026 (Echo): chiusa dopo ogni risposta, la domanda seguente andava ad Alexa ("non so come aiutarti").
    domanda = dict(intento="DoveLoButtoIntent", slots={"oggetto": "lo spazzolino"})
    aperta, intera = chiama(richiesta(nuova=False, **domanda)), chiama(richiesta(nuova=True, **domanda))
    assert "Cos'altro vuoi sapere?" in parlato(aperta) and aperta["response"]["shouldEndSession"] is False
    assert "Cos'altro" not in aperta["response"]["card"]["content"]
    assert "Cos'altro" not in parlato(intera) and intera["response"]["shouldEndSession"] is True
    assert chiama(richiesta(intento="AMAZON.StopIntent", nuova=False))["response"]["shouldEndSession"] is True


def test_raccoglitori_senza_comune_lo_chiede(memoria):
    r = chiama(richiesta(intento="DoveLoButtoIntent", slots={"oggetto": "i farmaci"}))
    assert "dimmi il tuo comune" in parlato(r) and r["response"]["shouldEndSession"] is False


def test_raccoglitori_del_comune_ricordato_o_detto(memoria):
    # Invariante (R008 R013): vale il comune ricordato; uno detto nella domanda vale solo per quella.
    chiama(richiesta(intento="ImpostaComuneIntent", slots={"comune": "Ossi"}))
    assert "A Uri" in parlato(chiama(richiesta(intento="DoveLoButtoIntent", slots={"oggetto": "le pile a Uri"})))
    r = chiama(richiesta(intento="DoveLoButtoIntent", slots={"oggetto": "i farmaci"}))
    assert "A Ossi" in parlato(r) and r["response"]["shouldEndSession"] is True
    assert "via Dessì" in r["response"]["card"]["content"] and "via Dessì" not in parlato(r)


def test_comune_salvato_con_l_adattatore_del_worker(monkeypatch):
    # Invariante (R008): con l'adattatore del Worker il comune scelto risulta da scrivere in KV, e poi vale.
    sys.path.insert(0, str(LAMBDA.parent / "worker"))
    import persistenza as P
    a = P.AttributiPrecaricati(None)
    monkeypatch.setattr(lf.sb, "persistence_adapter", a)
    chiama(richiesta(intento="ImpostaComuneIntent", slots={"comune": "Usini"}))
    assert a.da_scrivere == {"comune": "usini"}
    monkeypatch.setattr(lf.sb, "persistence_adapter", P.AttributiPrecaricati(a.da_scrivere))
    assert "Usini" in parlato(chiama(richiesta(intento="EcocentroIntent", slots={})))
