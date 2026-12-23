# palabras.py N : arma words.js + voz.wav del video N a partir de la voz ya paga (acorta silencios largos)
import json,sys,re,subprocess,numpy as np,soundfile as sf,librosa
n=int(sys.argv[1]);R=f'/home/claude/shorts-ia/demo/b3d/arq_v{n}/';L=[a for a,_ in json.load(open('/home/claude/arqtest/guiones/guiones.json'))[n-1][2]]
W=json.load(open(R+'voces/tiempos.json'))['1']['palabras'];SR=48000;x=librosa.load(R+'voces/01.wav',sr=SR)[0]
IDX=[];k=0
for l in L: IDX.append(k);k+=len(l.split())
assert k==len(W),(k,len(W))
# limite de pausa: .30 dentro de la frase, .42 entre frases
out=[];parts=[];cur=0.;off=.25;last=0.
b=W[0][0];parts.append((max(0,b-.08),None))
seg=[];st=max(0,W[0][0]-.08);sh=st-.12;NW=[]
for i,(a,c,w) in enumerate(W):
    NW.append([round(a-sh,3),round(c-sh,3),w])
    if i+1<len(W):
        g=W[i+1][0]-c;m=.42 if i+1 in IDX else .30
        if g>m+.03: cut=g-m;e=c+m*.55;seg.append((st,e));st=e+cut;sh+=cut
seg.append((st,min(len(x)/SR,W[-1][1]+.35)))
y=[np.zeros(int(.12*SR))]
for a,b in seg:
    s=x[int(a*SR):int(b*SR)].copy();f=int(.006*SR);s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);y.append(s)
sf.write('voz.wav',np.concatenate(y),SR)
SEN=[[NW[i][0],NW[(IDX+[len(NW)])[j+1]-1][1]] for j,i in enumerate(IDX)]
open('words.js','w').write('window.WORDS='+json.dumps(NW,ensure_ascii=False)+';window.IDX='+json.dumps(IDX)+';window.SEN='+json.dumps(SEN)+';')
print(NW[-1],len(np.concatenate(y))/SR)
for j,i in enumerate(IDX): print(j,SEN[j],' '.join(f"{q-i}:{NW[q][2]}@{NW[q][0]}" for q in range(i,(IDX+[len(NW)])[j+1])))
