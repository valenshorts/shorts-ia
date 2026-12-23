# hacer.sh <corto> : filma en 2 procesos, junta con el audio
v=$1; END=$(python3 -c "import json;print(json.load(open('v_$v.json'))['END'])"); N=$(python3 -c "print(round($END*30))"); H=$((N/2)); rm -rf fr/f_$v
(OUT=f_$v FPS=30 A=0 B=$H node shoot.js $v & OUT=f_$v FPS=30 A=$H B=$N node shoot.js $v & wait) | grep ERR
ls fr/f_$v | wc -l
ffmpeg -v error -y -framerate 30 -i fr/f_$v/%04d.jpg -i $v.wav -af "volume=2,alimiter=limit=0.78:level=false:attack=2:release=60" -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p -color_range tv -vf "scale=in_range=pc:out_range=tv" -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest out_$v.mp4 && rm -rf fr/f_$v; ls -la out_$v.mp4
