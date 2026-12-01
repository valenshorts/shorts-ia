"""Estadísticas de TikTok → stats/tiktok.json + stats/tiktok.md (+ historial diario en stats/tiktok_hist/).
Usa la API oficial (Display API) con el mismo token que crosspost.py (tt_token.enc). Necesita los permisos
user.info.stats (seguidores, likes) y video.list (vistas, likes, comentarios y compartidos de cada video).
Si el token no los tiene, lo dice en stats/tiktok.md con lo que hay que hacer (agregar los permisos y reconectar).
Lo corre tt_stats.yml todos los días. Uso: python3 tt_stats.py"""
import json, os, sys, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from crosspost import _tt_load, _tt_save, _tt_token   # noqa: E402

AR = timezone(timedelta(hours=-3))
API = 'https://open.tiktokapis.com/v2'
OUT = ROOT / 'stats'
HIST = OUT / 'tiktok_hist'
HIST.mkdir(parents=True, exist_ok=True)
hoy = datetime.now(AR).strftime('%Y-%m-%d')


def api(path, token, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': f'Bearer {token}',
                                          'Content-Type': 'application/json; charset=UTF-8'},
                                 method='POST' if body is not None else 'GET')
    try:
        return json.load(urllib.request.urlopen(req, timeout=40))
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode() or '{}')


def fmt(n):
    return f'{n:,.0f}'.replace(',', '.')


key, sec = os.environ['TIKTOK_CLIENT_KEY'], os.environ['TIKTOK_CLIENT_SECRET']
t = _tt_token({'client_key': key, 'client_secret': sec, 'grant_type': 'refresh_token', 'refresh_token': _tt_load(sec)})
if t.get('refresh_token'):
    _tt_save(t['refresh_token'], sec)          # el workflow lo commitea: crosspost.py sigue usando el más nuevo
tok, scopes = t['access_token'], set((t.get('scope') or '').split(','))
print('Permisos del token:', ', '.join(sorted(scopes)))
falta = [s for s in ('user.info.stats', 'video.list') if s not in scopes]

data = {'generado': datetime.now(timezone.utc).isoformat()[:19] + 'Z', 'permisos': sorted(scopes), 'faltan': falta,
        'cuenta': {}, 'videos': []}
if 'user.info.stats' in scopes:
    u = api('/user/info/?fields=display_name,follower_count,following_count,likes_count,video_count', tok)
    data['cuenta'] = (u.get('data') or {}).get('user') or {}
if 'video.list' in scopes:
    cursor, vids = None, []
    for _ in range(15):                          # hasta 300 videos
        body = {'max_count': 20, **({'cursor': cursor} if cursor else {})}
        r = api('/video/list/?fields=id,title,video_description,create_time,duration,view_count,like_count,'
                'comment_count,share_count,share_url', tok, body)
        d = r.get('data') or {}
        vids += d.get('videos') or []
        if not d.get('has_more'):
            break
        cursor = d.get('cursor')
    for v in vids:
        data['videos'].append({
            'id': v['id'], 'fecha': datetime.fromtimestamp(v.get('create_time', 0), AR).strftime('%Y-%m-%d %H:%M'),
            'texto': (v.get('video_description') or v.get('title') or '')[:150], 'duracion': v.get('duration'),
            'vistas': v.get('view_count', 0), 'likes': v.get('like_count', 0),
            'comentarios': v.get('comment_count', 0), 'compartidos': v.get('share_count', 0),
            'url': v.get('share_url')})

(OUT / 'tiktok.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(HIST / f'{hoy}.json').write_text(json.dumps({'cuenta': data['cuenta'],
                                               'vistas': {v['id']: v['vistas'] for v in data['videos']}},
                                              ensure_ascii=False) + '\n', encoding='utf-8')

# ---------------------------------------------------------------- resumen corto
L = [f'# TikTok ({datetime.now(AR):%d/%m %H:%M})', '']
if falta:
    L += [f'⚠️ Al token le faltan permisos: {", ".join(falta)}.',
          'Hay que agregarlos en developers.tiktok.com (la app → Products: Login Kit y Display API → Scopes) y',
          'reconectar la cuenta (workflow "TikTok" con el código nuevo). Hasta entonces, sin estadísticas por API.', '']
c = data['cuenta']
prev = None
for f in sorted(HIST.glob('*.json'), reverse=True):
    if f.stem <= (datetime.now(AR) - timedelta(days=7)).strftime('%Y-%m-%d'):
        prev = json.loads(f.read_text(encoding='utf-8')); break
if c:
    linea = f'- Seguidores: {fmt(c.get("follower_count", 0))}'
    if prev and prev['cuenta'].get('follower_count') is not None:
        linea += f' ({c.get("follower_count", 0) - prev["cuenta"]["follower_count"]:+,} en 7 días)'.replace(',', '.')
    L.append(linea + f'; likes totales {fmt(c.get("likes_count", 0))}; videos públicos {c.get("video_count", 0)}.')
vs = data['videos']
if vs:
    sem = [v for v in vs if v['fecha'][:10] >= (datetime.now(AR) - timedelta(days=7)).strftime('%Y-%m-%d')]
    if sem:
        med = sorted(v['vistas'] for v in sem)[len(sem) // 2]
        L.append(f'- Últimos 7 días: {len(sem)} videos, {fmt(sum(v["vistas"] for v in sem))} vistas, mediana {fmt(med)} por video.')
    if prev:
        ganadas = sum(v['vistas'] - prev['vistas'].get(v['id'], 0) for v in vs)
        L.append(f'- Vistas ganadas en 7 días (todos los videos): {fmt(ganadas)}.')
    rate = lambda v: (v['compartidos'] + v['likes'] / 10) / max(v['vistas'], 1)
    L += ['', '## Mejores (últimos 30 videos, por vistas)']
    ult = vs[:30]
    for v in sorted(ult, key=lambda v: v['vistas'], reverse=True)[:5]:
        L.append(f'- {v["fecha"][:10]} {fmt(v["vistas"])} vistas, {fmt(v["compartidos"])} compartidos, {v["duracion"]} s: {v["texto"][:60]}')
    L += ['', '## Peores (últimos 30 videos, con más de 2 días)']
    viejos = [v for v in ult if v['fecha'][:10] <= (datetime.now(AR) - timedelta(days=2)).strftime('%Y-%m-%d')]
    for v in sorted(viejos, key=lambda v: v['vistas'])[:5]:
        L.append(f'- {v["fecha"][:10]} {fmt(v["vistas"])} vistas, {v["duracion"]} s: {v["texto"][:60]}')
    largos = [v['vistas'] for v in ult if (v['duracion'] or 0) >= 35]
    cortos = [v['vistas'] for v in ult if (v['duracion'] or 0) < 35]
    if largos and cortos:
        m = lambda x: sorted(x)[len(x) // 2]
        L += ['', f'- Mediana de vistas: videos de 35 s o más {fmt(m(largos))} ({len(largos)}) vs más cortos {fmt(m(cortos))} ({len(cortos)}).']
(OUT / 'tiktok.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
print('\n'.join(L))
