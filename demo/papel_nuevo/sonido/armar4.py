# armar4.py <corto> <tema> '[["palabra",escena,corrimiento,escena_que_vuelve|null,corr],...]' : v_<corto>.json para los clasicos (voz separada)
import json,sys,subprocess,re,unicodedata as u
M='/home/claude/m'; c,tema,F=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]); q=json.loads(subprocess.run(['node','-e',open(f'd_{c}.js').read()+';console.log(JSON.stringify(TL))'],capture_output=True,text=True).stdout); T,END=q['T'],q['END']
nr=lambda x:re.sub('[^a-z0-9]','',''.join(k for k in u.normalize('NFD',x.lower()) if not u.combining(k)))
tr=[];a=0
for w,e,d,v,x in F:
    b=[z[1] for z in q['W'] if z[0]==e and z[2]==nr(w)][0]+d
    if b-a>.9: tr.append([round(a,2),round(b,2)])
    a=T[v]+x if v is not None else None
if a is not None: tr.append([round(a,2),round(END-1.3,2)])
fin=json.load(open(f'tl_{c}.json'))['words'][-1]['e']
json.dump(dict(END=END,fin=round(fin+.12,2),tema=tema,fxg=.68,voz=f'{M}/voz/{c}.wav',cues=f'{M}/cues_{c}.py',out=f'{M}/{c}.wav',tl=f'{M}/tl_{c}.json',d=f'{M}/d_{c}.js',tramos=tr,rem=round(END-.98,2)),open(f'v_{c}.json','w')); print(c,END,tr)
