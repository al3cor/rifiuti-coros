# Roadmap – Rifiuti Coros (skill Alexa non ufficiale)

> **Ultima revisione:** 21/12/2026 · **Ultimo aggiornamento:** 21/12/2026 · **Cambio:** maggiore · **Riferimento:** docs/riferimento.md

**Stadio:** M0 → M1 (motore e dati).

## Numeri

| | Valore | Tipo |
|---|---|---|
| Copertura | da misurare | `bash scripts/gate.sh` |
| Solidità | da misurare | |
| Requisiti | 17 | misurato 21/12/2026 |
| Ore di Claude per M3 | ~8 h (6–12 h) | stimato 21/12/2026 |
| Ore dell'utente per M4 | ~1–2 h + attesa della revisione Amazon | stimato 21/12/2026 |

I numeri si cambiano solo dopo averli misurati di nuovo, con tipo e data.

## Dettagli
Milestone e task: `docs/roadmap.md` · lacune: `docs/lacune.md` · copertura: `docs/copertura.md`.

## Registro progressi
Nuove righe: un file per cambio in `docs/progresso.d/` (`AAAA-MM-GG-<slug>.md`, una riga), unite qui da
`python3 scripts/unisci.py`. Non scrivere a mano tra i segnaposto.

<!-- progresso:inizio -->
- 21/12/2026 – M0.1: impianto Craft (riferimento, 17 requisiti, 6 lacune, cancello).
- 21/12/2026 – L7: raccoglitori di farmaci, pile e olio dei 9 comuni (Ecoguida 12/2020, pag. 30-38) in dati/comuni.json; "dove butto" li elenca per il comune ricordato o detto ("le pile a Uri"), a voce i primi 4 e tutti nella scheda dell'app; senza comune lo chiede. Aperte L8 (abiti e tossici) e L9 ("medicine scadute"); annotata in L5 la discordanza sugli orari dell'ecocentro di Ossi. Simulatore Alexa non ancora provato (M3.1).
- 21/12/2026 – M1.1: dati/calendario.json (settimanale domestiche e non domestiche, recuperi 2026 riletti dal PDF) e motore src/rifiuti/calendario.py con 17 test; il test sulle feste ha trovato la copertura 2026 sbagliata (dal 01/01 invece che dal 05/01).
- 21/12/2026 – M1.2: strumenti/estrai_ecodizionario.py (386 voci dalle pagine 4-24, conti per pagina uguali), dati/categorie.json (contenitore e giorno per categoria, parole nostre), sinonimi a voce e ricerca tollerante src/rifiuti/ecodizionario.py; 50 test in tutto. Nuova lacuna 7 (raccoglitori stradali di farmaci, pile e olio).
- 21/12/2026 – M1.3: dati/comuni.json (ecocentri di 7 comuni con orari stagionali, contatti, 34 ecoisole di Ossi) e moduli src/rifiuti/comuni.py e testo.py con 16 test.
- 21/12/2026 – M2.1+M2.2: frasi in src/rifiuti/risposte.py, gestori ask-sdk in skill/lambda (dati remoti con riserva locale, comune ricordato, errore unico di cortesia), modello it-IT con 8 intenti, manifesto, strumenti/pacchetto.sh; 82 test (anche richieste Alexa simulate e controlli del modello). Simulatore Alexa non ancora provato (M3.1).
- 21/12/2026 – M2.3: bozza della mail all'Unione (docs/lavoro/mail-unione.md), da inviare dall'operatore; chiave dedicata e remote pronti per il repository.
- 21/12/2026 – M3.0 (decisione 0001): Alexa-hosted non più disponibile; servizio su Cloudflare Workers in Python (skill/worker: verifica di firma, certificato, orario e id della skill; comune su KV con chiave non in chiaro), pacchetto con strumenti/worker.sh e prova locale con pywrangler (405/400 attesi, certificato vero di Amazon scaricato e rifiutato perché scaduto); 37 test nuovi. Non ancora pubblicato.
- 22/12/2026 – L9: nella ricerca gli aggettivi di stato (scaduto, usato, rotto...) danno punti ma non trovano voci da soli: "medicine scadute" risponde farmaci e non organico; aggiunte le "equivalenze" (olio motore, batteria della macchina, latte e yogurt scaduti); 7 casi di test nuovi, ricerche col nome delle 386 voci invariate. Aperta L11 (voce scelta con metà delle parole).
- 22/12/2026 – M3.1: a skill aperta dopo ogni risposta si può fare un'altra domanda ("Cos'altro vuoi sapere?"); con la frase intera "chiedi a rifiuti coros..." si chiude come prima. Prove da Echo: avvio, "quando passa" e "dove butto" arrivano al Worker.
- 22/12/2026 – M3.1: nel simulatore avvio e "abito a Ossi" rispondono; dopo il comune la conversazione ora resta aperta (prima si chiudeva e la domanda dopo andava ad Alexa). Correzione da pubblicare.
- 22/12/2026 – M3.1 (in parte): Worker pubblicato su Cloudflare con id della skill e namespace KV; online risponde 405 a GET e 400 alle richieste senza firma, con certificato non di Amazon o scaduto. CPU 836 ms a freddo e 5-13 ms a caldo (limite gratuito 10 ms per richiesta): da ricontrollare con richieste vere. Simulatore Alexa non ancora provato.
<!-- progresso:fine -->
