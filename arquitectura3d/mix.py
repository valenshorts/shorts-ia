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
    if d and d>.6:k=int(.3*SR);y[-k:]*=np.linspace(1,0,k)
    p=int(np.argmax(abs(y))) if peak else 0
    y=y/np.sqrt(np.sort(y**2)[-max(1,len(y)//3):].mean())*vr*10**(db/20);i=max(0,int(t*SR)-p);y=y[:N-i];a=(pan+1)*np.pi/4
    fx[i:i+len(y),0]+=y*np.cos(a)*1.41;fx[i:i+len(y),1]+=y*np.sin(a)*1.41
S='slow'
put('big',.75,0);put('bird',0,-17,-.4,3.9,False);put('siz',5.7,-12,.3,3.0,False);put('fire',6.6,-13,0,2.3,False)
put('big',10.55,0,.1);put('bad',13.45,-5);put(S,15.85,-3);put('ok',17.4,-9);put('pop',18.5,-7);put('pop',20.6,-7);put('ok',22.1,-11)
put('wind',23.0,-10,-.3,2.5,False);put('pop',23.4,-7);put('ok',26.45,-11);put('fly',27.7,-13,.5,2.1,False);put('slide',31.5,-7,.2,1.9)
put('breeze',33.0,-7,-.3,4.9,False);put('siz',38.4,-14,0,1.8,False);put('rum',40.3,-10,0,2.3,False);put('bad',41.35,-8);put('big',44.25,2)
for i in range(4):put('boing',45.25+i*.17,-11,-.5+i*.3)
put('pop',47.12,-7,.6);put('leaf',47.8,-9,.5,1.2,False);put('wind',50.95,-12,.3,1.9,False);put('leaf',51.0,-12,.5,1.8,False)
put('cork',53.0,-3);put('cheer',53.1,-12,0,2.1,False);put('pop',55.2,-7);put('pop',56.15,-7);put('click',58.55,-1)
put('cri',59.6,-15,.3,4,False);put('pop',61.05,-6)
for t in (61.4,62.15,62.9):put('key',t,-13,0,.32,False)
for t in (1.95,3.95,8.95,11.05,17,18.15,22.95,27.6,29.9,32.95,37.95,40.25,42.7,44.9,49.55,52.95,57.7,59.6):put('who',t,-13,.35*(-1)**int(t))
mu=np.stack([m,np.roll(m,int(.012*SR))],1)
out=v[:,None]+mu+fx;out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
pk=abs(out).max();out=np.tanh(out/pk*1.25)/np.tanh(1.25)*.89;sf.write('a/mix2.wav',out,SR)
db=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9);print('voz',db(v),'mus',db(m),'fx',db(fx))
