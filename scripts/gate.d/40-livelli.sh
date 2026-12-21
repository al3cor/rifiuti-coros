#!/usr/bin/env bash
# VERSIONE 1.0 - 21/12/2026
# Livelli (AGENTS.md "Struttura"): dati -> src/rifiuti (motore) -> skill.
# Impedisce: che il motore dipenda dalla skill o da librerie esterne (deve restare Python puro, provabile da solo).
errori=0
# il motore non importa ask_sdk, la skill o moduli fuori dalla libreria standard noti
if grep -rnE "^\s*(import|from)\s+(ask_sdk|skill|lambda_function|requests)" src/ ; then
  echo "ERRORE: il motore (src/) importa la skill o librerie esterne"; errori=1
fi
exit $errori
