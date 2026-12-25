#!/usr/bin/env python3
"""Solo lee: estado en YouTube de videos del canal de truco (privacidad, publishAt, procesamiento, rechazo).
Uso: IDS="P6 P4-M3 Tgf_PBPVLJo" python truco3d/canal/estado.py  (ids de la cola o ids de YouTube)"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from subir import token, C
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
subidos = json.loads((C / 'subidos.json').read_text(encoding='utf-8'))
ids = os.environ.get('IDS', '').split()
yid = {k: subidos[k]['youtube_id'] if k in subidos else k for k in ids}
yt = build('youtube', 'v3', credentials=Credentials(None, refresh_token=token(), client_id=os.environ['YT_CLIENT_ID'],
           client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token'))
r = yt.videos().list(part='snippet,status,statistics', id=','.join(yid.values())).execute()
vistos = {v['id']: v for v in r.get('items', [])}
for k, v in yid.items():
    x = vistos.get(v)
    if not x:
        print(f'{k} ({v}): NO APARECE en el canal'); continue
    s = x['status']
    print(f"{k} ({v}): {x['snippet']['title']!r} | {s.get('privacyStatus')} | publishAt {s.get('publishAt')} | "
          f"subida {s.get('uploadStatus')} {s.get('rejectionReason', '')} | vistas {x['statistics'].get('viewCount')} | "
          f"publicado {x['snippet'].get('publishedAt')} | insertar {s.get('embeddable')} | vistas públicas {s.get('publicStatsViewable')}")
