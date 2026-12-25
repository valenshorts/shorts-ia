"""25/12: los shorts verticales del partido a6e. Cada uno: id, [(desde, hasta), ...] en segundos del largo (se ajustan al
comienzo de cada toma). Quedan afuera las manos que Valentín marcó: 14 (9:45 y minuto 10), 15 (10:40) y 18 (12:30)."""
CORTOS = [
    ("A6-M2", [(91.7, 158.4)]),
    ("A6-M4", [(193.4, 223.0)]),
    ("A6-M5", [(223.0, 260.8)]),
    ("A6-M6", [(276.0, 279.3), (284.2, 334.1)]),
    ("A6-M7", [(336.7, 358.4)]),
    ("A6-M9", [(385.0, 418.4)]),
    ("A6-M10", [(444.2, 505.8)]),
    ("A6-M19", [(805.5, 875.7)]),
    ("A6-M3", [(168.0, 188.2), (549.0, 569.9)]),
    ("A6-M11", [(508.5, 530.3), (657.8, 675.7)]),
    ("A6-M12", [(530.3, 546.5), (676.7, 700.3)]),
]

def exactos(M):
    """Los tramos pegados a los bordes de las tomas del montaje M."""
    b = sorted({s["t0"] for s in M.SEGS} | {s["t1"] for s in M.SEGS})
    cerca = lambda x: min(b, key=lambda y: abs(y - x))
    out = []
    for i, tr in CORTOS:
        tr = [(cerca(a), cerca(c)) for a, c in tr]
        out.append((i, tr[0][0], tr[-1][1], [(x[1], y[0]) for x, y in zip(tr, tr[1:])]))
    return out
