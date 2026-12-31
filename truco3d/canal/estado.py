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
if os.environ.get('IDS', '').strip() == 'ultimos':          # 31/12: lo último del canal, tal cual está en YouTube (para no subir dos veces)
    ch = yt.channels().list(part='contentDetails,snippet', mine=True).execute()['items'][0]; print('canal', ch['snippet']['title'], ch['snippet'].get('customUrl'))
    L = [i['contentDetails']['videoId'] for i in yt.playlistItems().list(part='contentDetails', playlistId=ch['contentDetails']['relatedPlaylists']['uploads'], maxResults=25).execute()['items']]
else:
    L = [] if os.environ.get('IDS', '').strip() == 'listas' else list(yid.values())
for v in yt.videos().list(part='snippet,status,contentDetails,fileDetails,processingDetails', id=','.join(L)).execute().get('items', []) if L else []:
    f = (v.get('fileDetails', {}).get('videoStreams') or [{}])[0]; m = v['snippet'].get('thumbnails', {}).get('maxres') or {}
    print('DETALLE', v['id'], repr(v['snippet']['title']), v['status']['privacyStatus'], v['status'].get('publishAt'), v['contentDetails']['duration'], v['contentDetails']['definition'],
          f"archivo {f.get('widthPixels')}x{f.get('heightPixels')}", 'proceso', v.get('processingDetails', {}).get('processingStatus'), 'miniatura propia', v['contentDetails'].get('hasCustomThumbnail'), m.get('url'))
if os.environ.get('IDS', '').strip() == 'listas':          # las listas de reproducción del canal y qué videos tiene cada una
    for p in yt.playlists().list(part='snippet,status,contentDetails', mine=True, maxResults=50).execute()['items']:
        I = yt.playlistItems().list(part='snippet', playlistId=p['id'], maxResults=50).execute()['items']
        print('LISTA', repr(p['snippet']['title']), p['status']['privacyStatus'], p['contentDetails']['itemCount'], f"https://www.youtube.com/playlist?list={p['id']}", [i['snippet']['title'][:40] for i in I][:12])
