#!/bin/bash
# montar.sh vN SALIDA : con los cuadros en vN/base y vN/esc.xz deja video final, portada, hoja y control en SALIDA
set -euo pipefail
v=$1; mkdir -p "$2"; out=$(cd "$2" && pwd); cd /home/claude/arqtest
tmp=$(mktemp -d); (cd "$tmp" && python3 /home/claude/arqtest/palabras.py "${v#v}" > palabras.log && cmp words.js "/home/claude/arqtest/$v/words.js"); cp "$tmp/voz.wav" "$v/voz.wav"
python3 ov7.py "$v" > /dev/null
n=$(python3 -c "import json;print(round(json.load(open('$v/ov.json'))['D']*30))")
python3 comp7.py "$v" full 0 "$n" & imagen=$!
python3 musica7.py "$v"; python3 mix7.py "$v"
# mismo volumen que los videos publicados: -14,4 LUFS y pico de -2 dB, medido y despues aplicado
m=$(ffmpeg -hide_banner -nostats -i "$v/mix.wav" -af loudnorm=I=-14.4:TP=-2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
f=$(python3 -c "import json,sys;d=json.loads(sys.argv[1]);print('loudnorm=I=-14.4:TP=-2:LRA=11:linear=true:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s'%tuple(d[k] for k in('input_i','input_tp','input_lra','input_thresh','target_offset')))" "$m")
ffmpeg -v error -y -i "$v/mix.wav" -af "$f" -ar 48000 -c:a aac -b:a 256k "$v/mix.m4a"
wait $imagen
ffmpeg -v error -y -i "$v/w0.mp4" -i "$v/mix.m4a" -map 0:v -map 1:a -c:v libx264 -b:v 7500k -maxrate 15000k -bufsize 24000k -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart "$out/$v.mp4"
python3 port7.py "$v" "$out/${v}_portada.jpg"
python3 arq.py revisar "$out/$v.mp4" "$out/${v}_portada.jpg" | tee "$out/${v}_control.txt" || true
