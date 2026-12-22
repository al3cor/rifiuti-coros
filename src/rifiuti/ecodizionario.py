"""Ricerca tollerante nell'ecodizionario: "dove butto lo spazzolino?".  # R005 R017

Ogni voce viene ridotta a radici di parola (minuscole, senza accenti, senza articoli, senza
l'ultima vocale: "spazzolini" e "spazzolino" diventano "spazzolin"); dalla domanda si tolgono
anche le parole della domanda stessa ("dove butto", "come si smaltisce"). Ogni radice chiesta
vale 2 punti se la voce ha la stessa radice, 1 se una radice della voce comincia con essa
(solo da 5 lettere: "bottigl" trova "bottiglie"). Una voce risponde se contiene almeno metà
delle radici chieste che nominano l'oggetto: gli aggettivi di stato ("scaduto", "usato", "rotto")
danno punti ma da soli non scelgono una voce ("medicine scadute" non è "alimenti scaduti"). Vincono il punteggio più alto, poi più radici nel nome principale (prima
della parentesi), poi le voci più corte. Si restituiscono solo le voci a pari punteggio con la
migliore: se hanno categorie diverse (cartone della pizza pulito o unto), chi risponde le legge.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .testo import parole

# Massimo di voci restituite: a voce se ne leggono poche.
MAX_RISULTATI = 3
# Lunghezza minima di una radice per valere come inizio di una parola più lunga.
MIN_PREFISSO = 5
# Parole della domanda, non dell'oggetto.
PAROLE_DOMANDA = frozenset(
    "dove come cosa quale quali butto butta buttare buttarlo buttarla buttarli buttarle getto gettare "
    "metto mettere va vanno devo deve posso puo si smaltire smaltisco smaltisce conferire conferisco "
    "differenzia differenziare differenzio raccolta rifiuto rifiuti".split()
)
# Stato dell'oggetto, non l'oggetto: precisa la scelta fra voci già trovate, non ne trova di nuove.
PAROLE_STATO = frozenset(
    p + v
    for p in ("scadut usat rott vecchi nuov vuot sporc sporch pulit unt bagnat consumat deteriorat "
              "bruciat scaric scarich esaust avariat").split()
    for v in ("", "o", "a", "i", "e")
)


def radice(parola: str) -> str:
    if len(parola) > 3 and parola[-1] in "aeiou":
        return parola[:-1]
    return parola


RADICI_STATO = frozenset(radice(p) for p in PAROLE_STATO)


def radici(testo: object) -> list[str]:
    return [radice(p) for p in parole(testo)]


def radici_domanda(testo: object) -> list[str]:
    return [radice(p) for p in parole(testo) if p not in PAROLE_DOMANDA]


@dataclass(frozen=True)
class Voce:
    nome: str
    categoria: str


class Ecodizionario:
    def __init__(self, voci: dict[str, str], correzioni: dict | None = None):
        voci = dict(voci)
        self._equivalenze: list[tuple[set[str], list[str]]] = []
        if correzioni:
            for nome in correzioni.get("togli", []):
                voci.pop(nome, None)
            voci.update(correzioni.get("aggiungi", {}))
            self._equivalenze = [(set(radici(detto)), radici(al_posto))
                                 for detto, al_posto in correzioni.get("equivalenze", {}).items()]
            for detto, voce in correzioni.get("sinonimi", {}).items():
                if voce in voci:  # un sinonimo di una voce inesistente viene ignorato (lo segnala il test)
                    voci[detto] = voci[voce]
        self.voci = voci
        self._indice = []
        for nome, cat in voci.items():
            principale = re.split(r"[(\-]", nome, maxsplit=1)[0]
            self._indice.append((Voce(nome, cat), set(radici(principale)), set(radici(nome))))

    @classmethod
    def da_file(cls, percorso: str | Path, correzioni: str | Path | None = None) -> "Ecodizionario":
        with open(percorso, encoding="utf-8") as f:
            voci = json.load(f)["voci"]
        corr = None
        if correzioni and Path(correzioni).exists():
            with open(correzioni, encoding="utf-8") as f:
                corr = json.load(f)
        return cls(voci, corr)

    @staticmethod
    def _punti(r: str, insieme: set[str]) -> int:
        if r in insieme:
            return 2
        return 1 if len(r) >= MIN_PREFISSO and any(x.startswith(r) for x in insieme) else 0

    def cerca(self, domanda: object) -> list[Voce]:
        """Voci più adatte alla domanda (al massimo MAX_RISULTATI), la migliore per prima."""
        chieste = radici_domanda(domanda)
        for detto, al_posto in self._equivalenze:
            if detto and detto <= set(chieste):
                chieste = al_posto + [r for r in chieste if r not in detto and r not in al_posto]
        oggetto = [r for r in chieste if r not in RADICI_STATO]
        if not oggetto:
            return []
        minimo = (len(oggetto) + 1) // 2
        trovate = []
        for voce, principali, tutte in self._indice:
            if sum(1 for r in oggetto if self._punti(r, tutte)) < minimo:
                continue
            punti = [self._punti(r, tutte) for r in chieste]
            nel_principale = sum(self._punti(r, principali) for r in chieste)
            trovate.append((-sum(punti), -nel_principale, len(tutte), voce.nome.lower(), voce))
        if not trovate:
            return []
        trovate.sort(key=lambda t: t[:4])
        migliore = trovate[0][0]
        return [t[4] for t in trovate if t[0] == migliore][:MAX_RISULTATI]
