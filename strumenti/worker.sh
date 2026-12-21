#!/usr/bin/env bash
# Prepara in build/worker/ il Worker di Cloudflare da provare o pubblicare (decisione 0001).  # R011 R015
# build/worker/src = skill/worker + gestori (skill/lambda/lambda_function.py) + motore (src/rifiuti)
#                    + dati_incorporati.py (i JSON di dati/: il Worker non legge file)
# Non pubblica nulla. Uso:
#   bash strumenti/worker.sh            prepara e prova l'import con Python dell'ambiente
#   bash strumenti/worker.sh --prova    in più avvia il Worker in locale (pywrangler dev) e controlla
#                                       che rifiuti le richieste non firmate (serve rete la prima volta)
set -euo pipefail
radice="$(cd "$(dirname "$0")/.." && pwd)"
uscita="$radice/build/worker"
rm -rf "$uscita"                                       # sempre da zero
mkdir -p "$uscita/src"
cp "$radice/skill/worker/wrangler.jsonc" "$radice/skill/worker/pyproject.toml" "$uscita/"
cp "$radice/skill/worker/"{entry,verifica,persistenza}.py "$radice/skill/lambda/lambda_function.py" "$uscita/src/"
cp -r "$radice/src/rifiuti" "$uscita/src/rifiuti"
find "$uscita/src" -name '__pycache__' -prune -exec rm -rf {} +
"$radice/.venv/bin/python" -I -B - "$radice/dati" "$uscita/src/dati_incorporati.py" <<'PY'
import json, pathlib, sys
dati = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(pathlib.Path(sys.argv[1]).glob("*.json"))}
pathlib.Path(sys.argv[2]).write_text("# Generato da strumenti/worker.sh dai file di dati/: non modificare.\nDATI = "
                                     + repr(dati) + "\n", encoding="utf-8")
PY
# Prova: i gestori si importano dal pacchetto e leggono i dati incorporati (non dati/ del repository).
( cd "$uscita/src" && "$radice/.venv/bin/python" -I -B -c "
import sys; sys.path.insert(0, '.')
import lambda_function as lf, dati_incorporati, persistenza, verifica
assert lf._leggi_locale('comuni.json') is dati_incorporati.DATI['comuni.json']
d = lf.carica_dati()
print('worker ok:', len(d.ecodizionario.voci), 'voci,', len(d.comuni.elenco), 'comuni,', len(verifica.radici_di_sistema()), 'autorita')
" )
echo "pronto in $uscita"
[ "${1:-}" = "--prova" ] || exit 0

porta=8799
cd "$uscita"
export WRANGLER_SEND_METRICS=false
uvx --from workers-py==1.17.10 pywrangler dev --port "$porta" --ip 127.0.0.1 < /dev/null > dev.log 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null; pkill -P $pid 2>/dev/null || true' EXIT
for _ in $(seq 1 60); do                                  # il primo avvio scarica i pacchetti
  kill -0 $pid 2>/dev/null || break                       # pywrangler uscito: Worker non partito
  codice=$(curl -s -o /dev/null -w '%{http_code}' -m 30 "http://127.0.0.1:$porta/" || true)
  [ "$codice" != "000" ] && break; sleep 5
done
get=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$porta/" || true)
post=$(curl -s -o /dev/null -w '%{http_code}' -X POST -d '{}' "http://127.0.0.1:$porta/" || true)
falsa=$(curl -s -o /dev/null -w '%{http_code}' -X POST -d '{}' -H 'SignatureCertChainUrl: https://esempio.invalid/echo.api/x.pem' -H 'Signature-256: AAAA' "http://127.0.0.1:$porta/" || true)
echo "GET=$get (atteso 405) POST senza firma=$post (atteso 400) certificato non Amazon=$falsa (atteso 400)"
[ "$get" = 405 ] && [ "$post" = 400 ] && [ "$falsa" = 400 ] || { tail -30 dev.log; exit 1; }
echo "prova locale ok"
