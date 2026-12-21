#!/usr/bin/env python3
"""Estrae nome -> categoria dall'Ecodizionario del Coros (PDF) in dati/ecodizionario.json.  # R005

Uso:  .venv/bin/python -I strumenti/estrai_ecodizionario.py <Ecodizionario.pdf> [--scrivi]
Senza --scrivi stampa solo il riepilogo e le pagine da controllare.

Il PDF ha per ogni pagina due colonne che pypdf estrae una dopo l'altra (prima le categorie, poi
i nomi, o viceversa), nello stesso ordine. Un nome che va a capo occupa due righe: la seconda
comincia con "(" o con una minuscola e si unisce alla prima. Se in una pagina nomi e categorie
non sono lo stesso numero, la pagina viene segnalata e NON scritta: va sistemata a mano in
dati/ecodizionario_correzioni.json. Si tengono solo nome e categoria (FONTI.md).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pypdf

RADICE = Path(__file__).resolve().parent.parent
# Pagine (da 1) dell'elenco dalla A alla Z nell'edizione 12/2020. Le 25-29 sono testi descrittivi
# (non si copiano), le 30-38 i contenitori stradali per comune (dati/comuni.json).
PAGINE_VOCI = range(4, 25)
# Categorie stampate nel PDF -> chiave usata nei dati.
CATEGORIE = {
    "ABITI USATI": "abiti", "CARTA/CARTONE": "carta", "ECOCENTRO": "ecocentro", "FARMACI": "farmaci",
    "INDIFFERENZIATO": "secco", "SECCO INDIFFERENZIATO": "secco", "INGOMBRANTI/ECOCENTRO": "ingombranti",
    "METALLO": "metallo", "OLIO VEGETALE": "olio", "ORGANICO": "organico", "PANNI IGIENICI": "panni",
    "PILE": "pile", "PLASTICA": "plastica", "TOSSICI E INFIAMMABILI": "tossici", "VETRO": "vetro",
}


def pulisci(riga: str) -> str:
    return re.sub(r"\s+", " ", riga.replace("\u2019", "'")).strip()


def estrai_pagina(testo: str) -> tuple[list[str], list[str]]:
    """(nomi, categorie) di una pagina, nomi già uniti se andavano a capo."""
    nomi: list[str] = []
    categorie: list[str] = []
    for grezza in testo.splitlines():
        riga = pulisci(grezza)
        if not riga or re.fullmatch(r"[A-Z]", riga):  # vuota o lettera dell'indice
            continue
        if riga.upper() == riga and riga in CATEGORIE:
            categorie.append(CATEGORIE[riga])
        elif nomi and (riga[0] == "(" or riga[0].islower()):
            nomi[-1] = f"{nomi[-1]} {riga}"
        else:
            nomi.append(riga)
    return nomi, categorie


def estrai(pdf: Path) -> tuple[dict[str, str], list[str]]:
    voci: dict[str, str] = {}
    problemi: list[str] = []
    for i, pagina in enumerate(pypdf.PdfReader(pdf).pages, start=1):
        if i not in PAGINE_VOCI:
            continue
        nomi, categorie = estrai_pagina(pagina.extract_text() or "")
        if not categorie:
            continue
        if len(nomi) != len(categorie):
            problemi.append(f"pagina {i}: {len(nomi)} nomi e {len(categorie)} categorie")
            continue
        for nome, cat in zip(nomi, categorie):
            if nome in voci and voci[nome] != cat:
                problemi.append(f"pagina {i}: '{nome}' già presente con categoria diversa")
            voci[nome] = cat
    return voci, problemi


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    voci, problemi = estrai(Path(argv[0]))
    print(f"{len(voci)} voci, {len(problemi)} pagine da controllare")
    for p in problemi:
        print("  -", p)
    if "--scrivi" in argv:
        uscita = {"_nota": "Generato da strumenti/estrai_ecodizionario.py: solo nome e categoria (FONTI.md). "
                           "Correzioni a mano in ecodizionario_correzioni.json.",
                  "voci": dict(sorted(voci.items(), key=lambda kv: kv[0].lower()))}
        (RADICE / "dati" / "ecodizionario.json").write_text(
            json.dumps(uscita, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("scritto dati/ecodizionario.json")
    return 1 if problemi else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
