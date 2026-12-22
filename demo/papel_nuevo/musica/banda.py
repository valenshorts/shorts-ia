# Banda: arma musica con instrumentos grabados (CC0) sobre los cortes de un video. Cada escena arranca en el "uno".
from inst import *
from pedalboard import Pedalboard,Compressor,HighpassFilter,LowpassFilter,PeakFilter,HighShelfFilter,LowShelfFilter,Reverb,Chorus,Limiter,Distortion,Phaser,Delay,Gain
from scipy.signal import butter,sosfilt,lfilter
import tinysoundfont,random
VD='/home/claude/mus/virtuosity_drums/Samples'; PC=f'{R}/virtuosity_drums/Samples/perc/close'
def dB(x): return 10**(x/20)
def filt(x,f,t='low',o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0).astype(np.float32)
def kw(x):   # sonoridad K sobre lo que suena (dB)
    b0=[1.53512485958697,-2.69169618940638,1.19839281085285];a0=[1,-1.69065929318241,.73248077421585];b1=[1,-2,1];a1=[1,-1.99004745483398,.99007225036621]
    y=lfilter(b1,a1,lfilter(b0,a0,x,axis=0),axis=0); h=int(.1*SR); n=len(y)//h
    if n<4: return -70
    p=(y[:n*h]**2).reshape(n,h,2).mean(1).sum(1); p=np.convolve(p,np.ones(4)/4,'valid'); q=p[p>10**(-7)]
    if not len(q): return -70
    q=q[q>q.mean()*.1]; return -.691+10*np.log10(q.mean())
class Tono:
    """instrumento con notas: elige la grabacion mas cercana y la afina"""
    def __init__(s,pat,rx,off=0,vmap=None,afina=False,vel=None):
        s.m={}; s.vmap=vmap or {}; s.afina=afina; s.c={}; s.det={}
        for f in sorted(glob.glob(f'{R}/{pat}')):
            m=re.search(rx,os.path.basename(f))
            if m: s.m.setdefault(midi(m[1],m[2])+off,{}).setdefault(s.vmap.get(m[3],m[3]) if m.lastindex>=3 else 1,[]).append(f)
        s.ks=np.array(sorted(s.m)); assert len(s.ks),pat
    def __call__(s,m,v=.8,rr=0):
        k=int(s.ks[np.argmin(np.abs(s.ks-m)+(s.ks<m)*.01)]); L=s.m[k]; vs=sorted(L); a=vs[min(len(vs)-1,int(v*len(vs)))]; f=L[a][rr%len(L[a])]
        if f not in s.det:
            d=0
            if s.afina:
                h=f0(rd(f),25,1500); e=69+12*np.log2(max(h,1)/440)-k if np.isfinite(h) else 9; e-=12*round(e/12); d=e if abs(e)<.45 else 0
            s.det[f]=d
        q=(f,m); 
        if q not in s.c:
            r=2**((m-k-s.det[f])/12); x=rd(f); s.c[q]=x if abs(r-1)<1e-4 else soxr.resample(x,SR*r,SR).astype(np.float32)
        return s.c[q]
class GM:
    """instrumento del banco General MIDI (GeneralUser GS)"""
    sy=None
    def __init__(s,prog,bank=0):
        if GM.sy is None: GM.sy=tinysoundfont.Synth(samplerate=SR,gain=0); GM.id=GM.sy.sfload(f'{R}/GeneralUser-GS/GeneralUser-GS.sf2')
        s.p=prog;s.b=bank;s.c={}
    def nota(s,m,v,d):
        q=(m,round(v,2),round(d,3))
        if q not in s.c:
            y=GM.sy; y.program_select(0,GM.id,s.b,s.p); y.noteon(0,int(m),int(v*127)); a=np.frombuffer(y.generate(int(d*SR)),np.float32).reshape(-1,2).copy(); y.noteoff(0,int(m)); b=np.frombuffer(y.generate(int(.5*SR)),np.float32).reshape(-1,2).copy(); y.sounds_off_all() if hasattr(y,'sounds_off_all') else y.generate(SR*2); s.c[q]=np.vstack([a,b])
        return s.c[q]
def golpes(pat,rx=r'(.*)'):   # {capa:[archivos]}
    o={}
    for f in sorted(glob.glob(pat)):
        m=re.search(rx,os.path.basename(f)); o.setdefault(int(m[1]),[]).append(f)
    return o
class Bata:
    """bateria con varios microfonos mezclados"""
    MIX={'kick':{'kickmic':0,'oh':-8,'room':-14},'snare':{'snaremic':0,'oh':-3,'room':-10},'hh':{'oh':0,'mid':-6},'crash':{'oh':0,'room':-10},'ride':{'oh':0},'htom':{'oh':0,'mid':-2},'ltom':{'oh':0,'mid':-2}}
    def __init__(s,lofi=False): s.c={}; s.lofi=lofi
    def __call__(s,pz,art,v,rr):
        q=(pz,art,round(v,2),rr)
        if q in s.c: return s.c[q]
        mx={'lofi':0} if s.lofi and pz in('kick','snare','hh') else s.MIX[pz]; y=None
        for mic,g in mx.items():
            fs={}
            for f in glob.glob(f'{VD}/{mic}/{pz}/{mic}_{pz}_{art}_*.flac'):
                a=re.search(r'_vl(\d+)(?:_rr(\d+))?',f)
                if a: fs.setdefault(int(a[1]),{})[int(a[2] or 1)]=f
            vs=sorted(fs); i=v*(len(vs)-1); k=vs[int(round(i))]; r=sorted(fs[k]); f=fs[k][r[rr%len(r)]]
            x=rd(f,False)*dB(g); y=x.copy() if y is None else (y[:min(len(y),len(x))]+x[:min(len(y),len(x))])
        s.c[q]=y; return y
class Perc:
    def __init__(s,pat,rx): s.o={}
    pass
def lista(pat): return sorted(glob.glob(pat))
class Tema:
    def __init__(s,V,bpm,swing=0.,semilla=3,hum=.004):
        s.V=V; s.T=[0.]+list(V['T']); s.END=V['END']; s.N=int((s.END+1)*SR); E=s.T[1:]+[s.END]; b=60/bpm
        s.n=[int(round((e-a)/b)) for a,e in zip(s.T,E)]; s.d=[(e-a)/n for a,e,n in zip(s.T,E,s.n)]; s.sw=swing; s.r=random.Random(semilla); s.hum=hum; s.p={}; s.fr=V['frenos']; s.fin=V.get('fin_mus',s.END); s.k=0
    def t(s,e,k): # paso k (semicorcheas) de la escena e
        return s.T[e]+k*s.d[e]/4+(s.sw*s.d[e]/4 if k%2 else 0)
    def libre(s,t,pulso=False):
        if t>s.fin-.02: return False
        for a,b,m in s.fr:
            if a-.03<=t<b-.02 and not (pulso and m=='pulso'): return False
        return True
    def corte(s,t):
        c=s.fin
        for a,b,m in s.fr:
            if a>t+.02: c=min(c,a)
        return c
    def pone(s,pista,t,x,g=0,dur=None,rel=.05,pan=0,fijo=False,jit=True):
        if jit: t=max(0,t+s.r.gauss(0,s.hum))
        if dur is not None:
            if not fijo: dur=min(dur,max(.03,s.corte(t)-t))
            n=int((dur+rel)*SR); x=x[:n].copy(); q=min(len(x),int(rel*SR)); 
            if len(x)>=n-2: x[-q:]*=(np.linspace(1,0,q)**1.6)[:,None]
        b=s.p.setdefault(pista,np.zeros((s.N,2),np.float32)); i=int(t*SR); e=min(s.N,i+len(x))
        if e>i: b[i:e]+=x[:e-i]*dB(g)*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
    def capa(s,e,c): return c in s.V['capas'][e]
def cadena(x,*fx): return Pedalboard(list(fx))(x.T.astype(np.float32),SR).T
def satura(x,g=6,m=1.): y=np.tanh(x*dB(g))/np.tanh(dB(g)*.5)*.5; return x*(1-m)+y*m
def sala(x,seg=.7,wet=.12,size=.35,damp=.6): return x+cadena(x,HighpassFilter(250),LowpassFilter(6500),Reverb(room_size=size,damping=damp,wet_level=wet,dry_level=0,width=1))
def nivel(x,obj): l=kw(x); return x*dB(obj-l) if l>-60 else x
