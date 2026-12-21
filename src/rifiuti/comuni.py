"""Comuni del Coros: ecocentri, contatti, ecoisole, raccoglitori stradali (dati/comuni.json).  # R006 R007 R008 R013"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from .testo import normalizza

GIORNI = ("lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica")
# Rifiuti con raccoglitori stradali elencati nei dati (stesse chiavi di categorie.json).
RACCOGLITORI = ("farmaci", "pile", "olio")


class Comuni:
    def __init__(self, dati: dict):
        errori = valida(dati)
        if errori:
            raise ValueError("; ".join(errori))
        self.dati = dati
        self.elenco: dict = dati["comuni"]
        self.contatti: dict = dati["contatti"]

    @classmethod
    def da_file(cls, percorso: str | Path) -> "Comuni":
        with open(percorso, encoding="utf-8") as f:
            return cls(json.load(f))

    def trova(self, detto: object) -> str | None:
        """Chiave del comune detto a voce ("Ossi", "comune di ossi", "Uri."), o None."""
        n = normalizza(detto)
        if not n:
            return None
        for chiave, c in self.elenco.items():
            nome = normalizza(c["nome"])
            if n == nome or n.split()[-1] == nome or n.endswith(" " + nome):
                return chiave
        return None

    def separa_comune(self, frase: object) -> tuple[object, str | None]:
        """"le pile a Ossi" -> ("le pile", "ossi"). Serve la "a": "gli ossi" resta un oggetto."""
        parti = normalizza(frase).split()
        if len(parti) >= 3 and parti[-2] in ("a", "ad"):
            for chiave, c in self.elenco.items():
                if normalizza(c["nome"]) == parti[-1]:
                    return " ".join(parti[:-2]), chiave
        return frase, None

    def nome(self, chiave: str) -> str:
        return self.elenco[chiave]["nome"]

    def orari_ecocentro(self, chiave: str, giorno: date) -> dict[str, str] | None:
        """Orari della settimana valida in `giorno` ({"1": "08:00-10:30", ...}); None se non c'è ecocentro."""
        eco = self.elenco[chiave].get("ecocentro")
        if not eco:
            return None
        md = giorno.strftime("%m-%d")
        for periodo in eco["orari"]:
            dal, al = periodo.get("dal"), periodo.get("al")
            if dal is None or (dal <= md <= al if dal <= al else (md >= dal or md <= al)):
                return periodo["orari"]
        return None

    def ecoisole(self, chiave: str, rifiuto: str | None = None) -> list[dict]:
        """Ecoisole del comune; con `rifiuto`, solo quelle che lo accettano."""
        isole = (self.elenco[chiave].get("ecoisole") or {}).get("elenco", [])
        return [e for e in isole if rifiuto is None or rifiuto in e["rifiuti"]]

    def punti_raccolta(self, chiave: str, rifiuto: str) -> list[str]:
        """Dove portare farmaci, pile o olio: prima le ecoisole (elenco più recente), poi i raccoglitori."""
        isole = [f"ecoisola in {e['indirizzo']}" for e in self.ecoisole(chiave, rifiuto)]
        return isole + list((self.elenco[chiave].get("raccoglitori") or {}).get(rifiuto, []))


def valida(dati: object) -> list[str]:
    """Errori di formato di comuni.json (vuoto se va bene). Non solleva mai eccezioni."""
    if not isinstance(dati, dict):
        return ["comuni.json deve essere un oggetto"]
    errori = []
    if not isinstance(dati.get("contatti"), dict) or "numero_verde" not in dati.get("contatti", {}):
        errori.append("manca contatti.numero_verde")
    comuni = dati.get("comuni")
    if not isinstance(comuni, dict) or not comuni:
        return errori + ["manca 'comuni'"]
    for chiave, c in comuni.items():
        if not isinstance(c, dict) or not isinstance(c.get("nome"), str):
            errori.append(f"{chiave}: manca il nome")
            continue
        racc = c.get("raccoglitori")
        if racc is not None:
            for rifiuto in RACCOGLITORI:
                punti = racc.get(rifiuto, []) if isinstance(racc, dict) else None
                if not isinstance(punti, list) or not all(isinstance(p, str) and p for p in punti):
                    errori.append(f"{chiave}: raccoglitori di {rifiuto} non validi")
        eco = c.get("ecocentro")
        if eco is None:
            continue
        periodi = eco.get("orari") if isinstance(eco, dict) else None
        if not isinstance(periodi, list) or not periodi:
            errori.append(f"{chiave}: ecocentro senza orari")
            continue
        for p in periodi:
            o = p.get("orari") if isinstance(p, dict) else None
            if not isinstance(o, dict) or set(o) != {str(n) for n in range(1, 8)}:
                errori.append(f"{chiave}: orari dell'ecocentro senza i 7 giorni")
    return errori
