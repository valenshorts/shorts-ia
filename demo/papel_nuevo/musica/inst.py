import numpy as np, soundfile as sf, soxr, re, glob, os
SR=48000; R='/home/claude/mus/s'
NT={'c':0,'db':1,'c#':1,'d':2,'eb':3,'d#':3,'e':4,'f':5,'gb':6,'f#':6,'g':7,'ab':8,'g#':8,'a':9,'bb':10,'a#':10,'b':11}
def midi(n,o): return 12*(int(o)+1)+NT[n.lower()]
_c={}
def rd(p,trim=True):
    if p in _c: return _c[p]
    x,sr=sf.read(p,dtype='float32',always_2d=True)
    if x.shape[1]==1: x=np.repeat(x,2,1)
    x=x[:,:2]
    if sr!=SR: x=soxr.resample(x,sr,SR).astype(np.float32)
    if trim:
        m=np.abs(x).max(1); pk=m.max()+1e-9; i=int(np.argmax(m>pk*10**(-32/20))); x=x[max(0,i-96):].copy(); q=min(96,len(x)); x[:q]*=np.linspace(0,1,q)[:,None]
    _c[p]=x; return x
def f0(x,lo=25,hi=2500):
    m=x.mean(1); i=int(.06*SR); s=m[i:i+int(.5*SR)]
    if len(s)<4000: s=m[:int(.5*SR)]
    s=s-s.mean(); n=1<<17; F=np.fft.rfft(s*np.hanning(len(s)),n); a=np.fft.irfft(np.abs(F)**2)[:n//2]
    k0=int(SR/hi);k1=int(SR/lo); a=a/a[0]; w=1-np.arange(len(a))/len(s); w[w<.1]=.1; b=a/w; seg=b[k0:k1]
    mx=seg.max(); k=k0+int(np.argmax(seg>mx*.92))
    while k+1<k1 and b[k+1]>b[k]: k+=1
    y0,y1,y2=b[k-1],b[k],b[k+1]; d=(y0-y2)/(2*(y0-2*y1+y2)+1e-12); return SR/(k+d)
