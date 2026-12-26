# filmar.sh <corto...>: filma en 4 procesos y deja los cuadros en fr/f_<corto>
for v in "$@"; do END=$(python3 -c "import json;print(json.load(open('tl_$v.json'))['total'])"); N=$(python3 -c "print(round($END*30))"); rm -rf fr/f_$v; mkdir -p fr/f_$v
for i in 0 1 2 3; do OUT=f_$v FPS=30 A=$((N*i/4)) B=$((N*(i+1)/4)) node shoot_nc.js $v & done; wait; echo "$v $(ls fr/f_$v | wc -l) de $N"; done
