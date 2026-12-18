#!/usr/bin/env python3
"""Borra de YouTube videos del canal de truco y los saca de la cola, para que no se vuelvan a subir.

Uso: BORRAR="T001" python truco3d/canal/borrar.py  (ids de cola.json, separados por espacio)
Solo borra el youtube_id anotado en subidos.json para ese id, y solo si el título en YouTube coincide.
Lo borrado queda anotado en borrados.json.
"""
import datetime as dt, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from subir import token, C

ids = os.environ.get('BORRAR', '').split()
if not ids:
    sys.exit('Falta BORRAR')
cola = json.loads((C / 'cola.json').read_text(encoding='utf-8'))
subidos = json.loads((C / 'subidos.json').read_text(encoding='utf-8'))
bp = C / 'borrados.json'
borrados = json.loads(bp.read_text(encoding='utf-8')) if bp.exists() else {}
rt = token()
if not rt:
    sys.exit('Canal de truco sin conectar')
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
yt = build('youtube', 'v3', credentials=Credentials(None, refresh_token=rt, client_id=os.environ['YT_CLIENT_ID'],
           client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token'))
fallas = 0
for k in ids:
    v = subidos.get(k)
    if not v:
        print(f'{k}: no está en subidos.json, no borro nada'); fallas += 1; continue
    vid = v['youtube_id']
    items = yt.videos().list(part='snippet,status', id=vid).execute().get('items', [])
    if items:
        titulo = items[0]['snippet']['title']
        if not titulo.startswith(v['titulo']):
            print(f'{k}: el título en YouTube ({titulo!r}) no coincide con {v["titulo"]!r}, no borro'); fallas += 1; continue
        yt.videos().delete(id=vid).execute()
        print(f'{k}: borrado {vid} ({titulo}, estaba {items[0]["status"]["privacyStatus"]})')
    else:
        print(f'{k}: {vid} ya no existe en YouTube')
    borrados[k] = {**v, 'borrado': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
    del subidos[k]
    cola = [x for x in cola if x['id'] != k]
(C / 'cola.json').write_text(json.dumps(cola, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(C / 'subidos.json').write_text(json.dumps(subidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
bp.write_text(json.dumps(borrados, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
sys.exit(1 if fallas else 0)
