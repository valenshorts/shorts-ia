# previa4.py salida.mp4 corto:"horario TikTok" ...: un solo archivo con tarjeta (numero, nombre, horario, miniatura) + video
import sys,subprocess,os; sys.path.insert(0,'/home/claude/m'); from clas_datos import D
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
F=lambda n:(lambda f:(f.set_variation_by_axes([800]),f)[1])(ImageFont.truetype('/home/claude/m/assets/Montserrat.ttf',n)); O='/tmp/previa'; os.makedirs(O,exist_ok=True)
def uno(a):
    i,(c,cu)=a; d=D[c]; im=Image.new('RGB',(720,1280),'#12142a'); q=ImageDraw.Draw(im); q.text((360,120),str(i+1),font=F(150),fill='#FFD22E',anchor='mm'); q.text((360,250),d['nom'],font=F(54),fill='#fff',anchor='mm'); q.text((360,325),'TikTok (propuesta)',font=F(34),fill='#8fd0f2',anchor='mm'); q.text((360,378),cu,font=F(34),fill='#fff',anchor='mm')
    m=Image.open(f'/mnt/project-files/boludatos/clasicos_2612/Miniatura {d["nom"].lower()}.jpg').resize((450,800),Image.LANCZOS); q.rounded_rectangle((129,434,591,1246),18,fill='#fff'); im.paste(m,(135,440)); im.save(f'{O}/{c}.png')
    subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-loop','1','-t','2','-i',f'{O}/{c}.png','-i',f'/home/claude/m/out_{c}.mp4','-filter_complex','[0:v]scale=720:1280,format=yuv420p,fps=30,setsar=1[a];[1:v]scale=720:1280:flags=lanczos,fps=30,setsar=1,format=yuv420p[b];[1:a]aresample=48000,asetpts=PTS+2/TB,aresample=async=1:first_pts=0[s];[a][b]concat=n=2:v=1:a=0[v]','-map','[v]','-map','[s]',*'-c:v libx264 -preset veryfast -crf 25 -pix_fmt yuv420p -c:a aac -b:a 128k -ar 48000 -video_track_timescale 30000'.split(),f'{O}/{c}.mp4'],check=True); return f'{O}/{c}.mp4'
L=[a.split(':',1) for a in sys.argv[2:]]
with ThreadPoolExecutor(2) as e: R=list(e.map(uno,enumerate(L)))
open(f'{O}/l.txt','w').write(''.join(f"file '{r}'\n" for r in R)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{O}/l.txt','-c','copy','-movflags','+faststart',sys.argv[1]],check=True); print(os.path.getsize(sys.argv[1])/1e6)
