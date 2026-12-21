#!/usr/bin/env bash
# VERSIONE 1.0 - 21/12/2026 (da claudeha)
# Copertura e solidita' dei requisiti (vedi scripts/copertura.py).
# Su Windows "python3" puo' essere l'alias del Microsoft Store: si prova prima "python".
for py in python python3; do
  if "$py" -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>/dev/null; then
    exec "$py" scripts/copertura.py
  fi
done
echo "ERRORE: serve Python 3.11 o successivo"
exit 1
