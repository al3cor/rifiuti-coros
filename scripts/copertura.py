#!/usr/bin/env python3
# VERSIONE 1.0 - 21/12/2026 (da claudeha 1.0, adattato: piu' cartelle di lavoro)
# Misura COPERTURA e SOLIDITA' dei requisiti (metodo Craft) e scrive docs/copertura.md.
# - copertura = requisiti citati nei file di lavoro (src/, skill/, strumenti/, test/, docs/lavoro/)
# - solidita  = requisiti citati E spuntati [x] in docs/requisiti.md
# Esce con 1 se: un numero e' sotto la soglia FLOOR, un [x] non e' citato,
# oppure lavoro/ cita un id che non esiste in requisiti.md.
# Solo libreria standard (Python 3.11+).

import re                      # espressioni regolari per righe e id
import sys                     # codice di uscita
from pathlib import Path       # percorsi indipendenti dal sistema operativo

# Soglie minime: si ALZANO quando i numeri crescono, mai si abbassano.
FLOOR_COPERTURA = 85.0         # 21/12/2026 dopo M2.2 (misurato 88,2%): si alza, mai si abbassa
FLOOR_SOLIDITA = 50.0          # 21/12/2026 dopo M2.2 (misurato 52,9%): si alza, mai si abbassa

RADICE = Path(__file__).resolve().parent.parent      # cartella del progetto
REQUISITI = RADICE / "docs" / "requisiti.md"          # elenco dei requisiti
LAVORI = [RADICE / d for d in ("src", "skill", "strumenti", "test", "docs/lavoro")]  # dove il lavoro cita gli id
USCITA = RADICE / "docs" / "copertura.md"             # rapporto generato

RIGA_REQ = re.compile(r"^\s*-\s*\[( |x|X)\]\s*\[(R\d{3,})\]\s*(.*)$")  # "- [x] [R001] testo"
ID_REQ = re.compile(r"\bR\d{3,}\b")                                   # un id qualsiasi nel testo


def leggi_requisiti():
    """Ritorna un dizionario id -> (spuntato, descrizione), nell'ordine del file."""
    req = {}
    for riga in REQUISITI.read_text(encoding="utf-8").splitlines():
        m = RIGA_REQ.match(riga)
        if m:
            req[m.group(2)] = (m.group(1).lower() == "x", m.group(3).strip())
    return req


def cerca_citazioni():
    """Ritorna un dizionario id -> insieme dei file di lavoro che lo citano."""
    citazioni = {}
    file = []
    for d in LAVORI:
        if d.is_dir():                          # cartella assente = nessuna citazione
            file += sorted(d.rglob("*"))
    for f in file:
        if "__pycache__" in f.parts or ".venv" in f.parts:   # file generati
            continue
        if not f.is_file():
            continue
        try:
            testo = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):    # salta i file non di testo
            continue
        for rid in ID_REQ.findall(testo):
            citazioni.setdefault(rid, set()).add(f.relative_to(RADICE).as_posix())
    return citazioni


def main():
    req = leggi_requisiti()
    cit = cerca_citazioni()
    errori = []
    totale = len(req)
    coperti = [r for r in req if r in cit]
    verificati = [r for r in coperti if req[r][0]]
    # Percentuali senza divisione per zero (elenco vuoto = 0%).
    cop = 100.0 * len(coperti) / totale if totale else 0.0
    sol = 100.0 * len(verificati) / totale if totale else 0.0

    # Controlli di coerenza.
    for r, (spuntato, _) in req.items():
        if spuntato and r not in cit:
            errori.append(f"{r} e' spuntato [x] ma nessun file di lavoro lo cita")
    for r in sorted(cit):
        if r not in req:
            errori.append(f"{r} citato in {', '.join(sorted(cit[r]))} ma assente da docs/requisiti.md")
    if cop < FLOOR_COPERTURA:
        errori.append(f"copertura {cop:.1f}% sotto la soglia {FLOOR_COPERTURA}%")
    if sol < FLOOR_SOLIDITA:
        errori.append(f"solidita' {sol:.1f}% sotto la soglia {FLOOR_SOLIDITA}%")

    # Rapporto in Markdown (file generato: non modificarlo a mano).
    righe = [
        "# Copertura (generato da scripts/copertura.py: non modificare)",
        "",
        f"Copertura: {len(coperti)}/{totale} = {cop:.1f}% · Solidità: {len(verificati)}/{totale} = {sol:.1f}% (misurati)",
        "",
        "| id | stato | requisito | dove |",
        "|---|---|---|---|",
    ]
    for r, (spuntato, descr) in req.items():
        if r in cit:
            stato = "verificato" if spuntato else "coperto"
        else:
            stato = "**mancante**"
        dove = ", ".join(sorted(cit.get(r, [])))
        righe.append(f"| {r} | {stato} | {descr} | {dove} |")
    USCITA.write_text("\n".join(righe) + "\n", encoding="utf-8")

    print(f"copertura {cop:.1f}%  solidita' {sol:.1f}%  ({totale} requisiti)")
    for e in errori:
        print("ERRORE:", e)
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
