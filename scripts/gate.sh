#!/usr/bin/env bash
# VERSIONE 1.0 - 21/12/2026 (da claudeha)
# Cancello del metodo Craft: esegue in ordine ogni script di scripts/gate.d/,
# stampa un riepilogo ed esce con 1 se almeno uno fallisce.
set -u                                   # errore sulle variabili non definite
shopt -s nullglob                        # cartella vuota = nessun ciclo
cd "$(dirname "$0")/.." || exit 1        # lavora dalla radice del progetto

falliti=0
for s in scripts/gate.d/*.sh; do         # ordine alfabetico: 10-, 20-, ...
  echo "== $s"
  if bash "$s"; then                      # bash esplicito: su Windows non serve chmod
    echo "   OK"
  else
    echo "   FALLITO"
    falliti=$((falliti + 1))
  fi
done

if [ "$falliti" -eq 0 ]; then
  echo "CANCELLO VERDE"
  exit 0
fi
echo "CANCELLO ROSSO: $falliti controlli falliti"
exit 1
