# Marcha nupcial (Wagner 1850, dominio publico) con organo de iglesia grabado (VCSL, CC0). 8 pulsos.
import sys; sys.path.insert(0,'.')
from organo import *
def nota(M,m,dur,g=0,ata=.0):
    ks=np.array(sorted(M)); 
    k=int(ks[np.argmin(np.abs(ks-m))]); x=rd(M[k]); r=2**((m-k)/12); y=soxr.resample(x[:int((dur+.6)*r*SR)+9000],SR*r,SR).astype(np.float32) if abs(r-1)>1e-4 else x.copy(); n=int(dur*SR); c=int(.09*SR); y=y[:n+c].copy(); y[n-int(.01*SR):]*=np.linspace(1,0,len(y)-n+int(.01*SR))[:,None]**1.5; q=int(.012*SR); y[:q]*=np.linspace(0,1,q)[:,None]; return y*dB(g)
def boda(tonica,T=3.72,fin=.95):   # tonica: 0=do
    b=T/8; base=60+((tonica+5)%12)-5; N=int((T+fin+2.6)*SR); o=np.zeros((N,2),np.float32)
    def pon(M,m,t,d,g): x=nota(M,m,d,g); i=int(t*SR); e=min(N,i+len(x)); o[i:e]+=x[:e-i]
    mel=[(0,-5,.92),(1,0,.68),(1.75,0,.2),(2,0,1.85),(4,-5,.92),(5,2,.68),(5.75,-1,.2),(6,0,2+fin/b)]
    for t,m,d in mel:
        for oc,g in((12,0),(0,-3),(24,-9)): pon(A,base+m+oc,t*b,d*b*.97,g)
    ac=[(0,4,(0,4,7)),(4,1,(0,4,7)),(5,1,(-1,2,5,7)),(6,2+fin/b,(0,4,7))]
    for t,d,ch in ac:
        for m in ch: pon(A,base+m-(12 if m>4 else 0),t*b,d*b*.98,-7)
        pon(P,base-24+(7-12 if ch[0]==-1 else 0),t*b,d*b*.98,-4); pon(P,base-12+(7-12 if ch[0]==-1 else 0),t*b,d*b*.98,-8)
    o=o+cadena(o,HighpassFilter(180),LowpassFilter(5200),Reverb(room_size=.93,damping=.35,wet_level=.42,dry_level=0,width=1)); o=cadena(o,HighpassFilter(45),PeakFilter(2500,1.5,.8),Compressor(-18,2,15,200)); return o
if __name__=='__main__':
    import soundfile as sf
    for n,t in(('funk',0),('hiphop',8),('swing',10),('soul',11)): x=boda(t); sf.write(f'out/boda_{n}.wav',x/np.abs(x).max()*.6,SR); print(n,f'{len(x)/SR:.2f}s',round(kw(x),1))
