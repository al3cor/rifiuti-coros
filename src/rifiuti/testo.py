"""Normalizzazione del testo detto a voce, condivisa da comuni ed ecodizionario.  # R005 R008"""
from __future__ import annotations

import re
import unicodedata

# Articoli e preposizioni che Alexa può lasciare nella frase ("dove butto lo spazzolino").
PAROLE_VUOTE = frozenset(
    "il lo la i gli le l un uno una un' del dello della dei degli delle di da a al allo alla ai agli alle "
    "in nel nello nella nei negli nelle con per su sul sulla e o d".split()
)
# Lunghezza massima accettata: oltre è testo ostile o sbagliato, si taglia (R010).
MAX_CARATTERI = 200


def senza_accenti(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def normalizza(s: object) -> str:
    """Minuscole, senza accenti né punteggiatura, spazi singoli. Accetta qualsiasi valore."""
    if not isinstance(s, str):
        return ""
    s = senza_accenti(s[:MAX_CARATTERI].lower())
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def parole(s: object) -> list[str]:
    """Parole significative (senza articoli e preposizioni)."""
    return [p for p in normalizza(s).split() if p not in PAROLE_VUOTE]
