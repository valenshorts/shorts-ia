import sys,re,base64,io,json,numpy as np,soundfile as sf,librosa,subprocess,os
SR=48000;d=sys.argv[1];sys.path.insert(0,d);import conf;Q=conf.MUS;src=open(d+'/words.js').read().rstrip().rstrip(';').split(';window.');SEN=json.loads(src[2].split('=',1)[1]);D=json.load(open(d+'/ov.json'))['D'];N=int((D+3)*SR)
B={};C={}
def inst(n):
    if n not in B: B[n]=dict(re.findall(r'"([A-G]b?\d)": "data:audio/mp3;base64,([^"]+)"',open(f'sf/{n}.js').read()))
    return B[n]
NM=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
def smp(n,m):
    k=(n,m)
    if k not in C:
        y,_=librosa.load(io.BytesIO(base64.b64decode(inst(n)[NM[m%12]+str(m//12-1)])),sr=SR,mono=True);i=np.argmax(np.abs(y)>.01*np.abs(y).max());C[k]=y[max(0,i-60):]/max(1e-6,np.abs(y).max())
    return C[k]
buf=np.zeros((N,2));rev=np.zeros(N);rg=np.random.default_rng(Q['seed'])
def nota(n,m,t,v,pan=0,l=None,r=.25):
    y=smp(n,m+Q['tr'])*v
    if l: k=int(l*SR);y=y[:k+3000].copy();f=min(3000,len(y));y[-f:]*=np.linspace(1,0,f)
    i=int(max(0,t+rg.normal(0,.004))*SR);y=y[:N-i];a=(pan+1)*np.pi/4;buf[i:i+len(y),0]+=y*np.cos(a)*1.41;buf[i:i+len(y),1]+=y*np.sin(a)*1.41;rev[i:i+len(y)]+=y*r
def shk(t,v,hp=6000):
    n=int(.06*SR);y=rg.normal(size=n)*np.exp(-np.arange(n)/SR*70);y=np.diff(y,prepend=0)*v;i=int(t*SR);buf[i:i+n]+=y[:max(0,N-i),None]*np.array([.8,1])
def kick(t,v):
    n=int(.28*SR);x=np.arange(n)/SR;y=np.sin(2*np.pi*(48*x+34*(1-np.exp(-x*32))/32*1.4))*np.exp(-x*13)*v;i=int(t*SR);y=y[:N-i];buf[i:i+n]+=y[:,None]
bt=60/Q['bpm'];ER=Q['ER'];S=[a for a,b in SEN]
def st(t):
    i=max([k for k in range(len(S)) if S[k]-.15<=t],default=0);return i
MA=[[48,52,55,59],[47,50,55,62],[45,52,57,60],[41,48,57,60]];MI=[[45,52,57,60],[41,48,53,57],[38,45,53,57],[40,47,52,56]]
MEL=[[(0,79),(1.5,76),(2,72),(3,74)],[(0,74),(1,71),(2.5,67)],[(0,72),(1.5,76),(2,81),(3,79)],[(0,77),(1,76),(2,72),(3.5,74)]]
nb=int((D-.2)/bt)
for q in range(nb):
    t=q*bt;i=st(t);bar=(q//4)%4;b=q%4;er=i in ER;ch=(MI if er else MA)[bar];fin=i>=Q['fin'];br=i==Q['br'];intro=i<=Q['intro']
    if br:
        nota('celesta',ch[(q*2)%4]+24,t,.22,.3,r=.6);nota('celesta',ch[(q*2+1)%4]+24,t+bt/2,.16,-.3,r=.6)
        if b==0:
            for m in ch[1:]: nota('string_ensemble_1',m+12,t,.09,0,bt*4,.5)
        continue
    if er:
        nota('pizzicato_strings',ch[0]+12,t,.5 if b in(0,2) else .22,-.2,r=.35)
        if b in(1,3): nota('pizzicato_strings',ch[2]+12,t+bt/2,.28,.3,r=.35)
        if b==0:
            for m in ch[1:3]: nota('acoustic_grand_piano',m,t,.14,.1,bt*3,.4)
        shk(t+bt/2,.05)
    else:
        ar=[0,2,1,3];nota('pizzicato_strings',ch[ar[b]]+12,t,.46,-.35,r=.3);nota('pizzicato_strings',ch[ar[(b+2)%4]]+24,t+bt/2,.3,.35,r=.3)
        if b in(0,2) : nota('acoustic_bass',ch[0]-12 if ch[0]>=43 else ch[0],t,.62,0,bt*1.7,.05)
        if not intro:
            if b==0 or (b==2 and bar%2): 
                for m in ch[1:]: nota('acoustic_grand_piano',m+(12 if m<55 else 0),t,.17,.15,bt*1.8,.3)
            if b in(0,2): kick(t,.42 if b==0 else .3)
            for h in(0,.5): shk(t+h*bt,.10 if h else .05)
            shk(t+.75*bt,.04)
            if fin or (q//16)%2==0:
                for o,m in MEL[bar]:
                    if int(o)==b: nota('marimba',m,t+(o-b)*bt,.42 if fin else .3,.2,r=.4)
        if fin and b==0:
            for m in ch[1:]: nota('string_ensemble_1',m+12,t,.12,0,bt*4,.4)
t=nb*bt
for m in(36,48,55,60,64,72): nota('acoustic_grand_piano' if m<60 else 'marimba',m,t-bt*.0,.4,0,r=.6)
n=int(1.5*SR);ir=rg.normal(size=(n,2))*np.exp(-np.arange(n)/SR*4.6)[:,None];from_=np.fft
L=N+n;W=np.stack([np.fft.irfft(np.fft.rfft(rev,L)*np.fft.rfft(ir[:,c],L),L)[:N] for c in(0,1)],1);buf+=W/np.sqrt((W**2).mean())*np.sqrt((buf**2).mean())*.28
sf.write(d+'/mus.wav',buf/np.abs(buf).max()*.9,SR);print('musica',np.sqrt((buf**2).mean()))
