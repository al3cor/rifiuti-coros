"""Test del modulo comuni (R006 R008 R013)."""
from datetime import date
from pathlib import Path

import pytest

from rifiuti.comuni import RACCOGLITORI, Comuni, valida
from rifiuti.testo import normalizza, parole

DATI = Path(__file__).resolve().parent.parent / "dati" / "comuni.json"


@pytest.fixture(scope="module")
def com():
    return Comuni.da_file(DATI)


def test_nove_comuni(com):
    # Invariante: la skill copre tutti e 9 i comuni del calendario.
    assert len(com.elenco) == 9


@pytest.mark.parametrize("detto,atteso", [("Ossi", "ossi"), ("comune di Ossi", "ossi"), ("URI.", "uri"),
                                           ("Putifigari", "putifigari"), ("Sassari", None), ("", None), (None, None)])
def test_trova_comune(com, detto, atteso):
    # Invariante (R008): il nome detto in modi diversi porta al comune giusto, uno estraneo a nessuno.
    assert com.trova(detto) == atteso


def test_orari_stagionali(com):
    # Invariante (R006): Ittiri ha orari diversi d'estate e d'inverno, scelti dalla data.
    inverno = com.orari_ecocentro("ittiri", date(2026, 12, 21))
    estate = com.orari_ecocentro("ittiri", date(2026, 7, 1))
    assert inverno and estate and inverno["1"] != estate["1"]


def test_comune_senza_ecocentro(com):
    assert com.orari_ecocentro("tissi", date(2026, 12, 21)) is None


def test_ecoisole_filtrate_per_rifiuto(com):
    # Invariante (R013): il filtro restituisce solo ecoisole che accettano quel rifiuto.
    olio = com.ecoisole("ossi", "olio")
    assert olio and all("olio" in e["rifiuti"] for e in olio)
    assert len(olio) < len(com.ecoisole("ossi"))


@pytest.mark.parametrize("ostile", [None, [], {"comuni": []}, {"comuni": {"x": {"nome": "X", "ecocentro": {"orari": [{}]}}}}])
def test_valida_non_solleva(ostile):
    assert valida(ostile)


def test_normalizza_ostile():
    # Invariante (R010): qualunque valore in ingresso dà una stringa, mai un'eccezione.
    assert normalizza(None) == "" and normalizza(3) == ""
    assert len(normalizza("à" * 10_000)) <= 200
    assert parole("Lo SPAZZOLINO da denti!") == ["spazzolino", "denti"]


@pytest.mark.parametrize("frase,atteso", [
    ("le pile a Ossi", ("le pile", "ossi")), ("i farmaci ad Ittiri", ("i farmaci", "ittiri")),
    ("gli ossi", ("gli ossi", None)), ("a Ossi", ("a Ossi", None)), ("le pile a Sassari", ("le pile a Sassari", None)),
    (None, (None, None))])
def test_separa_comune(com, frase, atteso):
    # Invariante (R013): "gli ossi" (l'oggetto) non diventa il comune di Ossi.
    assert com.separa_comune(frase) == atteso


def test_ogni_comune_ha_i_raccoglitori(com):
    # Invariante (R013): la guida elenca farmaci, pile e olio per tutti i comuni, senza doppioni.
    for chiave in com.elenco:
        for rifiuto in RACCOGLITORI:
            punti = com.punti_raccolta(chiave, rifiuto)
            assert punti and len(punti) == len(set(punti)), (chiave, rifiuto)


def test_raccoglitori_solo_tossici_esclusi_dai_farmaci(com):
    # Invariante (R013): i punti marcati solo "T e/o F" (tossici/infiammabili) non sono per i farmaci.
    assert com.punti_raccolta("olmedo", "farmaci") == ["via Sassari", "via Marconi"]
    assert com.punti_raccolta("putifigari", "farmaci") == ["via Gramsci", "via La Marmora"]


@pytest.mark.parametrize("ostile", [[], "x", {"pile": "via Roma"}, {"olio": [None]}])
def test_valida_raccoglitori(ostile):
    assert valida({"contatti": {"numero_verde": "1"}, "comuni": {"x": {"nome": "X", "raccoglitori": ostile}}})
