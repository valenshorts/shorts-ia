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


# semana anterior: la que terminó justo antes de que empiece esta (o la más cercana que no se pise). Hasta el 23/12
# tomaba el historial más nuevo con otra fecha de inicio, aunque compartiera 6 días, y el "vs la anterior" daba cualquier cosa.
prev = None
for f in sorted(glob.glob(str(ROOT / 'stats/historial/*.json')), reverse=True):
    h = json.loads(Path(f).read_text(encoding='utf-8'))
    if (h.get('semana', {}).get('hasta') or '9999') < sem['desde']:
        prev = dict(h['resumen'], desde=h['semana']['desde'], hasta=h['semana']['hasta']); break

L = [f'# Semana {sem["desde"][8:]}/{sem["desde"][5:7]} – {sem["hasta"][8:]}/{sem["hasta"][5:7]}', '']
ys = r.get('youtube_vistas_semana') or 0
linea = f'- YouTube: {fmt(ys)} vistas en la semana'
if prev and prev.get('youtube_vistas_semana'):
    p = prev['youtube_vistas_semana']
    linea += f' ({"+" if ys >= p else ""}{(ys - p) / p * 100:.0f}% vs {prev["desde"][8:]}/{prev["desde"][5:7]}-{prev["hasta"][8:]}/{prev["hasta"][5:7]}: {fmt(p)})'
L.append(linea + f'; {fmt(r.get("youtube_vistas_total", 0))} en total, {r.get("videos_youtube", 0)} videos.')
it = r.get('instagram_vistas_total') or 0
linea = f'- Instagram: {fmt(it)} vistas en total, {r.get("videos_instagram", 0)} reels'
if prev and prev.get('instagram_vistas_total'):
    linea += f' (+{fmt(it - prev["instagram_vistas_total"])} desde el {prev["hasta"][8:]}/{prev["hasta"][5:7]})'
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
# 22/12: TikTok (perfil público, mientras falten los permisos de la API) + compartidos cada 100 vistas + partes 2
ttp = ROOT / 'stats/tiktok_publico.json'
cand = []
if ttp.exists():
    tj = json.loads(ttp.read_text(encoding='utf-8'))
    tv = [v for v in tj.get('videos', []) if v.get('id')]
    if tv:
        L += ['', f'## TikTok (perfil público, leído {tj.get("leido", "?")[:10]})']
        for v in sorted(tv, key=lambda v: v['vistas'], reverse=True)[:5]:
            L.append(f'- {v["id"]} {v["video"][:40]}: {fmt(v["vistas"])} vistas, '
                     f'{v["compartidos"] * 100 / max(v["vistas"], 1):.1f} compartidos cada 100')
        flojos = sorted(tv, key=lambda v: v['vistas'])[:3]
        L.append('- Los más flojos: ' + ', '.join(f'{v["id"]} {v["video"][:25]} ({fmt(v["vistas"])})' for v in flojos))
        cand += [(v['id'], v['video'][:30], 'TikTok', v['vistas']) for v in tv if v['vistas'] >= 100000]
        rapidos = [v for v in tv if v['compartidos'] * 100 / max(v['vistas'], 1) >= 3 and v['vistas'] < 100000]
        if rapidos:
            L.append('- Se comparten mucho (3+ cada 100, ojo para parte 2): ' +
                     ', '.join(f'{v["id"]} {v["video"][:25]}' for v in rapidos[:6]))
for v in igv:
    if v['instagram']['vistas'] >= 100000:
        cand.append((v['id'], v['titulo'][:30], 'Instagram', v['instagram']['vistas']))
hechas = ' '.join(x.get('title', '').lower() for x in ideas.values())
clave = lambda t: next((w for w in t.lower().split() if w not in {'el', 'la', 'los', 'las'}), '')
cand = [c for c in cand if 'parte 2' not in c[1].lower()]
if cand:
    L += ['', '## Candidatos a parte 2 (100 mil o más en TikTok o Instagram)']
    vistos = set()
    for i, t, red, n in sorted(cand, key=lambda c: -c[3]):
        if i in vistos: continue
        vistos.add(i)
        ya = 'ya tiene parte 2' if f'{clave(t)} parte 2' in hechas else 'sin parte 2'
        L.append(f'- {i} {t}: {fmt(n)} en {red} ({ya})')

if d.get('avisos'):
    L += ['', '## Avisos'] + [f'- {a}' for a in d['avisos']]

(ROOT / 'stats/resumen.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
print('\n'.join(L))
