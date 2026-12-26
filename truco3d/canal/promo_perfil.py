#!/usr/bin/env python3
"""Con el OK de Valentín (26/12 18:11 UTC): suma el juego a la bio de YouTube (BIO=1) y la línea a los shorts (SHORTS="ids").
Lee lo que está en YouTube y solo agrega: no borra ni cambia nada más. Si ya está, no lo repite."""
import os, sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from subir import token, C
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

BIO = '🎮 Jugá gratis contra El Nuevo y El Veterano: https://proyectotruco.vercel.app/'
SHORT = '🎮 Jugá gratis contra El Nuevo y El Veterano: el link está en el perfil del canal.'
CAMPOS = ('title', 'description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage')
yt = build('youtube', 'v3', credentials=Credentials(None, refresh_token=token(), client_id=os.environ['YT_CLIENT_ID'],
           client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token'))


def canal():
    return yt.channels().list(part='id,brandingSettings', mine=True).execute()['items'][0]


def video(v):
    return yt.videos().list(part='snippet,status', id=v).execute()['items'][0]


def sumar(txt, linea):
    """La línea va justo antes del renglón de hashtags."""
    r = txt.split('\n')
    i = next((n for n, x in enumerate(r) if x.startswith('#')), len(r))
    while i > 0 and not r[i - 1].strip():
        i -= 1
    return '\n'.join(r[:i] + [linea] + r[i:])


mal = 0
if os.environ.get('BIO'):
    c = canal(); b = c['brandingSettings']; antes = json.loads(json.dumps(b))
    if 'proyectotruco.vercel.app' not in b['channel'].get('description', ''):
        b['channel']['description'] = BIO + '\n' + b['channel'].get('description', '')
        assert len(b['channel']['description']) <= 1000, len(b['channel']['description'])
        yt.channels().update(part='brandingSettings', body={'id': c['id'], 'brandingSettings': b}).execute()
        time.sleep(6)
    d = canal()['brandingSettings']
    igual = all(d['channel'].get(k) == v for k, v in antes['channel'].items() if k != 'description')
    ok = BIO in d['channel']['description'] and antes['channel']['description'].strip() in d['channel']['description'] and igual
    print('BIO ok:', ok, repr(d['channel']['description'])); mal += not ok
subidos = json.loads((C / 'subidos.json').read_text(encoding='utf-8'))
for k in os.environ.get('SHORTS', '').split():
    v = subidos[k]['youtube_id']; x = video(v); sn, st = x['snippet'], x['status']
    if SHORT not in sn['description']:
        yt.videos().update(part='snippet', body={'id': v, 'snippet': {
            **{a: sn[a] for a in CAMPOS if a in sn}, 'description': sumar(sn['description'], SHORT)}}).execute()
        time.sleep(2)
    y = video(v); d = y['snippet']
    ok = (SHORT in d['description'] and d['description'].replace(SHORT + '\n', '', 1).strip() == sn['description'].replace(SHORT + '\n', '', 1).strip()
          and d['title'] == sn['title'] and d.get('tags') == sn.get('tags')
          and y['status'].get('publishAt') == st.get('publishAt') and y['status']['privacyStatus'] == st['privacyStatus'])
    print(f"SHORT {k} {v} ok: {ok} | {y['status']['privacyStatus']} | sale {y['status'].get('publishAt')}")
    mal += not ok
    if k == os.environ['SHORTS'].split()[0]:
        print(repr(d['description']))
sys.exit(1 if mal else 0)
