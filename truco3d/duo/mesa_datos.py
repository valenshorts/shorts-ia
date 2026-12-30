"""Medidas de la mesa que también necesita el montaje (sin Blender). Salen de mesa.py leyendo sus constantes."""
import ast, math, os
_t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mesa.py"), encoding="utf-8").read())
_lee = lambda x: next(ast.literal_eval(n.value) for n in _t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == x)
VERT = bool(os.environ.get("VERT"))
CAMS = _lee("CAMS_V" if VERT else "CAMS")
if os.environ.get("LUGAR") == "salon" and not VERT: CAMS.update(_lee("CAMS_SALON"))
CW, CH = 0.24 * 0.55, 0.37 * 0.55
LADO = {"claude": -1, "gpt": 1}; YAW = {"claude": math.pi / 2, "gpt": -math.pi / 2}


def donde(mov, k, cartas):
    """(x, y, giro) de cada carta del tanto: la que mostró o la que ya había tirado."""
    out, s = [], LADO[k]
    for c in cartas:
        d = mov["cartas"][c][-1][3]
        if d[0] == "muestra": out.append((s * (0.135 + 0.215 * d[1]), -s * 0.305, YAW[k] + math.pi + math.radians(2 - 5 * d[1])))
        elif d[0] == "mesa": out.append((s * 0.135, (1 - d[1]) * 0.150, YAW[k] + math.pi + math.radians((d[1] - 1) * 4 + 1.5)))
    return out
