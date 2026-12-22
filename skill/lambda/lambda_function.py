"""Skill Alexa "Rifiuti Coros" (non ufficiale): gestori delle richieste.  # R003 R004 R005 R006 R007 R008 R009 R010 R011 R013

Livello 3 di AGENTS.md: qui solo il collegamento con Alexa. Le frasi stanno in rifiuti.risposte,
i dati in dati/ (copiati nel pacchetto da strumenti/pacchetto.sh).

Dati (R011): se la variabile d'ambiente DATI_URL è impostata, i JSON si leggono da quell'indirizzo
(cache di MAX_ETA_DATI secondi, validati prima di usarli); se manca o fallisce, si usa la copia
nel pacchetto. Comune (R008): ricordato negli attributi persistenti se la skill ha una tabella
DynamoDB (Alexa-hosted la fornisce), altrimenti solo per la sessione.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import time
import urllib.request
from datetime import date, datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

QUI = Path(__file__).resolve().parent
# Nel pacchetto "rifiuti" sta accanto a questo file; nel repository sta in src/.
for candidato in (QUI, QUI.parent.parent / "src"):
    if (candidato / "rifiuti").is_dir() and str(candidato) not in sys.path:
        sys.path.insert(0, str(candidato))

from ask_sdk_core.dispatch_components import AbstractExceptionHandler  # noqa: E402
from ask_sdk_core.handler_input import HandlerInput  # noqa: E402
from ask_sdk_core.skill_builder import CustomSkillBuilder  # noqa: E402
from ask_sdk_core.utils import get_slot, is_intent_name, is_request_type  # noqa: E402
from ask_sdk_model.ui import SimpleCard  # noqa: E402

from rifiuti import risposte as R  # noqa: E402
from rifiuti.calendario import Calendario, valida as valida_calendario  # noqa: E402
from rifiuti.comuni import Comuni, valida as valida_comuni  # noqa: E402
from rifiuti.ecodizionario import Ecodizionario  # noqa: E402

log = logging.getLogger("rifiuti")
log.setLevel(logging.INFO)

FUSO = ZoneInfo("Europe/Rome")
TITOLO = "Rifiuti Coros (non ufficiale)"
MAX_ETA_DATI = 6 * 3600
TIMEOUT_URL = 1.5
FILE_DATI = ("calendario.json", "comuni.json", "ecodizionario.json", "ecodizionario_correzioni.json", "categorie.json")
CARTELLA_DATI = next((p for p in (QUI / "dati", QUI.parent.parent / "dati") if p.is_dir()), QUI / "dati")

_cache: dict = {"quando": 0.0, "dati": None}


# --- dati ---------------------------------------------------------------------------------
def _leggi_locale(nome: str) -> dict:
    """Copia dei dati nel pacchetto: file in dati/ (Lambda) o modulo generato dati_incorporati (Worker)."""
    try:
        from dati_incorporati import DATI  # creato da strumenti/worker.sh
    except ImportError:
        DATI = None
    if DATI is not None:
        return DATI[nome]
    with open(CARTELLA_DATI / nome, encoding="utf-8") as f:
        return json.load(f)


def _leggi_url(base: str, nome: str) -> dict:
    with urllib.request.urlopen(f"{base.rstrip('/')}/{nome}", timeout=TIMEOUT_URL) as r:  # noqa: S310 (indirizzo nostro)
        return json.loads(r.read(5_000_000).decode("utf-8"))


def _costruisci(grezzi: dict[str, dict]) -> R.Dati:
    errori = valida_calendario(grezzi["calendario.json"]) + valida_comuni(grezzi["comuni.json"])
    if errori:
        raise ValueError("; ".join(errori[:5]))
    eco = Ecodizionario(grezzi["ecodizionario.json"]["voci"], grezzi["ecodizionario_correzioni.json"])
    return R.Dati(Calendario(grezzi["calendario.json"]), Comuni(grezzi["comuni.json"]), eco, grezzi["categorie.json"])


def carica_dati(adesso: float | None = None) -> R.Dati:
    """Dati da DATI_URL se impostato e valido, altrimenti dalla copia nel pacchetto. Con cache."""
    adesso = time.time() if adesso is None else adesso
    if _cache["dati"] is not None and adesso - _cache["quando"] < MAX_ETA_DATI:
        return _cache["dati"]
    dati = None
    base = os.environ.get("DATI_URL", "").strip()
    if base:
        try:
            dati = _costruisci({n: _leggi_url(base, n) for n in FILE_DATI})
        except Exception as e:  # rete, JSON o dati non validi: si usa la copia locale (R011)
            log.warning("dati remoti non usati: %s", e)
    if dati is None:
        dati = _costruisci({n: _leggi_locale(n) for n in FILE_DATI})
    _cache.update(quando=adesso, dati=dati)
    return dati


def adesso() -> datetime:
    """Data e ora di Roma, senza fuso (il motore lavora in ora locale)."""
    return datetime.now(FUSO).replace(tzinfo=None)


# --- comune ---------------------------------------------------------------------------------
def leggi_comune(hi: HandlerInput) -> str | None:
    am = hi.attributes_manager
    comune = am.session_attributes.get("comune")
    if comune is None and sb.persistence_adapter is not None:
        try:
            comune = am.persistent_attributes.get("comune")
        except Exception as e:  # DynamoDB non raggiungibile: si chiede di nuovo il comune
            log.warning("attributi persistenti non letti: %s", e)
    return comune


def salva_comune(hi: HandlerInput, comune: str) -> None:
    am = hi.attributes_manager
    am.session_attributes["comune"] = comune
    if sb.persistence_adapter is not None:
        try:
            am.persistent_attributes["comune"] = comune
            am.save_persistent_attributes()
        except Exception as e:
            log.warning("attributi persistenti non salvati: %s", e)


def comune_dalla_richiesta(hi: HandlerInput, d: R.Dati) -> str | None:
    """Comune detto in questa richiesta (e salvato), altrimenti quello ricordato."""
    detto = _slot(hi, "comune")
    trovato = d.comuni.trova(detto)
    if trovato:
        salva_comune(hi, trovato)
        return trovato
    return leggi_comune(hi)


def _ha_slot(hi: HandlerInput, nome: str) -> bool:
    slots = getattr(hi.request_envelope.request.intent, "slots", None) or {}
    return nome in slots


def _slot(hi: HandlerInput, nome: str) -> str | None:
    return get_slot(hi, nome).value if _ha_slot(hi, nome) else None


# --- risposta -------------------------------------------------------------------------------
def rispondi(hi: HandlerInput, testo: str, continua: bool = False, scheda: str | None = None,
             chiudi: bool = False):
    """Risposta a voce; `scheda` = testo per l'app Alexa, se più completo di quello letto.

    `continua` = il testo contiene già una domanda. Se la skill era già aperta si può fare un'altra domanda
    senza richiamarla; con la frase intera ("chiedi a rifiuti coros...") o con `chiudi` finisce qui.
    """
    sessione = hi.request_envelope.session
    if not continua and not chiudi and sessione is not None and sessione.new is False:
        scheda, testo, continua = scheda or testo, testo + " Cos'altro vuoi sapere?", True
    rb = hi.response_builder.speak(escape(testo, quote=False)).set_card(SimpleCard(TITOLO, scheda or testo))
    if continua:
        rb.ask(escape("Cosa vuoi sapere?", quote=False))
    else:
        rb.set_should_end_session(True)
    return rb.response


def giorno_dallo_slot(valore: str | None) -> date | None:
    """AMAZON.DATE: solo date precise (AAAA-MM-GG); settimane e mesi -> None."""
    if not valore:
        return None
    try:
        return date.fromisoformat(valore)
    except ValueError:
        return None


# --- gestori --------------------------------------------------------------------------------
def crea_adattatore():
    """DynamoDB di Alexa-hosted, se presente; altrimenti None (comune solo per la sessione)."""
    tabella = os.environ.get("DYNAMODB_PERSISTENCE_TABLE_NAME")
    if not tabella:
        return None
    try:
        import boto3
        from ask_sdk_dynamodb.adapter import DynamoDbAdapter

        risorsa = boto3.resource("dynamodb", region_name=os.environ.get("DYNAMODB_PERSISTENCE_REGION"))
        return DynamoDbAdapter(table_name=tabella, create_table=False, dynamodb_resource=risorsa)
    except Exception as e:
        log.warning("persistenza non disponibile: %s", e)
        return None


# Letto a ogni invocazione: i test lo sostituiscono con un adattatore in memoria.
sb = CustomSkillBuilder(persistence_adapter=crea_adattatore())


@sb.request_handler(can_handle_func=is_request_type("LaunchRequest"))
def avvio(hi):
    return rispondi(hi, R.benvenuto(), continua=True)


@sb.request_handler(can_handle_func=is_intent_name("AMAZON.HelpIntent"))
def aiuto(hi):
    return rispondi(hi, R.aiuto(), continua=True)


@sb.request_handler(can_handle_func=lambda hi: is_intent_name("AMAZON.CancelIntent")(hi)
                    or is_intent_name("AMAZON.StopIntent")(hi) or is_intent_name("AMAZON.NavigateHomeIntent")(hi))
def fine(hi):
    return rispondi(hi, "Ciao, e buona differenziata!", chiudi=True)


@sb.request_handler(can_handle_func=is_intent_name("AMAZON.FallbackIntent"))
def non_capito(hi):
    return rispondi(hi, "Non ho capito. " + R.aiuto(), continua=True)


@sb.request_handler(can_handle_func=is_request_type("SessionEndedRequest"))
def sessione_finita(hi):
    return hi.response_builder.response


@sb.request_handler(can_handle_func=is_intent_name("CosaRitiranoIntent"))
def cosa_ritirano(hi):
    giorno = giorno_dallo_slot(_slot(hi, "giorno"))
    return rispondi(hi, R.cosa_ritirano(carica_dati(), giorno, adesso()))


@sb.request_handler(can_handle_func=is_intent_name("QuandoPassaIntent"))
def quando_passa(hi):
    return rispondi(hi, R.quando_passa(carica_dati(), _slot(hi, "rifiuto"), adesso()))


@sb.request_handler(can_handle_func=is_intent_name("DoveLoButtoIntent"))
def dove_lo_butto(hi):
    d, ora = carica_dati(), adesso()
    # Il comune detto qui ("le pile a Uri") vale solo per questa domanda: non cambia quello ricordato.
    oggetto, comune = d.comuni.separa_comune(_slot(hi, "oggetto"))
    serve_comune = R.rifiuto_da_raccoglitore(d, oggetto) is not None
    if serve_comune and comune is None:
        comune = leggi_comune(hi)
    return rispondi(hi, R.dove_lo_butto(d, oggetto, ora, comune), continua=serve_comune and comune is None,
                    scheda=R.dove_lo_butto(d, oggetto, ora, comune, completo=True))


@sb.request_handler(can_handle_func=is_intent_name("EcocentroIntent"))
def ecocentro(hi):
    d = carica_dati()
    comune = comune_dalla_richiesta(hi, d)
    return rispondi(hi, R.ecocentro(d, comune, adesso()), continua=comune is None)


@sb.request_handler(can_handle_func=is_intent_name("EcoisoleIntent"))
def ecoisole(hi):
    d = carica_dati()
    comune = comune_dalla_richiesta(hi, d)
    return rispondi(hi, R.ecoisole(d, comune, _slot(hi, "rifiuto")), continua=comune is None)


@sb.request_handler(can_handle_func=is_intent_name("ImpostaComuneIntent"))
def imposta_comune(hi):
    d = carica_dati()
    detto = _slot(hi, "comune")
    trovato = d.comuni.trova(detto)
    if not trovato:
        nomi = R.elenco([c["nome"] for c in d.comuni.elenco.values()])
        domanda = "Non ho capito il comune." if detto else "In quale comune abiti?"
        return rispondi(hi, f"{domanda} Conosco {nomi}.", continua=True)
    salva_comune(hi, trovato)
    # Chi dice il comune di solito sta per fare una domanda: la conversazione resta aperta.
    return rispondi(hi, f"Va bene, ricordo che abiti a {d.comuni.nome(trovato)}. Cosa vuoi sapere?", continua=True)


@sb.request_handler(can_handle_func=is_intent_name("ContattiIntent"))
def contatti(hi):
    return rispondi(hi, R.contatti())


class ErroreQualsiasi(AbstractExceptionHandler):
    """Qualsiasi errore: risposta di cortesia con il numero verde, mai il silenzio (R010)."""

    def can_handle(self, handler_input, exception):
        return True

    def handle(self, handler_input, exception):
        log.error("errore: %s", exception, exc_info=True)
        return rispondi(handler_input, "Scusa, qualcosa non ha funzionato. Riprova tra poco, "
                                       f"oppure chiama il numero verde, {R.NUMERO_VERDE}.", chiudi=True)


sb.add_exception_handler(ErroreQualsiasi())
lambda_handler = sb.lambda_handler()
