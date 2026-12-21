#!/usr/bin/env bash
# VERSIONE 1.0 - 21/12/2026 (da claudeha)
# Ogni file in materiali/ (esclusi LICENSE*) deve comparire in FONTI.md.
# Se la cartella materiali/ non esiste, il controllo si salta.
[ -d materiali ] || { echo "materiali/ assente: controllo saltato"; exit 0; }
errori=0
while IFS= read -r f; do                         # un file per riga
  nome=$(basename "$f")
  case "$nome" in LICENSE*) continue ;; esac     # le licenze non vanno citate
  if ! grep -qF "$nome" FONTI.md; then
    echo "ERRORE: $f non compare in FONTI.md"
    errori=1
  fi
done < <(find materiali -type f)
exit $errori
