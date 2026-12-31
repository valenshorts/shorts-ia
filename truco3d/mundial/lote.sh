#!/bin/bash
# Un paso del render de una mano del Mundial: lote.sh <clip> <plan|probar|fondos|actores|cuadros|montar|...> [arg]
cd "$(dirname "$0")/../.."; C=$1; M=$2; shift 2
eval $(python3 - "$C" <<'P'
import json,sys; sys.path.insert(0,'truco3d/mundial'); import clip
D=clip.guion()[sys.argv[1]]; P=json.load(open(f"truco3d/mundial/partidos/{D['p']}.json")); print(f"export MUNDIAL={D['p']} IZQUIERDA={P['uno']} RIVAL={P['dos']}")
P
)
python3 truco3d/mundial/arbitro.py exigir || exit 9          # con una falla no se renderiza
SEDE=$(python3 -c "import sys,importlib,os; sys.path.insert(0,'truco3d/mundial'); print(getattr(importlib.import_module(os.environ['EPISODIO']),'SEDE',''))"); [ -z "$SEDE" ] || export SEDE
[ -z "$SEDE" ] || eval $(python3 -c "import sys,importlib,os; sys.path.insert(0,'truco3d/mundial'); import viajes; print('export DESDE=1.5' if '$C' in viajes.viajes(importlib.import_module(os.environ['EPISODIO'])) else '')")          # los primeros cuadros los tapa el viaje de la cámara
T=TRAMO_$C; [ -z "${!T}" ] || export TRAMO=${!T}
export LUGAR=salon PARTIDO=m_$C CARPETA_VOCES=mundial/$C; R=${SALIDA_R:-/tmp/mundial}/$C; mkdir -p $R
exec ${MOTOR:-python3} truco3d/duo/partido.py demo/truco/mundial/$C/voces $R $M "$@"
