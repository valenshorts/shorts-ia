import os, sys, json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); K=R+"/truco3d"; sys.path[:0]=[K+"/duo",K+"/prueba4",K+"/mundial"]; os.chdir(R)
c=sys.argv[1]; os.environ["EPISODIO"]="guion_ep2"
import clip; D=clip.guion()[c]; P=json.load(open(f"{K}/mundial/partidos/{D['p']}.json"))
os.environ.update(MUNDIAL=D['p'],IZQUIERDA=P['uno'],RIVAL=P['dos'],LUGAR="salon",PARTIDO="m_"+c,CARPETA_VOCES="mundial/"+c,FPSV="60")
sys.argv=["partido.py",f"{R}/demo/truco/mundial/{c}/voces","/tmp/vm","nada"]
import partido as X
from PIL import Image
f=Image.open("/tmp/R/planos/entrada_0149.jpg").convert("RGBA").resize((1920,1080)); X.base=lambda nf: f.copy()
M=X.M
def ic(k,s_):
    q=P['uno'] if k=='claude' else P['dos']; return Image.open(f"{K}/mundial/caras/{q}.png").convert("RGBA").resize((s_+3,s_+3))
M.icono=ic; vistos={}
for s in M.SEGS:
    k=s["tipo"]+("m" if s.get("muestra") else "")+("c" if s.get("canto") else ""); vistos.setdefault(k,s)
print({k:round(s["t0"],1) for k,s in vistos.items()}, M.TOTAL, M.FPS)
L=[]
for k,s in vistos.items():
    if k in("narra","cierre"): continue
    t=(s["t0"]+s["t1"])/2+(0.3 if k=="puntos" else 0); 
    try: L.append(X.cuadro(int(t*60)).convert("RGB").resize((960,540)))
    except Exception as e: import traceback; print(k, traceback.format_exc()[-700:])
W=Image.new("RGB",(1930,550*((len(L)+1)//2)))
for i,a in enumerate(L): W.paste(a,(i%2*970,i//2*550))
W.save("/tmp/vm.jpg",quality=88)
