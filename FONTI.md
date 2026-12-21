# Fonti

> **Ultima revisione:** 21/12/2026 · **Ultimo aggiornamento:** 21/12/2026 · **Cambio:** maggiore · **Riferimento:** docs/riferimento.md

Ogni dato in `dati/` viene da qui. I PDF NON sono nel repository (diritti dell'Unione/gestore): si scaricano dagli
indirizzi indicati. Dai PDF si ricavano solo fatti (giorni, orari, nome oggetto -> categoria), non testi descrittivi.

| percorso / citazione | titolo | autore | fonte con versione | licenza | come ottenuto / modificato |
|---|---|---|---|---|---|
| dati/calendario.json (settimanale) | Calendario Raccolta Settimanale Utenze Domestiche e Non Domestiche | Unione dei Comuni del Coros / Ambiente Italia, Cosir, Energetikambiente | https://www.dovelobutto.info/coros/wp-content/uploads/2020/12/calendario-WEB.pdf (12/2020, scaricato 20/12/2026) | non indicata (informazione pubblica; permesso da chiedere, lacuna 1) | letto a mano, trascritti giorni e regole |
| dati/calendario.json (recuperi 2026) | Calendario Recuperi 2026 | come sopra | https://www.dovelobutto.info/coros/wp-content/uploads/2026/01/Calendario-recuperi-2026-web.pdf (01/2026, scaricato 20/12/2026) | come sopra | letto a mano: voci senza segno = tutti, "A*" = solo domestiche, "*" = solo non domestiche; i panni solo per le domestiche; ingombranti e sfalci (su prenotazione) non trascritti; copertura dal 05/01/2026 (la settimana di Capodanno 2026 stava nel calendario 2025) |
| dati/comuni.json (ecocentri) | come il calendario settimanale (pagina 2, Ecocentro) | come sopra | come sopra | come sopra | trascritti indirizzi e orari |
| dati/comuni.json (ecoisole Ossi) | Le Ecoisole di Ossi | come sopra | https://www.dovelobutto.info/coros/wp-content/uploads/2026/11/Ecoisole-Ossi.pdf (ottobre 2026) | come sopra | trascritti indirizzi e rifiuti accettati |
| dati/comuni.json (raccoglitori di farmaci, pile, olio) | Ecoguida – Contenitori stradali ed Ecocentri, pagine 30-38 | come sopra | https://www.dovelobutto.info/coros/wp-content/uploads/2020/12/Ecodizionario-2020-WEB.pdf (12/2020, scaricato 21/12/2026) | come sopra | trascritti a mano, riletti sulle pagine; esclusi dai farmaci i punti marcati solo "T e/o F"; refusi corretti: Bocaccio/Boccaccio, Crocce/Croce, Monserratto/Monserrato, Matteoti/Matteotti; sciolte solo N. Sauro, N.S. di Paulis, L. da Vinci; "edifici pubblici / scolastici" su due righe letto come a Ittiri ("edifici pubblici scolastici"); per Putifigari omesso "ecocentro" tra le pile perché la guida non ne indica uno |
| dati/categorie.json | Contenitori e giorni per categoria | progetto rifiuti-coros | scritto a mano dai fatti del calendario settimanale (colore dei contenitori, servizi su prenotazione) | come il progetto | parole nostre, nessun testo copiato |
| dati/ecodizionario.json | Ecoguida – Ecodizionario | come sopra | https://www.dovelobutto.info/coros/wp-content/uploads/2020/12/Ecodizionario-2020-WEB.pdf (12/2020) | come sopra | estratto con strumenti/estrai_ecodizionario.py (pypdf) + pagine 4-24, 386 voci, conti nomi/categorie uguali in ogni pagina; sinonimi a voce in dati/ecodizionario_correzioni.json (rimandano a voci esistenti); solo nome e categoria |
| numero verde 800 134 089 e orari | Portale dovelobutto.info/coros | come sopra | https://www.dovelobutto.info/coros/ (20/12/2026) | come sopra | trascritti |
