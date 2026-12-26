import json,lzma,math,sys,numpy as np
from fps import fps
d=sys.argv[1];sys.path.insert(0,d);import conf
D=json.loads(lzma.open(d+'/esc.xz').read());F,M=D['F'],D['meta'];R=M.get('FPS',30);assert R==fps(d),'esc.xz se exporto a otros cuadros por segundo: correr exportar.py';src=open(d+'/words.js').read().rstrip().rstrip(';').split(';window.');W=json.loads(src[0].split('=',1)[1]);IDX=json.loads(src[1].split('=',1)[1]);IDX.append(len(W));S=json.loads(src[2].split('=',1)[1])
con=set('en de y el la al a del que te lo por un una tan le no se los las tu para otra otro casi si es son va cada más desde sin menos ni ese dos cinco tres'.split())
# frases
P=[];sent=[];
for i in range(len(S)):
    ws=[[a,b,w] for a,b,w in W[IDX[i]:IDX[i+1]]];cur=[]
    def ln(q): return len(' '.join(x[2] for x in q))
    parts=[]
    for w in ws:
        cur.append(w)
        if w[2][-1] in ',.:?;' : parts.append(cur);cur=[]
    if cur: parts.append(cur)
    # corta las largas, une las muy cortas
    q=[]
    for p in parts:
        while ln(p)>30:
            best=None
            for k in range(2,len(p)-1):
                if p[k-1][2].lower().strip('¿,.') in con: continue
                sc=abs(ln(p[:k])-min(25,ln(p)/math.ceil(ln(p)/27)))
                if best is None or sc<best[0]: best=(sc,k)
            k=best[1] if best else len(p)//2;q.append(p[:k]);p=p[k:]
        if q and ln(p)<=9 and ln(q[-1])+ln(p)<=26 and q[-1][-1][2][-1]!='.' : q[-1]=q[-1]+p
        else: q.append(p)
    P+=[(i,x) for x in q]
out=[]
for n,(i,p) in enumerate(P):
    ks=[j for j,w in enumerate(p) if w[2].lower().strip('¿?,.:') in conf.KEY.get(i,[])];k=ks[-1] if ks else -1
    nx=P[n+1][1][0][0] if n+1<len(P) else 999
    out.append(dict(a=round(p[0][0]-.05,3),b=round(min(nx-.06,p[-1][1]+.55),3),w=[[round(x[0],3),x[2].rstrip(',.:;') if j==len(p)-1 else x[2].rstrip('.'),int(j==k)] for j,x in enumerate(p)]))
def proj(q,f):
    e=f['cam'];C=np.array(e[:16]).reshape(4,4).T;v=np.linalg.inv(C)@np.array([*q,1]);h=1/math.tan(math.radians(e[16])/2);return (v[0]*h*16/9/-v[2]*.5+.5)*1080,(.5-v[1]*h/-v[2]*.5)*1920
T=[]
for a,b,tx,c,x,y,z in M['TG']:
    xy=[]
    for q in range(int(a*R),min(int(b*R)+2,len(F))):
        yy=y+(F[q]['HY']*.6 if a>M['up'] and x<80 else 0);xy.append([round(u,1) for u in proj((x,yy-.35,z),F[q])])
    c={'AGUA FRÍA':1,'FRESCOS':2}.get(tx,c);T.append(dict(a=round(a,3),b=round(b,3),t=tx,c=c,f0=int(a*R),xy=xy))
CH=[(S[a][0],n) for a,n in conf.CH]
json.dump(dict(P=out,T=T,CH=CH,RW=M['RW'],cta=S[-1][1]-.9,tit=conf.TIT,ctx=conf.CTA,tf=getattr(conf,'TF',2.85),cy=getattr(conf,'CY',372),D=len(F)/R,FPS=R),open(d+'/ov.json','w'),ensure_ascii=False);open(d+'/ov.js','w').write('window.OV='+json.dumps(json.load(open(d+'/ov.json')),ensure_ascii=False))
for o in out: print(o['a'],' '.join(('*'+w[1]+'*') if w[2] else w[1] for w in o['w']),end=' | ')
