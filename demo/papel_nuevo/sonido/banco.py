# banco.py: arma sfx/ SIN earshot. Reusa los efectos ya fabricados en demo/manual/*/sfx y sintetiza (numpy) golpes, whooshes, pops, timbal y tribuna.
import glob,os,numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,resample_poly
R=sys.argv[1] if len(sys.argv)>1 else '/home/claude/shorts-ia'; O='/home/claude/m/sfx/'; SR=48000; rg=np.random.default_rng(7); B={}
for p in sorted(glob.glob(R+'/demo/manual/*/sfx/*.wav')):
    n=os.path.basename(p)[:-4]
    if n in B: continue
    x,sr=sf.read(p,always_2d=True); x=x.mean(1)
    if sr!=SR: x=resample_poly(x,SR,sr)
    B[n]=x
w=lambda n,x:sf.write(O+n+'.wav',(x/np.abs(x).max()*.95).astype(np.float32),SR)
for n,x in B.items(): w(n,x)
F=lambda x,f,t='low',o=2:sosfilt(butter(o,f,t,fs=SR,output='sos'),x)
def barr(d,f0,f1,pk,q=.7,col=1):  # ruido con filtro que se mueve (whoosh)
    n=int(d*SR); x=rg.standard_normal(n); t=np.arange(n)/n; e=np.where(t<pk,(t/pk)**2.2,np.exp(-(t-pk)/(1-pk)*4.5)); y=np.zeros(n); lp=bp=0.; f=np.where(t<pk,f0*(f1/f0)**(t/pk),f1*(f0/f1)**((t-pk)/(1-pk)*.8)); g=2*np.sin(np.pi*np.minimum(f,7000)/SR)
    for i in range(n): lp+=g[i]*bp; hp=x[i]-lp-q*bp; bp+=g[i]*hp; y[i]=bp
    return y*e
def tono(d,f0,f1,k,dec): n=int(d*SR); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t*k); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*dec)
nz=lambda d,dec,f,t='low':F(rg.standard_normal(int(d*SR)),f,t)*np.exp(-np.arange(int(d*SR))/SR*dec)
def mz(*a): n=max(map(len,a)); o=np.zeros(n); [o.__iadd__(np.pad(x,(0,n-len(x)))) for x in a]; return o
w('whoosh',barr(.42,350,2600,.62)); w('sweep',barr(.5,500,3600,.6,.9)); w('profundo',mz(barr(.9,90,520,.6,.6),.25*barr(.9,300,1200,.6)))
w('punch',mz(tono(.35,190,62,38,13),.35*nz(.12,60,2600))); w('boom',np.tanh(1.6*mz(tono(1.2,120,38,14,4.2),.4*nz(.7,9,420)))); w('timpani',mz(tono(1.6,104,98,20,2.6),.5*tono(1.6,156,147,20,3.6),.3*tono(1.6,205,196,20,5),.2*nz(.08,60,1800)))
for i,f in enumerate((430,560,720)): w(f'popb_{i+1}',mz(tono(.13,f,f*2.1,-9 if 0 else 0,28)*0+np.sin(2*np.pi*np.cumsum(np.linspace(f,f*2.3,int(.13*SR)))/SR)*np.exp(-np.arange(int(.13*SR))/SR*30),.12*nz(.02,200,3000)))
p=B['pasitos']; e=np.sqrt(np.convolve(p**2,np.ones(480)/480,'same')); c=[]; i=0
while i<len(p)-4000 and len(c)<4:
    if e[i]>e.max()*.35: c.append(p[max(0,i-300):i+7000]*np.linspace(1,0,len(p[max(0,i-300):i+7000]))); i+=9000
    i+=100
for j in range(4): w(f'paso_{j+1}',c[j%len(c)])
for i,(a,b) in enumerate(((900,1500),(1100,700),(800,1900))): w(f'juguete_{i+1}',np.sin(2*np.pi*np.cumsum(np.linspace(a,b,int(.14*SR)))/SR+.6*np.sin(2*np.pi*np.arange(int(.14*SR))/SR*90))*np.hanning(int(.14*SR)))
br=sum(a*np.sin(2*np.pi*f*np.arange(int(.7*SR))/SR)*np.exp(-np.arange(int(.7*SR))/SR*(5+i*2)) for i,(f,a) in enumerate(((2093,1),(3136,.6),(4186,.4),(6272,.25)))); w('brillo',br)
# tribuna: muchas voces de los gritos/risas ya hechos, corridas y a distinto tono, + ruido con formantes
def tribu(d,n=46):
    N=int(d*SR); o=np.zeros(N+SR*4); S=[B['grito'],B['aww'],B['risa']]
    for _ in range(n):
        x=S[rg.integers(3)]; r=rg.uniform(.5,1.05); y=np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x); y=F(y,rg.uniform(1200,3400)); i=int(rg.uniform(0,d)*SR); y=y[:len(o)-i]; o[i:i+len(y)]+=y/np.abs(y).max()*rg.uniform(.3,1)
    q=rg.standard_normal(len(o)); q=F(F(q,[480,1100],'band'),2600)+.5*F(q,[1200,2300],'band'); q*=1+.25*np.sin(np.arange(len(o))/SR*2*np.pi*.9); o=o/np.abs(o).max()+.9*q/np.abs(q).max(); o=o[:N]; k=int(.12*SR); o[:k]*=np.linspace(0,1,k); o[-k*3:]*=np.linspace(1,0,k*3); return o
w('tribuna',tribu(3.2)); w('clinkv',sum(a*np.sin(2*np.pi*f*np.arange(int(.5*SR))/SR)*np.exp(-np.arange(int(.5*SR))/SR*(11+i*5)) for i,(f,a) in enumerate(((2750,1),(5480,.5),(7300,.3)))))
w('notif',mz(tono(.5,1318,1318,1,9),np.pad(tono(.5,1760,1760,1,9),(int(.11*SR),0)))); w('papel',np.concatenate([nz(.05,60,1500,'high')*rg.uniform(.4,1) for _ in range(9)])); w('baja',np.sin(2*np.pi*np.cumsum(np.linspace(620,180,int(.55*SR)))/SR)*np.linspace(1,0,int(.55*SR))+.3*np.sin(4*np.pi*np.cumsum(np.linspace(620,180,int(.55*SR)))/SR)*np.linspace(1,0,int(.55*SR)))
print(len(os.listdir(O)),sorted(os.listdir(O)))
