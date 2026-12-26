# arma v_<corto>.json: tema y frenadas (para, vuelve) -> tramos
import json,sys,subprocess
M='/home/claude/m'
D=dict(chin=('57cab530',[('Reventando',2,.02,3,0),('punalada',4,.0,5,0),('vos',7,.0,None,0)]),
 bono=('2d865ba9',[('Cogieron',3,-.1,4,0),('Calladito',5,-.05,6,0),('Vos',7,-.1,None,0)]),
 zorr=('170fd4e9',[('ni',0,-.1,1,0),('trucho',1,-.02,2,0),('tira',4,.1,5,0),('Sos',7,-.1,None,0)]),
 cone=('ca8600d5',[('caca',0,-.05,1,0),('Repite',2,.05,3,0),('Mas',5,-.1,6,0),('cactus',7,-.1,None,0)]),
 wojt=('0290fe38',[('De',2,-.1,3,0),('Cabo',5,-.05,6,0),('vos',7,-.15,None,0)]),
 tigr=('d8b110b4',[('De',2,-.1,3,0),('dientes',4,-.1,5,0),('Vos',6,-.1,7,0),('Vos',7,-.1,None,0)]),
 elef=('59e9467f',[('mas',0,-.05,1,0),('Abajo',4,-.05,5,0),('Cagones',6,-.05,7,0),('Vos',7,-.1,None,0)]),
 lobo=('3115cf23',[('Todos',1,-.05,2,0),('Lejos',4,-.05,5,0),('Patetico',6,-.05,7,0),('No',7,-.1,None,0)]),
 toro=('813bf2df',[('rojo',0,-.05,1,0),('Quieto',2,-.05,3,0),('Pobre',3,-.05,4,0),('Vos',7,-.1,None,0)]),
 chan=('a83d0dcc',[('Posta',1,-.05,2,0),('Nada',3,-.05,4,0),('sacacorchos',5,.1,6,0),('vos',7,-.2,None,0)]),
 paul=('a2a61a2b',[('cago',0,.0,1,0),('Cuatro',2,-.2,3,0),('Lo',4,-.05,5,0),('ex',7,-.4,None,0)]),
 noel=('82cbf487',[('no',0,-.05,1,0),('Zapallos',1,-.05,2,-.05),('error',2,-.05,3,0),('Feliz',6,-.1,None,0)]),
 perr=('e4db575f',[('vos',0,-.3,1,0),('error',2,-.05,3,0),('infeliz',6,-.1,None,0)]),
 pand=('7020953e',[('no',0,-.1,1,0),('error',2,-.05,3,0),('que',6,-.1,None,0)]),
 cama=('aac366cb',[('no',0,-.1,1,0),('error',2,-.05,3,0),('Vos',6,-.1,None,0)]),
 medi=('5909b28e',[('no',0,-.1,1,0),('error',2,-.05,3,0),('vos',6,-.1,None,0)]),
 sueg=('cbc2b7e5',[('no',0,-.1,1,0),('error',2,-.05,3,0),('Ahora',6,-.1,None,0)]),
 gps=('107c8120',[('pelotudo',0,-.1,1,0),('error',2,-.05,3,0),('ex',6,-.1,None,0)]),
 gimn=('e97672ca',[('escondete',0,-.1,1,0),('error',2,-.05,3,0),('vos',6,-.1,None,0)]),
 espe=('b80b2fb9',[('calmate',0,-.1,1,0),('error',2,-.05,3,0),('Tenia',6,-.1,None,0)]),
 anio=('d87e71f4',[('no',0,-.1,1,0),('error',2,-.05,3,0),('dejo',6,-.1,None,0)]),
 bala=('858efd34',[('corta',0,-.05,1,0),('Nunca',3,-.05,4,0),('Y',7,-.1,None,0)]))
import unicodedata as u,re
nr=lambda x:re.sub('[^a-z0-9]','',''.join(c for c in u.normalize('NFD',x.lower()) if not u.combining(c)))
for c in sys.argv[1:]:
    tema,F=D[c]; q=json.loads(subprocess.run(['node','-e',open(f'{M}/d_{c}.js').read()+';console.log(JSON.stringify(TL))'],capture_output=True,text=True).stdout); T=q['T']; END=q['END']
    k=lambda e,w:[z[1] for z in q['W'] if z[0]==e and z[2]==nr(w)][0 if c!='cone' or w!='Repite' else -1]
    tr=[];a=0
    for w,e,d,v,x in F:
        b=k(e,w)+d
        if b-a>.9: tr.append([round(a,2),round(b,2)])
        a=T[v]+x if v is not None else None
    if a is not None: tr.append([round(a,2),round(END-1.3,2)])
    V=dict(END=END,fin=round(END-.72,2),tema=tema,fxg=.7,voz=f'/home/claude/w/voz/{c}.mp3',cues=f'{M}/cues_{c}.py',out=f'{M}/{c}.wav',tl=f'{M}/tl_{c}.json',d=f'{M}/d_{c}.js',tramos=tr,rem=round(END-.98,2)); json.dump(V,open(f'{M}/v_{c}.json','w')); print(c,END,tr)
