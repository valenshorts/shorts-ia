#!/usr/bin/env python3
"""Solo lee: visitas, me gusta, comentarios y (si el permiso alcanza) retención de todo Proyecto Truco en YouTube e Instagram.
Escribe stats/truco_numeros.json. No renueva ni guarda tokens."""
import datetime as dt, json, os, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from subir import token, C
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import instagram as ig
S = json.loads((C / 'subidos.json').read_text(encoding='utf-8'))
G = json.loads((C / 'ig_subidos.json').read_text(encoding='utf-8'))
out = {'leido': dt.datetime.now(dt.timezone.utc).isoformat()[:19] + 'Z', 'videos': {k: {} for k in S}, 'avisos': []}
cred = Credentials(None, refresh_token=token(), client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'],
                   token_uri='https://oauth2.googleapis.com/token')
yt = build('youtube', 'v3', credentials=cred, cache_discovery=False)
ch = yt.channels().list(part='statistics,contentDetails,snippet', mine=True).execute()['items'][0]
out['canal'] = {**ch['statistics'], 'nombre': ch['snippet']['title']}
pl, todos, tok = ch['contentDetails']['relatedPlaylists']['uploads'], [], None
while True:
    r = yt.playlistItems().list(part='contentDetails', playlistId=pl, maxResults=50, pageToken=tok).execute()
    todos += [x['contentDetails']['videoId'] for x in r['items']]; tok = r.get('nextPageToken')
    if not tok: break
de = {v['youtube_id']: k for k, v in S.items()}
for v in de:
    if v not in todos: todos.append(v)
for i in range(0, len(todos), 50):
    for x in yt.videos().list(part='snippet,status,statistics,contentDetails', id=','.join(todos[i:i + 50])).execute()['items']:
        k = de.get(x['id'], 'yt:' + x['id'])
        out['videos'].setdefault(k, {})['yt'] = {'id': x['id'], 'titulo': x['snippet']['title'], 'publicado': x['snippet']['publishedAt'],
            'sale': x['status'].get('publishAt'), 'estado': x['status']['privacyStatus'], 'dur': x['contentDetails'].get('duration'),
            **{a: int(x['statistics'].get(b, 0)) for a, b in (('vistas', 'viewCount'), ('likes', 'likeCount'), ('com', 'commentCount'))}}
try:
    ya = build('youtubeAnalytics', 'v2', credentials=cred, cache_discovery=False)
    r = ya.reports().query(ids='channel==MINE', startDate='2026-12-09', endDate=dt.date.today().isoformat(),
        metrics='views,engagedViews,averageViewDuration,averageViewPercentage,shares,subscribersGained', dimensions='video', sort='-views', maxResults=200).execute()
    for row in r.get('rows', []):
        k = de.get(row[0], 'yt:' + row[0]); out['videos'].setdefault(k, {})['yt_an'] = dict(zip([c['name'] for c in r['columnHeaders']], row))
except Exception as e:
    out['avisos'].append('YouTube Analytics: ' + str(e)[:300])
t = None
try:
    t = ig._ssl(['-d'], ig.ENC.read_text().strip() + '\n')
except Exception:
    pass
t = t or os.environ.get('IG_TOKEN_TRUCO', '').strip()
def pedir(p, **q):
    try:
        with urllib.request.urlopen(f"{ig.API}/{p}?" + urllib.parse.urlencode({**q, 'access_token': t}), timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {'error': e.read().decode(errors='replace')[:250].replace(t, '***')}
if t:
    out['ig_cuenta'] = {k: v for k, v in pedir('me', fields='username,followers_count,media_count').items()}
    falla = 0
    for k, v in G.items():
        if not isinstance(v, dict) or 'ig_id' not in v: continue
        m = pedir(v['ig_id'], fields='like_count,comments_count,timestamp,permalink')
        if falla < 3:
            n = pedir(v['ig_id'] + '/insights', metric='views,reach,saved,shares,ig_reels_avg_watch_time')
            if 'error' in n: falla += 1; out['avisos'].append(f"IG {k}: {n['error']}")
            m.update({d['name']: (d.get('values') or [{}])[0].get('value') for d in n.get('data', [])})
        out['videos'].setdefault(k, {})['ig'] = m
Path('stats').mkdir(exist_ok=True)
Path('stats/truco_numeros.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(out['canal'], out.get('ig_cuenta'), out['avisos'][:4])
