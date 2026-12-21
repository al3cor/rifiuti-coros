#!/usr/bin/env bash
# VERSIONE 1.1 - 21/12/2026 (compila anche skill/worker)
# Codice: compila tutti i .py (errori di sintassi) ed esegue i test con pytest.
# Impedisce: salvare codice che non compila o che rompe un comportamento gia' protetto da un test.
# Serve l'ambiente .venv (vedi AGENTS.md "Comandi"); senza, il controllo FALLISCE (non si salta).
PY=.venv/bin/python                                   # interprete dell'ambiente del progetto
[ -x "$PY" ] || { echo "ERRORE: manca .venv (python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt)"; exit 1; }
"$PY" -m compileall -q src skill/lambda skill/worker strumenti test >/dev/null || { echo "ERRORE: compilazione"; exit 1; }
"$PY" -m pytest -q -p no:cacheprovider test          # -p no:cacheprovider: niente .pytest_cache
