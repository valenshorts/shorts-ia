#!/bin/bash
# termina el ventanal y sigue solo con el pasillo; cada video retoma donde quedo
cd /home/claude/arqtest
while pgrep -f "^python3 -W ignore blend7" >/dev/null; do sleep 5; done
for x in v3:1401 v1:1437; do v=${x%:*}; n=${x#*:}; mkdir -p $v/base
 for i in 1 2 3; do [ $(ls $v/base | wc -l) -ge $n ] && break; f=$(ls $v/base | tail -1); [ -n "$f" ] && rm -f $v/base/$f; python3 -W ignore blend7.py $v/esc.xz $v/base 0:$n:1 810 1440 8 >> $v/r.log 2>&1; done; done
