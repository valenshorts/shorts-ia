#!/usr/bin/env python3
"""Suma la línea del juego (proyectotruco.vercel.app) a la descripción y a un comentario de videos ya públicos.
No borra nada: lee la descripción que está en YouTube y le agrega la línea arriba. Si el link ya está, no lo repite.
Uso: IDS="SONNET1 A6 OPUS1" [SOLO_VER=1] python truco3d/canal/promo_sitio.py"""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from subir import token, C
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SITIO = 'proyectotruco.vercel.app'
LINEA = '¿Te animás a ganarle a la IA? Jugá al truco gratis, sin registrarte 🃏 https://proyectotruco.vercel.app/'
CAMPOS = ('title', 'description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage')

subidos = json.loads((C / 'subidos.json').read_text(encoding='utf-8'))
yt = build('youtube', 'v3', credentials=Credentials(None, refresh_token=token(), client_id=os.environ['YT_CLIENT_ID'],
           client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token'))
canal = yt.channels().list(part='id,snippet,statistics', mine=True).execute()['items'][0]
print('canal:', canal['snippet']['title'], canal['id'], canal['statistics'])
print('bio:', repr(canal['snippet'].get('description')))
ver = bool(os.environ.get('SOLO_VER'))


def video(v):
    return yt.videos().list(part='snippet,status,statistics,contentDetails', id=v).execute()['items'][0]


def mios(v):
    """Comentarios del propio canal en el video que ya llevan el link."""
    out, pag = [], None
    while True:
        r = yt.commentThreads().list(part='snippet', videoId=v, maxResults=100, order='time', textFormat='plainText',
                                     pageToken=pag).execute()
        for t in r.get('items', []):
            s = t['snippet']['topLevelComment']['snippet']
            if s.get('authorChannelId', {}).get('value') == canal['id'] and SITIO in s['textDisplay']:
                out.append((t['id'], s['textDisplay'], s.get('moderationStatus')))
        pag = r.get('nextPageToken')
        if not pag:
            return out


mal = 0
for k in os.environ['IDS'].split():
    v = subidos[k]['youtube_id']
    x = video(v)
    sn = x['snippet']
    print(f"\n== {k} {v} {sn['title']!r} | {x['status']['privacyStatus']} | {sn['publishedAt']} | "
          f"{x['contentDetails']['duration']} | {x['statistics']}")
    if x['status']['privacyStatus'] != 'public' or sn['channelId'] != canal['id']:
        print('  no es público o no es del canal: no se toca'); mal += 1; continue
    antes, c = sn['description'], mios(v)
    print('  link en descripción:', SITIO in antes, '| comentarios con link:', c)
    if ver:
        print('  descripción:', repr(antes)); continue
    if SITIO not in antes:
        nueva = LINEA + '\n\n' + antes
        assert len(nueva) <= 5000
        yt.videos().update(part='snippet', body={'id': v, 'snippet': {
            **{a: sn[a] for a in CAMPOS if a in sn}, 'description': nueva}}).execute()
    if not c:
        r = yt.commentThreads().insert(part='snippet', body={'snippet': {'videoId': v, 'topLevelComment': {
            'snippet': {'textOriginal': LINEA}}}}).execute()
        print('  comentario puesto:', r['id'])
    time.sleep(8)
    d = video(v)['snippet']
    ok = SITIO in d['description'] and antes.strip() in d['description'] and d.get('tags') == sn.get('tags') and d['title'] == sn['title']
    c = mios(v)
    print('  CONTROL descripción:', ok, '| comentario:', c)
    mal += (not ok) + (not c)
sys.exit(1 if mal else 0)
