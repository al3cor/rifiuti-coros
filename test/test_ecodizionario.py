"""Test della ricerca nell'ecodizionario (R005 R017)."""
import json
from pathlib import Path

import pytest

from rifiuti.ecodizionario import Ecodizionario

RADICE = Path(__file__).resolve().parent.parent / "dati"


@pytest.fixture(scope="module")
def eco():
    return Ecodizionario.da_file(RADICE / "ecodizionario.json", RADICE / "ecodizionario_correzioni.json")


@pytest.mark.parametrize("domanda,categoria", [
    ("lo spazzolino", "secco"),               # singolare contro "spazzolini" nella voce
    ("le bottiglie di vetro", "vetro"),
    ("BOTTIGLIE DI PLASTICA", "plastica"),
    ("i farmaci", "farmaci"),
    ("la pila", "pile"),
    ("dove butto il tetrapak", "carta"),       # parole della domanda ignorate
    ("cartone del latte", "carta"),           # parole dentro la parentesi
    ("il tappo", "metallo"),                  # "tappi" vince su "tapparelle"
])
def test_domande_tipiche(eco, domanda, categoria):
    # Invariante (R005): plurali, articoli, maiuscole e parole in più non impediscono di trovare la voce.
    risultati = eco.cerca(domanda)
    assert risultati and risultati[0].categoria == categoria, risultati


@pytest.mark.parametrize("domanda", ["", None, "astronave marziana", "il", "x" * 5000])
def test_niente_o_ostile(eco, domanda):
    # Invariante (R005 R010): domanda vuota, estranea o ostile = nessun risultato, mai un'eccezione.
    assert eco.cerca(domanda) == []


def test_ogni_categoria_ha_la_sua_scheda():
    # Invariante (R017): ogni categoria dell'ecodizionario ha contenitore e nome in categorie.json,
    # e la raccolta indicata esiste nel calendario.
    voci = json.loads((RADICE / "ecodizionario.json").read_text(encoding="utf-8"))["voci"]
    categorie = json.loads((RADICE / "categorie.json").read_text(encoding="utf-8"))
    calendario = json.loads((RADICE / "calendario.json").read_text(encoding="utf-8"))
    for c in set(voci.values()):
        assert c in categorie and categorie[c]["dove"], c
        r = categorie[c]["raccolta"]
        assert r is None or r in calendario["rifiuti"], c


def test_voci_con_categorie_diverse_tutte_restituite(eco):
    # Invariante: se le voci migliori dicono cose diverse (pulito/unto), arrivano entrambe.
    categorie = {v.categoria for v in eco.cerca("il cartone della pizza sporco")}
    assert {"carta", "organico"} <= categorie


@pytest.mark.parametrize("domanda,categorie", [
    ("le medicine scadute", {"farmaci"}),       # non "Alimenti (scaduti)": era organico
    ("vestiti usati", {"abiti"}),               # non "Olio usato"
    ("il vecchio televisore rotto", {"ingombranti"}),
    ("l'olio del motore", {"ecocentro"}),       # non l'olio da cucina
    ("l'olio usato", {"olio", "ecocentro"}),    # ambiguo davvero: si leggono entrambe
    ("il latte scaduto", {"organico"}),
    ("scaduto", set()),
])
def test_lo_stato_non_sceglie_la_voce(eco, domanda, categorie):
    # Invariante (R005, L9): un aggettivo di stato da solo non basta a trovare una voce.
    assert {v.categoria for v in eco.cerca(domanda)} == categorie


def test_correzioni_prevalgono():
    eco = Ecodizionario({"Pila": "pile"}, {"aggiungi": {"Pila": "ecocentro"}, "togli": []})
    assert eco.cerca("pila")[0].categoria == "ecocentro"


def test_sinonimi_puntano_a_voci_esistenti():
    # Invariante: ogni sinonimo rimanda a una voce vera (una voce rinominata nel PDF lo romperebbe).
    voci = json.loads((RADICE / "ecodizionario.json").read_text(encoding="utf-8"))["voci"]
    corr = json.loads((RADICE / "ecodizionario_correzioni.json").read_text(encoding="utf-8"))
    for detto, voce in corr.get("sinonimi", {}).items():
        assert voce in voci, detto
