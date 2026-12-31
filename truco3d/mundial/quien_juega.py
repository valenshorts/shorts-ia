"""Quién se sienta en cada sede, sacado de los resultados (mundial.json y partidos/), nunca escrito a mano. 31/12, Valentín: Claude aparecía en cuartos y estaba eliminado.

  python3 quien_juega.py        dice los cruces de cada etapa y controla que todos estén clasificados

Fecha 2 y 3: el fixture. Cuartos: los dos primeros de cada grupo. Semis y final: los que ganaron. Si todavía no se sabe, el asiento queda vacío."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
FECHA = {"club": 2, "plaza": 3, "teatro": 4, "estadio": 5, "cancha": 6}; MESAS = {2: 8, 3: 8, 4: 4, 5: 2, 6: 1}
M = json.load(open(f"{AQUI}/mundial.json")); TODOS = [k for v in M["grupos"].values() for k in v]


def partidos(n): return sorted((p for p in M["partidos"] if p["fecha"] == n), key=lambda p: p["id"])


def esperados(n):
    """Los cruces que tienen que salir según los resultados ya jugados; None si faltan."""
    import jugar
    if n < 4: return None
    if n == 4:
        T = jugar.tabla(M)
        return [(T[a][0]["k"], T[b][1]["k"]) for a, b in ("AB", "BA", "CD", "DC")] if all(x["pj"] == 3 for v in T.values() for x in v) else None
    previos = ("f4_Q1", "f4_Q3", "f4_Q2", "f4_Q4") if n == 5 else ("f5_S1", "f5_S2")
    if not partidos(n): return None
    g = [jugar._gano(M, i) for i in previos]; return list(zip(g[::2], g[1::2]))


def cruces(sede):
    """Un cruce por mesa, en orden. (None, None) = asientos vacíos. Si alguien no está clasificado, corta: no se renderiza."""
    n = FECHA[sede]; P = [(p["uno"], p["dos"]) for p in partidos(n)]
    if not P:
        if n < 4: raise SystemExit(f"{sede}: no hay partidos de la fecha {n} en mundial.json")
        return [(None, None)] * MESAS[n]
    q = [k for c in P for k in c]; bien = esperados(n)
    if len(P) != MESAS[n] or len(set(q)) != len(q): raise SystemExit(f"{sede}: {len(P)} partidos para {MESAS[n]} mesas, o alguien está dos veces: {P}")
    if n < 4 and set(q) != set(TODOS): raise SystemExit(f"{sede}: en los grupos juegan los 16 y faltan {set(TODOS) - set(q)}")
    if n >= 4 and P != bien: raise SystemExit(f"{sede}: sentados {P}, pero por los resultados tienen que ser {bien}. No se renderiza.")
    return P


def eliminados():
    """Los que ya quedaron afuera (miran la final desde las tarimas)."""
    n = max([p["fecha"] for p in M["partidos"]]); vivos = {k for p in partidos(n) for k in (p["uno"], p["dos"])} if n > 3 else set(TODOS); return [k for k in TODOS if k not in vivos]


def controlar(sede, sentados, miran=()):
    """sentados = [(uno, dos)] como quedaron en la escena. Se llama antes de cada render."""
    if list(sentados) != [tuple(c) for c in cruces(sede)]: raise SystemExit(f"{sede}: en la escena están {sentados} y tienen que estar {cruces(sede)}. No se renderiza.")
    if set(miran) - set(eliminados()): raise SystemExit(f"{sede}: miran {set(miran) - set(eliminados())} y no están eliminados. No se renderiza.")


if __name__ == "__main__":
    from equipos import IAS
    N = lambda k: IAS[k]["nombre"] if k else "asiento vacío"
    for s in FECHA: print(f"{s}:", "; ".join(f"mesa {i + 1} {N(a)} contra {N(b)}" for i, (a, b) in enumerate(cruces(s))))
    print("eliminados:", ", ".join(map(N, eliminados())))
