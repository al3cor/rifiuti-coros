"""Test del motore del calendario (R001 R002 R004). Ogni test dice l'invariante che protegge."""
import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from rifiuti.calendario import Calendario, DatiNonValidi, occorrenza_nel_mese, pasqua, valida

DATI = Path(__file__).resolve().parent.parent / "dati" / "calendario.json"


@pytest.fixture(scope="module")
def cal():
    return Calendario.da_file(DATI)


def test_dati_veri_validi():
    # Invariante: il file pubblicato passa la validazione (un refuso in un rifiuto lo romperebbe).
    assert valida(json.loads(DATI.read_text(encoding="utf-8"))) == []


def test_pasqua_date_note():
    # Invariante: Pasquetta cade il giorno giusto (sbagliare l'algoritmo sposta una festa).
    assert pasqua(2024) == date(2024, 3, 31)
    assert pasqua(2026) == date(2026, 4, 5)
    assert pasqua(2027) == date(2027, 3, 28)
    assert pasqua(2038) == date(2038, 4, 25)


def test_secco_e_alluminio_solo_settimane_dispari(cal):
    # Invariante: secco (martedì) e alluminio (venerdì) solo la 1a/3a/5a occorrenza nel mese,
    # nei giorni senza recuperi.
    g = date(2026, 1, 1)
    while g.year == 2026:
        if g not in cal._recuperi and g.isoweekday() in (2, 5):
            rif = "secco" if g.isoweekday() == 2 else "alluminio"
            assert (rif in cal.raccolte(g).rifiuti) == (occorrenza_nel_mese(g) in (1, 3, 5)), g
        g += timedelta(days=1)


def test_recupero_prevale_sulla_regola_settimanale(cal):
    # Invariante: un giorno dei recuperi usa la voce del recupero, non la settimana normale.
    esito = cal.raccolte(date(2026, 4, 8))  # mercoledì dopo Pasquetta: secco al posto della carta
    assert esito.recupero and "secco" in esito.rifiuti and "carta" not in esito.rifiuti


def test_festa_senza_raccolta(cal):
    # Invariante: a Natale non si ritira niente.
    esito = cal.raccolte(date(2026, 12, 25))
    assert esito.festa and esito.rifiuti == ()


def test_panni_solo_se_richiesti(cal):
    # Invariante: i panni (servizio su iscrizione) non compaiono se non richiesti.
    lunedi = date(2026, 1, 12)
    assert "panni" not in cal.raccolte(lunedi).rifiuti
    assert "panni" in cal.raccolte(lunedi, panni=True).rifiuti


def test_settimana_di_festa_senza_recuperi_non_e_certa(cal):
    # Invariante (R002): fuori dai recuperi pubblicati, la settimana di una festa è incerta;
    # le altre settimane restano certe.
    assert not cal.coperto(date(2027, 3, 30))
    assert cal.raccolte(date(2027, 3, 30)).certo is False  # settimana di Pasquetta 2027
    assert cal.raccolte(date(2027, 3, 23)).certo is True


def test_prossima_tiene_conto_dei_recuperi(cal):
    # Invariante (R004): "quando passa" usa i recuperi (vetro anticipato a martedì 22/12).
    esito = cal.prossima("vetro", date(2026, 12, 21))
    assert esito is not None and esito.giorno == date(2026, 12, 22)


def test_prossima_rifiuto_sconosciuto(cal):
    with pytest.raises(ValueError):
        cal.prossima("uranio", date(2026, 12, 21))


def test_ogni_festa_coperta_ha_la_sua_voce(cal):
    # Invariante sui dati: dentro gli anni dei recuperi ogni festa senza raccolta ha una voce
    # esplicita (festa o recupero); dimenticarne una darebbe la raccolta normale in un giorno di festa.
    for dal, al in cal._coperture:
        g = dal
        while g <= al:
            if cal.festa_senza_raccolta(g):
                assert g in cal._recuperi, g
            g += timedelta(days=1)


@pytest.mark.parametrize("ostile", [None, [], "testo", 3, {"rifiuti": "x"},
                                    {"rifiuti": {"a": {}}, "settimanale": {"domestiche": {"9": []}}}])
def test_valida_non_solleva_mai(ostile):
    # Invariante (R010): dati rovinati danno errori leggibili, mai un'eccezione.
    assert valida(ostile)


def test_rifiuto_sconosciuto_rifiutato():
    dati = json.loads(DATI.read_text(encoding="utf-8"))
    dati["settimanale"]["domestiche"]["1"].append({"r": "carta_igienica"})
    with pytest.raises(DatiNonValidi):
        Calendario(dati)
