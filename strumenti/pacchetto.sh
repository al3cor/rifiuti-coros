#!/usr/bin/env bash
# Prepara in build/skill/ la cartella da caricare su Alexa-hosted (o con ask-cli).  # R011 R015
# build/skill/lambda   = skill/lambda + src/rifiuti + dati/ (copia di riserva dei dati)
# build/skill/skill-package = manifesto e modello di interazione
# Non pubblica nulla: il caricamento lo fa l'operatore (AGENTS.md, regola 3).
set -euo pipefail
radice="$(cd "$(dirname "$0")/.." && pwd)"
uscita="$radice/build/skill"
rm -rf "$uscita"                                     # sempre da zero: niente file vecchi nel pacchetto
mkdir -p "$uscita/lambda/dati"
cp "$radice/skill/lambda/lambda_function.py" "$radice/skill/lambda/requirements.txt" "$uscita/lambda/"
cp -r "$radice/src/rifiuti" "$uscita/lambda/rifiuti"
find "$uscita/lambda/rifiuti" -name '__pycache__' -prune -exec rm -rf {} +   # niente bytecode locale
cp "$radice"/dati/*.json "$uscita/lambda/dati/"
cp -r "$radice/skill/skill-package" "$uscita/skill-package"
# Prova di caricamento: il pacchetto deve importarsi da solo, senza src/ del repository.
( cd "$uscita/lambda" && "$radice/.venv/bin/python" -I -B -c "
import sys; sys.path.insert(0, '.')
import lambda_function as lf
d = lf.carica_dati()
assert lf.CARTELLA_DATI.resolve() == (lf.QUI / 'dati').resolve(), lf.CARTELLA_DATI
print('pacchetto ok:', len(d.ecodizionario.voci), 'voci,', len(d.comuni.elenco), 'comuni')
" )
echo "pronto in $uscita"
