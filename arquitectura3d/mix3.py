import sys,numpy as np,soundfile as sf,librosa
sys.path.insert(0,'/home/claude/shorts-ia')
import music
from scipy.ndimage import uniform_filter1d
SR=48000;D=63.6;N=int(D*SR)
ld=lambda f:librosa.load(f,sr=SR,mono=True)[0]
v=np.zeros(N);x=ld('01.wav');v[:len(x)]=x;vr=np.sqrt((x**2).mean())
music.make_track(D+1,11,'a/mus2.wav');m=ld('a/mus2.wav')[:N];m=np.pad(m,(0,N-len(m)));m/=np.sqrt((m**2).mean())
env=np.sqrt(uniform_filter1d(v**2,int(.25*SR)));duck=1-.45*np.clip(env/(vr*.7),0,1);duck=uniform_filter1d(duck,int(.2*SR))
m*=vr*10**(-15/20)*1.5*duck
fx=np.zeros((N,2))
def put(f,t,db,pan=0,d=None,peak=True):
    y=ld(f'a/{f}.wav');y=y[:int(d*SR)].copy() if d else y.copy()
    if d and d>.3:k=int(min(.3,d*.3)*SR);y[-k:]*=np.linspace(1,0,k)
    p=int(np.argmax(abs(y))) if peak else 0
    y=y/np.sqrt(np.sort(y**2)[-max(1,len(y)//3):].mean())*vr*10**(db/20);i=max(0,int(t*SR)-p);y=y[:N-i];a=(pan+1)*np.pi/4
    fx[i:i+len(y),0]+=y*np.cos(a)*1.41;fx[i:i+len(y),1]+=y*np.sin(a)*1.41
W='who'
put('step',0.1,-13,-.3,1.3,False);put('big',.63,-1);put('bark',1.25,-11,.4);put('clink',3.05,-8,.1);put('siz',5.7,-13,.3,2.9,False);put('bad',7.45,-10)
put('big',10.43,-1,.1);put('bad',13.3,-7);put('who',15.05,-9);put('stone',15.35,-10,0,.8,False);put('big',16.33,1);put('ok',17.45,-11);put('pop',18.7,-8);put('pop',20.7,-8);put('clink',22.2,-8,.2)
put('wind',23.0,-11,-.3,2.1,False);put('pop',23.5,-8);put('ok',26.5,-12);put('fly',27.8,-14,.5,1.8,False);put('bad',28.5,-11);put('big',31.43,-2,.2);put('ok',32.0,-13)
put('breeze',32.95,-8,-.3,4.9,False);put('pop',33.9,-8);put('pop',36.3,-8);put('siz',38.4,-15,0,1.8,False);put('bad',39.2,-11);put('rum',40.3,-11,0,2.1,False);put('bad',41.1,-10)
put('big',43.83,3);put('pop',44.25,-9);put('boing',44.95,-10,.2);put('boing',45.12,-12,-.2);put('can',45.75,-6,.2);put('bark',46.35,-12,.5)
put('big',47.88,-1,.5);put('leaf',48.0,-11,.5,1.2,False);put('pop',48.6,-8,.6);put('ok',49.7,-13,.4);put('wind',50.95,-13,.3,1.9,False);put('leaf',51.0,-12,.5,1.8,False)
put('cork',53.0,-3);put('cheer',53.1,-12,0,2.0,False);put('pop',55.2,-8);put('pop',56.2,-8);put('click',58.45,-1);put('cri',59.6,-16,.3,4,False);put('cheer',59.7,-19,0,1.8,False);put('pop',61.0,-7);put('key',61.4,-13,0,.7,False);put('pop',62.05,-10)
from scipy.signal import butter,sosfilt
for t in (8.74,14.24,29.62,42.4):
    c=v[int((t-1.75)*SR):int((t-.05)*SR)][::-1];q=np.interp(np.arange(0,len(c),len(c)/(.37*SR)),np.arange(len(c)),c);q=sosfilt(butter(2,[500,6500],'bandpass',fs=SR,output='sos'),q);k=int(.02*SR);q[:k]*=np.linspace(0,1,k);q[-k:]*=np.linspace(1,0,k)
    q=q/np.sqrt((q**2).mean())*vr*10**(-7/20);i=int(t*SR);fx[i:i+len(q)]+=q[:,None]
for t in (2.6,3.95,5.45,6.95,11.02,12.7,16.75,18.2,20,21.65,22.98,25.2,33,35.55,37.98,40.2,44.75,45.5,48.5,49.55,50.85,53,55.1,56.1,57.65,59.5):put('who',t,-13,.35*(-1)**int(t*3))
mu=np.stack([m,np.roll(m,int(.012*SR))],1)
out=v[:,None]+mu+fx;out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
pk=abs(out).max();out=np.tanh(out/pk*1.25)/np.tanh(1.25)*.89;sf.write('a/mix3.wav',out,SR)
db=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9);print('voz',db(v),'mus',db(m),'fx',db(fx))
