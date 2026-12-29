import numpy as np,subprocess,wave,json,sys,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;M='/home/claude/m';V=json.load(open(sys.argv[1])); TM=V['tema']; sys.path.insert(0,M);END=V['END'];N=int(END*SR);T=0
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
C={}
def s(n):
    if n not in C:
        q=next((f'{M}/sfx/{n}.{e}' for e in('wav','ogg') if os.path.exists(f'{M}/sfx/{n}.{e}')),None)
        if not q: raise SystemExit(f'mezcla: no existe el efecto "{n}". Los que hay: papel.py efectos [palabra]')
        C[n]=rd(q); C[n]=C[n]/np.abs(C[n]).max()
    return C[n]
def rate(x,r): k=np.arange(0,len(x)-1,r); return np.stack([np.interp(k,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
def filt(x,f,t='low',o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
FX=np.zeros((N,2));MU=np.zeros((N,2));BED=np.zeros((N,2))
def ad(n,t,g=-10,r=1.,pan=0.,pk=False,dur=None,fo=.03,lp=None,hp=None,bus=None,fi=0):
    x=s(n).copy() if isinstance(n,str) else n.copy()
    if r!=1:x=rate(x,r)
    if lp:x=filt(x,lp)
    if hp:x=filt(x,hp,'high')
    if pk:t-=np.abs(x).max(1).argmax()/SR
    if dur:x=x[:int(dur*SR)]
    q=min(len(x),int(fo*SR)); x[-q:]*=np.linspace(1,0,q)[:,None]
    if fi: q=min(len(x),int(fi*SR)); x[:q]*=np.linspace(0,1,q)[:,None]
    x=x*10**(g/20)*[1-max(0,pan),1+min(0,pan)]; b=FX if bus is None else bus; i=int(t*SR)
    if i<0:x=x[-i:];i=0
    e=min(N,i+len(x)); 
    if e>i:b[i:e]+=x[:e-i]
exec(open(V['cues']).read())
import soundfile as sf,os
sys.path.insert(0,'/home/claude/mus/b'); from musica2 import armar
tm=armar(V).astype(np.float64); tm=np.vstack([tm,np.zeros((N,2))])[:N]
tt=np.arange(N)/SR
def lufs(x):
    w=wave.open(f'/tmp/u{os.getpid()}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x*.25,-1,1)*32767).astype('<i2').tobytes());w.close(); q=subprocess.run(['ffmpeg','-hide_banner','-i',f'/tmp/u{os.getpid()}.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(q.split('I:')[-1].split('LUFS')[0])+12.04
tm*=10**((-20-lufs(tm))/20)
v=rd(V['voz'])[:N]; v=np.vstack([v,np.zeros((N-len(v),2))]); v[int(V['fin']*SR):]=0; v=filt(v,75,'high')
def env(x,ms): m=np.sqrt(np.convolve(x.mean(1)**2,np.ones(int(ms*48))/int(ms*48),'same')); return m
def lento(e,at,re):   # sube rapido, baja lento
    h=240; q=e[::h]; o=np.zeros(len(q)); a_,r_=np.exp(-h/(at*SR)),np.exp(-h/(re*SR)); y=0
    for i,z in enumerate(q): y=z+(y-z)*(a_ if z>y else r_); o[i]=y
    return np.interp(np.arange(len(e)),np.arange(len(q))*h,o)
e=env(v,60); e/=np.percentile(e,92); ev=lento(np.clip(e*1.6,0,1),.03,.28); ev=np.roll(ev,-int(.04*SR))
v*=10**((-15-lufs(v))/20)
fx=FX*.64*V['fxg']*(1-.25*np.clip(e,0,1))[:,None]; q_=filt(filt(fx,600,'high'),5200); fx=fx-q_+q_*(10**(-8.5*np.clip(np.roll(lento(np.clip(e*1.8,0,1),.012,.10),-int(.025*SR)),0,1)/20))[:,None]; ef=env(fx,40); ef=lento(np.clip((ef-.035)/.12,0,1),.01,.22)
G=V.get('mus',-25.5); tm*=10**((G+20)/20)
lo=filt(tm,350,o=2); hi=filt(tm,4500,'high',o=2); me=tm-lo-hi
D=lambda x:10**(x/20)
MU=lo*D(-2.5*ev)[:,None]+me*D(-5.5*ev)[:,None]+hi*D(-4*ev)[:,None]; MU=MU*D(-5.5*ef)[:,None]
if V.get('sin'): MU=MU*0+1e-7
du=(1-.42*np.clip(ev,0,1))[:,None]; bed=BED*.95*du
if V.get('palabra',1):   # 26/12: ningun efecto tapa una palabra. Baja (max 10 dB) los efectos solo mientras dura, hasta dejar la voz 4 dB arriba en 300-4000 Hz
    _b=butter(3,[300,4000],'band',fs=SR,output='sos'); _v=sosfilt(_b,v.mean(1)); _r=sosfilt(_b,(fx+bed+MU).mean(1)); _g=np.zeros(N)
    for w in json.load(open(V['tl']))['words']:
        i,j=int(max(0,w['t']-.02)*SR),min(N,int((w['e']+.03)*SR))
        if j-i<1500: continue
        q=10*np.log10(((_v[i:j]**2).mean()+1e-12)/((_r[i:j]**2).mean()+1e-12))
        if q<4: _g[i:j]=np.minimum(_g[i:j],-min(10,(4-q)*1.15))
    _k=np.hanning(int(.05*SR)); _g=np.convolve(_g,_k/_k.sum(),'same'); fx=fx*(10**(_g/20))[:,None]
x=v+MU+fx+bed; print(TM,'voz',lufs(v),'mus',round(lufs(MU),1),'fx',lufs(fx),'amb',lufs(bed))
x*=10**((-14.2-lufs(x))/20)*.5
sf.write(V['out'],np.clip(x,-1,1),SR,subtype='PCM_24')

