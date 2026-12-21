# Copertura (generato da scripts/copertura.py: non modificare)

Copertura: 5/17 = 29.4% · Solidità: 1/17 = 5.9% (misurati)

| id | stato | requisito | dove |
|---|---|---|---|
| R001 | verificato | Calendario settimanale delle utenze domestiche dei 9 comuni (giorni per rifiuto, secco e alluminio solo il 1°/3°/5° martedì/venerdì del mese). *Evidenza 21/12/2026: dati/calendario.json riletto contro il PDF calendario-WEB (pag. 1); test/test_calendario.py (regola 1a/3a/5a su tutto il 2026).* | src/rifiuti/calendario.py, test/test_calendario.py |
| R002 | coperto | Recuperi delle festività per anno dal calendario ufficiale; fuori dagli anni coperti la risposta lo dice invece di indovinare. | src/rifiuti/calendario.py, test/test_calendario.py |
| R003 | **mancante** | "Cosa ritirano oggi / domani / <giorno della settimana> / <data>", con l'orario di esposizione (22:00-06:00). |  |
| R004 | coperto | "Quando passa <rifiuto>": prossima data di raccolta di ogni rifiuto (organico, plastica, carta, vetro, alluminio, secco). | src/rifiuti/calendario.py, test/test_calendario.py |
| R012 | coperto | Calendario delle utenze non domestiche (bar, ristoranti, pizzerie), a richiesta. | src/rifiuti/calendario.py |
| R005 | **mancante** | "Dove butto <oggetto>": ricerca tollerante (maiuscole, articoli, plurali, parole in più) tra le voci dell'ecodizionario ufficiale; se non trova, lo dice e dà il numero verde. |  |
| R017 | **mancante** | Per ogni rifiuto, il contenitore da usare (colore/tipo) e il giorno di raccolta, senza copiare i testi dell'Ecoguida. |  |
| R006 | **mancante** | Ecocentro del comune scelto: indirizzo e orari. |  |
| R007 | **mancante** | Contatti: numero verde e orari, prenotazione di ingombranti (martedì) e sfalci (sabato). |  |
| R008 | **mancante** | Scelta del comune, chiesta alla prima volta e ricordata; si cambia a voce. |  |
| R013 | **mancante** | Ecoisole del comune (elenco e indirizzi), dove pubblicate. |  |
| R009 | **mancante** | Avvio e aiuto dicono che è un servizio NON ufficiale, la fonte e il numero verde. |  |
| R010 | coperto | Mai crash: richiesta non capita, dati mancanti o errore interno = risposta di cortesia con il numero verde. | test/test_calendario.py |
| R011 | **mancante** | Dati in JSON aggiornabili senza ripassare dalla revisione di Amazon (indirizzo pubblico + copia nel pacchetto come riserva). |  |
| R014 | **mancante** | Promemoria la sera prima con i promemoria di Alexa, solo col permesso esplicito di chi usa la skill. |  |
| R015 | **mancante** | Pronta per la revisione di Amazon: manifesto, informativa privacy, descrizioni, frasi di esempio provate. |  |
| R016 | **mancante** | Il promemoria di Home Assistant di casa (claudeha) usa gli stessi dati. |  |
