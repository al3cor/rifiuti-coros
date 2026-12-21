# Decisione 0001 – La skill gira su Cloudflare Workers (piano gratuito)

> **Data:** 21/12/2026 · **Stato:** accettata · **Chi decide:** l'utente

## Problema
Amazon non offre più le skill Alexa-hosted per le skill nuove (nella console c'è solo "Provision your own";
fonti non ufficiali danno l'8/12/2026). Serve un servizio HTTPS. L'utente non vuole dare una carta di credito
a un servizio che potrebbe addebitare costi per un errore (AWS Lambda), e vuole limiti che fermano invece di far pagare.

## Alternative valutate
- AWS Lambda: il codice c'era già, ma serve una carta e i costi oltre i limiti gratuiti non hanno un tetto.
- Server di casa con il tunnel Cloudflare: zero costi, ma la skill tace se il server è spento e lo espone al pubblico.
- PythonAnywhere gratuito: niente carta, ma va rinnovato ogni mese a mano e le uscite verso internet sono filtrate.
- **Cloudflare Workers, piano gratuito (scelta):** niente carta, 100.000 richieste al giorno e poi si ferma;
  Python (Pyodide) con il motore e i gestori ask-sdk senza modifiche (provato il 21/12/2026); comune su Workers KV.

## Decisione
1. Il servizio della skill è il Worker in `skill/worker/` (ingresso, verifica delle richieste, persistenza),
   che usa i gestori di `skill/lambda/lambda_function.py` e il motore; il pacchetto lo prepara `strumenti/worker.sh`.
2. Ogni richiesta è verificata come chiede Amazon (indirizzo e catena del certificato, firma, orario) e deve
   avere l'id della nostra skill; altrimenti 400.
3. Solo piano gratuito: passare a Workers Paid o ad altri servizi a pagamento è una spesa e chiede il sì dell'utente.
4. Pubblicare il Worker (`deploy`) rende raggiungibile un servizio: chiede il sì dell'utente (AGENTS.md, regola 3).
   Il token di Cloudflare è un segreto: lo crea e lo custodisce l'utente.

## Cosa chiede al progetto
- `AGENTS.md`: struttura e comandi con `skill/worker/` e `strumenti/worker.sh`.
- Il codice per Lambda (DynamoDB, `strumenti/pacchetto.sh`) resta finché serve come riserva; toglierlo è un cambio a sé.
- Limiti noti: avvio a freddo di circa 1 secondo (Alexa aspetta 8); i dati sono incorporati nel pacchetto, quindi
  DATI_URL (R011) nel Worker va rifatto con il fetch di Cloudflare (lacuna).
