"""Controlli statici del modello di interazione it-IT (R015): errori che Amazon rifiuterebbe al build."""
import json
import re
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
MODELLO = json.loads((RADICE / "skill/skill-package/interactionModels/custom/it-IT.json").read_text(encoding="utf-8"))
LM = MODELLO["interactionModel"]["languageModel"]
CODICE = (RADICE / "skill/lambda/lambda_function.py").read_text(encoding="utf-8")


def test_slot_delle_frasi_dichiarati():
    # Invariante: ogni {slot} usato in una frase è dichiarato nell'intento.
    for intento in LM["intents"]:
        dichiarati = {s["name"] for s in intento.get("slots", [])}
        for frase in intento.get("samples", []):
            assert set(re.findall(r"{(\w+)}", frase)) <= dichiarati, (intento["name"], frase)


def test_nessuna_frase_in_due_intenti():
    # Invariante: la stessa frase in due intenti fa fallire il build del modello.
    viste = {}
    for intento in LM["intents"]:
        for frase in intento.get("samples", []):
            chiave = frase.lower().strip()
            assert chiave not in viste, (frase, viste.get(chiave), intento["name"])
            viste[chiave] = intento["name"]


def test_ogni_intento_ha_un_gestore():
    # Invariante: un intento nel modello senza gestore finirebbe nella risposta di errore.
    for intento in LM["intents"]:
        nome = intento["name"]
        assert f'is_intent_name("{nome}")' in CODICE, nome


def test_tipi_degli_slot_esistono():
    tipi = {t["name"] for t in LM["types"]}
    for intento in LM["intents"]:
        for s in intento.get("slots", []):
            assert s["type"].startswith("AMAZON.") or s["type"] in tipi, s


def test_searchquery_con_frase_di_appoggio():
    # Invariante: AMAZON.SearchQuery richiede altre parole nella frase oltre allo slot.
    for intento in LM["intents"]:
        sq = {s["name"] for s in intento.get("slots", []) if s["type"] == "AMAZON.SearchQuery"}
        for frase in intento.get("samples", []):
            for nome in sq:
                if f"{{{nome}}}" in frase:
                    assert frase.replace(f"{{{nome}}}", "").strip(), frase


def test_nome_di_invocazione_valido():
    nome = LM["invocationName"]
    assert nome == nome.lower() and len(nome.split()) >= 2 and "alexa" not in nome
