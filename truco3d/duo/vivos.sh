#!/bin/bash
# Un paso de un short vivo: vivos.sh <id> <ver|probar|fondos|actores|algunos|cuadros|montar|portada> [arg]. Los cuadros van a $SALIDA_R/<id>.
cd "$(dirname "$0")/../.."; export FPS3D=${FPS3D:-240}; I=$1; M=$2; A=${3:-0/1}
eval $(python3 - "$I" <<'P'
import json, sys
sys.path.insert(0, 'truco3d/mundial'); c = next(c for c in json.load(open('truco3d/duo/vivos.json')) if c['id'] == sys.argv[1]); p = c['partido']; print(f"export PARTIDO={p}")
if p.startswith('m_'):
    import os; os.environ['EPISODIO'] = c.get('episodio', 'guion_ep1'); import clip
    D = clip.guion()[p[2:]]; P = json.load(open(f"truco3d/mundial/partidos/{D['p']}.json")); print(f"export EPISODIO={os.environ['EPISODIO']} LUGAR=salon MUNDIAL={D['p']} IZQUIERDA={P['uno']} RIVAL={P['dos']} CARPETA_VOCES=mundial/{p[2:]} V=demo/truco/mundial/{p[2:]}/voces")
else: print(f"export LUGAR={c['lugar']} V=demo/truco/{p}/voces" + (f" MUNDIAL={c['ias']}" if c.get('ias') else ""))
P
)
R=${SALIDA_R:-/tmp/vivos}/$I; mkdir -p $R; [ ! -d demo/truco/$PARTIDO/retratos ] || export RETRATOS=demo/truco/$PARTIDO/retratos
exec python3 truco3d/duo/vivos.py $V $R $M $I $A
