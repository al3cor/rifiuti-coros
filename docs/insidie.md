# Insidie

> **Ultima revisione:** 21/12/2026 · **Ultimo aggiornamento:** 21/12/2026 · **Cambio:** maggiore · **Riferimento:** docs/riferimento.md

Errori già fatti: cosa è successo, quanto è costato, la regola. Da leggere prima del primo cambio.

| data | cosa è successo | costo | regola |
|---|---|---|---|
| 20/12/2026 | (claudeha) commit fatto con il cancello rosso: `bash scripts/gate.sh \| tail -3 && git commit` guarda l'esito di `tail`, non del cancello | un commit da correggere | salvare l'esito del cancello (`bash scripts/gate.sh; rc=$?`) e fare commit solo con `rc` 0 |
| 21/12/2026 | piano scritto per una skill Alexa-hosted: nella console c'era solo "Provision your own" (Alexa-hosted non più offerto alle skill nuove) | guida all'utente da rifare a metà | prima di dare passi della console di Amazon, verificare che l'opzione esista ancora (ricerca recente o schermata) |
