#!/bin/bash
# render.sh vN : cuadros finales de 1080 x 1920 en vN/base. Arranca o sigue donde quedo, espera hasta 9 minutos y da UNA linea.
# Repetir el mismo comando hasta que diga LISTO. Otro tramo en otro chat: render.sh vN 1000:2000
cd /home/claude/arqtest || exit 1
v=$1; t=${2:-}; mkdir -p "$v/base"
[ -f "$v/n" ] && [ "$v/n" -nt "$v/esc.xz" ] || python3 -c "import json,lzma;print(len(json.loads(lzma.open('$v/esc.xz').read())['F']))" > "$v/n"
[ -n "$t" ] || t="0:$(cat "$v/n")"
a=${t%:*}; b=${t#*:}
g=${GUARDAR-/mnt/project-files/cuadros_$v}  # copia compartida: sobrevive a la maquina y junta lo que rinden otros chats
[ -z "$g" ] || { mkdir -p "$g"; cp -n "$g"/*.jpg "$v/base/" 2>/dev/null; }
cuenta(){ ls "$v/base" | awk -v a="$a" -v b="$b" '{n=$1+0; if(n>=a&&n<b)c++} END{print c+0}'; }
vivo(){ kill -0 "$(cat "$v/pid" 2>/dev/null)" 2>/dev/null; }
if ! vivo && [ "$(cuenta)" -lt $((b-a)) ]; then
  # un corte puede dejar un cuadro a medio escribir: se borra y se rehace
  python3 -c "
import glob,os
for f in glob.glob('$v/base/*.jpg'):
    q=open(f,'rb').read()
    if q[-2:]!=b'\\xff\\xd9':os.remove(f);print('rehago',f)"
  nohup python3 -W ignore blend7.py "$v/esc.xz" "$v/base" "$t" 1080 1920 8 > "$v/r.log" 2>&1 & echo $! > "$v/pid"
fi
for _ in $(seq "${ESPERA:-108}"); do vivo || break; sleep 5; done
# solo cuadros terminados: el que se esta escribiendo tiene menos de 3 segundos
[ -z "$g" ] || find "$v/base" -name '*.jpg' -not -newermt '3 seconds ago' -printf '%f\n' | while read -r f; do [ -e "$g/$f" ] || cp "$v/base/$f" "$g/$f"; done
c=$(cuenta); s=$(grep -E '^[0-9]+ [0-9.]+$' "$v/r.log" 2>/dev/null | tail -20 | awk '{x+=$2} END{print NR?x/NR:0}')
if [ "$c" -ge $((b-a)) ]; then echo "LISTO $c cuadros"
elif vivo; then awk -v c="$c" -v n=$((b-a)) -v s="$s" 'BEGIN{printf "%d de %d cuadros, %.0f s cada uno, faltan %.1f horas\n",c,n,s,(n-c)*s/3600}'
else echo "CORTADO en $c de $((b-a)): $(grep -iE 'error|killed' "$v/r.log" | tail -1)"; fi
