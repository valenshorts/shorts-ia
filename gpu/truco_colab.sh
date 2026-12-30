#!/bin/bash
# Partidos de truco (truco3d/duo/partido.py) en la placa gratis de Colab. Se pega en una celda, con el partido y la rama donde están sus voces:
#   !curl -fsSL https://raw.githubusercontent.com/valenshorts/shorts-ia/main/gpu/truco_colab.sh | bash -s medir gemini3 main
#   medir   40 cuadros repartidos por todo el partido, misma calidad que GitHub: dice los segundos por cuadro y cuánto tardaría entero
#   todo    fondos, jugadores, retratos, montaje y video final. Si se corta, el mismo comando sigue donde quedó mientras viva la máquina
# SAL=/content/drive/MyDrive/truco deja todo en Drive (hay que montarlo antes). PROC=2 usa dos Blender a la vez.
set -eo pipefail
MODO=$1; export PARTIDO=$2; REF=${3:-main}; PROC=${PROC:-2}; T=/content/truco; SAL=${SAL:-/content/truco_sal}/$PARTIDO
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
muestra)      # el camino entero con 4 segundos del partido (80 a 84): sirve para probar un lugar nuevo antes del render largo
  export SAL=/content/truco_muestra; rm -rf $SAL; mkdir -p $SAL; h() { echo "$1: $(( $(date +%s) - t )) s"; t=$(date +%s); }; t=$(date +%s)
  B fondos 0/1 | grep -E "$VER"; h "fondos"; REHACER=2380-2459 B actores 0/1 | grep -E "$VER" & REHACER=2460-2540 B actores 0/1 | grep -E "$VER" & wait; h "161 cuadros"
  B retratos | grep -E "$VER" || true; h "retratos"; pip install -q pillow numpy; t=$(date +%s)
  R="python3 truco3d/duo/partido.py $V $SAL"; $R montar 20/79; h "montar 4 s de video"; $R cuadros 82.95; ls $SAL $SAL/control; echo LISTO ;;
todo)
  p() { for i in $(seq 0 $((PROC-1))); do B $1 $i/$PROC | grep -E "$VER" & done; wait; }
  p fondos; p actores; N=$(B probar 1000/1001 | grep -oE '[0-9]+ cuadros' | cut -d' ' -f1); H=$(ls "$SAL/a" | wc -l)
  [ "$H" = "$N" ] || { echo "FALTAN CUADROS: $H de $N. Correr lo mismo de nuevo"; exit 1; }
  B retratos | grep -E "$VER" || true
  pip install -q pillow numpy; R="python3 truco3d/duo/partido.py $V $SAL"
  for i in 0 1; do $R montar $i/2 & done; wait; $R unir 2; ls -la "$SAL/$PARTIDO.mp4"; echo LISTO ;;
remontar)     # solo para medir el montaje de la muestra
  export SAL=/content/truco_muestra; t=$(date +%s); python3 truco3d/duo/partido.py $V $SAL montar 20/79; echo "montar 4 s de video: $(( $(date +%s) - t )) s"; ls -la $SAL/*.p20.mp4
  ffmpeg -hide_banner -i $SAL/$PARTIDO.mp4.p20.mp4 2>&1 | grep Video ;;
*) sed -n 2,7p "$0" 2>/dev/null; exit 1 ;;
esac
