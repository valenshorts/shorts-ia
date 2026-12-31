#!/bin/bash
# Manos del Mundial de truco (truco3d/mundial) en la placa gratis de Colab. SIN PROBAR todavía en Colab: empezar por "muestra". En una celda:
#   !curl -fsSL https://raw.githubusercontent.com/valenshorts/shorts-ia/RAMA/gpu/mundial_colab.sh | bash -s muestra guion_ep2 RAMA A1_5
#   muestra  4 cuadros de la primera mano, con el tiempo por cuadro: comparar con GitHub antes del largo
#   todo     las manos que se pasen, enteras. Cada una queda hecha video apenas termina, en /content/mundial_sal/LISTAS/<mano>.zip (unos 20 MB)
# Repartir manos ENTERAS: estas van acá y las demás en truco3d/mundial/render.txt, nunca la misma en los dos lados.
set -eo pipefail
MODO=$1; export EPISODIO=$2; REF=$3; shift 3; T=/content/truco; export SALIDA_R=${SAL:-/content/mundial_sal} FPSV=60 FPSA=60 LAZO=48 FPS_LAZO=12 ANCHO_F=1280 MUESTRAS_F=16; mkdir -p $SALIDA_R/LISTAS
[ -x /content/b5/blender ] || curl -fsSL https://raw.githubusercontent.com/valenshorts/shorts-ia/main/gpu/preparar.sh | bash
[ -d $T/.git ] || git clone -q --depth 1 --filter=blob:none --no-checkout -b "$REF" https://github.com/valenshorts/shorts-ia $T
cd $T; git sparse-checkout set --no-cone '/truco3d/' '!/truco3d/canal/videos/' '/demo/truco/mundial/' '/demo/truco/sonidos/'; git fetch -q --depth 1 origin "$REF"; git checkout -q -f FETCH_HEAD; git log -1 --format='codigo %h %s'
PY=$(ls /content/b5/5.3/python/bin/python3.1? | head -1); $PY -c 'import PIL' 2>/dev/null || $PY -m pip install -q pillow; pip install -q pillow numpy
B() { MOTOR="/content/b5/blender -b -P /content/gpu_on.py --" truco3d/mundial/lote.sh "$@" 2>&1 | grep -E 'cuadros en|fondos$|^PLACA|^SIN|Error|Traceback' || true; }
export ANCHO=1408 MUESTRAS=8          # 31/12: con 8 y 12 la imagen sale igual (diferencia media 0,5 de 255)
if [ $MODO = muestra ]; then truco3d/mundial/lote.sh $1 plan; t=$(date +%s); B $1 algunos 3,6,9,12; echo "4 cuadros en $(( $(date +%s) - t )) s con el arranque"; ls -la $SALIDA_R/$1/a; exit; fi
for c in "$@"; do
  [ -f $SALIDA_R/LISTAS/$c.zip ] && { echo "$c: ya estaba"; continue; }; t=$(date +%s); truco3d/mundial/lote.sh $c plan
  B $c fondos 0/2 & B $c fondos 1/2 & wait; B $c actores 0/2 & B $c actores 1/2 & wait
  truco3d/mundial/lote.sh $c montar 0/2 & P1=$!; truco3d/mundial/lote.sh $c montar 1/2 & P2=$!; wait $P1; wait $P2
  (cd $SALIDA_R/$c; ls *.p0[01].mp4 | sort | sed "s/.*/file '&'/" > l.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -c copy ../$c.mp4); (cd $SALIDA_R; zip -q LISTAS/$c.zip $c.mp4 $c/plan.json $c/pista.npy $c/partes.npy); echo "MANO $c lista en $(( ($(date +%s) - t) / 60 )) min"
done; ls -la $SALIDA_R/LISTAS; echo LISTO
