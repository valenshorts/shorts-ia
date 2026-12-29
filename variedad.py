"""variedad.py: avisa si un guion se parece demasiado a los últimos (29/12, mejora 1 del plan de 26, elegida por Valentín).

  variedad.py <c> …     compara el guion con los 10 bichos anteriores. Solo avisa, nunca frena. Lo corre `canal.py guion`.

Mira cuatro cosas: la muletilla de la segunda frase, los insultos gastados, la forma del cierre y la "estructura"
(campo del bloque idea; las seis están en reglas/estructuras.md). NO toca el arranque: la receta dice que
"este…" y "el/la <bicho> es…" con insulto rinde más, así que eso se queda.
"""
import json, os, re, sys, unicodedata

REPO = os.path.dirname(os.path.abspath(__file__))
ESTRUCTURAS = ['juicio', 'partido', 'prontuario', 'carta', 'ranking', 'caso']
GASTADOS = {'la concha de la lora': 3, 'la puta madre': 3}   # máximo cada 10 guiones
REMATE = re.compile(r'\b(gil de goma|cabeza de termo|papafrita|pelotudo|pelotuda|salame|sorete|boludo|gil|forro|pelandrun|mamerto|zapallo)\W*$')


def leer(p, d=None):
    p = os.path.join(REPO, p)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d


def norm(s):
    s = unicodedata.normalize('NFD', (s or '').lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def guion(c):
    pj = leer(f'demo/plugin/{c}/plugin.json') or {}
    s = leer(f'demo/manual/{pj.get("base")}/storyboard.json') or {}
    E = [norm(x['text']) for x in s.get('scenes') or [] if isinstance(x, dict) and x.get('text')]
    n = re.match(r'\d+', str(pj.get('id') or ''))
    return dict(c=c, id=int(n.group()) if n else None, E=E, est=(s.get('idea') or {}).get('estructura'),
                saltar=s.get('formato') == 'consejo' or bool(pj.get('variante_de')) or c.endswith(('_nuevo', '_nueva')))


def segunda(E):
    """Cómo arranca lo que viene después de la primera escena."""
    m = re.match(r'(es (?:el|la|un|una)|se llamaba|tiene)\b', E[1]) if len(E) > 1 else None
    return m.group(1).split()[0] if m else None


def avisos(c, n=10):
    g = guion(c)
    if not g['E'] or g['saltar']:
        return []
    otros = [guion(x) for x in os.listdir(f'{REPO}/demo/plugin') if x != c and os.path.exists(f'{REPO}/demo/plugin/{x}/plugin.json')]
    otros = sorted((o for o in otros if o['E'] and o['id'] and not o['saltar'] and (not g['id'] or o['id'] < g['id'])), key=lambda o: -o['id'])[:n]
    if len(otros) < 3:
        return []
    A, k, t = [], len(otros), ' '.join(g['E'])
    s = segunda(g['E'])
    q = [o['c'] for o in otros if s and segunda(o['E']) == s]
    if len(q) >= 3:
        A.append(f'la segunda frase arranca con «{s}…», igual que {len(q)} de los últimos {k}: entrá directo a la acción')
    for x, tope in GASTADOS.items():
        q = sum(x in ' '.join(o['E']) for o in otros)
        if x in t and q >= tope:
            A.append(f'«{x}» ya está en {q} de los últimos {k} (tope {tope}): cambiala')
    m = REMATE.search(g['E'][-1])
    q = [o['c'] for o in otros if m and (r := REMATE.search(o['E'][-1])) and r.group(1) == m.group(1)]
    if len(q) >= 2:
        A.append(f'el cierre termina en «{m.group(1)}», igual que {", ".join(q[:3])}')
    if not g['est']:
        A.append('falta "estructura" en el bloque idea: ' + ' | '.join(ESTRUCTURAS) + ' (reglas/estructuras.md)')
    elif g['est'] in [o['est'] for o in otros[:2]]:
        A.append(f'la estructura «{g["est"]}» ya se usó en los dos anteriores: rotá')
    return A


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for c in sys.argv[1:]:
        A = avisos(c)
        print(f'variedad {c}: ' + ('OK' if not A else ''))
        for a in A:
            print('  ' + a)
