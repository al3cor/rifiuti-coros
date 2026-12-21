#!/usr/bin/env bash
# VERSIONE 1.0 - 10/12/2026
# Lacune e registro progressi sono un file per voce (docs/lacune.d, docs/progresso.d).
# Impedisce: voci malformate o numeri duplicati, e tabelle unite modificate a mano
# (le modifiche a mano si perderebbero alla prossima unione). Rimedio: python3 scripts/unisci.py
for py in python python3; do                     # su Windows "python3" può essere l'alias dello Store
  if "$py" -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>/dev/null; then
    exec "$py" scripts/unisci.py --check
  fi
done
echo "ERRORE: serve Python 3.11 o successivo"
exit 1
