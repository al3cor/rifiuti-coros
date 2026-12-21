"""Comune ricordato su Workers KV (R008): solo il comune, chiave non in chiaro, scrittura solo se cambia."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skill" / "worker"))
import persistenza as P  # noqa: E402


def test_chiave_non_contiene_id_utente():
    # Invariante (R008, privacy): in KV non finisce l'id di Amazon in chiaro.
    k = P.chiave_utente("amzn1.ask.account.SEGRETO")
    assert "SEGRETO" not in k and k == P.chiave_utente("amzn1.ask.account.SEGRETO")


def test_scrive_solo_se_cambia_e_solo_il_comune():
    a = P.AttributiPrecaricati({"comune": "ossi"})
    a.save_attributes(None, {"comune": "ossi"})
    assert a.da_scrivere is None
    a.save_attributes(None, {"comune": "uri", "altro": "dato"})
    assert a.da_scrivere == {"comune": "uri"}


def test_attributi_letti_sono_una_copia():
    a = P.AttributiPrecaricati(None)
    a.get_attributes(None)["comune"] = "uri"
    assert a.get_attributes(None) == {}
