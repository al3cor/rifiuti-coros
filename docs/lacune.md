# Lacune (dalla più importante)

> **Ultima revisione:** 21/12/2026 · **Ultimo aggiornamento:** 22/12/2026 · **Cambio:** minore · **Riferimento:** docs/riferimento.md

Ordine: ciò che impedisce la pubblicazione, poi la correttezza dei dati, poi la comodità. Si lavora dall'alto.
Tipo: **C** = Claude, **U** = utente, **C+U** = insieme. Ogni lacuna è un file in `docs/lacune.d/`; tabella e
dettagli li scrive `python3 scripts/unisci.py` (non modificarli a mano). Numeri mai riusati.

<!-- lacune:inizio -->
| # | Lacuna | Req | Tipo | Bloccante | Stima |
|---|---|---|---|---|---|
| L1 | Permesso dell'Unione del Coros a usare calendario ed ecodizionario in una skill pubblica | R015 | C+U | sì (pubblicazione) | 15 min + attesa |
| L2 | Account sviluppatore Amazon e nome pubblico dello sviluppatore | R015 | U | sì (prove) | 20 min |
| L12 | Con Alexa+ l'Echo spesso risponde da solo e non passa la domanda alla skill | R015 | C+U | no | da capire |
| ~~L3~~ | Repository GitHub privato e chiave dedicata per il push dal server | R011 | U | no | 5 min |
| L4 | Il calendario settimanale pubblicato è del 12/2020: confermare che valga ancora (ecoisole dal 10/2026) | R001 | U | no | 5 min |
| L5 | Orari degli ecocentri presi dal PDF del 2020: possono essere cambiati | R006 | C+U | no | 30 min |
| ~~L9~~ | "Dove butto le medicine scadute" risponde organico (trova "Alimenti scaduti") | R005 | C | no | 1 h |
| L11 | "Dove butto la macchina del caffè" risponde con le capsule (secco) | R005 | C | no | 1 h |
| L6 | Ecoisole pubblicate solo per Ossi | R013 | C | no | 1 h |
| ~~L7~~ | Dove sono i raccoglitori di farmaci, pile e olio vegetale in ogni comune | R013 | C | no | 2 h |
| L10 | Nel Worker DATI_URL non funziona (urllib non ha rete in Pyodide): i dati cambiano solo ripubblicando | R011 | C | no | 1 h |
| L8 | Dove sono i contenitori di abiti usati e di prodotti tossici o infiammabili (T e/o F) in ogni comune | R013 | C | no | 1 h |
<!-- lacune:fine -->

<!-- dettagli:inizio -->
## L1 – Permesso dell'Unione
- **Manca:** risposta dell'Unione (protocollo@unionecoros.it) alla richiesta; bozza in `docs/lavoro/mail-unione.md`.
- **Perché conta:** i documenti sono loro; senza permesso la skill resta privata (solo per casa).
- **Fatto quando:** risposta scritta archiviata (senza dati personali) e regole d'uso annotate in `FONTI.md`.

## L2 – Account sviluppatore Amazon
- **Manca:** account su developer.amazon.com con lo stesso account degli Echo; nome sviluppatore mostrato al pubblico (non il nome della persona, se preferisce).
- **21/12/2026:** l'operatore aveva già un account sviluppatore (nome pubblico già impostato, non richiama l'Unione). Alexa-hosted non è più disponibile (decisione 0001: Cloudflare Workers). Restano: Worker pubblicato, endpoint nella console, prova nel simulatore e su un Echo.
- **Fatto quando:** skill creata in sviluppo e provata su un Echo di casa.

## L12 – Skill richiamata a tratti da Alexa+
- **Manca:** su un Echo con Alexa+ "apri rifiuti coros" e "cosa ritirano domani" a volte ricevono una risposta di Alexa ("non so come aiutarti", "non ho trovato informazioni") e al Worker non arriva nulla (22/12/2026, registro dal vivo e statistiche). Dal simulatore funziona.
- **Perché conta:** se dipende da Alexa+, chi userà la skill pubblicata avrà lo stesso problema.
- **Ipotesi da provare:** avvio dal pulsante nell'app; nome di richiamo più comune; confronto con Alexa classica. Non accertato: un sito per sviluppatori parla di skill raggiunte in modo inaffidabile da Alexa+, ma la pagina non è stata letta per intero.
- **Fatto quando:** si sa se la causa è Alexa+ o il nome, e 10 aperture su 10 dall'Echo arrivano al Worker, oppure il limite è scritto nelle istruzioni della skill.

## L3 – Repository GitHub – CHIUSA
- **Manca:** l'operatore crea il repository privato `al3cor/rifiuti-coros` e aggiunge la chiave pubblica `~/.ssh/github_rifiuti_coros.pub` del server come deploy key con scrittura. Remote `origin` già impostato su `git@github-rifiuti-coros:al3cor/rifiuti-coros.git`.
- **Fatto quando:** primo push riuscito. *Chiusa 21/12/2026: push di main riuscito.*

## L4 – Calendario 2020 ancora valido
- **Manca:** conferma dal numero verde o dall'Unione; per Ossi l'utente conferma il porta a porta (20/12/2026) e i recuperi 2026 sono coerenti con lo stesso schema.
- **Fatto quando:** conferma annotata in `FONTI.md`.

## L5 – Orari degli ecocentri
- **Manca:** confronto con le pagine dei comuni o col numero verde; il PDF non indica un ecocentro per Putifigari e Tissi (in `dati/comuni.json` sono `null`: la skill rimanda al numero verde).
- **Ossi, fonti discordi (21/12/2026):** il calendario 12/2020 (usato nei dati) dice lun-mer 8:00-10:30 e 14:30-16:30, ven-sab 8:00-10:30 e 14:00-16:30; l'Ecoguida 12/2020 (pag. 34) dice lun, mer, ven, sab 9:30-13:30 e mar 9:30-13:30 e 14:00-18:00. Giovedì e domenica chiuso in entrambi. Da confermare; gli altri 6 ecocentri coincidono.
- **Putifigari:** l'Ecoguida nomina un ecocentro tra i punti per le pile, ma non ne dà indirizzo né orari.
- **Fatto quando:** ogni ecocentro ha una data di verifica in `dati/comuni.json`.

## L9 – Ricerca ingannata dagli aggettivi – CHIUSA
- **Manca:** "le medicine scadute" trova solo "Alimenti (deteriorati, scaduti, resti)" e risponde organico; "olio motore" mette per prima la voce dell'olio da cucina. "Medicine" da solo funziona.
- **Perché conta:** è una risposta sbagliata data con sicurezza, su un rifiuto da non mettere nell'organico.
- **Fatto quando:** aggettivi come scaduto, usato, vecchio, rotto non bastano da soli a scegliere una voce, con un test per "medicine scadute". *Chiusa 22/12/2026: gli aggettivi di stato non trovano voci da soli; "equivalenze" per olio motore, batteria della macchina, latte e yogurt scaduti; test_ecodizionario.*

## L11 – Voce scelta con metà delle parole
- **Manca:** basta metà delle parole dell'oggetto per scegliere una voce: "macchina del caffè" trova "Capsule del caffè" e "Confezione sottovuoto caffè".
- **Collegato:** alcuni oggetti comuni non sono trovati (per esempio "frigorifero" e "carne scaduta"): la skill rimanda al numero verde.
- **Perché conta:** è una risposta sbagliata data con sicurezza.
- **Fatto quando:** "macchina del caffè" non risponde con le capsule, con un test, e le voci cercate col loro nome danno lo stesso risultato di prima.

## L6 – Ecoisole degli altri comuni
- **Manca:** cercare i PDF delle ecoisole degli altri 8 comuni sul portale.
- **Fatto quando:** ogni comune ha le sue ecoisole o la nota "non pubblicate".

## L7 – Contenitori stradali di farmaci, pile e olio – CHIUSA
- **Manca:** gli elenchi delle pagine 30-38 dell'Ecoguida 12/2020 (vie dei raccoglitori per comune) in `dati/comuni.json`, con la data della fonte.
- **Perché conta:** "dove butto i farmaci" oggi risponde solo con la categoria, non con il punto più vicino.
- **Fatto quando:** per ogni comune che li pubblica, la skill elenca i raccoglitori del rifiuto chiesto. *Chiusa 21/12/2026: 9 comuni su 9 in `dati/comuni.json`; a voce i primi 4, tutti nella scheda dell'app; test_comuni, test_risposte, test_skill. Simulatore Alexa non ancora (M3.1).*

## L10 – Dati aggiornabili nel Worker
- **Manca:** lettura dei JSON da un indirizzo pubblico con il fetch di Cloudflare (asincrono, prima dei gestori), con la copia incorporata come riserva.
- **Perché conta:** R011 chiede di aggiornare calendario e recuperi senza ripubblicare; oggi nel Worker si ripubblica (comunque senza nuova revisione di Amazon).
- **Fatto quando:** un test del Worker legge dati remoti validi e ripiega sulla copia con dati rotti; serve prima il permesso dell'Unione (L1) per rendere pubblici i dati.

## L8 – Contenitori stradali di abiti usati e tossici
- **Manca:** gli elenchi "Abiti usati" e i punti "T e/o F" delle pagine 30-38 dell'Ecoguida 12/2020; il meccanismo c'è già (`RACCOGLITORI` in `src/rifiuti/comuni.py`).
- **Attenzione:** per i tossici alcuni comuni non dicono quali punti li accettano (elenco unico "Farmaci + T e/o F").
- **Fatto quando:** la skill elenca anche questi punti, per ogni comune che li pubblica.
<!-- dettagli:fine -->
