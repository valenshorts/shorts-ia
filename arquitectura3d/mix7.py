import sys,json,numpy as np,soundfile as sf,librosa
sys.path.insert(0,'/home/claude/shorts-ia')
import music
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
SR=48000;d_=sys.argv[1];sys.path.insert(0,d_);import conf;src=open(d_+'/words.js').read().rstrip().rstrip(';').split(';window.');WORDS=json.loads(src[0].split('=',1)[1]);IDX=json.loads(src[1].split('=',1)[1]);IDX.append(len(WORDS));SEN=json.loads(src[2].split('=',1)[1])
S=lambda i:SEN[i][0];EN=lambda i:SEN[i][1];W=lambda i,k:WORDS[IDX[i]+k][0]
D=json.load(open(d_+'/ov.json'))['D'];N=int(D*SR);ld=lambda f:librosa.load(f,sr=SR,mono=True)[0]
v=np.zeros(N);x=ld(d_+'/voz.wav');x=sosfilt(butter(2,85,'high',fs=SR,output='sos'),x);x=x+.22*sosfilt(butter(1,4200,'high',fs=SR,output='sos'),x);e_=np.sqrt(uniform_filter1d(x**2,int(.03*SR))+1e-9);r_=np.sqrt((x**2).mean());g_=np.where(e_>r_*1.2,(e_/(r_*1.2))**-.38,1);x=x*uniform_filter1d(g_,int(.02*SR));v[:len(x)]=x;vr=np.sqrt((x**2).mean())
M,_=sf.read(d_+'/mus.wav');M=M[:N];M=M/np.sqrt((M**2).mean());env=np.sqrt(np.maximum(uniform_filter1d(v**2,int(.25*SR)),0));duck=uniform_filter1d(1-.45*np.clip(env/(vr*.7),0,1),int(.2*SR));M=M*(vr*10**(-14.5/20)*1.55*duck)[:,None];m=M.mean(1)
fx=np.zeros((N,2))
def put(f,t,db,pan=0,d=None,peak=True):
    y=ld(f'a/{f}.wav');y=(y[:int(d*SR)] if d else y[:int(3*SR)]).copy();k=int(min(.3,len(y)/SR*.3)*SR);y[-k:]*=np.linspace(1,0,k)
    if d and not peak:q=int(.05*SR);y[:q]*=np.linspace(0,1,q)
    p=int(np.argmax(abs(y))) if peak else 0;y=y/np.sqrt(np.sort(y**2)[-max(1,len(y)//3):].mean())*vr*10**(db/20);i=max(0,int(t*SR)-p);y=y[:N-i];a=(pan+1)*np.pi/4
    fx[i:i+len(y),0]+=y*np.cos(a)*1.41;fx[i:i+len(y),1]+=y*np.sin(a)*1.41
conf.SFX(put,W,S,EN);c0=EN(len(SEN)-1)-.9
for k in range(3):put('key',c0+.4+k*.95,-13,0,.45,False)
for i,t in enumerate([S(a) for a,_ in conf.CH]):put('x7',t,-17,.35*(-1)**i)
rg=np.random.default_rng(1);n_=int(.5*SR);ir=rg.normal(size=(n_,2))*np.exp(-np.arange(n_)/SR*11)[:,None];L_=N+n_;w_=np.stack([np.fft.irfft(np.fft.rfft(fx[:,c],L_)*np.fft.rfft(ir[:,c],L_),L_)[:N] for c in(0,1)],1);fx+=w_/np.sqrt((w_**2).mean())*np.sqrt((fx**2).mean())*.22;mu=M;out=v[:,None]+mu+fx;out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];pk=abs(out).max();out=np.tanh(out/pk*1.25)/np.tanh(1.25)*.89;sf.write(d_+'/mix.wav',out,SR)
db=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9);print('voz',db(v),'mus',db(m),'fx',db(fx))
