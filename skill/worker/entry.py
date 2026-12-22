"""Worker di Cloudflare della skill "Rifiuti Coros" (non ufficiale).  # R008 R010 R015

Riceve le richieste di Alexa (POST), le verifica (verifica.py), legge il comune da KV, chiama i gestori
di lambda_function.py e, se il comune è cambiato, lo scrive. Una richiesta non verificata riceve 400.
Variabili (wrangler.jsonc): SKILL_ID = id della skill; binding KV: COMUNI.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

from pyodide.http import pyfetch
from workers import Response, WorkerEntrypoint

import lambda_function as lf
import persistenza as P

# cryptography (in verifica.py) usa numeri casuali appena caricata, e Cloudflare li vieta durante il
# caricamento del Worker: si importa alla prima richiesta.
_verifica: dict = {}
_certificati: dict[str, bytes] = {}  # indirizzo -> PEM, per non riscaricarlo a ogni richiesta


def _V():
    if not _verifica:
        import verifica

        _verifica.update(modulo=verifica, radici=verifica.radici_di_sistema())
    return _verifica["modulo"]


async def _certificato(url: str) -> bytes:
    if url not in _certificati:
        risposta = await pyfetch(url)
        if risposta.status != 200:
            raise _V().RichiestaNonValida(f"certificato non scaricato ({risposta.status})")
        _certificati.clear()  # ne basta uno: Amazon ne usa uno alla volta
        _certificati[url] = await risposta.bytes()
    return _certificati[url]


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        if request.method != "POST":
            return Response("Skill Alexa non ufficiale: accetta solo richieste di Alexa.", status=405)
        adesso = datetime.now(timezone.utc)
        V = _V()
        try:
            corpo = (await request.text()).encode("utf-8")
            url = V.controlla_url_certificato(request.headers.get("SignatureCertChainUrl"))
            chiave = V.chiave_dal_certificato(await _certificato(url), adesso, _verifica["radici"])
            V.controlla_firma(chiave, request.headers.get("Signature-256"), corpo)
            evento = json.loads(corpo)
            V.controlla_evento(evento, adesso, str(getattr(self.env, "SKILL_ID", "") or ""))
        except (V.RichiestaNonValida, ValueError) as e:
            print("richiesta rifiutata:", e)
            return Response("richiesta non valida", status=400)

        kv = self.env.COMUNI
        try:
            chiave_kv = P.chiave_utente(evento["context"]["System"]["user"]["userId"])
            salvati = await kv.get(chiave_kv)
            adattatore = P.AttributiPrecaricati(json.loads(salvati) if salvati else None)
        except Exception as e:  # KV non raggiungibile: il comune vale solo per la sessione (R008)
            print("KV non letto:", e)
            adattatore = None
        lf.sb.persistence_adapter = adattatore  # nessun await fino alla risposta: niente richieste intrecciate
        risposta = lf.lambda_handler(evento, None)
        if adattatore is not None and adattatore.da_scrivere is not None:
            try:
                await kv.put(chiave_kv, json.dumps(adattatore.da_scrivere))
            except Exception as e:
                print("KV non scritto:", e)
        # Solo tipo di domanda ed esito: mai le parole dette né l'id di chi parla.
        richiesta = evento["request"]
        print("risposto:", richiesta.get("type"), (richiesta.get("intent") or {}).get("name"),
              "motivo fine:", richiesta.get("reason"), (richiesta.get("error") or {}).get("type"),
              "chiude:", ((risposta or {}).get("response") or {}).get("shouldEndSession"))
        return Response(json.dumps(risposta, ensure_ascii=False),
                        headers={"Content-Type": "application/json;charset=UTF-8"})
