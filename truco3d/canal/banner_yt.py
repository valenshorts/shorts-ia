#!/usr/bin/env python3
"""Pone marca/elegido/banner.jpg como banner del canal de YouTube de truco y suma el crédito de las cartas a la
descripción del canal. Guarda antes lo que había (marca/elegido/antes.json y banner_antes.jpg). La foto de perfil no se
puede cambiar por la API: va a mano en YouTube Studio."""
import json, os, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from subir import token, C, CFG
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
D = C / 'marca' / 'elegido'
yt = build('youtube', 'v3', credentials=Credentials(None, refresh_token=token(), client_id=os.environ['YT_CLIENT_ID'],
           client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token'))
leer = lambda: yt.channels().list(part='id,snippet,brandingSettings', mine=True).execute()['items']
canales = leer(); assert len(canales) == 1, 'no hay un único canal'
c = canales[0]
if 'truco' not in c['snippet']['title'].lower():
    sys.exit(f"El token es de otro canal ({c['snippet']['title']}): no toco nada")
viejo = c['brandingSettings'].get('image', {}).get('bannerExternalUrl')
if not (D / 'antes.json').exists():
    (D / 'antes.json').write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding='utf-8')
    for url, f in ((viejo and viejo + '=w2560', 'banner_antes.jpg'), (c['snippet']['thumbnails']['high']['url'], 'perfil_antes.jpg')):
        if url:
            try: (D / f).write_bytes(urllib.request.urlopen(url, timeout=60).read())
            except Exception as e: print('no pude guardar', f, e)
url = yt.channelBanners().insert(body={}, media_body=MediaFileUpload(str(D / 'banner.jpg'), mimetype='image/jpeg')).execute()['url']
b = c['brandingSettings']; ch = b['channel']; desc = ch.get('description', '')
if 'Basquetteur' not in desc:
    desc = (desc.rstrip() + '\n\n' + CFG['credito_cartas']).strip()
    if len(desc) <= 1000: ch['description'] = desc
    else: print('El crédito no entra en la descripción (máximo 1000)')
b['image'] = {'bannerExternalUrl': url}
yt.channels().update(part='brandingSettings', body={'id': c['id'], 'brandingSettings': b}).execute()
n = leer()[0]
(D / 'despues.json').write_text(json.dumps(n, ensure_ascii=False, indent=1), encoding='utf-8')
print('Canal:', n['snippet']['title'], n['id']); print('Banner:', viejo, '->', n['brandingSettings'].get('image'))
print('Descripción:', n['brandingSettings']['channel'].get('description'))
