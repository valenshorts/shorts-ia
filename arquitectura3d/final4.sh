cd /home/claude/arqtest
while [ $(ls v4/base/*.jpg | wc -l) -lt 1453 ]; do sleep 15; done; sleep 20
E="-c:v libx264 -b:v 7500k -maxrate 15000k -bufsize 24000k -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart"
python3 ov7.py v4 && python3 comp7.py v4 full 0 1453 && ffmpeg -v error -y -i v4/w0.mp4 -i v4/mix.m4a -map 0:v -map 1:a $E publicar/4_la_escalera_que_te_comio_el_living.mp4 && echo ok4
echo fin
