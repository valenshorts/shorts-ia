from montar import *
from planes import PING,MANT
M='/home/claude/mus/cc0/t/'
TEMAS=dict(
 funk=dict(f=M+'a0335d3eb2.mp3',bpm=99.0,t0=0.0,nombre='Make Funk',autor='HoliznaCC0',ini=5*4,tonica=9,menor=1),        # arranca en el compas 6
 hiphop=dict(f=M+'9c449c520c.mp3',bpm=88.0,t0=.006,nombre="High on Loungin'",autor='Wax Lyricist',ini=16*4,tonica=8,menor=0),
 swing=dict(f=M+'36e6e2d26b.mp3',bpm=95.0,t0=.034,nombre="Swingin' Richards",autor='HoliznaCC0',ini=9*4,tonica=7,menor=1),
 soul=dict(f=M+'15c955cbb7.mp3',bpm=90.0,t0=.093,nombre="I Guess What I'm Trying to Say",autor='FreePD',ini=24*4,tonica=11,menor=0),
)
# tramos con musica: (desde, hasta, arranque libre). La musica frena solo en los golpes grandes
TRAMOS=dict(ping=[(0,10.80,1),(12.92,27.72,0),(34.88,37.36,1)],mant=[(0,3.34,1),(4.28,12.22,0),(14.84,18.52,0),(20.32,28.26,0),(30.49,38.26,0)])
# compas de cada tema donde arranca cada tramo (la banda llena en el gancho y la fiesta; la parte vacia cuando algo se esconde)
COMP=dict(funk=dict(ping=[10,28,32],mant=[10,11,18,26,30],rem=10),swing=dict(ping=[9,14,29],mant=[9,10,22,26,29],rem=9),hiphop=dict(ping=[17,21,28],mant=[17,18,9,21,25],rem=17),soul=dict(ping=[25,19,29],mant=[25,26,9,29,33],rem=25))
REM=dict(ping=38.10,mant=40.98)
_x={}
def tema(n):
    if n not in _x: x=leer(TEMAS[n]['f']); _x[n]=emparejar(x)
    return _x[n]
def emparejar(x):   # lleva el color de cada tema a un mismo equilibrio (que se escuche en el parlante del celu y deje lugar a la voz)
    F=np.array([50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000]); O=np.array([-2,0,0,0,-1,-2,-3,-4,-5,-6,-7,-8,-9,-10,-11,-12.5,-14,-15,-15.5,-15.5,-15.5,-16,-17,-18.5,-21,-27.])
    m=x.mean(1); n=16384; w=np.hanning(n); P=np.mean([np.abs(np.fft.rfft(m[i:i+n]*w))**2 for i in range(0,len(m)-n,n*2)],0); q=np.fft.rfftfreq(n,1/SR); v=np.array([10*np.log10(P[(q>=c/1.122)&(q<c*1.122)].sum()+1e-12) for c in F]); k=slice(6,18); d=O-(v-v[k].mean()+O[k].mean()); d=np.convolve(np.pad(d,2,'edge'),[.1,.2,.4,.2,.1],'valid'); d=np.clip(d*.75,-9,7)
    H=np.interp(np.log(np.maximum(q,20)),np.log(F),d); h=np.fft.irfft(10**(H/20)); h=np.roll(h,n//2)*np.hanning(n); from scipy.signal import fftconvolve; y=np.stack([fftconvolve(x[:,c],h,'same') for c in(0,1)],1).astype(np.float32); print('   ecualizacion',' '.join(f'{int(f)}:{g:+.0f}' for f,g in zip(F,d) if f in(63,125,250,500,1000,2000,4000,8000,12500))); return y
def resolver(a,b,libre,P):   # cuantos pulsos entran, estirando lo minimo; la frenada cae en un pulso fuerte
    best=None
    for db in np.arange(-.24,.06,.02):
        L=b+db-a
        for n in range(1,80):
            for pre in ((0,.5,1,2) if libre else (0,)):
                N=n+(pre if pre==.5 else 0); s=L/(N*P); c=abs(s-1)*100+(0 if n%4==0 else .35 if n%2==0 else 1.0)+abs(db)*3+(.3 if pre else 0)
                if abs(s-1)<.05 and (best is None or c<best[0]): best=(c,N,pre,s,b+db)
    if best is None:   # tramo muy corto: puede frenar en el contratiempo
        for db in np.arange(-.24,.06,.02):
            for n in np.arange(.5,40,.5):
                s=(b+db-a)/(n*P); c=abs(s-1)*100+abs(db)*3
                if best is None or c<best[0]: best=(c,n,0,s,b+db)
    return best
def tramo(x,T,beat0,N,s,cola=.16):   # saca N pulsos desde beat0, estirados s, y deja sonar el golpe final
    P=60/T['bpm']; a=T['t0']+beat0*P; i=int(max(0,a-.012)*SR); y=x[i:int((a+N*P+.75)*SR)]
    if abs(s-1)>.0015: y=time_stretch(y.T.copy(),SR,1/s,0,high_quality=True,transient_mode='crisp',transient_detector='compound').T
    n=int((N*P*s+.012*s)*SR); c=int(cola*SR); y=y[:n+c+int(.02*SR)].copy(); y[:240]*=np.linspace(0,1,240)[:,None]; e=np.ones(len(y)); e[n+int(.03*SR):]=np.exp(-np.arange(len(y)-n-int(.03*SR))/(.045*SR)); return (y*e[:,None]).astype(np.float32),n
def sala_cola(y,n,niv=-7):   # al frenar queda el ambiente de la sala, no un corte seco
    s=y[max(0,n-int(.35*SR)):].copy(); s[:int(.05*SR)]*=np.linspace(0,1,int(.05*SR))[:,None]; s=np.vstack([s,np.zeros((int(1.3*SR),2),np.float32)]); r=cad(s,HighpassFilter(220),LowpassFilter(6000),Reverb(room_size=.55,damping=.55,wet_level=1,dry_level=0,width=1)); r[:int(.30*SR)]*=np.linspace(0,1,int(.30*SR))[:,None]**2; return r*10**(niv/20),max(0,n-int(.35*SR))
def armar(v,n,verbo=True):
    V=dict(ping=PING,mant=MANT)[v]; T=TEMAS[n]; x=tema(n); P=60/T['bpm']; N=int((V['END']+1.5)*SR); o=np.zeros((N,2),np.float32); inf=[]
    def pon(y,t):
        i=int(t*SR); 
        if i<0: y=y[-i:]; i=0
        e=min(N,i+len(y)); o[i:e]+=y[:e-i]
    for (a,b,l),cp in zip(TRAMOS[v],COMP[n][v]):
        c,K,pre,s,bb=resolver(a,b,l,P); ini=(cp-1)*4-pre; y,m=tramo(x,T,ini,K,s); pon(y,a-.012); r,d=sala_cola(y,m); pon(r,a-.012+d/SR); inf.append(f'{a:.2f}-{bb:.2f}: {K} pulsos x{s:.3f}'+(f' (levare {pre})' if pre else ''))
    # remate: dos golpes del tema con la sala abierta
    d=P/2 if P<.75 else P/4
    for k,(dt,g,co) in enumerate(((0,.85,.10),(d,1,.42))):
        y,m=tramo(x,T,(COMP[n]['rem']-1)*4+(0 if k else 2),.02,1,co); y=y*g; pon(y,REM[v]+dt); r,q=sala_cola(np.vstack([y,np.zeros((4800,2),np.float32)]),int(.35*SR),-4 if k else -9); pon(r,REM[v]+dt)
    for a,b,f0_,f1_ in V['filtro']:
        tt=np.arange(N)/SR; w=(np.clip((tt-a)/.10,0,1)*np.clip((b-tt)/.30,0,1))[:,None].astype(np.float32); lo=filt(filt(o,f0_),f0_); hi=filt(filt(o,f1_),f1_); q=np.clip((tt-a)/(b-a),0,1)[:,None].astype(np.float32)**1.5; o=o*(1-w)+(lo*(1-q)+hi*q)*1.35*w
    if verbo: print(v,n,' | '.join(inf))
    return o[:int(V['END']*SR)]
if __name__=='__main__':
    for v in sys.argv[1].split(','):
        for n in sys.argv[2].split(','): sf.write(f'out/r_{v}_{n}.wav',np.clip(armar(v,n)*.5,-1,1),SR,subtype='PCM_24')
