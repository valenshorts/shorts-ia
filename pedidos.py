"""Junta los pedidos de temas de los comentarios (YouTube + Instagram) → pedidos.json.
El comentario fijado de cada Short pregunta "¿Qué tema querés para mañana?": acá se guardan las respuestas que piden algo.
Lo corre pedidos.yml todos los días. Claude lee pedidos.json (o `canal.py estado`) y marca "hecho": true al usarlos.
Uso: python3 pedidos.py"""
import json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
CANAL = 'UCevywRXO6-rBi6qy_6KRoeQ'
ULTIMOS = 40                      # videos más nuevos que se miran en cada red
PIDE = re.compile(r'\b(hac[eé]|hagan|haz|hacer|pod[eé]s|podr[ií]as?|quiero|quisiera|qu[eé] tal|video (de|sobre)|'
                  r'uno (de|sobre)|habl[aá]|hablen|explic|pr[oó]xim[oa]|ma[ñn]ana|tema|sub[ií]|pedido|por qu[eé])\b',
                  re.I)
NO = re.compile(r'^\W*(s[ií]+|no+|ya lo sab[ií]a|jaja+|ja+|xd+|primero|first)\W*$', re.I)

out_p, visto_p = ROOT / 'pedidos.json', ROOT / 'pedidos_visto.json'   # visto aparte: pedidos.json queda chico
data = json.loads(out_p.read_text(encoding='utf-8')) if out_p.exists() else {'pedidos': []}
lista_visto = json.loads(visto_p.read_text()) if visto_p.exists() else data.pop('visto', [])
data.pop('visto', None)
visto = set(lista_visto)
nuevos = []


def es_pedido(t):
    t = t.strip()
    return 6 <= len(t) <= 300 and not NO.match(t) and bool(PIDE.search(t))


def anotar(red, cid, video, autor, texto, fecha):
    if cid in visto:
        return
    visto.add(cid); lista_visto.append(cid)
    if es_pedido(texto):
        p = {'id': cid, 'red': red, 'video': video, 'autor': autor, 'texto': texto.strip()[:300],
             'fecha': fecha[:10], 'hecho': False}
        data['pedidos'].append(p); nuevos.append(p)


done = json.loads((ROOT / 'done.json').read_text(encoding='utf-8'))
ig_done = json.loads((ROOT / 'ig_done.json').read_text(encoding='utf-8'))
ahora = datetime.now(timezone.utc).isoformat()

# ---------------------------------------------------------------- YouTube
try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from stats import yt_refresh_token
    creds = Credentials(None, refresh_token=yt_refresh_token(), client_id=os.environ['YT_CLIENT_ID'],
                        client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token')
    yt = build('youtube', 'v3', credentials=creds, cache_discovery=False)
    vids = [(k, v['youtube_id']) for k, v in done.items()
            if v.get('youtube_id') and (v.get('publish_at') or '') <= ahora]
    for k, vid in vids[-ULTIMOS:]:
        try:
            res = yt.commentThreads().list(part='snippet', videoId=vid, maxResults=100,
                                           textFormat='plainText', order='time').execute()
        except Exception as e:
            print(f'[yt] {k}: {str(e)[:120]}'); continue
        for it in res.get('items', []):
            s = it['snippet']['topLevelComment']['snippet']
            if (s.get('authorChannelId') or {}).get('value') == CANAL:
                continue
            anotar('youtube', it['id'], k, s.get('authorDisplayName', '?').lstrip('@'),
                   s.get('textDisplay', ''), s.get('publishedAt', ''))
except Exception as e:
    print('[yt] no pude leer comentarios:', str(e)[:200])

# ---------------------------------------------------------------- Instagram
try:
    from igtoken import load
    tok = load()
    if not tok:
        raise RuntimeError('sin token')
    for k, v in list(ig_done.items())[-ULTIMOS:]:
        url = (f'https://graph.instagram.com/v23.0/{v["ig_id"]}/comments?' +
               urllib.parse.urlencode({'fields': 'id,text,username,timestamp', 'access_token': tok}))
        try:
            res = json.load(urllib.request.urlopen(url, timeout=30))
        except Exception as e:
            print(f'[ig] {k}: {str(e)[:120]}'); continue
        for c in res.get('data', []):
            if c.get('username') == 'elporquedetodo.ok':
                continue
            anotar('instagram', c['id'], k, c.get('username', '?'), c.get('text', ''), c.get('timestamp', ''))
except Exception as e:
    print('[ig] no pude leer comentarios:', str(e)[:200])

visto_p.write_text(json.dumps(lista_visto[-5000:]) + '\n', encoding='utf-8')
data['actualizado'] = ahora[:16]
out_p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
pend = [p for p in data['pedidos'] if not p['hecho']]
print(f'pedidos: {len(nuevos)} nuevos, {len(pend)} sin hacer')
for p in nuevos:
    print(f'  [{p["red"]}] {p["autor"]} (video {p["video"]}): {p["texto"][:100]}')
