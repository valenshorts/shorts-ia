# filmar.sh <corto...>: filma en un proceso por núcleo (mínimo 4) y deja los cuadros en fr/f_<corto>
for v in "$@"; do END=$(python3 -c "import json;print(json.load(open('tl_$v.json'))['total'])"); N=$(python3 -c "print(round($END*30))"); rm -rf fr/f_$v; mkdir -p fr/f_$v
J=$(nproc); [ $J -lt 4 ] && J=4; for i in $(seq 0 $((J-1))); do OUT=f_$v FPS=30 A=$((N*i/J)) B=$((N*(i+1)/J)) node shoot_nc.js $v & done; wait; echo "$v $(ls fr/f_$v | wc -l) de $N"; done
