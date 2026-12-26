# guardar.py <corto> : deja el clasico terminado en el repo (SIN encolar) y en /mnt/project-files. Reusable.
import sys,json,os,shutil,subprocess as sp
sys.path.insert(0,'/home/claude/m'); from clas_datos import D
R='/home/claude/shorts-ia'; M='/home/claude/m'; P='/mnt/project-files/boludatos/clasicos_2612'; v=sys.argv[1]; d=D[v]; c=d['c']; b=c+'_2612'; os.chdir(R); sys.path.insert(0,R)
import canal
pj=f'demo/plugin/{c}/plugin.json'; iid=json.load(open(pj))['id'] if os.path.exists(pj) else str(canal.proximo_id())
vj=json.load(open(f'demo/manual/{d["de"]}/storyboard.json')); tl=json.load(open(f'{M}/tl_{v}.json')); W=tl['words']
sc=[dict(key=e['key'],text=' '.join(w['x'] for w in W if w['s']==i)) for i,e in enumerate(vj.get('scenes') or vj['escenas'])]; sc=[s for s in sc if s['text']]
for s in sc: s['text']=s['text'][0].upper()+s['text'][1:]; s['text']=s['text'] if s['text'][-1] in '.?!' else s['text'].rstrip(',:')+'.'
sb=dict(id=iid,title=d['title'],nota=f'Clásico rehecho en papel nuevo (Valentín 26/12). Misma voz que {d["de"]}, 0 créditos. {d["recorte"]} SIN ENCOLAR: espera que Valentín lo vea.',pause=.12,tail=.3,scenes=sc,keywords=vj['keywords'],caption_replace=vj['caption_replace'],estrella=True,
 idea=dict(title=d['title'],yt_title=d['yt'],narration=' '.join(s['text'] for s in sc),scenes=[dict(image='cartoon '+d['nom'].lower())],tags=d['tags'],playlist='Animales increíbles',highlight=d['hl'],question=d['q'],tiktok=d['tt']))
for x in(f'demo/manual/{b}',f'demo/plugin/{c}',P): os.makedirs(x,exist_ok=True)
json.dump(sb,open(f'demo/manual/{b}/storyboard.json','w'),ensure_ascii=False,indent=1); json.dump(tl,open(f'demo/manual/{b}/timeline.json','w'),ensure_ascii=False)
sp.run(['ffmpeg','-v','error','-y','-i',f'{M}/voz/{v}.wav','-t',str(json.load(open(f'{M}/v_{v}.json'))['fin']),'-c:a','aac','-b:a','192k',f'demo/manual/{b}/voz_sola.m4a'],check=True)
json.dump(dict(base=b,id=iid),open(pj,'w')); open(f'demo/plugin/{c}/qa.txt','w').close(); shutil.copy('demo/plugin/panda_nuevo/PAPEL_NUEVO',f'demo/plugin/{c}/PAPEL_NUEVO'); shutil.copy(f'{M}/out_{v}.mp4',f'demo/plugin/{c}/video.mp4'); shutil.copy(f'{M}/out_{v}.mp4',f'{P}/Clasico {d["nom"].lower()}.mp4')
print(sp.run(['python3','canal.py','miniatura',c,*d['mini']],capture_output=True,text=True)); shutil.copy(f'manual/miniaturas/{iid}.jpg',f'{P}/Miniatura {d["nom"].lower()}.jpg')
N='demo/papel_nuevo'
for x,y in((f'{v}.js','2d'),(f'{v}.html','2d'),(f'd_{v}.js','2d'),('mar4.js','2d'),('shoot_nc.js','2d'),('hoja.sh','2d'),('filmar.sh','2d'),(f'cues_{v}.py','sonido'),(f'v_{v}.json','sonido'),('banco.py','sonido'),('mezcla2.py','sonido'),('tapa.py','sonido'),('previa4.py','sonido'),('medir.sh','2d'),('junta2.sh','2d'),('armar4.py','sonido'),('acento.py','sonido'),('clas_datos.py','sonido'),('guardar.py','sonido')): shutil.copy(f'{M}/{x}',f'{N}/{y}/{x}')
import re
for x in re.findall(r'src="([a-z0-9_]+\.js)"',open(f'{M}/{v}.html').read()): shutil.copy(f'{M}/{x}',f'{N}/2d/{x}')
shutil.copy('/home/claude/w/sep_ort.py',f'{N}/sonido/sep_ort.py'); L=open(f'{N}/LEEME.md').read(); f=f'| {iid} | {c} ({v}), clásico rehecho, SIN ENCOLAR | {d["nt"]} ({d["tema"]}) | A |\n'
if f'| {iid} |' not in L: L=L.replace('| 211 | pingüino',f+'| 211 | pingüino'); open(f'{N}/LEEME.md','w').write(L)
print('id',iid,sb['idea']['narration'])
