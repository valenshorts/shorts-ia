import numpy as np,subprocess,json,os,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;M='/home/claude/m';J=json.load(open(M+'/tortuga/datos.json'));END=J['END'];N=int(END*SR);S={s['k']:s for s in J['shots']};KS=[s['k'] for s in J['shots']]
f32=np.float32; rng=np.random.default_rng(7)
def at(k,p=None,n=1,d=0.):
    s=S[k]
    if p is None: return s['a']+d
    h=[w for w in s['w'] if w['n']==p]; h=h if len(h)>=n else [w for w in s['w'] if w['n'].startswith(p)]
    assert len(h)>=n,(k,p,n); return s['a']+h[n-1]['t']+d
fin=lambda k:S[k]['a']+S[k]['d']
def rd(p,ss=0,t=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,f32).reshape(-1,2)
def filt(x,f,t='low',o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0).astype(f32)
def D(x): return 10**(np.asarray(x)/20)
def lufs(x):
    p=f'/tmp/u{os.getpid()}.wav'; sf.write(p,np.clip(x*.25,-1,1),SR,subtype='PCM_16'); q=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(q.split('I:')[-1].split('LUFS')[0])+12.04
C={}
def s(n):
    if n not in C:
        if n=='gaviota': C[n]=gav()
        elif n=='ring': C[n]=ring()
        elif n=='glitch': C[n]=glitch()
        else: x=rd(f'{M}/sfx/{n}.wav'); C[n]=x/np.abs(x).max()
    return C[n]
def gav(d=1.25):   # grito de gaviota: tono con armonicos que sube y cae, aspero, repetido y cada vez mas corto
    o=np.zeros((int(d*SR),2),f32)
    for t0,l,f,g in((0,.42,1.0,1),(.40,.30,1.06,.95),(.68,.24,1.03,.85),(.90,.20,.98,.6)):
        n=int(l*SR);u=np.linspace(0,1,n); f0=f*(780+620*np.sin(np.pi*np.clip(u*1.25,0,1))**.7-240*u); f0*=1+.012*np.sin(2*np.pi*31*u*l); ph=2*np.pi*np.cumsum(f0)/SR
        y=sum(a*np.sin(k*ph+.3*k) for k,a in enumerate((.55,1,.75,.5,.28,.16,.08),1)); y=np.tanh(1.5*y*(1+.55*np.sin(2*np.pi*78*u*l))); y+=.25*filt(rng.standard_normal(n)[:,None],[1500,5200],'band')[:,0]
        e=np.clip(u/.06,0,1)*np.clip((1-u)/.35,0,1)**.8; i=int(t0*SR); m=min(n,len(o)-i); o[i:i+m]+=(y*e*g)[:m,None].astype(f32)
    o=filt(o,650,'high'); return o/np.abs(o).max()
def ring():
    t=np.arange(int(1.9*SR))/SR; y=np.zeros(len(t))
    for i,(f,a) in enumerate(((988,0),(1319,.13),(1661,.26),(1319,.39),(988,.8),(1319,.93),(1661,1.06),(1319,1.19))): u=np.clip(t-a,0,None); y+=(t>=a)*(np.sin(2*np.pi*f*u)+.3*np.sin(4*np.pi*f*u))*np.exp(-u*9)
    return np.repeat((y/np.abs(y).max())[:,None],2,1).astype(f32)
def glitch():
    n=int(.7*SR);o=np.zeros(n)
    for i in range(22): a=int(rng.random()*n*.92); l=int(rng.uniform(.01,.04)*SR); f=rng.choice([180,340,720,1300,2400]); u=np.arange(l)/SR; o[a:a+l]+=(np.sign(np.sin(2*np.pi*f*u))*.6)[:len(o[a:a+l])]
    return np.repeat(filt(o[:,None],5200),2,1)/1.2
REF=sf.read(M+'/tortuga/ref_mus.wav',dtype='float32')[0].mean(1); FX=np.zeros((N,2),f32);BED=np.zeros((N,2),f32);LOG=[]
def ad(n,t,g=-10,r=1.,pan=0.,pk=False,dur=None,fo=.03,lp=None,hp=None,bus=None,fi=0):
    x=s(n).copy(); 
    if r!=1:k=np.arange(0,len(x)-1,r);x=np.stack([np.interp(k,np.arange(len(x)),x[:,c]) for c in(0,1)],1).astype(f32)
    if lp:x=filt(x,lp)
    if hp:x=filt(x,hp,'high')
    if pk:t-=np.abs(x).max(1).argmax()/SR
    if dur:
        while bus is not None and len(x)<dur*SR: h=int(min(.4*SR,len(x)/3)); w=np.linspace(0,1,h)[:,None]; x=np.vstack([x[:-h],x[-h:]*(1-w)+x[:h]*w,x[h:]]).astype(f32)
        x=x[:int(dur*SR)]
    q=min(len(x),int(fo*SR)); x[-q:]*=np.linspace(1,0,q)[:,None]
    if fi:q=min(len(x),int(fi*SR)); x[:q]*=np.linspace(0,1,q)[:,None]
    if bus is None:   # cada efecto queda parejo sobre la musica de ese momento
        m_=x.mean(1); h=int(.05*SR); c=np.concatenate([[0],np.cumsum(m_.astype(np.float64)**2)]); lv=10*np.log10(((c[h:]-c[:-h]).max() if len(c)>h else c[-1])/h+1e-9)+g-3.9; i0=max(0,int((t-.3)*SR)); z=REF[i0:int((t+.5)*SR)]; mr=max(-36,20*np.log10(np.sqrt(np.mean(z**2))+1e-6)); tg=np.clip(6.5+.45*(g+11),2.5,10.5); lv2=min(mr+tg,-15.5+.3*(g+8)); g=g+np.clip(lv2-lv,-10,24)
    x=x*f32(10**(g/20))*np.array([1-max(0,pan),1+min(0,pan)],f32); x=(.7*np.tanh(x/.7)).astype(f32) if bus is None else x; b=FX if bus is None else bus; i=int(t*SR)
    if i<0:x=x[-i:];i=0
    e=min(N,i+len(x))
    if e>i:b[i:e]+=x[:e-i]
    if bus is None: LOG.append((round(t,2),n))
def amb(n,a,b,g,**k): ad(n,a-.15,g,dur=b-a+.3,fi=.25,fo=.3,bus=BED,**k)
exec(open(M+'/tortuga/efectos.py').read())
# ---- musica: temas CC0, cada acto con su tema; frena solo en los golpes
TM='/home/claude/mus/cc0/'; T=dict(funk=('t/a0335d3eb2',99.0,0.),hiphop=('t/9c449c520c',88.0,.006),swing=('t/36e6e2d26b',95.0,.034),soul=('t/15c955cbb7',90.0,.093),cumbia=('t/8c1a16c34d',123.0,0.),piano=('m/a361f3ebb0',0,0))
MU=np.zeros((N,2),f32); ir=rng.standard_normal((int(1.3*SR),2))*np.exp(-np.arange(int(1.3*SR))/(.26*SR))[:,None]; ir=filt(filt(ir,250,'high'),5500); ir/=np.sqrt((ir**2).sum(0))
for (n,a,b,bar,g,lp) in MUS:
    f,bpm,t0=T[n]; ss=bar if n=='piano' else t0+(bar-1)*4*60/bpm; L=b-a; x=rd(TM+f+'.mp3',ss,L+.3).copy(); L=min(L,len(x)/SR-.05); x*=f32(D(-20-lufs(x[:int(L*SR)])+g))
    if lp: x=filt(filt(x,lp),lp)*f32(1.5)
    m=int(L*SR); y=np.zeros((m+int(1.4*SR),2),f32); y[:m]=x[:m]; q=int(.05*SR); y[m-q:m]*=np.linspace(1,0,q)[:,None]; q=int((1.2 if n=='piano' else .01)*SR); y[:q]*=np.linspace(0,1,q)[:,None]
    z=x[max(0,m-int(.35*SR)):m]; c=np.stack([fftconvolve(z[:,k],ir[:,k]) for k in(0,1)],1)*D(-9); p=m-len(z); c[:int(.3*SR)]*=np.linspace(0,1,int(.3*SR))[:,None]**2; e=min(len(y),p+len(c)); y[p:e]+=c[:e-p].astype(f32)
    i=int(a*SR); e=min(N,i+len(y)); MU[i:e]+=y[:e-i]
v=rd(M+'/tortuga/voz_final.wav')[:N]; v=np.vstack([v,np.zeros((N-len(v),2),f32)]); v=filt(v,75,'high')
def env(x,ms): 
    c=np.concatenate([[0],np.cumsum(x.mean(1).astype(np.float64)**2)]); h=int(ms*24); i=np.arange(len(x)); return np.sqrt(np.maximum(0,(c[np.minimum(len(x),i+h)]-c[np.maximum(0,i-h)])/(2*h))).astype(f32)
def lento(e,at_,re):
    h=240;q=e[::h];o=np.zeros(len(q));a_,r_=np.exp(-h/(at_*SR)),np.exp(-h/(re*SR));y=0
    for i,z in enumerate(q): y=z+(y-z)*(a_ if z>y else r_);o[i]=y
    return np.interp(np.arange(len(e)),np.arange(len(q))*h,o).astype(f32)
e=env(v,60); e/=np.percentile(e[e>1e-4],88); ev=np.roll(lento(np.clip(e*1.6,0,1),.03,.28),-int(.04*SR)); v*=f32(D(-15-lufs(v)))
fx=FX*.64*(1-.25*np.clip(e,0,1))[:,None]; q_=filt(filt(fx,600,'high'),5200); fx=fx-q_+q_*D(-8*np.clip(np.roll(lento(np.clip(e*1.8,0,1),.012,.10),-int(.025*SR)),0,1))[:,None].astype(f32)
# el grito de la gaviota tapa la palabra: va arriba de todo, sin agacharse
FG=np.zeros((N,2),f32); g_=s('gaviota')
for a,b in J['tapa']:
    L=b-a+.05; x=g_[:int(max(.36,min(L,1.25))*SR)].copy(); q=int(.06*SR); x[-q:]*=np.linspace(1,0,q)[:,None]; i=int((a-.05)*SR); FG[i:i+len(x)]+=x*f32(D(-10.5))
ef=lento(np.clip((env(fx+FG,40)-.035)/.12,0,1),.01,.22)
lo=filt(MU,350);hi=filt(MU,4500,'high');me=MU-lo-hi; G=.5
MU=(lo*D(-2.5*ev)[:,None]+me*D(-5.5*ev)[:,None]+hi*D(-4*ev)[:,None])*D(-4.5*ef+G)[:,None]
bed=BED*2.1*(1-.42*np.clip(ev,0,1))[:,None]
x=(v+MU+fx+FG+bed).astype(f32); print('voz',lufs(v),'mus',round(lufs(MU),1),'fx',round(lufs(fx),1),'amb',round(lufs(bed),1),'efectos',len(LOG))
x*=f32(D(-14.2-lufs(x)))
# limitador suave (pico -1.3)
p=np.abs(x).max(1); lim=D(-3.0); g=np.minimum(1,lim/np.maximum(p,1e-6)); from scipy.ndimage import minimum_filter1d,uniform_filter1d
g=uniform_filter1d(minimum_filter1d(g,481),481); x*=g[:,None].astype(f32); print('limita max',round(20*np.log10(g.min()),1),'dB; mas de 1 dB en',round(100*(g<.89).mean(),2),'%')
sf.write(M+'/tortuga/mezcla.wav',x,SR,subtype='PCM_24'); sf.write(M+'/tortuga/m_mus.wav',MU,SR); sf.write(M+'/tortuga/m_fx.wav',fx+FG,SR)
json.dump(sorted(LOG),open(M+'/tortuga/efectos_log.json','w'))
