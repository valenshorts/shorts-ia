# junta las dos voces, mete los silencios entre tomas y deja datos.js + voz_final.wav
import json,re,subprocess,numpy as np,soundfile as sf
R='/home/claude/p/voz/';SR=48000
G0=dict(A1=.45,A2=.5,A3=.6,A4=.45,A5=.6,A6=.5,TIT=0,B1=.35,B2=.45,B3=.55,B4=1.0,B5=.6,B6=.7,C7=.7,D1=.45,D2=.8,D4=.9,D7=.6,D8=.9,E2=.35,E3=.9,E5=.6,E6=.6,E7=.8,E10=.7,F1=.6,F3=1.1,F4=.7,G2=.45,G3=.35,G4=.35,G5=.6,G6=.5,G7=1.0,H1=.4,H5=.7,H6=1.1,I1=.45,I4=.9,J2=.6,J3=.5,J5=.7,J6=1.0,J7=.5,J8=1.2,K1=1.0,K2=1.1,K3=1.0)
class _G(dict):
    def __missing__(s,k): return .4
GAP=_G(G0)
KW=set('pingüino huevo cuarenta noche pies plan papa secuestrar quinto foca comer australia verdad carpincho bufanda hambre mate helado bajón sauna vuelve banco viento subte frac transpirás rotonda turnan ola nadie colectivo carlos reencarnó sesenta fiaca celular vieja garganta asco volvieron traje gritos voces documento boludo corbata mar beso guardería hormonas afanan secuestro ladrona ex grito cagás caca espacio marrón marambio congelado enfermos vencimiento impermeable nueve chiste suerte plumas escalón quince piso dron pileta pelotudo misil cobrador leopardo burbujas sidra tres veintidós seis latidos treinta cinco freezer parejas días sorete visto contestale gus surfistas jeta arena gratis obelisco despacito adentro calor'.split())
DR={}
MAL={'puta':2,'concha':4}
shots=[];subs=[];tapa=[];out=[];t=.25
def tit(k,d): 
    global t; shots.append(dict(k=k,a=t,d=d,w=[])); t+=d
for n in (1,2,3):
    x,_=sf.read(f'{R}{n}/v.wav') if False else (np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{R}{n}/voz_sola.m4a','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32),SR)
    d=json.load(open(f'{R}{n}/timeline.json')); W=d['words']
    h=int(.005*SR); e_=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(4*h)/(4*h),'same')[::h]).clip(1e-6)); um=np.percentile(e_,90)-28
    CORTE=[]   # corte real: 45 ms antes de que termine el silencio que separa las dos tomas
    for i in range(1,len(d['scenes'])):
        p=[w for w in W if w['s']==i-1][-1]; q=[w for w in W if w['s']==i][0]; i0=int((p['e']-.5)*SR/h); s_=e_[i0:int((q['t']+.12)*SR/h)]<um; best=None; st=None
        for k,v in enumerate(list(s_)+[False]):
            if v and st is None: st=k
            if not v and st is not None:
                if k-st>=30: best=(i0+k)*h/SR
                st=None
        assert best,(n,i); CORTE.append(min(best-.045,q['t']))
    for i,s in enumerate(d['scenes']):
        ws=[w for w in W if w['s']==i]; a=max(0,ws[0]['t']-.06); prev=[w for w in W if w['s']==i-1]; nx=[w for w in W if w['s']==i+1]
        a=max(a,(prev[-1]['e']+ws[0]['t'])/2 if prev else 0); b=min((ws[-1]['e']+nx[0]['t'])/2 if nx else d['total'],ws[-1]['e']+.25)
        a2=CORTE[i-1] if i else a; b2=CORTE[i] if nx else b
        seg=x[int(a2*SR):int(b2*SR)].copy(); f=int(.012*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f); out.append((t+a2-a,seg)); off=t-a
        g=GAP[s['key']]; w2=[dict(x=w['x'],n=re.sub(r'[^\wáéíóúñü]','',w['x'].lower()),t=round(w['t']+off,3),e=round(w['e']+off,3)) for w in ws]
        for j,w in enumerate(w2):
            c=MAL.get(w['n'])
            if c:
                for v in w2[j:j+c]: v['tap']=1
                dr=DR.get(s['key'],0); tapa.append((round(w['t']-dr,3),round(w2[min(len(w2)-1,j+c-1)]['e']-dr*.6,3)))
        L=b-a+g; shots.append(dict(k=s['key'],a=round(t,3),d=round(L,3),w=[dict(n=w['n'],t=round(w['t']-t,3)) for w in w2]))
        cur=[]
        gr=[];cur=[]
        for w in w2:
            cur.append(w); n_=sum(len(v['x'])+1 for v in cur)
            if re.search(r'[.?!:]$',w['x']) or (re.search(r',$',w['x']) and n_>22) or n_>44: gr.append(cur);cur=[]
        if cur: gr.append(cur)
        L_=lambda h:sum(len(v['x'])+1 for v in h)
        for j in range(1,len(gr)):   # sin palabras colgadas: se reparte con la frase anterior
            if L_(gr[j])<15 and not re.search(r'[.?!:]$',gr[j-1][-1]['x']):
                q=gr[j-1]+gr[j]; m=min(range(1,len(q)),key=lambda i:abs(L_(q[:i])-L_(q[i:])) - (8 if q[i-1]['x'].endswith(',') else 0)); gr[j-1],gr[j]=q[:m],q[m:]
        for j,h in enumerate(gr):
            fin=gr[j+1][0]['t']-.05 if j+1<len(gr) else h[-1]['e']+.35
            P=[]
            for v in h:
                if v.get('tap'):
                    if not (P and P[-1].get('tp')): P.append(dict(x='#$%&!',t=v['t'],k=1,tp=1))
                    continue
                P.append(dict(x=v['x'],t=v['t'],k=int(v['n'] in KW)))
            subs.append(dict(a=h[0]['t'],b=round(min(fin,h[-1]['e']+.7,t+L-.03),3),w=P))
        t+=L
        if s['key']=='A6': tit('TIT',2.6)
tit('FIN',5.0)
END=t; o=np.zeros(int(END*SR)+SR)
for a,s in out: i=int(a*SR); o[i:i+len(s)]+=s
for a,b in tapa: i,j=int((a-.03)*SR),int((b+.06)*SR); o[i:j]=0
sf.write('/home/claude/p/voz_final.wav',o[:int(END*SR)],SR)
json.dump(dict(END=END,shots=shots,tapa=tapa),open('/home/claude/p/datos.json','w'),ensure_ascii=False)
open('/home/claude/p/datos_t.js','w').write('const SHOTS='+json.dumps(shots,ensure_ascii=False)+',SUBS='+json.dumps(subs,ensure_ascii=False)+',FIN_T='+str(END)+';')
print('total',round(END,1),int(END//60),':',int(END%60),len(subs)); print('largos',[''.join(w['x']+' ' for w in s['w']) for s in subs if sum(len(w['x'])+1 for w in s['w'])>52]); print('cortos',[s['w'][0]['x'] for s in subs if len(s['w'])==1])
