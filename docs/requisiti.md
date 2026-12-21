# Requisiti

> **Ultima revisione:** 21/12/2026 · **Ultimo aggiornamento:** 21/12/2026 · **Cambio:** maggiore · **Riferimento:** docs/riferimento.md

Ricavati da `docs/riferimento.md`. Id mai riusati né rinumerati. `[x]` solo con evidenza (scritta accanto).

## Calendario
- [x] [R001] Calendario settimanale delle utenze domestiche dei 9 comuni (giorni per rifiuto, secco e alluminio solo il 1°/3°/5° martedì/venerdì del mese). *Evidenza 21/12/2026: dati/calendario.json riletto contro il PDF calendario-WEB (pag. 1); test/test_calendario.py (regola 1a/3a/5a su tutto il 2026).*
- [ ] [R002] Recuperi delle festività per anno dal calendario ufficiale; fuori dagli anni coperti la risposta lo dice invece di indovinare.
- [ ] [R003] "Cosa ritirano oggi / domani / <giorno della settimana> / <data>", con l'orario di esposizione (22:00-06:00).
- [ ] [R004] "Quando passa <rifiuto>": prossima data di raccolta di ogni rifiuto (organico, plastica, carta, vetro, alluminio, secco).
- [ ] [R012] Calendario delle utenze non domestiche (bar, ristoranti, pizzerie), a richiesta.

## Dove lo butto
- [ ] [R005] "Dove butto <oggetto>": ricerca tollerante (maiuscole, articoli, plurali, parole in più) tra le voci dell'ecodizionario ufficiale; se non trova, lo dice e dà il numero verde.
- [ ] [R017] Per ogni rifiuto, il contenitore da usare (colore/tipo) e il giorno di raccolta, senza copiare i testi dell'Ecoguida.

## Comune e servizi
- [ ] [R006] Ecocentro del comune scelto: indirizzo e orari.
- [ ] [R007] Contatti: numero verde e orari, prenotazione di ingombranti (martedì) e sfalci (sabato).
- [ ] [R008] Scelta del comune, chiesta alla prima volta e ricordata; si cambia a voce.
- [ ] [R013] Ecoisole del comune (elenco e indirizzi), dove pubblicate.

## Qualità e pubblicazione
- [ ] [R009] Avvio e aiuto dicono che è un servizio NON ufficiale, la fonte e il numero verde.
- [ ] [R010] Mai crash: richiesta non capita, dati mancanti o errore interno = risposta di cortesia con il numero verde.
- [ ] [R011] Dati in JSON aggiornabili senza ripassare dalla revisione di Amazon (indirizzo pubblico + copia nel pacchetto come riserva).
- [ ] [R014] Promemoria la sera prima con i promemoria di Alexa, solo col permesso esplicito di chi usa la skill.
- [ ] [R015] Pronta per la revisione di Amazon: manifesto, informativa privacy, descrizioni, frasi di esempio provate.
- [ ] [R016] Il promemoria di Home Assistant di casa (claudeha) usa gli stessi dati.
