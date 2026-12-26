# tapa.py <corto...>: palabras donde los efectos/musica tapan la voz (voz menos resto, 300-4000 Hz)
import sys,json,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt
rd=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout,np.float32).astype(float)
hp=butter(2,75,'high',fs=48000,output='sos'); bp=butter(3,[300,4000],'band',fs=48000,output='sos')
for v in sys.argv[1:]:
    x=rd(f'{v}.wav'); a=sosfilt(hp,rd(f'voz/{v}.wav')); n=min(len(x),len(a)); x,a=x[:n],a[:n]; g=(x@a)/(a@a); r=sosfilt(bp,x-g*a); a=sosfilt(bp,g*a); o=[]
    for w in json.load(open(f'tl_{v}.json'))['words']:
        i,j=int(w['t']*48000),int(w['e']*48000)
        if j-i<2000 or j>n: continue
        d=10*np.log10((a[i:j]**2).mean()/((r[i:j]**2).mean()+1e-12)); o.append((round(d,1),w['x'],round(w['t'],1)))
    print(v,'mediana',np.median([z[0] for z in o]).round(1),sorted(o)[:12])
