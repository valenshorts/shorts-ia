"""Mundial de truco: juega partidos mano a mano a 30 con el motor de prueba4/partido6.py (el del pica pica, que ya calcula cada
jugada solo con lo que ese jugador puede saber). Cartas al azar de verdad (SystemRandom). El primer partido que sale es el que vale:
nunca se vuelve a sortear para cambiar un resultado. Lo único que se repite es UNA mano donde el motor hizo una jugada que
revisar6.py marca como mal hecha: se anula y se reparte de nuevo en el momento, sin mirar quién iba ganando.

  python3 jugar.py prueba 200          juega muchos sin guardar y cuenta marcas y tipos de evento
  python3 jugar.py sorteo              sortea los grupos y arma el fixture (mundial.json); si ya está, no lo toca
  python3 jugar.py fecha 1             juega la fecha y guarda partidos/f1_<local>_<visita>.json (si ya existe, no lo toca)
"""
import json, os, random, sys, copy
from collections import Counter
from multiprocessing import Pool
AQUI = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(AQUI)
sys.path[:0] = [os.path.join(K, "prueba4"), K]
import partido6 as P6, motor as MO

UNO, DOS = "claude", "deepseek"          # las dos sillas de partido6 que quedan enfrentadas (equipos A y B)
P6.falta_de = lambda puntos, a, duelo: a - max(puntos.values())          # falta envido común: el tope de 6 es solo del pica pica de a 6
_sube = P6.minimo_sube
P6.minimo_sube = lambda canto, vale, mano, duelo=False: _sube(canto, vale, mano, False)


def partido(a=30, semilla=None, uno=None, dos=None, dif=False, desde=None):
    """dif: en los grupos, el que está por ganar busca la diferencia de tantos (Valentín, 31/12). Desde la fecha 2."""
    import revisar6 as R
    from equipos import IAS
    srng = random.SystemRandom(); semilla = semilla if semilla is not None else srng.randrange(10 ** 9)
    if uno: P6.PERS[UNO], P6.PERS[DOS] = IAS[uno]["pers"], IAS[dos]["pers"]
    rng = random.Random(semilla); MO.semilla(semilla); pts = dict(desde or {"A": 0, "B": 0}); mano = srng.choice([UNO, DOS]); manos, anuladas = [], []
    while max(pts.values()) < a:
        mazo = list(P6.MAZO); srng.shuffle(mazo); cartas = {p: [] for p in P6.J}; otro = DOS if mano == UNO else UNO; antes = dict(pts)
        for _ in range(3):
            for p in (mano, otro): cartas[p].append(mazo.pop())
        for p in P6.J:          # los cuatro asientos vacíos del motor de seis: cartas de relleno, nadie las mira
            if p not in (UNO, DOS): cartas[p] = [mazo.pop() for _ in range(3)]
        m = P6.Mano6(rng, srng, pts, len(manos) + 1, otro, a, cartas, act=[mano, otro], duelo=1); m.dif = dif; m.jugar(); m.anotar(); r = m.resumen(); r["duelo"] = None
        mal = [f for f in R.revisar(dict(a=a, inicio=desde, manos=manos + [r])) if f[0] == r["n"]]
        if mal: anuladas.append((r["n"], mal[0][1])); pts.update(antes); continue
        manos.append(r); mano = otro
    return dict(a=a, semilla=semilla, ganador=max("AB", key=lambda q: pts[q]), final=dict(pts), manos=manos, anuladas=anuladas, uno=uno, dos=dos)


def _uno(i):
    import revisar6 as R
    try: P = partido()
    except Exception as e: return ("ERR", repr(e), None)
    return (len(R.revisar(P)), R.revisar(P), P)


if __name__ == "__main__" and sys.argv[1] == "prueba":
    MO.lib()
    with Pool(4) as p: r = p.map(_uno, range(int(sys.argv[2])), chunksize=1)
    er = [x for x in r if x[0] == "ERR"]; r = [x for x in r if x[0] != "ERR"]; print(len(r), "ok", len(er), "errores", er[:3])
    print("marcas", sorted(Counter(x[0] for x in r).items())); print("manos", sum(len(x[2]["manos"]) for x in r) / len(r)); print("gana A", sum(x[2]["ganador"] == "A" for x in r))
    print("diferencia", sorted(abs(x[2]["final"]["A"] - x[2]["final"]["B"]) for x in r)[::max(1, len(r) // 12)])
    print(Counter(f[1].split(" con ")[0][:60] for x in r for f in x[1]).most_common(20)); print(Counter(e["tipo"] for x in r for m in x[2]["manos"] for e in m["eventos"]))
    json.dump(r[0][2], open("/tmp/m0.json", "w"), ensure_ascii=False)


FIXTURE = {1: ((0, 1), (2, 3)), 2: ((0, 2), (3, 1)), 3: ((3, 0), (1, 2))}          # posiciones dentro del grupo


def sorteo():
    from equipos import IAS
    r = f"{AQUI}/mundial.json"
    if os.path.exists(r): return json.load(open(r))
    s = random.SystemRandom(); G = {g: [] for g in "ABCD"}
    for b in (1, 2, 3, 4):
        x = [k for k in IAS if IAS[k]["bombo"] == b]; s.shuffle(x)
        for g, k in zip("ABCD", x): G[g].append(k)
    M = dict(grupos=G, partidos=[dict(id=f"f{f}_{g}{i + 1}", fecha=f, grupo=g, uno=G[g][a], dos=G[g][b]) for f in FIXTURE for i in (0, 1) for g in "ABCD" for a, b in [FIXTURE[f][i]]])
    json.dump(M, open(r, "w"), ensure_ascii=False, indent=1); return M


def _jugar(x):
    r = f"{AQUI}/partidos/{x['id']}.json"
    if not os.path.exists(r): P = partido(uno=x["uno"], dos=x["dos"], dif=1 < x["fecha"] < 4); json.dump(P, open(r, "w"), ensure_ascii=False, indent=0)
    return x, json.load(open(r))


def tabla(M, hasta=3):
    """Ganar 3, perder 0. Desempata la diferencia de puntos y, si sigue igual, el partido entre ellos."""
    T = {}
    for g, ks in M["grupos"].items():
        F = {k: dict(k=k, pj=0, g=0, p=0, pf=0, pc=0, pts=0) for k in ks}; D = {}
        for x in M["partidos"]:
            r = f"{AQUI}/partidos/{x['id']}.json"
            if x["grupo"] != g or x["fecha"] > hasta or not os.path.exists(r): continue
            P = json.load(open(r)); a, b = P["final"]["A"], P["final"]["B"]
            for k, m, o in ((x["uno"], a, b), (x["dos"], b, a)): f = F[k]; f["pj"] += 1; f["g"] += m > o; f["p"] += m < o; f["pf"] += m; f["pc"] += o; f["pts"] += 3 * (m > o)
            D[frozenset((x["uno"], x["dos"]))] = x["uno"] if a > b else x["dos"]
        import functools
        cmp = lambda u, v: (v["pts"] - u["pts"]) or ((v["pf"] - v["pc"]) - (u["pf"] - u["pc"])) or (0 if frozenset((u["k"], v["k"])) not in D else -1 if D[frozenset((u["k"], v["k"]))] == u["k"] else 1)
        T[g] = sorted(F.values(), key=functools.cmp_to_key(cmp))
    return T


FASES = {4: "cuartos", 5: "semis", 6: "final"}


def _gano(M, pid): x = next(p for p in M["partidos"] if p["id"] == pid); return x["uno"] if json.load(open(f"{AQUI}/partidos/{pid}.json"))["ganador"] == "A" else x["dos"]


def llaves(M, f):
    """Los partidos de cada llave (31/12, los cruces que vio Valentín): 1A-2B, 1B-2A, 1C-2D, 1D-2C; semis Q1-Q3 y Q2-Q4, así dos del mismo grupo no se cruzan antes de la final."""
    if any(p["fecha"] == f for p in M["partidos"]): return
    if f == 4: T = tabla(M); C = [(T[a][0]["k"], T[b][1]["k"]) for a, b in ("AB", "BA", "CD", "DC")]; assert all(x["pj"] == 3 for v in T.values() for x in v)
    elif f == 5: C = [(_gano(M, f"f4_Q{a}"), _gano(M, f"f4_Q{b}")) for a, b in ((1, 3), (2, 4))]
    else: C = [(_gano(M, "f5_S1"), _gano(M, "f5_S2"))]
    M["partidos"] += [dict(id=f"f{f}_{'QSF'[f - 4]}{i + 1}", fecha=f, grupo="QSF"[f - 4], uno=a, dos=b) for i, (a, b) in enumerate(C)]; json.dump(M, open(f"{AQUI}/mundial.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__" and sys.argv[1] in ("sorteo", "fecha"):
    M = sorteo(); [llaves(M, int(sys.argv[2])) if sys.argv[1:2] == ["fecha"] and int(sys.argv[2]) > 3 else None]; os.makedirs(f"{AQUI}/partidos", exist_ok=True); MO.lib()
    for g, ks in M["grupos"].items(): print("Grupo", g, ks)
    if sys.argv[1] == "fecha":
        with Pool(4) as p: r = p.map(_jugar, [x for x in M["partidos"] if x["fecha"] == int(sys.argv[2])], chunksize=1)
        for x, P in r: print(x["id"], x["uno"], P["final"]["A"], "-", P["final"]["B"], x["dos"], len(P["manos"]), "manos; anuladas", P["anuladas"])
        for g, fs in tabla(M).items(): print(g, [(f["k"], f["pts"], f["pf"] - f["pc"]) for f in fs])
