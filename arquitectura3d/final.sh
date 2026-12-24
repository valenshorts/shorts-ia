cd /home/claude/arqtest; E="-c:v libx264 -b:v 7500k -maxrate 15000k -bufsize 24000k -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart"
mkdir -p publicar
python3 comp7.py v3 full 0 1401 && ffmpeg -v error -y -i v3/w0.mp4 -i v3/mix.m4a -map 0:v -map 1:a $E publicar/1_el_ventanal_al_oeste.mp4 && rm v3/w0.mp4 && echo ok3
python3 comp7.py v1 full 0 1437 && ffmpeg -v error -y -i v1/w0.mp4 -i v1/mix.m4a -map 0:v -map 1:a $E publicar/2_el_pasillo_que_no_usa_nadie.mp4 && rm v1/w0.mp4 && echo ok1
python3 comp.py full 0 3310 && ffmpeg -v error -y -i w0.mp4 -i casa_en_un_lote_v2.mp4 -map 0:v -map 1:a $E publicar/3_los_9_errores.mp4 && rm w0.mp4 && echo ok9
echo fin
