"""Frasi in italiano della skill, senza dipendenze da Alexa.  # R003 R004 R005 R006 R007 R009 R013 R017

Ogni funzione riceve i dati già caricati e "adesso" (data e ora di Roma) e restituisce il testo
da leggere. Nessuna funzione solleva eccezioni per input sbagliati: chi chiama (la skill) passa
quello che ha capito Alexa, anche vuoto.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta

from .calendario import Calendario, Esito
from .comuni import RACCOGLITORI, Comuni
from .ecodizionario import Ecodizionario
from .testo import normalizza, parole

NUMERO_VERDE = "800 134 089"
GIORNI = ("lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica")
MESI = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
        "settembre", "ottobre", "novembre", "dicembre")
# Ora (esclusa) fino a cui "oggi" vale ancora per la raccolta: i rifiuti si espongono entro le 6.
ORA_FINE_RITIRO = 6

# Come si può chiamare a voce ogni rifiuto del calendario.
RIFIUTI_DETTI = {
    "organico": "organico", "umido": "organico",
    "plastica": "plastica", "plastiche": "plastica",
    "carta": "carta", "cartone": "carta", "carta e cartone": "carta", "cartoni": "carta",
    "vetro": "vetro",
    "alluminio": "alluminio", "lattine": "alluminio", "lattina": "alluminio", "metalli": "alluminio", "metallo": "alluminio",
    "secco": "secco", "indifferenziata": "secco", "indifferenziato": "secco", "secco non riciclabile": "secco",
    "panni": "panni", "pannolini": "panni", "panni igienici": "panni", "pannoloni": "panni",
    "scarti cibo": "organico",
}
# Rifiuti che si possono chiedere ma non passano porta a porta: chiave di categorie.json.
SENZA_PORTA_A_PORTA = {
    "olio": "olio", "olio esausto": "olio", "vestiti": "abiti", "abiti": "abiti", "abiti usati": "abiti",
    "indumenti": "abiti", "ingombranti": "ingombranti", "pile": "pile", "farmaci": "farmaci", "medicinali": "farmaci",
}
# Come si chiamano a voce i rifiuti con raccoglitori stradali.
NOMI_RACCOGLITORI = {"farmaci": "i farmaci", "pile": "le pile", "olio": "l'olio vegetale"}
# Quanti punti di raccolta si leggono a voce: l'elenco completo va nella scheda dell'app.
MAX_PUNTI_A_VOCE = 4


@dataclass
class Dati:
    """Tutto ciò che serve per rispondere, caricato una volta sola."""

    calendario: Calendario
    comuni: Comuni
    ecodizionario: Ecodizionario
    categorie: dict


# --- formattazione ----------------------------------------------------------------------
def data_parlata(giorno: date, oggi: date) -> str:
    delta = (giorno - oggi).days
    base = f"{GIORNI[giorno.weekday()]} {giorno.day} {MESI[giorno.month - 1]}"
    if giorno.year != oggi.year:
        base += f" {giorno.year}"
    return {0: f"oggi, {base}", 1: f"domani, {base}", 2: f"dopodomani, {base}"}.get(delta, base)


def ora_parlata(hhmm: str) -> str:
    h, _, m = hhmm.strip().partition(":")
    h = str(int(h)) if h.isdigit() else h
    return h if m in ("", "00") else f"{h} e {m}"


def fasce_parlate(testo: str) -> str:
    """"08:00-10:30 e 14:30-16:30" -> "dalle 8 alle 10 e 30 e dalle 14 e 30 alle 16 e 30"."""
    parti = []
    for fascia in testo.split(" e "):
        inizio, _, fine = fascia.partition("-")
        parti.append(f"dalle {ora_parlata(inizio)} alle {ora_parlata(fine)}")
    return " e ".join(parti)


def nome_rifiuto(cal: Calendario, chiave: str) -> str:
    """Nome con l'articolo ("la carta e il cartone"), dal campo "detto" dei dati."""
    r = cal.rifiuti[chiave]
    return r.get("detto") or r["nome"]


def come_detto(detto: object) -> str:
    """Il testo detto, ripulito, per ripeterlo nella risposta."""
    return " ".join(detto.split())[:60] if isinstance(detto, str) else ""


def elenco(parti: list[str]) -> str:
    if len(parti) <= 1:
        return "".join(parti)
    return ", ".join(parti[:-1]) + " e " + parti[-1]


def nome_parlato(voce: str) -> str:
    """Nome di una voce dell'ecodizionario leggibile a voce (parentesi e barre tolte)."""
    s = voce.replace("e/o", "o").replace("/", " o ").replace("(", ", ").replace(")", "")
    return " ".join(s.replace(" ,", ",").split()).strip(", ")


def chiave_rifiuto(detto: object) -> str | None:
    """Rifiuto del calendario detto a voce ("la carta", "l'umido"), o None."""
    return RIFIUTI_DETTI.get(" ".join(parole(detto)))


def plurale(cal: Calendario, chiave: str) -> bool:
    return bool(cal.rifiuti[chiave].get("plurale"))


def oggi_di_raccolta(adesso: datetime) -> date:
    """Primo giorno di raccolta ancora utile: prima delle 6 è oggi, dopo è domani."""
    return adesso.date() if adesso.hour < ORA_FINE_RITIRO else adesso.date() + timedelta(days=1)


AVVISO_INCERTO = ("Attenzione: è una settimana di feste e non ho ancora il calendario dei recuperi "
                  f"per quel periodo. Controlla sul sito dell'Unione o chiama il numero verde, {NUMERO_VERDE}.")


# --- risposte ---------------------------------------------------------------------------
def benvenuto() -> str:
    return ("Ciao! Questo è un servizio non ufficiale, con il calendario della raccolta differenziata "
            "dei comuni dell'Unione del Coros preso dai documenti pubblici. Puoi chiedermi cosa ritirano "
            "domani, quando passa la carta o dove butto lo spazzolino. Cosa vuoi sapere?")


def aiuto() -> str:
    return ("Puoi chiedermi: cosa ritirano domani, o un altro giorno; quando passa il vetro, o un altro rifiuto; "
            "dove butto le pile, o un altro oggetto; gli orari dell'ecocentro; il numero verde. "
            "Non sono un servizio ufficiale: per segnalazioni e prenotazioni chiama il numero verde, "
            f"{NUMERO_VERDE}. Cosa vuoi sapere?")


def cosa_ritirano(d: Dati, giorno: date | None, adesso: datetime) -> str:
    oggi = adesso.date()
    if giorno is None:
        giorno = oggi_di_raccolta(adesso)
    esito = d.calendario.raccolte(giorno)
    quando = data_parlata(giorno, oggi)
    quando = quando[0].upper() + quando[1:] + ("," if "," in quando else "")
    if esito.festa:
        testo = f"{quando} è festa: non si ritira niente."
    elif not esito.rifiuti:
        testo = f"{quando} non si ritira niente."
    else:
        nomi = [nome_rifiuto(d.calendario, r) for r in esito.rifiuti]
        verbo = "si ritira" if len(nomi) == 1 else "si ritirano"
        testo = f"{quando} {verbo} {elenco(nomi)}."
        if esito.recupero:
            testo += " È un giorno di recupero per le feste."
        testo += " " + esposizione(giorno, oggi, adesso)
    if not esito.certo:
        testo += " " + AVVISO_INCERTO
    return testo


def esposizione(giorno: date, oggi: date, adesso: datetime) -> str:
    if giorno == oggi and adesso.hour < ORA_FINE_RITIRO:
        return "Da mettere fuori entro le 6."
    if giorno == oggi:
        return "Andava messo fuori entro le 6 di stamattina."
    if giorno == oggi + timedelta(days=1):
        return "Da mettere fuori stasera, dopo le 22."
    return "Da mettere fuori la sera prima, dopo le 22."


def quando_passa(d: Dati, detto: object, adesso: datetime) -> str:
    chiave = chiave_rifiuto(detto)
    altra = SENZA_PORTA_A_PORTA.get(" ".join(parole(detto)))
    if chiave is None and altra in d.categorie:
        cosa = come_detto(detto)
        return f"{cosa[:1].upper()}{cosa[1:]} non passa porta a porta: {d.categorie[altra]['dove']}."
    if chiave is None:
        return ("Non ho capito quale rifiuto. Puoi chiedermi dell'organico, della plastica, della carta, "
                "del vetro, dell'alluminio o del secco.")
    da = oggi_di_raccolta(adesso)
    esito = d.calendario.prossima(chiave, da)
    nome = nome_rifiuto(d.calendario, chiave)
    if esito is None:
        return f"Non trovo il prossimo ritiro per {nome}. Chiedi al numero verde, {NUMERO_VERDE}."
    oggi = adesso.date()
    verbo = "passano" if plurale(d.calendario, chiave) else "passa"
    testo = f"{nome[0].upper()}{nome[1:]} {verbo} {data_parlata(esito.giorno, oggi)}. {esposizione(esito.giorno, oggi, adesso)}"
    if chiave == "panni":
        testo += " Il ritiro dei panni è solo per chi è iscritto al servizio."
    if not esito.certo:
        testo += " " + AVVISO_INCERTO
    return testo


def rifiuto_da_raccoglitore(d: Dati, oggetto: object) -> str | None:
    """Rifiuto con raccoglitori stradali (farmaci, pile, olio) a cui appartiene l'oggetto, o None."""
    return next((v.categoria for v in d.ecodizionario.cerca(oggetto) if v.categoria in RACCOGLITORI), None)


def punti_raccolta(d: Dati, rifiuto: str, comune: str | None, completo: bool = False) -> str:
    """Punti di raccolta nel comune; a voce solo i primi, con `completo` (scheda dell'app) tutti."""
    nome = NOMI_RACCOGLITORI[rifiuto]
    if comune is None:
        return (f"Per sapere dove portare {nome} dimmi il tuo comune, per esempio: abito a Ossi. "
                "Poi rifammi la domanda.")
    punti = d.comuni.punti_raccolta(comune, rifiuto)
    dove = d.comuni.nome(comune)
    if not punti:
        return f"Per {nome} non ho i punti di raccolta di {dove}. Chiedi al numero verde, {NUMERO_VERDE}."
    letti = punti if completo or len(punti) <= MAX_PUNTI_A_VOCE + 1 else punti[:MAX_PUNTI_A_VOCE]
    inizio = "il punto di raccolta è" if len(punti) == 1 else "i punti di raccolta sono"
    testo = f"A {dove}, per {nome}, {inizio}: {'; '.join(letti)}"
    if len(letti) < len(punti):
        testo += f"; e altri {len(punti) - len(letti)}, che trovi nella scheda dell'app Alexa"
    return testo + ". I raccoglitori vengono da una guida del 2020: qualcuno può essere cambiato."


def dove_lo_butto(d: Dati, oggetto: object, adesso: datetime, comune: str | None = None,
                  completo: bool = False) -> str:
    """Categoria dell'oggetto e, per farmaci, pile e olio, dove sono i raccoglitori nel comune."""
    testo = _categoria_oggetto(d, oggetto, adesso)
    rifiuto = rifiuto_da_raccoglitore(d, oggetto)
    return f"{testo} {punti_raccolta(d, rifiuto, comune, completo)}" if rifiuto else testo


def _categoria_oggetto(d: Dati, oggetto: object, adesso: datetime) -> str:
    detto = normalizza(oggetto)
    voci = d.ecodizionario.cerca(oggetto)
    if not voci:
        if not detto:
            return "Quale oggetto vuoi buttare? Per esempio: dove butto lo spazzolino."
        return (f"Non ho trovato {detto} nell'ecodizionario. Prova a dirlo con altre parole, "
                f"oppure chiedi al numero verde, {NUMERO_VERDE}.")
    categorie = {v.categoria for v in voci}
    if len(categorie) > 1:
        frasi = [f"{nome_parlato(v.nome)}: {d.categorie[v.categoria]['dove']}." for v in voci]
        return "Dipende. " + " ".join(frasi)
    voce = voci[0]
    cat = d.categorie[voce.categoria]
    testo = f"{nome_parlato(voce.nome)}: {cat['dove']}."
    if cat.get("raccolta"):
        esito = d.calendario.prossima(cat["raccolta"], oggi_di_raccolta(adesso))
        if esito is not None and esito.certo:
            testo += f" Il prossimo ritiro è {data_parlata(esito.giorno, adesso.date())}."
    return testo


def ecocentro(d: Dati, comune: str | None, adesso: datetime) -> str:
    if comune is None:
        return "Di quale comune? Per esempio: orari dell'ecocentro di Ossi."
    nome = d.comuni.nome(comune)
    eco = d.comuni.elenco[comune].get("ecocentro")
    orari = d.comuni.orari_ecocentro(comune, adesso.date())
    if not eco or not orari:
        return f"Per {nome} non ho gli orari di un ecocentro. Chiedi al numero verde, {NUMERO_VERDE}."
    testo = f"L'ecocentro di {nome} è in {eco['indirizzo']}. "
    oggi = adesso.date()
    for n in range(7):
        g = oggi + timedelta(days=n)
        fascia = (d.comuni.orari_ecocentro(comune, g) or {}).get(str(g.isoweekday()), "chiuso")
        if fascia != "chiuso":
            quando = "Oggi" if n == 0 else ("Domani" if n == 1 else f"{GIORNI[g.weekday()].capitalize()}")
            prima = "" if n == 0 else ("Oggi è chiuso. " if n >= 1 else "")
            testo += f"{prima}{quando} è aperto {fasce_parlate(fascia)}."
            break
    else:
        testo += "Non trovo giorni di apertura nella prossima settimana."
    return testo + " Gli orari vengono da un calendario del 2020: per sicurezza verifica con il numero verde."


def contatti() -> str:
    return (f"Il numero verde è {NUMERO_VERDE}, dal lunedì al sabato dalle 8 e 30 alle 12 e 30. "
            "Lì si prenotano gli ingombranti, ritirati il martedì, e gli sfalci, ritirati il sabato, "
            "e ci si iscrive al ritiro dei panni igienici.")


def ecoisole(d: Dati, comune: str | None, detto: object = None) -> str:
    if comune is None:
        return "Di quale comune? Per esempio: ecoisole di Ossi."
    nome = d.comuni.nome(comune)
    tutte = d.comuni.ecoisole(comune)
    if not tutte:
        return f"Non ho l'elenco delle ecoisole di {nome}."
    rifiuto = chiave_rifiuto(detto) or (" ".join(parole(detto)) or None)
    if rifiuto == "alluminio":
        rifiuto = "metalli"
    scelte = d.comuni.ecoisole(comune, rifiuto) if rifiuto else []
    if rifiuto and not scelte:
        return f"A {nome} ci sono {len(tutte)} ecoisole, ma non ne trovo una per {come_detto(detto)}."
    if rifiuto:
        indirizzi = elenco([e["indirizzo"] for e in scelte[:3]])
        altre = f", e altre {len(scelte) - 3}" if len(scelte) > 3 else ""
        return f"A {nome}, per {come_detto(detto)} puoi usare le ecoisole in {indirizzi}{altre}."
    return f"A {nome} ci sono {len(tutte)} ecoisole. Chiedimi per un rifiuto, per esempio: ecoisola per l'olio."
