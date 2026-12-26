# prep4.py <corto> "palabras,clave" [fin_en_segundos_de_voz]: para REHACER videos viejos. Usa voz/<corto>.json (timeline del repo) y voz/<corto>.wav (voz separada con sep.py)
import json,sys,re,unicodedata,subprocess
v=sys.argv[1]; K=set(sys.argv[2].lower().split(',')); corte=float(sys.argv[3]) if len(sys.argv)>3 else None
tl=json.load(open(f'voz/{v}.json')); WW=tl['words']
if corte: WW=[w for w in WW if w['t']<corte]
src=open('prep3.py').read(); ns={'json':json,'re':re}
fin=WW[-1]['e']; END=round(fin+1.0,2); NE=max(w['s'] for w in WW)+1
T=[min(w['t'] for w in WW if w['s']==i) for i in range(NE)]; T[0]=0
json.dump(dict(scenes=[dict(key=f'e{i+1}',a=T[i],b=T[i+1] if i+1<NE else END) for i in range(NE)],words=WW,total=END),open(f'tl_{v}.json','w'),ensure_ascii=False)
cr={'hijo de puta':'','puta':'p*ta','boludo':'b*ludo','boluda':'b*luda','forro':'f*rro','forra':'f*rra','forros':'f*rros','forras':'f*rras','concha':'c*ncha','reconcha':'rec*ncha','reputa':'rep*ta','mierda':'m*erda','mierdita':'m*erdita','pelotudo':'pel*tudo','pelotuda':'pel*tuda','pelotas':'pel*tas','culo':'c*lo','orto':'*rto','ano':'*no','cagando':'cag*ndo','cagar':'c*gar','cagarse':'c*garse','cagándola':'cag*ndola','cagada':'c*gada','caga':'c*ga','cagó':'c*gó','soretes':'s*retes','sorete':'s*rete','turra':'t*rra','turro':'t*rro','turras':'t*rras','carajo':'car*jo','pito':'p*to','coge':'c*ge','testículos':'test*culos','pajeros':'p*jeros','huevo':'huevo','guacho':'g*acho'}
exec(src[src.index('LIG={'):src.index('def cen')]); 
def cen(x):
    y=cr.get(x.lower(),x); return y[0].upper()+y[1:] if x[:1].isupper() else y
a=src.index('O=[];cur=[]'); b=src.index('z=lambda s'); exec(src[a:b])
z=lambda s:re.sub(r'[^a-z0-9ñ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('ñ','\1')) if not unicodedata.combining(c)).replace('\1','n'))
open(f'd_{v}.js','w').write('const SUB='+json.dumps(SS,ensure_ascii=False)+';\nconst TL='+json.dumps(dict(T=T,END=END,W=[[w['s'],w['t'],z(w['n'])] for w in WW]))+';')
L=sys.argv[4].split(',') if len(sys.argv)>4 and sys.argv[4] else []
h=open('mant.html').read().replace('d_mant.js',f'd_{v}.js').replace('<script src="mant.js">','<script src="comun.js"></script><script src="tanda.js"></script><script src="clas.js"></script>'+''.join(f'<script src="{x}.js"></script>' for x in L)+f'<script src="{v}.js">'); open(f'{v}.html','w').write(h)
print(' | '.join(' '.join(('^' if w[3] else '')+w[0] for w in x['w']) for x in SS)); print([round(t,2) for t in T],END)
for i in range(NE): print(i,' '.join(f"{w['x']}@{w['t']-T[i]:.1f}" for w in WW if w['s']==i))
