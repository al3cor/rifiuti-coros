"""Test delle frasi (R003 R004 R005 R009 R010)."""
import json
from datetime import date, datetime
from pathlib import Path

import pytest

from rifiuti import risposte as R
from rifiuti.calendario import Calendario
from rifiuti.comuni import Comuni
from rifiuti.ecodizionario import Ecodizionario

DATI = Path(__file__).resolve().parent.parent / "dati"
SERA = datetime(2026, 12, 21, 20, 30)


@pytest.fixture(scope="module")
def d():
    return R.Dati(Calendario.da_file(DATI / "calendario.json"), Comuni.da_file(DATI / "comuni.json"),
                  Ecodizionario.da_file(DATI / "ecodizionario.json", DATI / "ecodizionario_correzioni.json"),
                  json.loads((DATI / "categorie.json").read_text(encoding="utf-8")))


def test_benvenuto_e_aiuto_dicono_non_ufficiale():
    # Invariante (R009): avvio e aiuto dichiarano che il servizio non è ufficiale; l'aiuto dà il numero verde.
    assert "non ufficiale" in R.benvenuto()
    assert "ufficiale" in R.aiuto() and R.NUMERO_VERDE in R.aiuto()


def test_prima_delle_6_vale_oggi_dopo_domani(d):
    # Invariante (R003): senza giorno, prima delle 6 si risponde per oggi, dopo per domani.
    assert R.cosa_ritirano(d, None, datetime(2026, 12, 22, 5, 0)).startswith("Oggi")
    assert R.cosa_ritirano(d, None, datetime(2026, 12, 22, 7, 0)).startswith("Domani")


def test_settimana_incerta_rimanda_al_numero_verde(d):
    # Invariante (R002): dove i recuperi mancano la risposta lo dice e dà il numero verde.
    assert R.NUMERO_VERDE in R.cosa_ritirano(d, date(2027, 3, 30), SERA)


@pytest.mark.parametrize("detto", ["la carta", "l'umido", "Lattine", "il secco"])
def test_quando_passa_capisce_i_nomi(d, detto):
    # Invariante (R004): nomi detti con articoli e sinonimi portano a una data.
    assert "dicembre" in R.quando_passa(d, detto, SERA)


def test_dove_lo_butto_dice_il_prossimo_ritiro(d):
    # Invariante (R017): per un rifiuto del porta a porta si dice anche quando passa.
    assert "prossimo ritiro" in R.dove_lo_butto(d, "lo spazzolino", SERA)


@pytest.mark.parametrize("ostile", [None, "", 42, "x" * 10_000, "<speak>", "'; DROP TABLE"])
def test_nessuna_risposta_solleva(d, ostile):
    # Invariante (R010): qualunque cosa capisca Alexa, ogni risposta è un testo non vuoto.
    for testo in (R.quando_passa(d, ostile, SERA), R.dove_lo_butto(d, ostile, SERA),
                  R.ecoisole(d, "ossi", ostile), R.ecocentro(d, None, SERA)):
        assert isinstance(testo, str) and testo
