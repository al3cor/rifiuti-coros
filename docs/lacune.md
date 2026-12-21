# Lacune (dalla più importante)

> **Ultima revisione:** 21/12/2026 · **Ultimo aggiornamento:** 21/12/2026 · **Cambio:** minore · **Riferimento:** docs/riferimento.md

Ordine: ciò che impedisce la pubblicazione, poi la correttezza dei dati, poi la comodità. Si lavora dall'alto.
Tipo: **C** = Claude, **U** = utente, **C+U** = insieme. Ogni lacuna è un file in `docs/lacune.d/`; tabella e
dettagli li scrive `python3 scripts/unisci.py` (non modificarli a mano). Numeri mai riusati.

<!-- lacune:inizio -->
| # | Lacuna | Req | Tipo | Bloccante | Stima |
|---|---|---|---|---|---|
| L1 | Permesso dell'Unione del Coros a usare calendario ed ecodizionario in una skill pubblica | R015 | C+U | sì (pubblicazione) | 15 min + attesa |
| L2 | Account sviluppatore Amazon e nome pubblico dello sviluppatore | R015 | U | sì (prove) | 20 min |
| ~~L3~~ | Repository GitHub privato e chiave dedicata per il push dal server | R011 | U | no | 5 min |
| L4 | Il calendario settimanale pubblicato è del 12/2020: confermare che valga ancora (ecoisole dal 10/2026) | R001 | U | no | 5 min |
| L5 | Orari degli ecocentri presi dal PDF del 2020: possono essere cambiati | R006 | C+U | no | 30 min |
| L6 | Ecoisole pubblicate solo per Ossi | R013 | C | no | 1 h |
| L7 | Dove sono i raccoglitori di farmaci, pile e olio vegetale in ogni comune | R013 | C | no | 2 h |
<!-- lacune:fine -->

<!-- dettagli:inizio -->
## L1 – Permesso dell'Unione
- **Manca:** risposta dell'Unione (protocollo@unionecoros.it) alla richiesta; bozza in `docs/lavoro/mail-unione.md`.
- **Perché conta:** i documenti sono loro; senza permesso la skill resta privata (solo per casa).
- **Fatto quando:** risposta scritta archiviata (senza dati personali) e regole d'uso annotate in `FONTI.md`.

## L2 – Account sviluppatore Amazon
- **Manca:** account su developer.amazon.com con lo stesso account degli Echo; nome sviluppatore mostrato al pubblico (non il nome della persona, se preferisce).
- **Fatto quando:** skill creata in sviluppo e provata su un Echo di casa.

## L3 – Repository GitHub – CHIUSA
- **Manca:** l'operatore crea il repository privato `al3cor/rifiuti-coros` e aggiunge la chiave pubblica `~/.ssh/github_rifiuti_coros.pub` del server come deploy key con scrittura. Remote `origin` già impostato su `git@github-rifiuti-coros:al3cor/rifiuti-coros.git`.
- **Fatto quando:** primo push riuscito. *Chiusa 21/12/2026: push di main riuscito.*

## L4 – Calendario 2020 ancora valido
- **Manca:** conferma dal numero verde o dall'Unione; per Ossi l'utente conferma il porta a porta (20/12/2026) e i recuperi 2026 sono coerenti con lo stesso schema.
- **Fatto quando:** conferma annotata in `FONTI.md`.

## L5 – Orari degli ecocentri
- **Manca:** confronto con le pagine dei comuni o col numero verde; il PDF non indica un ecocentro per Putifigari e Tissi (in `dati/comuni.json` sono `null`: la skill rimanda al numero verde).
- **Fatto quando:** ogni ecocentro ha una data di verifica in `dati/comuni.json`.

## L6 – Ecoisole degli altri comuni
- **Manca:** cercare i PDF delle ecoisole degli altri 8 comuni sul portale.
- **Fatto quando:** ogni comune ha le sue ecoisole o la nota "non pubblicate".

## L7 – Contenitori stradali di farmaci, pile e olio
- **Manca:** gli elenchi delle pagine 31-38 dell'Ecoguida 12/2020 (vie dei raccoglitori per comune) in `dati/comuni.json`, con la data della fonte.
- **Perché conta:** "dove butto i farmaci" oggi risponde solo con la categoria, non con il punto più vicino.
- **Fatto quando:** per ogni comune che li pubblica, la skill elenca i raccoglitori del rifiuto chiesto.
<!-- dettagli:fine -->
