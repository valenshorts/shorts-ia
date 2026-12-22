import sys,json,numpy as np,soundfile as sf,librosa
sys.path.insert(0,'/home/claude/shorts-ia')
import music
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
SR=48000;src=open('words4g.js').read().split(';window.');WORDS=json.loads(src[0].split('=',1)[1]);IDX=json.loads(src[1].split('=',1)[1]);SEN=json.loads(src[2].split('=',1)[1])
S=lambda i:SEN[i][0];EN=lambda i:SEN[i][1];W=lambda i,k:WORDS[IDX[i]+k][0]
D=3310/30;N=int(D*SR);ld=lambda f:librosa.load(f,sr=SR,mono=True)[0]
v=np.zeros(N);x=ld('voz4g.wav');x=sosfilt(butter(2,85,'high',fs=SR,output='sos'),x);x=x+.22*sosfilt(butter(1,4200,'high',fs=SR,output='sos'),x);e_=np.sqrt(uniform_filter1d(x**2,int(.03*SR))+1e-9);r_=np.sqrt((x**2).mean());g_=np.where(e_>r_*1.2,(e_/(r_*1.2))**-.38,1);x=x*uniform_filter1d(g_,int(.02*SR));v[:len(x)]=x;vr=np.sqrt((x**2).mean())
M,_=sf.read('a/mus5.wav');M=M[:N];M=M/np.sqrt((M**2).mean());env=np.sqrt(np.maximum(uniform_filter1d(v**2,int(.25*SR)),0));duck=uniform_filter1d(1-.45*np.clip(env/(vr*.7),0,1),int(.2*SR));M=M*(vr*10**(-14.5/20)*1.55*duck)[:,None];m=M.mean(1)
fx=np.zeros((N,2))
def put(f,t,db,pan=0,d=None,peak=True):
    y=ld(f'a/{f}.wav');y=(y[:int(d*SR)] if d else y[:int(3*SR)]).copy();k=int(min(.3,len(y)/SR*.3)*SR);y[-k:]*=np.linspace(1,0,k)
    if d and not peak:q=int(.05*SR);y[:q]*=np.linspace(0,1,q)
    p=int(np.argmax(abs(y))) if peak else 0;y=y/np.sqrt(np.sort(y**2)[-max(1,len(y)//3):].mean())*vr*10**(db/20);i=max(0,int(t*SR)-p);y=y[:N-i];a=(pan+1)*np.pi/4
    fx[i:i+len(y),0]+=y*np.cos(a)*1.41;fx[i:i+len(y),1]+=y*np.sin(a)*1.41
put('x4',0,-17,-.4,2.5,False);put('golpe',W(0,5)+.23,1);put('err',W(1,3),-10);put('step',W(1,5)+.1,-13,.2,1.3,False)
for a in (W(2,2),W(4,2)):put('slow',a+.45,-8);put('golpe',a+.94,2)
put('x3',W(2,8),-19,0,1.8,False);put('bark',W(2,11),-13,.4);put('err',W(3,4),-11);put('wind',W(3,5),-11,-.3,3.8,False);put('tic',W(3,13)+.4,-8)
put('aci',W(4,8),-12);put('x3',W(4,11),-19,0,1.8,False);put('siz',W(5,6),-13,.2,1.7,False)
put('golpe',W(6,3)+.23,-2,.1);put('tic',W(6,4)+.3,-8);put('tic',W(6,8),-9);put('tic',W(6,14),-9);put('aci',W(6,14)+.2,-13)
put('err',W(7,3),-11);put('fly',W(7,7)+.1,-14,.4,1.8,False);put('slow',W(8,1)+.4,-8);put('golpe',W(8,1)+.9,1,-.4);put('gallo',W(8,5)+.35,-10,-.3);put('snore',W(8,9)+.1,-13,-.2,1.3,False)
put('golpe',W(9,2)+.24,2,.5);put('horn',W(9,9)+.1,-14,.4);put('drip',W(9,12),-7,.3);put('golpe2',W(9,15)+.35,-12,.4)
put('stone',W(10,2)+.3,-12,0,.9,False);put('shower',W(10,8),-9,-.2,2,False);put('err',W(10,10),-11);put('splash',W(10,11),-10,-.2)
put('slow',W(11,2)+.4,-10);put('golpe',W(11,2)+.88,0,.2);put('tic',W(11,8),-9);put('tic',W(11,11),-9);put('shower',W(11,14),-11,.2,1.3,False);put('aci',W(11,14)+.25,-12);put('aci',W(11,20),-11)
put('x12',S(12),-9,-.3,1.6,False);put('err',W(12,5),-11);put('golpe',W(13,3)+.23,-3,.1);put('breeze',W(13,7),-7,-.2,2.6,False)
put('thun',W(14,3),-7,.2,3);put('x5',S(14),-13,0,4.5,False);put('x5',S(14)+4.1,-15,.1,4.7,False);put('x5',S(14)+8.3,-17,0,2.4,False);put('splash',W(14,8),-7,-.2);put('stone',W(15,1)+.2,-9,0,.8,False);put('golpe',W(15,4)+.23,-2,.2);put('tic',W(15,12),-9);put('aci',W(15,17),-13)
for k in range(6):put('drip',W(16,3)+k*.55,-9,.3*(-1)**k)
put('slow',S(17)+.7,-11);put('stone',W(17,5)+.2,-9,-.2,.8,False);put('golpe',W(17,5)+1.02,0,-.1);put('aci',W(17,8)+.1,-12);put('err',W(17,13),-10);put('ham',W(17,14)+.9,-9,.2)
put('baby',S(18)+.75,-13,.2,1.4,False);put('x11',S(18)+.05,-8);put('baby',W(18,7),-15,-.3,1.4,False);put('err',W(18,9),-11)
put('tic',W(19,7),-9);put('golpe',W(19,13)+.24,2,-.4);put('aci',W(19,15),-12);put('x11',S(20),-4);put('x3',S(20)+.15,-12,0,2.6,False)
for k in range(8):put('key',S(21)+.1+k*.09,-15,-.4+k*.1,.12,False)
put('shut',W(21,3),-10);put('x6',S(22),-17,.3,4.5,False);c0=EN(22)-.9;put('tic',c0+.1,-8)
for k in range(3):put('key',c0+.4+k*1.05,-13,0,.45,False)
for i in RWI if 'RWI' in globals() else (2,4,6,8,13,15,17):
    t=EN(i-1)+.02;c=v[int((t-1.8)*SR):int((t-.05)*SR)][::-1];n=int((S(i)-.02-t)*SR);q=np.interp(np.linspace(0,len(c)-1,n),np.arange(len(c)),c);q=sosfilt(butter(2,[500,6500],'bandpass',fs=SR,output='sos'),q);k=int(.02*SR);q[:k]*=np.linspace(0,1,k);q[-k:]*=np.linspace(1,0,k);q=q/np.sqrt((q**2).mean())*vr*10**(-7/20);j=int(t*SR);fx[j:j+n]+=q[:,None]
for i,t in enumerate([S(k) for k in (1,3,5,7,10,12,14,16,18,20,21,22)]):put('x7',t,-17,.35*(-1)**i)
rg=np.random.default_rng(1);n_=int(.5*SR);ir=rg.normal(size=(n_,2))*np.exp(-np.arange(n_)/SR*11)[:,None];L_=N+n_;w_=np.stack([np.fft.irfft(np.fft.rfft(fx[:,c],L_)*np.fft.rfft(ir[:,c],L_),L_)[:N] for c in(0,1)],1);fx+=w_/np.sqrt((w_**2).mean())*np.sqrt((fx**2).mean())*.22;mu=M;out=v[:,None]+mu+fx;out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];pk=abs(out).max();out=np.tanh(out/pk*1.25)/np.tanh(1.25)*.89;sf.write('a/mix5.wav',out,SR)
db=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9);print('voz',db(v),'mus',db(m),'fx',db(fx))
