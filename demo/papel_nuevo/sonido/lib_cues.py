# lib_cues.py: tiempos atados a la palabra (K) + gestos de sonido repetidos. Lo ejecuta cada cues_*.py
import json as _j,unicodedata as _u,re as _r,random as _rd
_TL=_j.load(open(V['tl'])); T=[z['a'] for z in _TL['scenes']]
def _nr(x): return _r.sub('[^a-z0-9]','',''.join(c for c in _u.normalize('NFD',x.lower()) if not _u.combining(c)))
_ds=open(V['d']).read(); _q=_j.loads(_ds[_ds.index('=')+1:].strip().rstrip(';')) if False else None
import subprocess as _sp
_q=_j.loads(_sp.run(['node','-e',_ds+';console.log(JSON.stringify(TL))'],capture_output=True,text=True).stdout)
T=_q['T']
def K(e,w,n=0):
    l=[q[1] for q in _q['W'] if q[0]==e and q[2]==_nr(w)]
    if not l: raise SystemExit(f'no esta {w} en {e}')
    return l[min(n,len(l)-1)]
R=_rd.Random(7)
def amb(n,a,b,g=-15,**k):
    L=len(s(n))/SR; t=a
    while t<b-.05: d=min(L-.1,b-t); ad(n,t,g,bus=BED,dur=d,fo=.15,fi=.12,**k); t+=max(.3,d-.12)
def pum(t,g=0,r=.8): ad('punch',t,g,pk=True,r=r); ad('golpe',t,g-1,pk=True,r=.75); ad('boom',t,g-3,pk=True,dur=.5,fo=.3)
def corte(t,g=-10,r=1.): ad('sweep',t,g,pk=True,r=r)
def entra(t,g=-9,r=1.): ad('popb_%d'%R.randint(1,3),t,g,r=r)
def pasos(a,b,p=.27,g=-13,r=1.):
    t=a; i=0
    while t<b: ad(f'paso_{i%4+1}',t,g+R.uniform(-1.5,1.5),r=r*R.uniform(.95,1.05)); t+=p; i+=1
def globos(a,b,p=.3,g=-17,r=1.3):   # corazoncitos que salen
    t=a; i=0
    while t<b: ad('popb_%d'%(i%3+1),t,g,r=r+.12*(i%4),pan=(-.4,.4)[i%2]); t+=p; i+=1
def chispas(a,b,p=.42,g=-17):
    t=a; i=0
    while t<b: ad('brillo',t,g,r=1+.12*(i%3),pan=(-.5,.5,0)[i%3]); t+=p; i+=1
def ojos(t,g=-13,r=1.3): ad('juguete_%d'%R.randint(1,3),t,g,r=r)
def fin_(t,g=0): ad('timpani',t,g-4,pk=True,dur=1.2,fo=.8); pum(t,g)
