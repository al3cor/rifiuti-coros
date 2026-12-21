# Riferimento

> **Ultima revisione:** 21/12/2026 · **Ultimo aggiornamento:** 21/12/2026 · **Cambio:** maggiore · **Riferimento:** docs/riferimento.md

## Cos'è
Il servizio informativo ufficiale della raccolta differenziata dell'Unione dei Comuni del Coros, come pubblicato
sul portale https://www.dovelobutto.info/coros/ (gestore del servizio: Ambiente Italia srl con Cosir ed
Energetikambiente; campagna "Facciamo la Differenza"). La skill deve dare a voce le STESSE informazioni, senza errori,
per i 9 comuni del servizio associato. Documenti di riferimento (versioni e date in `FONTI.md`):
- Calendario della raccolta settimanale, utenze domestiche e non domestiche, con gli ecocentri (PDF del 12/2020,
  ancora quello pubblicato al 20/12/2026);
- Calendario dei recuperi 2026 (PDF del 01/2026);
- Ecoguida/Ecodizionario (PDF del 12/2020, 42 pagine, ~400 voci);
- Ecoisole di Ossi (PDF aggiornato a ottobre 2026); per gli altri comuni da cercare.

Come livello di servizio vocale si prendono le skill dei gestori già pubblicate in Italia (calendario della
settimana, "dove lo butto", ecocentri), descritte da articoli pubblici: solo la funzione, mai testi o nomi.

## Come si misura
- Ogni informazione dei documenti che una persona può chiedere a voce è un requisito in `docs/requisiti.md`.
- Un requisito è verificato quando un test confronta la risposta con il documento (date del calendario su un anno
  intero, un campione di voci dell'ecodizionario controllato a mano) e la frase è provata nel simulatore di Alexa.
- Formula: copertura = requisiti citati nel lavoro / totale; solidità = citati e spuntati / totale (scripts/copertura.py).

## Stadi
M0 impianto · M1 motore e dati (copertura ≥ 60%) · M2 skill completa in sviluppo (copertura ≥ 90%) ·
M3 solidità ≥ 90% e prove nel simulatore · M4 permesso dell'Unione, revisione Amazon, pubblicazione.

## Calibrazione delle ore
Si stima per task; dopo ogni task chiuso si confronta la stima con il tempo reale (diario).

## Storico
- 21/12/2026: prima stesura (richiesta dell'utente del 20/12/2026).
