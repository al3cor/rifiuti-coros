#!/usr/bin/env python3
# VERSIONE 1.0 - 10/12/2026
# Metodo Craft: unisce le voci scritte una per file nei documenti di coordinamento.
#   - lacune:   docs/lacune.d/<n>-<slug>.md  -> tabella (e dettagli) in docs/lacune.md
#   - progresso: docs/progresso.d/<data>-<slug>.md -> righe del registro in ROADMAP.md
# Perché: due lavori che toccano voci diverse non modificano la stessa riga (nessun conflitto).
# La configurazione (cartelle, colonne, intestazioni) sta in scripts/unisci.toml.
#
#   python3 scripts/unisci.py            scrive i documenti uniti
#   python3 scripts/unisci.py --check    esce 1 se una voce è malformata o se una parte unita
#                                        è stata modificata a mano (la usa il cancello)
# Solo libreria standard (Python 3.11+).
import re                                   # nomi dei file e front-matter
import subprocess                           # data dell'ultimo commit sulle voci
import sys                                  # argomenti e codice di uscita
import tomllib                              # lettura della configurazione
from datetime import date                   # data di oggi come ripiego
from pathlib import Path                    # percorsi

RADICE = Path(__file__).resolve().parent.parent          # radice del progetto
NOME_VOCE = re.compile(r"^(\d+)-[a-z0-9-]+\.md$")        # es. 7-prova-ripristino.md
NOME_FRAMMENTO = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$")  # es. 2026-12-10-regole.md
STATI = {"open", "closed"}                               # valori ammessi di status


def leggi_voce(percorso: Path) -> tuple[dict, str]:
    """Separa il front-matter (righe chiave: valore tra due '---') dal corpo."""
    testo = percorso.read_text(encoding="utf-8")
    if not testo.startswith("---\n"):
        raise ValueError("manca il front-matter in testa (riga ---)")
    fine = testo.find("\n---\n", 4)                       # seconda riga ---
    if fine < 0:
        raise ValueError("front-matter non chiuso (seconda riga ---)")
    campi = {}
    for n, riga in enumerate(testo[4:fine].splitlines(), start=2):
        if not riga.strip():
            continue                                     # righe vuote ammesse
        if ":" not in riga:
            raise ValueError(f"riga {n} senza 'chiave: valore'")
        chiave, valore = riga.split(":", 1)              # solo il primo ':' separa
        campi[chiave.strip()] = valore.strip()
    return campi, testo[fine + 5:].strip("\n")


def sostituisci(doc: str, nome: str, nuovo: str, file: str) -> str:
    """Rimpiazza il testo tra <!-- nome:inizio --> e <!-- nome:fine -->."""
    inizio, fine = f"<!-- {nome}:inizio -->", f"<!-- {nome}:fine -->"
    a, b = doc.find(inizio), doc.find(fine)
    if a < 0 or b < a:
        raise ValueError(f"{file}: mancano i segnaposto {inizio} / {fine}")
    return doc[: a + len(inizio)] + "\n" + nuovo + "\n" + doc[b:]


def unisci_lacune(cfg: dict, errori: list[str]) -> dict[Path, str]:
    """Costruisce tabella e dettagli delle lacune; restituisce {file: testo nuovo}."""
    cartella, documento = RADICE / cfg["cartella"], RADICE / cfg["documento"]
    voci, visti = [], {}
    for f in sorted(cartella.glob("*.md")):
        if f.name == "LEGGIMI.md":
            continue                                     # spiegazione della cartella
        m = NOME_VOCE.match(f.name)
        if not m:
            errori.append(f"{f}: nome non valido (serve <numero>-<slug>.md, minuscole)")
            continue
        numero = int(m.group(1))
        if numero in visti:                              # numeri mai duplicati
            errori.append(f"{f}: numero {numero} già usato da {visti[numero]}")
            continue
        visti[numero] = f.name
        try:
            campi, corpo = leggi_voce(f)
        except (ValueError, UnicodeDecodeError) as e:
            errori.append(f"{f}: {e}")
            continue
        for chiave in cfg["obbligatori"]:                # campi richiesti dalla tabella
            if chiave not in campi:
                errori.append(f"{f}: manca il campo '{chiave}'")
        stato = campi.get("status", "open")
        if stato not in STATI:
            errori.append(f"{f}: status '{stato}' non ammesso (open|closed)")
        rank = campi.get("rank")
        if rank is not None and not re.fullmatch(r"-?\d+", rank):
            errori.append(f"{f}: rank '{rank}' non è un numero intero")
            rank = None
        voci.append((numero, campi, corpo, stato, None if rank is None else int(rank)))
    # Ordine: prima le voci con rank (crescente), poi le altre per numero; mai rinumerare.
    voci.sort(key=lambda v: (v[4] is None, v[4] if v[4] is not None else 0, v[0]))

    righe = ["| " + " | ".join(t for t, _ in cfg["colonne"]) + " |",
             "|" + "---|" * len(cfg["colonne"])]
    dettagli = []
    for numero, campi, corpo, stato, _ in voci:
        if stato == "closed" and cfg.get("chiuse") == "escluse":
            continue                                     # le chiuse non si mostrano
        ident = f"{cfg['prefisso']}{numero}"
        celle = []
        for _, chiave in cfg["colonne"]:
            v = ident if chiave == "id" else campi.get(chiave, "")
            if stato == "closed" and chiave == "id":
                v = f"~~{v}~~"                           # chiusa: numero barrato
            celle.append(v.replace("|", "\\|") or "–")
        righe.append("| " + " | ".join(celle) + " |")
        if cfg.get("dettagli", True):                    # sezione per voce sotto la tabella
            titolo = cfg["intestazione"].format(id=ident, **campi)
            if stato == "closed":
                titolo += " – CHIUSA"
            dettagli.append(titolo + "\n" + (corpo + "\n" if corpo else ""))

    testo = documento.read_text(encoding="utf-8")
    nuovo = sostituisci(testo, "lacune", "\n".join(righe), cfg["documento"])
    if cfg.get("dettagli", True):
        nuovo = sostituisci(nuovo, "dettagli", "\n".join(dettagli).rstrip("\n"), cfg["documento"])
    return {documento: nuovo}


def unisci_progresso(cfg: dict, errori: list[str], testo: str) -> str:
    """Mette i frammenti del registro, in ordine di data, tra i segnaposto 'progresso'."""
    cartella = RADICE / cfg["cartella"]
    righe = []
    for f in sorted(cartella.glob("*.md")):
        if f.name == "LEGGIMI.md":
            continue
        if not NOME_FRAMMENTO.match(f.name):
            errori.append(f"{f}: nome non valido (serve AAAA-MM-GG-<slug>.md, minuscole)")
            continue
        contenuto = f.read_text(encoding="utf-8").strip()
        if not contenuto:
            errori.append(f"{f}: frammento vuoto")
            continue
        righe.append(contenuto)
    return sostituisci(testo, "progresso", "\n".join(righe), cfg["documento"])


def aggiorna_riga_stato(testo: str, cartella: str) -> str:
    """Riga di stato: solo data dell'ultimo commit sulle voci e tipo di cambio (minore)."""
    try:
        giorno = subprocess.run(["git", "log", "-1", "--format=%cs", "--", cartella],
                                cwd=RADICE, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        giorno = ""
    if not giorno:                                       # voci non ancora committate
        giorno = date.today().isoformat()
    a, m, g = giorno.split("-")
    return re.sub(r"\*\*Ultimo aggiornamento:\*\* [^·\n]*· \*\*Cambio:\*\* [^·\n]*",
                  f"**Ultimo aggiornamento:** {g}/{m}/{a} · **Cambio:** minore ", testo, count=1)


def main() -> int:
    controllo = "--check" in sys.argv[1:]
    cfg = tomllib.loads((RADICE / "scripts" / "unisci.toml").read_text(encoding="utf-8"))
    errori: list[str] = []
    risultati: dict[Path, str] = {}
    try:
        if "lacune" in cfg:
            risultati.update(unisci_lacune(cfg["lacune"], errori))
        if "progresso" in cfg:
            documento = RADICE / cfg["progresso"]["documento"]
            # se lacune e progresso usano lo stesso documento, si parte dal testo già unito
            base = risultati.get(documento) or documento.read_text(encoding="utf-8")
            testo = unisci_progresso(cfg["progresso"], errori, base)
            risultati[documento] = testo
    except ValueError as e:
        errori.append(str(e))
    if errori:
        print("\n".join("ERRORE: " + e for e in errori))
        return 1
    diversi = [p for p, t in risultati.items() if p.read_text(encoding="utf-8") != t]
    if controllo:
        for p in diversi:                                # tabella toccata a mano o voce non unita
            print(f"ERRORE: {p.relative_to(RADICE)} non corrisponde alle voci: "
                  f"eseguire python3 scripts/unisci.py (e non modificare a mano le parti unite)")
        if not diversi:
            print("unisci: documenti allineati alle voci")
        return 1 if diversi else 0
    for p in diversi:
        testo = risultati[p]
        if "lacune" in cfg and p == RADICE / cfg["lacune"]["documento"]:
            testo = aggiorna_riga_stato(testo, cfg["lacune"]["cartella"])
        p.write_text(testo, encoding="utf-8")
        print(f"scritto {p.relative_to(RADICE)}")
    if not diversi:
        print("unisci: niente da cambiare")
    return 0


if __name__ == "__main__":
    sys.exit(main())
