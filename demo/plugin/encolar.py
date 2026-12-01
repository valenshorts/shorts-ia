"""Lo corre el workflow al publicar: si el storyboard trae "idea" (yt_title, narration, etc.),
la agrega a ideas.json después del id más alto (los puteadores van juntos al principio), sin duplicar ids. Así Claude no edita ideas.json a mano.
Uso (workflow): python3 demo/plugin/encolar.py demo/plugin/<carpeta>"""
import json, sys
from pathlib import Path
folder = Path(sys.argv[1])
pj = json.loads((folder / 'plugin.json').read_text(encoding='utf-8'))
sb = json.loads((Path('demo/manual') / pj['base'] / 'storyboard.json').read_text(encoding='utf-8'))
idea = sb.get('idea')
if not idea: print('encolar: el storyboard no trae "idea", no toco ideas.json'); sys.exit(0)
ideas = json.loads(Path('ideas.json').read_text(encoding='utf-8'))
if any(str(x.get('id')) == str(pj['id']) for x in ideas): print('encolar: ya estaba', pj['id']); sys.exit(0)
idea = dict({'id': str(pj['id'])}, **idea)
import re
num = lambda x: int(re.match(r'\d+', str(x.get('id', '0'))).group()) if re.match(r'\d+', str(x.get('id', ''))) else -1
last = max(range(len(ideas)), key=lambda i: (num(ideas[i]), i)) if ideas else -1
ideas.insert(last + 1, idea)
Path('ideas.json').write_text(json.dumps(ideas, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('encolar: agregado', pj['id'], 'en la posición', last + 1)
