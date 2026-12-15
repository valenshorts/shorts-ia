"""Escucha un video armado con earshot (los modelos que reconocen sonidos) y deja un informe al lado del video:
demo/plugin/<c>/escucha.md (para leer) y escucha.json (todo crudo).
Qué mira: volumen y picos de la mezcla, qué suena en cada efecto del storyboard (¿la cachetada suena a cachetada?),
si cada efecto cae sobre su palabra, y el puntaje general de earshot (critique) contra films profesionales.
Corre en GitHub (workflow escuchar.yml): en la nube de Claude huggingface.co suele estar bloqueado.
Uso: python3 escuchar.py acaros"""
import json, subprocess, sys, traceback
from pathlib import Path

c = sys.argv[1]
D = Path('demo/plugin') / c
pj = json.loads((D / 'plugin.json').read_text(encoding='utf-8'))
B = Path('demo/manual') / pj['base']
sb = json.loads((B / 'storyboard.json').read_text(encoding='utf-8'))
tl = json.loads((B / 'timeline.json').read_text(encoding='utf-8'))
video = D / 'video.mp4'
if not video.exists():
    sys.exit(f'escuchar: falta {video} (armar primero)')


def cue(si, pre):
    for w in tl['words']:
        if w['s'] == si and w['n'].startswith(pre.lower()):
            return w['t']
    s = tl['scenes'][si]
    return (s['a'] + s['b']) / 2


def seguro(nombre, f):
    try:
        return f()
    except Exception as e:  # un paso que falla no tira abajo el informe
        traceback.print_exc()
        return {'error': f'{nombre}: {e}'}


from earshot import api  # noqa: E402  (carga los modelos una sola vez en este proceso)

efectos = [(fx, cue(fx['escena'], fx['palabra'])) for fx in sb.get('sfx', []) if 'palabra' in fx]
cues = ','.join(f'{t:.2f}' for _, t in efectos)
r = {'video': str(video), 'efectos': []}
r['measure'] = seguro('measure', lambda: api.measure(str(video)))
r['timeline'] = seguro('timeline', lambda: api.timeline(str(video), cues=cues or None, detail='normal'))
r['critique'] = seguro('critique', lambda: api.critique(str(video)))
for fx, t in efectos:
    nombre = fx.get('archivo', fx['tipo'])
    # solo: el archivo del efecto sin voz ni música (en la mezcla la voz tapa la lectura: earshot pide escuchar "stems")
    solo = seguro('solo ' + nombre, lambda: api.describe(str(B / fx['archivo']), top=5)) if fx.get('archivo') else None
    mez = seguro('mezcla ' + nombre, lambda: api.measure(str(video), start=max(0.0, t - 0.15), end=t + 0.6)) \
        if 'start' in str(getattr(api, 'measure', '')) else None
    r['efectos'].append({'efecto': nombre, 'palabra': fx['palabra'], 't': round(t, 2), 'solo': solo,
                         'en_la_mezcla': seguro('describe ' + nombre, lambda: api.describe(str(video), start=max(0.0, t - 0.15), end=t + 0.6, top=5))})
(D / 'escucha.json').write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding='utf-8')


def corto(x, n=900):
    if isinstance(x, dict):
        for k in ('summary', 'text', 'verdict'):
            if isinstance(x.get(k), str):
                return x[k]
    s = json.dumps(x, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + '…'


def mezcla(m):
    if not isinstance(m, dict) or 'lufs' not in m:
        return corto(m)
    return (f"{m.get('lufs')} LUFS, pico {m.get('true_peak_dbtp')} dBTP, rango {m.get('lra_lu')} LU, "
            f"recortes: {m.get('clipped_samples')}, estéreo: {'NO (mono)' if (m.get('side_to_mid_db') or 0) < -40 else 'sí'}")


md = [f'# Escucha de earshot: {c} (id {pj["id"]})', '',
      'Lo que reconocen los modelos de earshot (no es gusto: el chiste lo juzga Valentín).', '',
      '## Mezcla', mezcla(r['measure']), '', '## Sincronía y eventos (timeline)', corto(r['timeline'], 2500), '',
      '## Puntaje general (critique)', corto(r['critique'], 2500), '', '## Cada efecto', '']
for e in r['efectos']:
    md.append(f'- **{e["efecto"]}** en «{e["palabra"]}» ({e["t"]} s)')
    md.append(f'  - solo: {corto(e["solo"], 350)}')
    md.append(f'  - en la mezcla: {corto(e["en_la_mezcla"], 250)}')
(D / 'escucha.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
print('\n'.join(md))
