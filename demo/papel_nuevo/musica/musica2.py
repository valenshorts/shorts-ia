# musica2.py: corta un tema grabado a los tramos de un video. Elige solo el compas de arranque (lleno en el gancho).
import sys,json,os
sys.path.insert(0,'/home/claude/mus/b'); os.chdir('/home/claude/mus')
from montar import *
from pistas import resolver,tramo,sala_cola,emparejar
OY=json.load(open('oye.json'))
def armar(V):
    h=V['tema']; o=OY[h]; P=o['P']; c=o['uno']['cambios']; f=int(np.argmax(c)) if max(c)>.45 else int(np.argmax(o['fase'])); b0=o['uno']['fase0'] if max(c)>.45 else o['t0']%P
    if max(c)<=.45: b0=o['t0']; f=0
    T=dict(bpm=60/P,t0=b0+f*P); x=emparejar(leer(f't/{h}.mp3')); END=V['END']; N=int((END+1.5)*SR); out=np.zeros((N,2),np.float32)
    nb=int((len(x)/SR-T['t0'])/(4*P))-1; E=np.array([20*np.log10(np.sqrt((x[int((T['t0']+4*i*P)*SR):int((T['t0']+4*(i+1)*P)*SR)]**2).mean())+1e-9) for i in range(nb)])
    def pon(y,t):
        i=int(t*SR)
        if i<0: y=y[-i:]; i=0
        e=min(N,i+len(y))
        if e>i: out[i:e]+=y[:e-i]
    usados=[]
    for k,tr in enumerate(V['tramos']):
        a,b=tr[:2]; l=k==0; need=int(np.ceil((b-a)/(4*P)))+1; _,K,pre,s,bb=resolver(a,b,l,P)
        if len(tr)>2: cp=tr[2]
        else:
            can=[i for i in range(0,max(1,nb-need),2) if E[i:i+need].min()>np.median(E)-7]
            if not can: can=list(range(0,max(1,nb-need)))
            sc=lambda i:E[i:i+max(1,min(4,need))].mean()+(.6 if i%4==0 else 0)-3*sum(abs(i-u)<need for u in usados)-(.0 if k in(0,len(V['tramos'])-1) else .5*max(0,E[i:i+need].mean()-np.median(E)))
            cp=max(can,key=sc)
        usados.append(cp); y,m=tramo(x,T,cp*4-pre if cp*4-pre>=0 else cp*4,K,s); pon(y,a-.012); r,d=sala_cola(y,m); pon(r,a-.012+d/SR); print(f'  {a:.2f}-{bb:.2f} compas {cp} x{s:.3f} E{E[cp]:.0f}')
    d=P/2 if P<.75 else P/4
    if V.get('rem'):
        for k,(dt,g,co) in enumerate(((0,.85,.10),(d,1,.42))):
            y,m=tramo(x,T,usados[0]*4+(0 if k else 2),.02,1,co); pon(y*g,V['rem']+dt); r,q=sala_cola(np.vstack([y*g,np.zeros((4800,2),np.float32)]),int(.35*SR),-4 if k else -9); pon(r,V['rem']+dt)
    for a,b,f0,f1 in V.get('filtro',[]):
        tt=np.arange(N)/SR; w=(np.clip((tt-a)/.10,0,1)*np.clip((b-tt)/.30,0,1))[:,None].astype(np.float32); lo=filt(filt(out,f0),f0); hi=filt(filt(out,f1),f1); q=np.clip((tt-a)/(b-a),0,1)[:,None].astype(np.float32)**1.5; out=out*(1-w)+(lo*(1-q)+hi*q)*1.35*w
    return out[:int(END*SR)]
