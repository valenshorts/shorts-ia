# junta2.sh <corto...>: une cuadros + sonido, controla duracion, congelados, negro y pico; hoja de cuadros
for v in "$@"; do N=$(ls fr/f_$v | wc -l)
ffmpeg -v error -y -framerate 30 -i fr/f_$v/%04d.jpg -i $v.wav -af "volume=2,alimiter=limit=0.78:level=false:attack=2:release=60" -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -color_range tv -vf "scale=in_range=pc:out_range=tv" -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest out_$v.mp4
echo "$v cuadros $N $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 out_$v.mp4)" $(ffmpeg -hide_banner -i out_$v.mp4 -af ebur128=peak=true -vf "scale=360:-1,freezedetect=n=0.001:d=0.6,blackdetect=d=0.2" -f null - 2>&1 | grep -E "^ +(I|Peak):|freeze_start|black_start" | tr -s ' ' | tr '\n' ' ')
ffmpeg -v error -y -i out_$v.mp4 -vf "fps=2,scale=150:-1,tile=15x6" -frames:v 1 fr/t_$v.jpg; done
