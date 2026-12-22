# junta las dos voces, mete los silencios entre tomas y deja datos.js + voz_final.wav
import json,re,subprocess,numpy as np,soundfile as sf
R='/home/claude/shorts-ia/demo/manual/';SR=48000
GAP=dict(A1=.35,A2=.55,A3=.75,A4=.7,A5=.35,A6=.3,A7=.35,A8=.5,TIT=0,B1=.1,B2=.35,B3=.45,B4=.35,B5=.55,B6=.6,B7=.35,C1=.2,C2=.35,C3=.5,C4=.5,C5=.35,C6=.6,C7=.5,C8=.7,D1=.45,D2=.35,D3=.5,D4=.6,D5=.8,E1=.5,E2=.5,E3=.3,E4=.7,E5=.45,E6=.7,F1=.5,F2=.4,F3=.6,F4=.4,F5=.6,F6=.9,F7=.9,G1=.6,G2=.35,G3=.5,G4=1.0,G5=1.1,H1=.6,H2=1.0,FIN=0)
KW=set('tortuga enterrado metro pateando meses nota mil cangrejo garza contador tiburón farol desaparecer playa hijos carpincho carlos subte ojo macho hembra pizza noventa agotado noche parador enamoraste moneda alfajor tenazas cueva suelta mapache ochocientas peor bióloga hilito tres ochenta nadás banco frenesí colectivo perdidos bolsón manicura uñas sargazo monoambiente medusa plata cuarenta carnicero grasa rollos paraguas lomo girás milanesa sal horas dos ascensión magnético heladera huevos escondió escribir domingos llamala'.split())
MAL={'mierda':1,'concha':4,'hija':3}   # palabra -> cuantas palabras tapa la gaviota
shots=[];subs=[];tapa=[];out=[];t=.25
def tit(k,d): 
    global t; shots.append(dict(k=k,a=t,d=d,w=[])); t+=d
for n in (1,2):
    x,_=sf.read(f'{R}tortuga_larga_{n}/v.wav') if False else (np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{R}tortuga_larga_{n}/voz_sola.m4a','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32),SR)
    d=json.load(open(f'{R}tortuga_larga_{n}/timeline.json')); W=d['words']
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
            if w['n']=='hija' and s['key']!='F7': c=None
            if c:
                for v in w2[j:j+c]: v['tap']=1
                dr=dict(G5=.21,F7=.12,C7=.18,A3=.13).get(s['key'],0); tapa.append((round(w['t']-dr,3),round(w2[min(len(w2)-1,j+c-1)]['e']-dr*(dict(F7=.8,C7=.55).get(s['key'],0)),3)))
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
                P.append(dict(x=v['x'],t=v['t'],k=int(v['n'] in KW or (v['n']=='una' and s['key'] in('A4','F7')))))
            subs.append(dict(a=h[0]['t'],b=round(min(fin,h[-1]['e']+.7,t+L-.03),3),w=P))
        t+=L
        if s['key']=='A8': tit('TIT',2.6)
tit('FIN',5.0)
END=t; o=np.zeros(int(END*SR)+SR)
for a,s in out: i=int(a*SR); o[i:i+len(s)]+=s
for a,b in tapa: i,j=int((a-.03)*SR),int((b+.06)*SR); o[i:j]=0
sf.write('/home/claude/m/tortuga/voz_final.wav',o[:int(END*SR)],SR)
json.dump(dict(END=END,shots=shots,tapa=tapa),open('/home/claude/m/tortuga/datos.json','w'),ensure_ascii=False)
open('/home/claude/m/2d/datos_t.js','w').write('const SHOTS='+json.dumps(shots,ensure_ascii=False)+',SUBS='+json.dumps(subs,ensure_ascii=False)+',FIN_T='+str(END)+';')
print('total',round(END,1),int(END//60),':',int(END%60),len(subs)); print('largos',[''.join(w['x']+' ' for w in s['w']) for s in subs if sum(len(w['x'])+1 for w in s['w'])>52]); print('cortos',[s['w'][0]['x'] for s in subs if len(s['w'])==1])
