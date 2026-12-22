# Montaje musical: agarra un tema grabado y lo edita a los cortes de un video (tramos que arrancan en el "uno" y frenan en un golpe)
import numpy as np,soundfile as sf,soxr,subprocess,librosa,sys,json
from pedalboard import Pedalboard,HighpassFilter,LowpassFilter,Reverb,Compressor,PeakFilter,HighShelfFilter,time_stretch
from scipy.signal import butter,sosfiltfilt,sosfilt
SR=48000
def leer(p):
    r=subprocess.run(['ffmpeg','-v','quiet','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(r,np.float32).reshape(-1,2).copy()
def cad(x,*f): return Pedalboard(list(f))(x.T.astype(np.float32),SR).T
def filt(x,f,t='low',o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0).astype(np.float32)
def ataques(x):   # curva de ataques a 5 ms, total y de graves
    m=x.mean(1); h=240; n=len(m)//h
    def fl(y): S=np.abs(librosa.stft(y,n_fft=1024,hop_length=h,center=True)); L=np.log1p(50*S); d=np.maximum(0,L[:,1:]-L[:,:-1]).sum(0); return np.concatenate([[0],d])[:n]
    lo=sosfiltfilt(butter(4,160,'low',fs=SR,output='sos'),m); return fl(m),fl(lo)
def grilla(x,lo=70,hi=180,ini=0,seg=None):
    """pulso constante: periodo P y primer 'uno' t0 (s)"""
    a,g=ataques(x); fr=200.; a=a/(a.mean()+1e-9); g=g/(g.mean()+1e-9); e=a+.7*g
    t,_=librosa.beat.beat_track(onset_envelope=e,sr=SR,hop_length=240,start_bpm=110); b0=float(np.atleast_1d(t)[0]); best=(-1,)
    n=len(e); k=np.convolve(e,np.ones(3)/3,'same')
    for f in(1,):
        for b in np.arange(b0*f*.97,b0*f*1.03,.02):
            P=60/b*fr; q=np.arange(0,n-P,P)
            for o in np.arange(0,P,1.5):
                s=k[(q+o).astype(int)].mean()
                if s>best[0]: best=(s,b,o)
    s,b,o=best; P=60/b*fr
    for b2 in np.arange(b-.03,b+.03,.002):   # ajuste fino
        P2=60/b2*fr; q=np.arange(0,n-P2,P2)
        for o2 in np.arange(o-4,o+4,.5):
            if o2<0: continue
            s=k[np.minimum(n-1,np.round(q+o2).astype(int))].mean()
            if s>best[0]: best=(s,b2,o2)
    s,b,o=best; P=60/b; t0=o/fr
    # el "uno": donde pegan mas los graves y cambia la armonia
    C=librosa.feature.chroma_stft(y=x.mean(1),sr=SR,n_fft=8192,hop_length=2400); nb=int((len(x)/SR-t0)/P)-1; sc=np.zeros(4)
    for i in range(1,nb):
        T=t0+i*P; j=int(T*20); v=0
        if 8<j<C.shape[1]-8: v=1-float(np.dot(C[:,j-7:j].mean(1),C[:,j:j+7].mean(1))/(np.linalg.norm(C[:,j-7:j].mean(1))*np.linalg.norm(C[:,j:j+7].mean(1))+1e-9))
        q=int(T*fr); sc[i%4]+=.25*g[max(0,q-3):q+4].max()/(np.percentile(g,99)+1e-9)+3*v
    sc/=nb/4; f=int(np.argmax(sc)); cl=float(np.sort(e)[::-1][:nb].mean()); return dict(P=P,bpm=b,t0=t0+f*P,claridad=round(float(s),2),fase=[round(float(z),2) for z in sc])
def energia(x,G):   # energia y brillo por compas
    n=int((len(x)/SR-G['t0'])/(4*G['P'])); o=[]
    for i in range(n): a=int((G['t0']+4*i*G['P'])*SR); s=x[a:a+int(4*G['P']*SR)]; o.append(20*np.log10(np.sqrt((s**2).mean())+1e-9))
    return np.array(o)
def uno(x,G):
    """fase del compas: los cambios de seccion y el arranque del tema caen en el 'uno'"""
    P=G['P']; m=x.mean(1); t0=G['t0']%P; n=int((len(m)/SR-t0)/P)-1
    S=librosa.feature.melspectrogram(y=m,sr=SR,n_fft=2048,hop_length=1024,n_mels=40); L=np.log(S+1e-4); B=np.stack([L[:,int((t0+i*P)*SR/1024):max(int((t0+i*P)*SR/1024)+1,int((t0+(i+1)*P)*SR/1024))].mean(1) for i in range(n)])
    nv=np.array([np.linalg.norm(B[i:i+4].mean(0)-B[i-4:i].mean(0)) if 4<=i<n-4 else 0 for i in range(n)]); pk=[i for i in range(1,n-1) if nv[i]>=nv[i-1] and nv[i]>=nv[i+1]]; pk=sorted(pk,key=lambda i:-nv[i])[:14]
    v=np.zeros(4)
    for i in pk: v[i%4]+=nv[i]
    e=np.abs(m); ini=np.argmax(e>e.max()*.02)/SR; k=int(round((ini-t0)/P)); return dict(fase0=round(t0,3),cambios=[round(float(z/(v.sum()+1e-9)),2) for z in v],arranque=round(float(ini),3),fase_arranque=k%4,desfase_arranque=round((ini-t0)/P-k,2),secciones=sorted([(i,round(float(nv[i]),1)) for i in pk]))
