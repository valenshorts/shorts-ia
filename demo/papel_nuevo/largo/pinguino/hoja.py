# hoja.py K1 K2 …: 6 cuadros por toma en una hoja
import sys,json,subprocess,os,glob
from PIL import Image,ImageDraw
J=json.load(open('/home/claude/p/datos.json'));S={s['k']:s for s in J['shots']};n=int(os.environ.get('N','6'));T=[];ks=sys.argv[1:]
for k in ks:
    s=S[k];T+=[round(s['a']+s['d']*(i+.5)/n,2) for i in range(n)]
r=subprocess.run(['node','shoot.js','largo']+[f'{t:.2f}' for t in T],env=dict(os.environ,OUT='hoja'),capture_output=True,text=True,cwd='/home/claude/p');print('\n'.join(l for l in r.stdout.split('\n') if '404' not in l and l))
w,h=640,360;o=Image.new('RGB',(w*3,h*((len(T)+2)//3)))
for i,t in enumerate(T):
    im=Image.open(f'/home/claude/m/fr/hoja/test_{t:.2f}.jpg').resize((w,h));ImageDraw.Draw(im).text((6,4),f'{ks[i//n]} {t}',fill='red');o.paste(im,((i%3)*w,(i//3)*h))
o.save('/tmp/h.jpg',quality=85)
