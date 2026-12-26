# prep3.py <corto>: timeline (real si esta voz/<corto>.json, si no estimado) + subtitulos + html
import json,sys,re,os,unicodedata
sys.path[:0]=['/home/claude/w']; from guiones import G as GG
try:
    from consejos import C as CC
except Exception: CC=[]
v=sys.argv[1]; g=[x for x in list(GG)+list(CC) if x[0]==v][0]; esc=g[-1]; K=set(' '.join(g[5]).lower().split()) if any(x[0]==v for x in CC) else set(g[6].split(',')); W='/home/claude/w/'
nn=lambda s:re.sub(r'[^\wáéíóúñü]','',s.lower())
toks=[(i,x) for i,s in enumerate(esc) for x in s.split()]
real=os.path.exists(f'{W}voz/{v}.json')
if real:
    st=json.load(open(f'{W}voz/{v}.json')); assert len(st)-1==len(toks),(len(st),len(toks)); fin=st[-1]; st=st[:-1]
else:
    st=[];t=0
    for i,x in toks: st.append(round(t,3)); t+=.052*len(nn(x))+.06+(.34 if re.search(r'[.?!:]$',x) else .12 if x.endswith(',') else 0)
    fin=t
WW=[]
for j,((i,x),a) in enumerate(zip(toks,st)):
    n=st[j+1] if j+1<len(st) else fin; e=max(a+.04,min(n-.04,a+.085*len(nn(x))+.12)) if j+1<len(st) else fin
    WW.append(dict(s=i,t=a,e=round(e,3),x=x,n=nn(x)))
T=[min(w['t'] for w in WW if w['s']==i) for i in range(len(esc))]; END=round(fin+1.0,2)
tl=dict(scenes=[dict(key=f'e{i+1}',a=T[i],b=T[i+1] if i+1<len(T) else END) for i in range(len(T))],words=WW,total=END); json.dump(tl,open(f'tl_{v}.json','w'),ensure_ascii=False,indent=1)
cr={k.lower():x for k,x in json.load(open(W+'cr.json'))}; cr['voitek']='wojtek'
cr.update({'pija':'p*ja','coge':'c*ge','cogen':'c*gen','cogieron':'c*gieron','cogés':'c*gés','coger':'c*ger','cagarte':'c*garte','cagaron':'c*garon','cagó':'c*gó','caca':'caca','culo':'c*lo','agujero':'agujero','puta':'p*ta','cagazo':'c*gazo','cagones':'c*gones','meo':'meo','mea':'mea','enfermo':'enfermo'})
LIG={'el','la','los','las','un','una','de','del','en','y','a','que','con','al','por','se','su','para','muy','más','le','te','lo','es','como','casi','dos','tres','sin','no','mi','tu','cuando','porque','o','cada','tiene','hay','ni','si'}
def cen(x):
    y=cr.get(x.lower(),x); return y[0].upper()+y[1:] if x[:1].isupper() else y
LIB=dict(noel=['cons','paul','cons2'],perr=['cons','cons2'],pand=['cons','cons2'],cama=['cons','elef','toro','cons2'],medi=['cons','cons2'],sueg=['cons','tigr','cons2'],gps=['cons','cone','toro','cons2'],gimn=['cons','lobo','cons2'],espe=['cons','wojt','chan','cons2'],anio=['cons','elef','cons2'])
O=[];cur=[]
def cierra():
    global cur
    if cur: O.append(cur); cur=[]
for i,w in enumerate(WW):
    cur.append(w); f=re.search(r'[,.:?!;]$',w['x']); L=sum(len(q['x'])+1 for q in cur); n=WW[i+1] if i+1<len(WW) else None
    if f and n and any('¿' in q['x'] for q in cur) and '?' not in w['x']: f=None
    if f or n is None or n['s']!=w['s']: cierra(); continue
    if L+len(n['x'])<=27 and re.search(r'[,.:?!;]$',n['x']): continue
    if L+len(n['x'])>21 and w['n'] not in LIG and len(cur)>1: cierra()
    elif L>17 and w['n'] not in LIG and len(cur)>2: cierra()
SS=[]
for ch in O:
    q=[[re.match(r'^[¿¡]*',x['x']).group()+cen(re.sub(r'[¿¡,.:;?!]','',x['x']))+re.search(r'[?!]*',re.sub(r'^.*?([?!]*)[.,:;]*$',r'\1',x['x'])).group(),round(x['t'],3),round(x['e'],3),int(x['n'] in K)] for x in ch]
    SS.append({'a':q[0][1],'w':q})
for i,x in enumerate(SS):
    e=x['w'][-1][2]; n=SS[i+1]['a'] if i+1<len(SS) else 99; x['b']=round(n if n-e<.6 else e+.4,3)
z=lambda s:re.sub(r'[^a-z0-9ñ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('ñ','\1')) if not unicodedata.combining(c)).replace('\1','n'))
open(f'd_{v}.js','w').write('const SUB='+json.dumps(SS,ensure_ascii=False)+';\nconst TL='+json.dumps(dict(T=T,END=END,W=[[w['s'],w['t'],z(w['n'])] for w in WW]))+';')
h=open('mant.html').read().replace('d_mant.js',f'd_{v}.js').replace('<script src="mant.js">',f'<script src="comun.js"></script><script src="tanda.js"></script>'+''.join(f'<script src="{x}.js"></script>' for x in LIB.get(v,[]))+f'<script src="{v}.js">')
open(f'{v}.html','w').write(h)
if '-q' not in sys.argv: print(' | '.join(' '.join(('^' if w[3] else '')+w[0] for w in x['w']) for x in SS)); print('REAL' if real else 'ESTIMADO',[round(t,2) for t in T],END)
