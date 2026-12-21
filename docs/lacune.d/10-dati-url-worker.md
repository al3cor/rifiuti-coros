---
titolo: Dati aggiornabili nel Worker
lacuna: Nel Worker DATI_URL non funziona (urllib non ha rete in Pyodide): i dati cambiano solo ripubblicando
req: R011
tipo: C
bloccante: no
stima: 1 h
status: open
rank: 65
---
- **Manca:** lettura dei JSON da un indirizzo pubblico con il fetch di Cloudflare (asincrono, prima dei gestori), con la copia incorporata come riserva.
- **Perché conta:** R011 chiede di aggiornare calendario e recuperi senza ripubblicare; oggi nel Worker si ripubblica (comunque senza nuova revisione di Amazon).
- **Fatto quando:** un test del Worker legge dati remoti validi e ripiega sulla copia con dati rotti; serve prima il permesso dell'Unione (L1) per rendere pubblici i dati.
