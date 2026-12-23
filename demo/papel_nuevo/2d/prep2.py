# prep2.py <carpeta> <corto>: subtitulos automaticos desde el timeline (corta por frase y largo) + html
import json,sys,re
c,v=sys.argv[1:3]; K=set((sys.argv[3] if len(sys.argv)>3 else '').lower().split(','))
R='/home/claude/shorts-ia/demo/'; b=json.load(open(f'{R}plugin/{c}/plugin.json'))['base']
tl=json.load(open(f'{R}manual/{b}/timeline.json')); W=tl['words']; sb=json.load(open(f'{R}manual/{b}/storyboard.json'))
cr={k.lower():x for k,x in (sb.get('caption_replace') or [])}
extra={'puta':'p*ta','boludo':'b*ludo','boluda':'b*luda','forro':'f*rro','concha':'c*ncha','mierda':'m*erda','pelotudo':'pel*tudo','culo':'c*lo','orto':'*rto','bolas':'b*las','cagando':'cag*ndo'}
LIG={'el','la','los','las','un','una','de','del','en','y','a','que','con','al','por','se','su','para','muy','más','le','te','lo','es','como','casi','dos','tres','sin','no','mi','tu','cuando','porque','o','cada','tiene','hay'}
def cen(x):
    k=x.lower(); y=cr.get(k,extra.get(k,x)); return y[0].upper()+y[1:] if x[0].isupper() else y
O=[];cur=[]
def cierra():
    global cur
    if cur: O.append(cur); cur=[]
for i,w in enumerate(W):
    cur.append(w); fin=re.search(r'[,.:?!;]$',w['x']); L=sum(len(q['x'])+1 for q in cur); n=W[i+1] if i+1<len(W) else None
    if fin and n and any('¿' in q['x'] for q in cur) and '?' not in w['x']: fin=None
    if fin or n is None or n['s']!=w['s']: cierra(); continue
    if L+len(n['x'])<=27 and re.search(r'[,.:?!;]$',n['x']): continue
    # corta si ya hay frase y la proxima no entra
    if L+len(n['x'])>21 and w['n'] not in LIG and len(cur)>1: cierra()
    elif L>17 and w['n'] not in LIG and len(cur)>2: cierra()
S=[]
for ch in O:
    q=[[ (re.match(r'^[¿¡]*',x['x']).group()+cen(re.sub(r'[¿¡,.:;]','',x['x']).rstrip('?!'))+(re.search(r'[?!]*$',x['x']).group())),round(x['t'],3),round(x['e'],3),int(x['n'] in K)] for x in ch]
    S.append({'a':q[0][1],'w':q})
for i,x in enumerate(S):
    e=x['w'][-1][2]; n=S[i+1]['a'] if i+1<len(S) else 99; x['b']=round(n if n-e<.6 else e+.4,3)
open(f'd_{v}.js','w').write('const SUB='+json.dumps(S,ensure_ascii=False)+';')
h=open('mant.html').read().replace('d_mant.js',f'd_{v}.js').replace('<script src="mant.js">',f'<script src="comun.js"></script><script src="{v}.js">'); open(f'{v}.html','w').write(h)
print(' | '.join(' '.join(('^' if w[3] else '')+w[0] for w in x['w']) for x in S)); print([s['a'] for s in tl['scenes']][1:],tl['total'])
