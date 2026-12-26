"""Cerebro de truco: decide calculando, no con umbrales a ojo.

Dos piezas:
1) PWIN[a][b]: probabilidad de ganar el partido estando a puntos, el rival b (a 15 o a 30). Se calcula con
   programación dinámica sobre la distribución real de puntos por mano (sacada de simular miles de manos).
   Con eso cualquier decisión se mide en "cuánto me sube la chance de ganar el partido", y sale solo que a 27
   iguales con 30 de mano se canta la falta, o que con 29 no tiene sentido arriesgar el truco con basura.
2) Probabilidades de la mano: P(gano el envido) y P(gano las bazas), sorteando cientos de manos posibles del
   rival con las cartas que no vi (Monte Carlo), y jugándolas con la misma política de cartas.
"""
import functools, random, zlib

PALOS = "oceb"
NUMS = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
MAZO = [f"{x}{p}" for x in NUMS for p in PALOS]

def num(c): return int(c[:-1])
def palo(c): return c[-1]

def rank(c):
    esp = {"1e": 14, "1b": 13, "7e": 12, "7o": 11}
    if c in esp:
        return esp[c]
    return {3: 10, 2: 9, 1: 8, 12: 7, 11: 6, 10: 5, 7: 4, 6: 3, 5: 2, 4: 1}[num(c)]

def al_ultimo_4(nb, rivales):
    """Regla de Valentín (16/12 y 26/12): al último 4 no se le canta truco (ni retruco ni vale cuatro). Si en la tercera
    baza los rivales ya tiraron todos y lo mejor que pusieron es un 4, se tira la carta y listo.
    nb: bazas terminadas; rivales: la carta que tiró cada rival en esta baza (None si todavía no tiró)."""
    return nb == 2 and all(rivales) and max(rank(c) for c in rivales) == 1

def envido(m):
    v = lambda c: 0 if num(c) >= 10 else num(c)
    best = max(v(c) for c in m)
    for p in PALOS:
        s = sorted((v(c) for c in m if palo(c) == p), reverse=True)
        if len(s) >= 2:
            best = max(best, 20 + s[0] + s[1])
    return best

# --------------------------------------------------------------------------- P(ganar el partido)
# distribución de (puntos del que gana la mano, puntos del que la pierde) en manos reales: envido y truco mezclados.
DIST = [  # (uno, el otro, prob) medida en 600 partidos simulados a 30 (08/12); se usa simétrica
    (2, 0, 0.2593), (1, 0, 0.1898), (3, 0, 0.164), (2, 1, 0.1218), (1, 1, 0.1031), (4, 0, 0.0626), (3, 1, 0.0337),
    (2, 2, 0.0204), (5, 0, 0.0122), (3, 2, 0.0074), (4, 1, 0.0073), (6, 0, 0.0034), (5, 1, 0.0023), (7, 0, 0.0022)]

def _dist_sim():
    tot = sum(p for _, _, p in DIST)
    d = {}
    for a, b, p in DIST:
        d[(a, b)] = d.get((a, b), 0) + p / tot / 2
        d[(b, a)] = d.get((b, a), 0) + p / tot / 2
    return list(d.items())

_D = _dist_sim()

@functools.lru_cache(maxsize=None)
def pwin(a, b, meta):
    """Chance de ganar el partido a meta, con a puntos míos y b del rival (antes de repartir)."""
    if a >= meta:
        return 1.0
    if b >= meta:
        return 0.0
    # los dos llegan en la misma mano: se anota primero el envido; aproximamos con un desempate al 50 %
    tot, acc = 0.0, 0.0
    for (x, y), p in _D:
        if x == 0 and y == 0:
            continue
        na, nb = min(meta, a + x), min(meta, b + y)
        if na >= meta and nb >= meta:
            v = 0.5
        else:
            v = pwin(na, nb, meta)
        acc += p * v
        tot += p
    return acc / tot

def valor(puntos, yo, meta, suma_yo=0, suma_otro=0):
    """P(ganar el partido) si a 'yo' se le suman suma_yo y al rival suma_otro (en ese orden: primero los míos)."""
    otro = [k for k in puntos if k != yo][0]
    a, b = puntos[yo] + suma_yo, puntos[otro]
    if a >= meta:
        return 1.0
    b += suma_otro
    if b >= meta:
        return 0.0
    return pwin(a, b, meta)

# --------------------------------------------------------------------------- Monte Carlo de la mano
def sortear_rival(rng, vistas, n_cartas, filtro=None, intentos=400):
    """Manos posibles del rival (n_cartas) entre las cartas que no vi; filtro opcional (lo que cantó)."""
    resto = [c for c in MAZO if c not in vistas]
    out = []
    for _ in range(intentos):
        m = rng.sample(resto, n_cartas)
        if filtro is None or filtro(m):
            out.append(m)
        if len(out) >= 160:
            break
    return out or [rng.sample(resto, n_cartas) for _ in range(40)]

def p_envido(rng, mias, vistas, soy_mano, filtro=None):
    e = envido(mias)
    manos = sortear_rival(rng, vistas, 3, filtro)
    gana = sum(1 for m in manos if e > envido(m) or (e == envido(m) and soy_mano))
    return gana / len(manos)

def filtro_canto(canto, mentiroso):
    """Qué envido es creíble que tenga el que cantó (con un poco de margen para la mentira)."""
    piso = {"ENVIDO": 24, "ENVIDO ENVIDO": 27, "REAL ENVIDO": 26, "FALTA ENVIDO": 28}.get(canto, 0)
    rnd = random.Random(zlib.crc32(f"{canto}|{mentiroso}".encode()) & 0xffff)   # hash() de str cambia en cada corrida
    return lambda m: envido(m) >= piso or rnd.random() < mentiroso

def resolver(b, mano):
    for q in ("A", "B"):
        if b.count(q) >= 2:
            return q
    if len(b) >= 2:
        if b[0] is None and b[1]:
            return b[1]
        if b[0] and b[1] is None:
            return b[0]
    if len(b) == 3:
        if b[0] is None and b[1] is None:
            return b[2] or mano
        return b[2] or b[0]
    return None

def jugar_resto(mia, suya, bazas, sale, mano, mesa_rival=None):
    """Juega lo que queda con una política simple y razonable. A = yo, B = rival. Devuelve True si gano."""
    mia, suya, bazas = sorted(mia, key=rank), sorted(suya, key=rank), list(bazas)
    primera = True
    while True:
        g = resolver(bazas, mano)
        if g:
            return g == "A"
        if not mia or not suya:
            return (resolver(bazas + [None] * (3 - len(bazas)), mano) or mano) == "A"
        if primera and mesa_rival is not None:      # el rival ya tiró en esta baza
            r = mesa_rival
            gana = [c for c in mia if rank(c) > rank(r)]
            iguala = [c for c in mia if rank(c) == rank(r)]
            c = gana[0] if gana else (iguala[0] if iguala else mia[0])
            mia.remove(c)
            w = "A" if rank(c) > rank(r) else "B" if rank(r) > rank(c) else None
            bazas.append(w); sale = w or sale; primera = False
            continue
        primera = False
        lider, seg = (mia, suya) if sale == "A" else (suya, mia)
        x = lider[-1] if len(bazas) >= 1 and bazas[-1] is None else (lider[len(lider) // 2] if len(lider) == 3 else lider[-1] if len(bazas) else lider[0])
        lider.remove(x)
        gana = [c for c in seg if rank(c) > rank(x)]
        iguala = [c for c in seg if rank(c) == rank(x)]
        y = gana[0] if gana else (iguala[0] if iguala and len(bazas) == 0 else seg[0])
        seg.remove(y)
        ca, cb = (x, y) if sale == "A" else (y, x)
        w = "A" if rank(ca) > rank(cb) else "B" if rank(cb) > rank(ca) else None
        bazas.append(w)
        sale = w or sale

def p_truco(rng, mias, vistas, n_rival, bazas, sale, mano, mesa_rival=None, filtro=None):
    manos = sortear_rival(rng, vistas, n_rival, filtro)
    g = sum(1 for m in manos if jugar_resto(mias, m, bazas, sale, mano, mesa_rival))
    return g / len(manos)

def mejor_carta(rng, mias, vistas, n_rival, bazas, sale, mano, mesa_rival=None):
    """Elige la carta que más chance da de ganar las bazas."""
    if len(mias) == 1:
        return mias[0]
    manos = sortear_rival(rng, vistas, n_rival)[:90]
    mejor, pm = None, -1
    for c in sorted(set(mias), key=rank):
        resto = [x for x in mias if x != c]
        g = 0
        for m in manos:
            if mesa_rival is not None:
                w = "A" if rank(c) > rank(mesa_rival) else "B" if rank(mesa_rival) > rank(c) else None
                nb = bazas + [w]
                g += jugar_resto(resto, m, nb, w or sale, mano)
            else:
                # el rival contesta con su mejor respuesta simple
                ms = sorted(m, key=rank)
                gana = [x for x in ms if rank(x) > rank(c)]
                iguala = [x for x in ms if rank(x) == rank(c)]
                y = gana[0] if gana else (iguala[0] if iguala and not bazas else ms[0])
                ms.remove(y)
                w = "A" if rank(c) > rank(y) else "B" if rank(y) > rank(c) else None
                g += jugar_resto(resto, ms, bazas + [w], w or sale, mano)
        p = g / len(manos)
        if p > pm + 1e-9:          # a igual chance, la más baja (guardar las buenas)
            mejor, pm = c, p
    return mejor
