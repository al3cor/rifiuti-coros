# Copertura (generato da scripts/copertura.py: non modificare)

Copertura: 11/17 = 64.7% · Solidità: 1/17 = 5.9% (misurati)

| id | stato | requisito | dove |
|---|---|---|---|
| R001 | verificato | Calendario settimanale delle utenze domestiche dei 9 comuni (giorni per rifiuto, secco e alluminio solo il 1°/3°/5° martedì/venerdì del mese). *Evidenza 21/12/2026: dati/calendario.json riletto contro il PDF calendario-WEB (pag. 1); test/test_calendario.py (regola 1a/3a/5a su tutto il 2026).* | src/rifiuti/calendario.py, test/test_calendario.py |
| R002 | coperto | Recuperi delle festività per anno dal calendario ufficiale; fuori dagli anni coperti la risposta lo dice invece di indovinare. | src/rifiuti/calendario.py, test/test_calendario.py |
| R003 | **mancante** | "Cosa ritirano oggi / domani / <giorno della settimana> / <data>", con l'orario di esposizione (22:00-06:00). |  |
| R004 | coperto | "Quando passa <rifiuto>": prossima data di raccolta di ogni rifiuto (organico, plastica, carta, vetro, alluminio, secco). | src/rifiuti/calendario.py, test/test_calendario.py |
| R012 | coperto | Calendario delle utenze non domestiche (bar, ristoranti, pizzerie), a richiesta. | src/rifiuti/calendario.py |
| R005 | coperto | "Dove butto <oggetto>": ricerca tollerante (maiuscole, articoli, plurali, parole in più) tra le voci dell'ecodizionario ufficiale; se non trova, lo dice e dà il numero verde. | src/rifiuti/ecodizionario.py, src/rifiuti/testo.py, strumenti/estrai_ecodizionario.py, test/test_ecodizionario.py |
| R017 | coperto | Per ogni rifiuto, il contenitore da usare (colore/tipo) e il giorno di raccolta, senza copiare i testi dell'Ecoguida. | src/rifiuti/ecodizionario.py, test/test_ecodizionario.py |
| R006 | coperto | Ecocentro del comune scelto: indirizzo e orari. | src/rifiuti/comuni.py, test/test_comuni.py |
| R007 | coperto | Contatti: numero verde e orari, prenotazione di ingombranti (martedì) e sfalci (sabato). | src/rifiuti/comuni.py |
| R008 | coperto | Scelta del comune, chiesta alla prima volta e ricordata; si cambia a voce. | src/rifiuti/comuni.py, src/rifiuti/testo.py, test/test_comuni.py |
| R013 | coperto | Ecoisole del comune (elenco e indirizzi), dove pubblicate. | src/rifiuti/comuni.py, test/test_comuni.py |
| R009 | **mancante** | Avvio e aiuto dicono che è un servizio NON ufficiale, la fonte e il numero verde. |  |
| R010 | coperto | Mai crash: richiesta non capita, dati mancanti o errore interno = risposta di cortesia con il numero verde. | src/rifiuti/testo.py, test/test_calendario.py, test/test_comuni.py, test/test_ecodizionario.py |
| R011 | **mancante** | Dati in JSON aggiornabili senza ripassare dalla revisione di Amazon (indirizzo pubblico + copia nel pacchetto come riserva). |  |
| R014 | **mancante** | Promemoria la sera prima con i promemoria di Alexa, solo col permesso esplicito di chi usa la skill. |  |
| R015 | **mancante** | Pronta per la revisione di Amazon: manifesto, informativa privacy, descrizioni, frasi di esempio provate. |  |
| R016 | **mancante** | Il promemoria di Home Assistant di casa (claudeha) usa gli stessi dati. |  |
