# dejar.sh <carpeta> <corto> <id> "<tema>" <est>
c=$1; v=$2; id=$3; M=/home/claude/m; cd /home/claude/shorts-ia; git pull --rebase -q; P=demo/papel_nuevo
python3 - $v <<'P' || { echo 'NO SUBO: video cortado'; exit 1; }
import json,subprocess,sys
v=sys.argv[1]; M='/home/claude/m/'; d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',M+f'out_{v}.mp4'])); e=json.load(open(M+f'v_{v}.json'))['END']; sys.exit(abs(d-e)>.15)
P
cp $M/out_$v.mp4 demo/plugin/$c/video.mp4; cp $M/out_$v.mp4 manual/$id.mp4; cp demo/plugin/lamprea/PAPEL_NUEVO demo/plugin/$c/; : > demo/plugin/$c/qa.txt; cp $M/out_$v.mp4 /mnt/user-data/outputs/Boludatos_${c}_nuevo.mp4
cp $M/$v.js $M/d_$v.js $M/$v.html $P/2d/; cp $M/cues_$v.py $M/v_$v.json $P/sonido/
python3 - "$c" $id "$4" $5 <<'P'
import sys
c,i,t_,e=sys.argv[1:]; p='demo/papel_nuevo/LEEME.md'; t=open(p).read(); a='| 211 | pingüino |'
t=t.replace(a,f'| {i} | {c} | {t_} | {e} |\n'+a).replace(f'{c}, ','',1) if f'| {i} | {c} |' not in t else t; open(p,'w').write(t)
P
git add -A $P demo/plugin/$c manual/$id.mp4; git commit -qm "Papel nuevo: $c

Co-Authored-By: Claude <noreply@anthropic.com>"; git pull --rebase -q; git push -q; git status -sb | head -1; grep FALTAN $P/LEEME.md
