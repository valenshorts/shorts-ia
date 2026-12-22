#!/usr/bin/env python3
"""Retención real por escena (Valentín, 09/12): ¿qué tipo de frase hace que la gente se vaya y cuál la engancha?

Para cada video hecho a mano que salió COMPLETO en YouTube, baja la curva de retención (YouTube Analytics,
audienceWatchRatio por cada 1% del video), la cruza con las escenas (demo/manual/<base>/timeline.json) y calcula la
"fuga" de cada escena: qué parte de la gente que estaba se fue, por segundo. Guarda:
  stats/escenas.json   una fila por escena (video, clave, texto, duración, fuga, rasgos)
  stats/retencion.md   qué rasgos espantan y cuáles enganchan + las 10 peores y las 10 mejores escenas
corto.py usa stats/escenas.json para elegir qué escenas sacar en la versión de YouTube.
Corre los lunes con el workflow retencion.yml (necesita los secretos de YouTube, igual que stats.py).
"""
import datetime as dt, json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import corto  # noqa: E402

NUMEROS = set('dos tres cuatro cinco seis siete ocho nueve diez once doce quince veinte treinta cuarenta cincuenta '
              'sesenta setenta ochenta noventa cien ciento doscientos trescientos quinientos mil millón millones '
              'millon tonelada toneladas kilos metros kilómetros grados'.split())


def rasgos(texto, dur, pos, n):
    t = texto.lower()
    p = corto.puteadas(texto)
    return {
        'numero': bool(re.search(r'\d', t)) or any(w in NUMEROS for w in re.findall(r'\w+', t)),
        'sin_puteada': p == 0,
        'varias_puteadas': p >= 2,
        'larga': dur > 6.0,
        'pregunta': '?' in t,
        'saludo': bool(corto.SALUDO.search(texto)),
        'primera': pos == 0,
        'ultima': pos == n - 1,
    }


def videos_completos():
    """(id, youtube_id, carpeta, base) de los hechos a mano que salieron enteros en YouTube."""
    done = json.loads((ROOT / 'done.json').read_text(encoding='utf-8'))
    por_id = {}
    for pj in ROOT.glob('demo/plugin/*/plugin.json'):
        try:
            d = json.loads(pj.read_text(encoding='utf-8'))
            por_id[str(d['id'])] = (pj.parent.name, d['base'])
        except Exception:
            pass
    ahora = dt.datetime.now(dt.timezone.utc).isoformat()
    out = []
    for i, v in done.items():
        if v.get('style') != 'manual' or not v.get('youtube_id') or i not in por_id:
            continue
        if v.get('publish_at', '') > ahora:
            continue
        if '2026-12-10' <= v.get('date', '') <= '2026-12-22':
            continue  # del 10/12 al 22/12 a YouTube fue el corto (manual/yt/): la curva no corresponde al timeline completo
        c, b = por_id[i]
        if (ROOT / 'demo' / 'manual' / b / 'timeline.json').exists():
            out.append((i, v['youtube_id'], c, b))
    return out


def curva(ya, vid, hasta):
    res = ya.reports().query(ids='channel==MINE', startDate='2026-10-01', endDate=hasta, metrics='audienceWatchRatio',
                             dimensions='elapsedVideoTimeRatio', filters=f'video=={vid}', maxResults=200).execute()
    return [(float(x), float(r)) for x, r in res.get('rows', []) or []]


def en(curv, x):
    if not curv:
        return 0.0
    if x <= curv[0][0]:
        return curv[0][1]
    for (x0, y0), (x1, y1) in zip(curv, curv[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / ((x1 - x0) or 1)
    return curv[-1][1]


def informe(filas):
    L = [f'# Retención por escena ({len(filas)} escenas de {len({f["video"] for f in filas})} videos, '
         f'{dt.date.today():%d/%m})', '',
         'Fuga = qué parte de la gente que estaba se va por segundo durante esa escena (más alto = espanta).', '']
    if not filas:
        return '\n'.join(L + ['Sin datos todavía.'])
    media = sum(f['fuga'] for f in filas) / len(filas)
    L += [f'Fuga media: {media * 100:.2f}% por segundo', '', '## Qué rasgo espanta (+) y cuál engancha (−)', '']
    for r in filas[0]['rasgos']:
        con = [f['fuga'] for f in filas if f['rasgos'][r]]
        sin = [f['fuga'] for f in filas if not f['rasgos'][r]]
        if len(con) >= 5 and sin:
            d = sum(con) / len(con) - sum(sin) / len(sin)
            L.append(f'- {r}: {d * 100:+.2f} puntos ({len(con)} escenas)')
    orden = sorted(filas, key=lambda f: -f['fuga'])
    L += ['', '## Las 10 que más gente echan', ''] + [f'- {f["fuga"] * 100:.1f}%/s · {f["carpeta"]} · {f["texto"][:90]}' for f in orden[:10]]
    L += ['', '## Las 10 que mejor retienen', ''] + [f'- {f["fuga"] * 100:.1f}%/s · {f["carpeta"]} · {f["texto"][:90]}' for f in orden[-10:]]
    return '\n'.join(L) + '\n'


def main():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    import stats
    creds = Credentials(None, refresh_token=stats.yt_refresh_token(), client_id=os.environ['YT_CLIENT_ID'],
                        client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token')
    ya = build('youtubeAnalytics', 'v2', credentials=creds, cache_discovery=False)
    hasta = dt.date.today().isoformat()
    filas = []
    for i, vid, c, b in videos_completos():
        try:
            cv = curva(ya, vid, hasta)
        except Exception as e:
            print(f'{i}: sin curva ({str(e)[:120]})'); continue
        if len(cv) < 20:
            continue
        tl = json.loads((ROOT / 'demo' / 'manual' / b / 'timeline.json').read_text(encoding='utf-8'))
        sb = json.loads((ROOT / 'demo' / 'manual' / b / 'storyboard.json').read_text(encoding='utf-8'))
        textos = {s['key']: s['text'] for s in sb.get('scenes', [])}
        esc = tl['scenes']
        total = esc[-1]['b'] + float(sb.get('tail', 0.3))
        for k, e in enumerate(esc):
            ra, rb, dur = en(cv, e['a'] / total), en(cv, e['b'] / total), max(0.5, e['b'] - e['a'])
            fuga = max(0.0, (ra - rb) / max(ra, 0.05)) / dur
            txt = textos.get(e['key'], '')
            filas.append({'video': i, 'carpeta': c, 'clave': e['key'], 'texto': txt, 'dur': round(dur, 2),
                          'fuga': round(fuga, 5), 'rasgos': rasgos(txt, dur, k, len(esc))})
        print(f'{i} {c}: {len(esc)} escenas')
    (ROOT / 'stats').mkdir(exist_ok=True)
    (ROOT / 'stats' / 'escenas.json').write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding='utf-8')
    (ROOT / 'stats' / 'retencion.md').write_text(informe(filas), encoding='utf-8')
    print(informe(filas))


if __name__ == '__main__':
    main()
