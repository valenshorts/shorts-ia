"""Resumen corto de la semana → stats/resumen.md (lo corre stats.yml después de stats.py).
La tarea "Resumen semanal" lee solo este archivo en vez de stats/semana.json entero.
Uso: python3 resumen.py"""
import glob, json, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
d = json.loads((ROOT / 'stats/semana.json').read_text(encoding='utf-8'))
ideas = {str(x['id']): x for x in json.loads((ROOT / 'ideas.json').read_text(encoding='utf-8'))}
r, vids = d['resumen'], d['videos']
sem = d['semana']


def yt(v, k='vistas', parte='semana'):
    return ((v.get('youtube') or {}).get(parte) or {}).get(k) or 0


def fmt(n):
    return f'{n:,.0f}'.replace(',', '.')


# semana anterior (el historial más nuevo que no sea esta misma semana)
prev = None
for f in sorted(glob.glob(str(ROOT / 'stats/historial/*.json')), reverse=True):
    h = json.loads(Path(f).read_text(encoding='utf-8'))
    if h.get('semana', {}).get('desde') != sem['desde']:
        prev = h['resumen']; break

L = [f'# Semana {sem["desde"][8:]}/{sem["desde"][5:7]} – {sem["hasta"][8:]}/{sem["hasta"][5:7]}', '']
ys = r.get('youtube_vistas_semana') or 0
linea = f'- YouTube: {fmt(ys)} vistas en la semana'
if prev and prev.get('youtube_vistas_semana'):
    p = prev['youtube_vistas_semana']
    linea += f' ({"+" if ys >= p else ""}{(ys - p) / p * 100:.0f}% vs la anterior: {fmt(p)})'
L.append(linea + f'; {fmt(r.get("youtube_vistas_total", 0))} en total, {r.get("videos_youtube", 0)} videos.')
it = r.get('instagram_vistas_total') or 0
linea = f'- Instagram: {fmt(it)} vistas en total, {r.get("videos_instagram", 0)} reels'
if prev and prev.get('instagram_vistas_total'):
    linea += f' (+{fmt(it - prev["instagram_vistas_total"])} en la semana)'
L.append(linea + '.')
pub = r.get('publicados_esta_semana', [])
L.append(f'- Publicados esta semana: {len(pub)}.')

con = [v for v in vids if yt(v) > 0]
if con:
    ret = [yt(v, 'retencion_pct') for v in con if yt(v, 'retencion_pct')]
    seg = [yt(v, 'seg_medio_visto') for v in con if yt(v, 'seg_medio_visto')]
    if ret:
        L.append(f'- Retención promedio YouTube: {sum(ret) / len(ret):.0f}% ({sum(seg) / max(len(seg), 1):.0f} s vistos).')
    L += ['', '## Top 5 de la semana (YouTube)']
    for v in sorted(con, key=yt, reverse=True)[:5]:
        L.append(f'- {v["id"]} {v["titulo"][:48]}: {fmt(yt(v))} vistas, {yt(v, "retencion_pct"):.0f}% retención')

    nuevos = [v for v in vids if v['id'] in pub and v.get('youtube')]
    tot = lambda v: (v.get('youtube') or {}).get('vistas') or 0   # vistas de siempre (las de la semana tardan en llegar)
    flojos = sorted([v for v in nuevos if tot(v) < 300], key=tot)[:5]
    if flojos:
        L += ['', '## Los que no arrancaron (publicados esta semana, <300 vistas hasta hoy)']
        for v in flojos:
            L.append(f'- {v["id"]} {v["titulo"][:48]}: {fmt(tot(v))} vistas ({v.get("fecha") or "?"})')

    # qué tipo de tema rinde (vistas medias de la semana por playlist, mínimo 3 videos)
    por = {}
    for v in con:
        pl = (ideas.get(v['id']) or {}).get('playlist') or 'sin playlist'
        por.setdefault(pl, []).append(yt(v))
    filas = sorted(((sum(x) / len(x), pl, len(x)) for pl, x in por.items() if len(x) >= 3), reverse=True)
    if filas:
        L += ['', '## Vistas medias de la semana por tipo de tema']
        L += [f'- {pl}: {fmt(m)} ({n} videos)' for m, pl, n in filas]

igv = [v for v in vids if (v.get('instagram') or {}).get('vistas')]
if igv:
    L += ['', '## Top 3 Instagram (total)']
    for v in sorted(igv, key=lambda v: v['instagram']['vistas'], reverse=True)[:3]:
        i = v['instagram']
        L.append(f'- {v["id"]} {v["titulo"][:48]}: {fmt(i["vistas"])} vistas, {i.get("compartidos", 0)} compartidos')
if d.get('avisos'):
    L += ['', '## Avisos'] + [f'- {a}' for a in d['avisos']]

(ROOT / 'stats/resumen.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
print('\n'.join(L))
