import numpy as np,subprocess,wave,json,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;M='/home/claude/m';V=json.load(open(sys.argv[1])); TM=sys.argv[2]; V['out']=sys.argv[3];END=V['END'];N=int(END*SR);T=V['T']
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
C={}
def s(n):
    if n not in C: C[n]=rd(f'{M}/sfx/{n}.wav'); C[n]=C[n]/np.abs(C[n]).max()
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
src=open(V['cues']).read()
if 'pinguino' in V['voz']: src='\n'.join(l.replace("ad('organo',31.0,-10,dur=2.2,fo=.8); ad('organo',31.5,-13,r=1.26,dur=1.7,fo=.6); ",'') for l in src.split('\n'))
exec(src)

# ---- musica: tema grabado (CC0) editado a los cortes; en el casamiento toca el organo
sys.path.insert(0,'/home/claude/mus/b'); import soundfile as sf, os
os.chdir('/home/claude/mus/b'); vn='ping' if 'pinguino' in V['voz'] else 'mant'
tm=sf.read(f'out/r_{vn}_{TM}.wav',always_2d=True)[0][:N]; tm=np.vstack([tm,np.zeros((N-len(tm),2))])
tt=np.arange(N)/SR
def lufs(x):
    w=wave.open(f'/tmp/u{os.getpid()}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x*.25,-1,1)*32767).astype('<i2').tobytes());w.close(); q=subprocess.run(['ffmpeg','-hide_banner','-i',f'/tmp/u{os.getpid()}.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(q.split('I:')[-1].split('LUFS')[0])+12.04
tm*=10**((-20-lufs(tm))/20)
if vn=='ping':
    og=sf.read(f'out/boda_{TM}.wav',always_2d=True)[0]; og=og*10**((-21.5-lufs(og[:int(3.7*SR)]))/20); i=int(29.10*SR); og=og[:N-i]; k=np.ones(len(og)); c=int((33.80-29.10)*SR); k[c:]=np.exp(-np.arange(len(og)-c)/(.05*SR)); tm[i:i+len(og)]+=og*k[:,None]
v=rd(V['voz'])[:N]; v=np.vstack([v,np.zeros((N-len(v),2))]); v[int(V['fin']*SR):]=0; v=filt(v,75,'high')
def env(x,ms): m=np.sqrt(np.convolve(x.mean(1)**2,np.ones(int(ms*48))/int(ms*48),'same')); return m
def lento(e,at,re):   # sube rapido, baja lento
    h=240; q=e[::h]; o=np.zeros(len(q)); a_,r_=np.exp(-h/(at*SR)),np.exp(-h/(re*SR)); y=0
    for i,z in enumerate(q): y=z+(y-z)*(a_ if z>y else r_); o[i]=y
    return np.interp(np.arange(len(e)),np.arange(len(q))*h,o)
e=env(v,60); e/=np.percentile(e,92); ev=lento(np.clip(e*1.6,0,1),.03,.28); ev=np.roll(ev,-int(.04*SR))
v*=10**((-15-lufs(v))/20)
fx=FX*.64*V['fxg']*(1-.25*np.clip(e,0,1))[:,None]; fx=fx*10**(np.interp(tt,[39.46,39.54,40.24,40.33],[0,-4.5,-4.5,0])/20)[:,None] if vn=='mant' else fx; q_=filt(filt(fx,600,'high'),5200); fx=fx-q_+q_*(10**(-8.5*np.clip(np.roll(lento(np.clip(e*1.8,0,1),.012,.10),-int(.025*SR)),0,1)/20))[:,None]; ef=env(fx,40); ef=lento(np.clip((ef-.035)/.12,0,1),.01,.22)
G=V.get('mus',-25.5); tm*=10**((G+20)/20)
lo=filt(tm,350,o=2); hi=filt(tm,4500,'high',o=2); me=tm-lo-hi
D=lambda x:10**(x/20)
MU=lo*D(-2.5*ev)[:,None]+me*D(-5.5*ev)[:,None]+hi*D(-4*ev)[:,None]; MU=MU*D(-5.5*ef)[:,None]
du=(1-.42*np.clip(ev,0,1))[:,None]; bed=BED*.95*du
x=v+MU+fx+bed; print(TM,'voz',lufs(v),'mus',round(lufs(MU),1),'fx',lufs(fx),'amb',lufs(bed))
x*=10**((-14.2-lufs(x))/20)*.5
sf.write(V['out'],np.clip(x,-1,1),SR,subtype='PCM_24')
sf.write(V['out'].replace('.wav','_mus.wav'),MU,SR); sf.write(V['out'].replace('.wav','_voz.wav'),v,SR)
