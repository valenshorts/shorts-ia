import sys,os,json,subprocess,numpy as np,glob
sys.path.insert(0,'/home/claude/mus/b'); import oir as O, librosa
k=int(sys.argv[1]); idx=json.load(open('idx.json')); out=open(f'p3_{k}.jsonl','w')
import hashlib
nom={}
for d in('freepd','safari'):
    for x in subprocess.run(['git','-C',d,'-c','core.quotepath=off','ls-tree','-r','--name-only','-z','HEAD'],capture_output=True).stdout.decode('utf8','replace').split('\0'): nom[hashlib.md5((d+x).encode()).hexdigest()[:10]]=x
for f in sorted(glob.glob('t/*.mp3'))[k::2]:
    h=f[2:-4]
    try:
        r=subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32); L=len(y)/16000
        if L<20: continue
        c={}; W=[y[int(L*p)*16000:][:160000] for p in ((.08,.25,.45,.7) if L>50 else (.05,.4))]
        for w in W:
            for n,p in O.tags(w,16000,527): c[n]=c.get(n,0)+p/len(W)
        z=y[int(L*.2)*16000:][:480000]; on=librosa.onset.onset_strength(y=z,sr=16000,hop_length=256); t,b=librosa.beat.beat_track(onset_envelope=on,sr=16000,hop_length=256); i=np.diff(b); S=np.abs(np.fft.rfft(z[:2**18]))**2; q=np.fft.rfftfreq(2**18,1/16000); bd=lambda a,e:10*np.log10(S[(q>=a)&(q<e)].sum()+1e-9)
        out.write(json.dumps(default=float,obj=dict(h=h,f=nom.get(h,'?'),L=round(L,1),bpm=round(float(np.atleast_1d(t)[0]),1),firme=round(float(np.std(i)/np.mean(i)),3),pulso=round(float(on[b].mean()/on.mean()),2),medios=round(bd(1000,4000)-bd(40,250),1),agudos=round(bd(4000,8000)-bd(40,250),1),c={n:round(p,3) for n,p in c.items() if p>.01}),ensure_ascii=False)+'\n'); out.flush()
    except Exception as e: print(f,e,flush=True)
print('fin')
