#!/bin/bash
cd /home/claude/p; D=/home/claude/p/tr
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('datos.json'))['END']*24))")
w(){ for((k=$1;k*480<N;k+=2));do a=$((k*480));b=$((a+480));((b>N))&&b=$N;s=$(printf %03d $k)
 [ -s $D/$s.mp4 ]&&continue
 rm -rf /home/claude/m/fr/P_$s; A=$a B=$b OUT=P_$s node shoot.js largo >>$D/log$1 2>&1
 ffmpeg -v error -y -framerate 24 -start_number $a -i "/home/claude/m/fr/P_$s/%04d.jpg" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -tune animation -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 24000 $D/t_$s.mp4 && mv $D/t_$s.mp4 $D/$s.mp4; rm -rf /home/claude/m/fr/P_$s
done;}
w 0 & w 1 & wait; touch $D/listo
