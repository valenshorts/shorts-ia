#!/bin/bash
# Partidos de truco (truco3d/duo/partido.py) en la placa gratis de Colab. Se pega en una celda, con el partido y la rama donde están sus voces:
#   !curl -fsSL https://raw.githubusercontent.com/valenshorts/shorts-ia/main/gpu/truco_colab.sh | bash -s medir gemini3 main
#   medir   40 cuadros repartidos por todo el partido, misma calidad que GitHub: dice los segundos por cuadro y cuánto tardaría entero
#   muestra un 1/80 del partido (unos 4 segundos, al cuarto del video) de punta a punta y un cuadro terminado, para mirar un lugar nuevo antes del largo
#   todo    el partido entero, en 20 bloques. El mismo comando sigue donde quedó. Con Drive montado (from google.colab import drive;
#           drive.mount('/content/drive')) sigue aunque se haya perdido la máquina: guarda ahí cada bloque y el video final
set -eo pipefail
MODO=$1; export PARTIDO=$2; REF=${3:-main}; T=/content/truco; SAL=${SAL:-/content/truco_sal}/$PARTIDO
export ANCHO=1600 MUESTRAS=14
export CODEC="-c:v h264_nvenc -preset p6 -rc vbr -cq 19 -b:v 0"      # el video lo comprime la placa, no el procesador
[ -x /content/b5/blender ] || curl -fsSL https://raw.githubusercontent.com/valenshorts/shorts-ia/main/gpu/preparar.sh | bash
nvidia-smi --query-gpu=name,utilization.gpu,memory.used --format=csv,noheader
[ -d $T/.git ] || git clone -q --depth 1 --filter=blob:none --no-checkout -b "$REF" https://github.com/valenshorts/shorts-ia $T
cd $T; git sparse-checkout set --no-cone '/truco3d/' '!/truco3d/canal/videos/' "/demo/truco/$PARTIDO/voces/" '/demo/truco/sonidos/'
git fetch -q --depth 1 origin "$REF"; git checkout -q -f FETCH_HEAD; git log -1 --format='codigo %h %s'
PY=$(ls /content/b5/5.3/python/bin/python3.1? | head -1); $PY -c 'import PIL' 2>/dev/null || $PY -m pip install -q pillow 2>&1 | grep -v -i warn || true
V=demo/truco/$PARTIDO/voces; mkdir -p "$SAL"
B() { /content/b5/blender -b -P /content/gpu_on.py -- truco3d/duo/partido.py $V "$SAL" "$@" 2>&1; }
VER='cuadros|^fondo|^PLACA|^SIN|Error|Traceback|File "/content/truco'
case $MODO in
medir)
  SAL=/content/truco_medir; rm -rf $SAL; mkdir -p $SAL; B probar 1000/1001 | grep -E 'cuadros|Error|Traceback' | tee $SAL/n.txt
  N=$(grep -oE '[0-9]+ cuadros' $SAL/n.txt | cut -d' ' -f1); D=$(grep -oE '^[0-9.]+' $SAL/n.txt)
  for P in 1 2; do
    rm -rf $SAL/a; t=$(date +%s)
    for i in $(seq 0 $((P-1))); do Q=$(python3 -c "print(','.join(f'{(k+.5)*$D/40:.3f}' for k in range(40))) if $P==1 else print(','.join([f'{(k+.5)*$D/40:.3f}' for k in range(40)][$i*20:$i*20+20]))"); B algunos $Q > $SAL/log$P$i.txt & done; wait
    s=$(( $(date +%s) - t )); grep -hE '^PLACA|^SIN|Error:|Traceback|cuadros en' $SAL/log$P*.txt || true
    echo "CON $P BLENDER: $(ls $SAL/a | wc -l) cuadros en $s s con el arranque"
  done; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader; echo "TOTAL DEL PARTIDO: $N cuadros. LISTO" ;;
muestra)      # el camino entero con un 1/80 del partido: sirve para probar un lugar nuevo antes del render largo
  export SAL=/content/truco_muestra; rm -rf $SAL; mkdir -p $SAL; h() { echo "$1: $(( $(date +%s) - t )) s"; t=$(date +%s); }; t=$(date +%s)
  B fondos 0/1 | grep -E "$VER"; h "fondos"; B actores 40/160 | grep -E "$VER" & B actores 41/160 | grep -E "$VER" & wait; h "$(ls $SAL/a | wc -l) cuadros"
  B retratos | grep -E "$VER" || true; h "retratos"; pip install -q pillow numpy; t=$(date +%s)
  R="python3 truco3d/duo/partido.py $V $SAL"; $R montar 20/80; h "montar un 1/80 del video"; X=$(B probar 1000/1001 | grep -oE "^[0-9.]+ s," | cut -d" " -f1); $R cuadros $(python3 -c "print(round($X/4+1,2))"); ls $SAL $SAL/control; echo LISTO ;;
todo)
  D=${DRIVE:-/content/drive/MyDrive}; if [ -d "$D" ]; then D=$D/truco_colab/$PARTIDO; mkdir -p "$D"; cp -n "$D"/*.p*.mp4 "$SAL"/ 2>/dev/null || true; echo "guarda en Drive: $D"; else D=; echo "SIN DRIVE: si la máquina se corta, se empieza de cero"; fi
  T0=$(date +%s); pip install -q pillow numpy; R="python3 truco3d/duo/partido.py $V $SAL"
  B probar 1000/1001 | grep -E "$VER" || true
  p() { B $1 $2 | grep -E 'cuadros en|^fondo|^SIN|Error|Traceback' || true; }
  ls "$SAL"/f/*.png >/dev/null 2>&1 && [ -f "$SAL/fondos_ok" ] || { p fondos 0/2 & p fondos 1/2 & wait; touch "$SAL/fondos_ok"; }
  ls "$SAL"/ret_*.png >/dev/null 2>&1 || p retratos 0/1
  for b in $(seq 0 2 38); do c=$((b+1)); x=$(printf '%02d' $b); y=$(printf '%02d' $c)      # 20 bloques: cada uno queda hecho video apenas termina
    [ -f "$SAL/ok$x" ] || { [ -n "$D" ] && [ -f "$D/ok$x" ]; } && { echo "bloque $x: ya estaba"; continue; }
    p actores $b/40 & p actores $c/40 & wait
    $R montar $b/40 & P1=$!; $R montar $c/40 & P2=$!; wait $P1; wait $P2
    touch "$SAL/ok$x"; [ -z "$D" ] || { cp "$SAL"/$PARTIDO.mp4.p{$x,$y}.mp4 "$D"/; touch "$D/ok$x"; }
    echo "BLOQUE $((b/2+1)) de 20 listo a los $(( ($(date +%s) - T0) / 60 )) min"
  done
  $R unir 40; [ -z "$D" ] || cp "$SAL/$PARTIDO.mp4" "$D"/; ls -la "$SAL/$PARTIDO.mp4"; echo "LISTO en $(( ($(date +%s) - T0) / 60 )) min" ;;
remontar)     # solo para medir el montaje de la muestra
  export SAL=/content/truco_muestra; t=$(date +%s); python3 truco3d/duo/partido.py $V $SAL montar 20/80; echo "montar un 1/80 del video: $(( $(date +%s) - t )) s"; ls -la $SAL/*.p20.mp4
  ffmpeg -hide_banner -i $SAL/$PARTIDO.mp4.p20.mp4 2>&1 | grep Video ;;
*) sed -n 2,7p "$0" 2>/dev/null; exit 1 ;;
esac
