# acento.py <corto> palabra,...: tono (semitonos sobre la media) y volumen por tercios/cuartos de la palabra, para detectar acento corrido
import sys,json,numpy as np,soundfile as sf,librosa
v=sys.argv[1]; x,sr=sf.read(f'voz/{v}.wav'); x=librosa.resample(x.mean(1),orig_sr=sr,target_sr=16000); W=json.load(open(f'tl_{v}.json'))['words']
for q in sys.argv[2].split(','):
    p,n=q.split(':'); n=int(n)
    for w in W:
        if w['n']!=p: continue
        s=x[int((w['t']-.03)*16000):int((w['e']+.03)*16000)]; f,vo,_=librosa.pyin(s,fmin=70,fmax=420,sr=16000,frame_length=1024,hop_length=128); r=librosa.feature.rms(y=s,frame_length=512,hop_length=128)[0][:len(f)]; m=np.nanmedian(f); k=len(f); o=[]
        for i in range(n):
            a,b=int(i*k/n),int((i+1)*k/n); g=f[a:b]; o.append(f"{12*np.log2(np.nanmedian(g)/m) if np.isfinite(g).any() else float('nan'):+.1f}st/{20*np.log10(r[a:b].max()+1e-6):.0f}dB")
        print(v,p,round(w['t'],2),round(w['e']-w['t'],2),' '.join(o))
