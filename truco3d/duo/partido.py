"""Partido entero mano a mano con el motor visual nuevo (25/12). Toma el guion y los tiempos de montaje_duelo.py (paneles,
anotador, subtítulos y final ya aprobados) y arma solo las cámaras, las miradas, las manos y las cartas.

  PARTIDO=<x> python3 partido.py <voces> <carpeta> probar              cabezas, brazos y tomas, sin renderizar
  ...                                              fondos i/n | actores i/n | retratos
  ...                                              cuadros 12.5,80      cuadros terminados, a control/
  ...                                              montar i/n | unir n   el video
"""
import math, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(AQUI)
sys.path[:0] = [AQUI, os.path.join(K, "prueba4")]
VOCES, SAL, MODO = sys.argv[1:4]; ARG = sys.argv[4] if len(sys.argv) > 4 else "0/1"
os.makedirs(SAL, exist_ok=True); RET = os.environ.get("RETRATOS", SAL); os.environ["DUO"] = "1"; os.environ.setdefault("R6", SAL)
_a = sys.argv; sys.argv = ["m", VOCES, os.path.join(SAL, os.environ.get("PARTIDO", "opus1") + ".mp4")]
import montaje_duelo as M
sys.argv = _a
if getattr(sys.modules["guion_duelo"].G, "RIVAL", None): os.environ["RIVAL"] = sys.modules["guion_duelo"].G.RIVAL          # quién se sienta a la derecha (personajes.py)
if getattr(sys.modules["guion_duelo"].G, "IZQUIERDA", None): os.environ["IZQUIERDA"] = sys.modules["guion_duelo"].G.IZQUIERDA      # 30/12: quién se sienta a la izquierda
if not os.environ.get("LUGAR"): os.environ["LUGAR"] = getattr(sys.modules["guion_duelo"].G, "LUGAR", "campo")          # 29/12: dónde se juega
import interfaz; interfaz.aplicar(M)          # paneles, subtítulos, libreta y carteles: los del pica pica de a 6
import numpy as np
from animar import Actor, FPS, MIRAR, revisar_cabeza, suave

SEGS, TOTAL, P = M.SEGS, M.TOTAL, M.P
OTRO = {"claude": "gpt", "gpt": "claude"}
NM = len(P["manos"]); LIN = sys.modules["guion_duelo"].G


def hora_de(n):
    h = getattr(LIN, "HORA", None)
    if h: return h.get(n, "dorada")
    return "dorada" if n <= NM * 0.45 else "ocaso" if n <= NM * 0.72 else "noche"


# ---------------------------------------------------------------- tomas
def tomas():
    out, ult, veces = [], None, {}
    for s in SEGS:
        tp, q, n = s["tipo"], s.get("quien"), s.get("mano_n") or 1
        if s.get("final") or tp == "cierre": n = NM
        if tp == "narra" and s.get("solapa") and not s.get("antes") and s["d"] < 1.1 and ult: c = ult          # el relator arriba de la jugada: la cámara no se mueve
        elif tp == "cierre" or s.get("intro") and not s.get("rotulo") or tp == "reparto" or tp == "narra": c = "general"
        elif s.get("muestra"): c = "muestra"
        elif tp in ("tira", "baza") or "tira" in s: c = ("alta_" + q if "tira" in s else ult) if M.VERT else "alta"
        elif tp == "puntos": c = ult if ult in ("alta", "muestra", "general") or ult.startswith("alta_") else "general"
        else:
            veces[q] = veces.get(q, 0) + 1
            larga = s["dv"] > 2.3 and not s.get("canto") and not s.get("piensa") and not s.get("final") and not s.get("rotulo")
            c = ("hombro_" if larga or (s.get("canto") and veces[q] % 4 == 0) else "") + q
        h = hora_de(n)
        if not out or (out[-1][1], out[-1][2]) != (c, h): out.append((s["t0"], c, h))
        ult = c
    if P.get("clip") and os.environ.get("SEDE") and out[-1][1] != "general":          # la mano termina en la toma general: de ahí sale la cámara para la mesa que sigue
        s = SEGS[-1]
        if s["tipo"] == "puntos" and s["t0"] - out[-1][0] > 0.8 and TOTAL - s["t0"] > 1.2: out.append((s["t0"], "general", out[-1][2]))
    return out


# ---------------------------------------------------------------- cartas: cada una con sus movimientos
B_REP = 0.25                      # cuándo sale la primera carta del reparto, y cada cuánto
PASO, VUELO = 0.20, 0.27


def movimientos():
    """{mano: dict(rep, cartas={carta: [(t0, t1, de, a, mano que la lleva)]})}. de/a: 'mazo', 'pila', 'abanico', ('mesa', i), ('muestra', j), 'tapada'."""
    out = {}
    for m in P["manos"]:
        n = m["n"]; ss = [s for s in SEGS if s.get("mano_n") == n and not s.get("final") and s["tipo"] != "cierre"]
        r = next(s for s in ss if s["tipo"] == "reparto"); C = {c: [] for k in M.ORDEN for c in m["cartas"][k]}; dueno = {c: k for k in M.ORDEN for c in m["cartas"][k]}
        orden = [m["mano"], OTRO[m["mano"]]]
        for j in range(6): c = m["cartas"][orden[j % 2]][j // 2]; t = r["t0"] + B_REP + PASO * j; C[c].append((t, t + VUELO, "mazo", "pila", None))
        tl = r["t0"] + B_REP + PASO * 5 + VUELO + 0.10
        for c in C: C[c].append((tl, tl + 0.60, "pila", "abanico", "izq"))
        fuera = {k: 0 for k in M.ORDEN}
        for s in ss:
            if "tira" in s:
                k = s["quien"]; t1 = s["t_tiro"] + s["d_vuelo"]; C[s["tira"]].append((t1 - 0.62, t1, "abanico", ("mesa", fuera[k]), "der")); fuera[k] += 1
        for s in ss:
            if s.get("muestra"):
                en = [c for c in s["muestra"] if not any(x[3][0] == "mesa" for x in C[c] if isinstance(x[3], tuple))]
                for j, c in enumerate(en): C[c].append((s["t0"] + 0.12, s["t0"] + 0.85, "abanico", ("muestra", j), "izq"))
                for c, k in dueno.items():             # la que no hace al tanto queda boca abajo: nada flota sin mano
                    if en and k == s["quien"] and C[c][-1][3] == "abanico": C[c].append((s["t0"] + 0.12, s["t0"] + 0.85, "abanico", "aparte", "izq"))
            if s.get("mazo"):
                for c, k in dueno.items():
                    if k == s["quien"] and C[c][-1][3] == "abanico": C[c].append((s["voz0"] + 0.45 * s["dv"], s["voz0"] + 0.45 * s["dv"] + 0.65, "abanico", "tapada", "izq"))
        out[n] = dict(t0=r["t0"], cartas=C, dueno=dueno, reparte=m["reparte"], sube=tl, orden=orden)
    return out


# ---------------------------------------------------------------- actuación
class Direccion:
    """Traduce el guion a miradas y gestos. Los ojos se mueven cuando quieren; la cabeza, con un descanso mínimo entre giros."""
    DESC = 1.75

    def __init__(self):
        self.A = {k: Actor(k, 3 + i * 5, TOTAL + 1, "rival") for i, k in enumerate(M.ORDEN)}; self.ord, self.golpes = [], []

    def m(self, k, t, donde): self.ord.append((t, 0, k, "mirar", donde))
    def g(self, k, t, **e): self.ord.append((t, 1, k, "gesto", e))

    def armar(self):
        A = self.A; ult = {k: -9 for k in A}; ref = {k: "rival" for k in A}
        for t, _, k, que, x in sorted(self.ord, key=lambda o: (o[0], o[1])):
            t = max(t, 0.0)
            if que == "gesto":
                for n in x:
                    p = A[k].incl if n == "incl" else A[k].expr[n]
                    if p.m and t < p.m[-1][0]: t = p.m[-1][0]
                A[k].gesto(t, **x); continue
            if ref[k] == x: continue
            y0, y1 = MIRAR[ref[k]][0], MIRAR[x][0]
            if abs(y1 - y0) > 3 and t - ult[k] < self.DESC:          # muy seguido: miran solo los ojos, la cabeza ya no gira
                yy, pp = MIRAR[x]; c = A[k]; act = c.cab(t); c.ojo.a(t, (max(act[0] - 24, min(act[0] + 24, yy)), pp), 0.07); c.cab.a(max(t, c.cab.m[-1][0] if c.cab.m else 0) + 0.05, (c.cab.m[-1][3][0] if c.cab.m else act[0], pp * 0.62), 0.45)
            else:
                A[k].mirar(t, x)
                if abs(y1 - y0) > 3: ult[k] = t
            ref[k] = x
        for s in SEGS:
            if "i" in s and s["quien"] in A and not s.get("piensa"):
                r = f"{VOCES}/{int(s['i']):02d}.wav"
                if os.path.exists(r): A[s["quien"]].decir(s["voz0"], r)
                elif P.get("clip"): A[s["quien"]].decir_mudo(s["voz0"], s["dv"])
        return A


def dirigir():
    D = Direccion(); j = lambda k: OTRO[k]
    for s in SEGS:
        tp, q, t0, t1 = s["tipo"], s.get("quien"), s["t0"], s["t1"]
        if tp == "reparto":
            r = s["reparte"]; D.m(r, t0 + 0.05, "mazo_i" if r == "gpt" else "mazo"); D.m(j(r), t0 + 0.35, "mesa"); D.g(r, t0, frunce=0, ceja=0.1, sonrisa=0.15, incl=2); D.g(j(r), t0, frunce=0, ceja=0.1, sonrisa=0.15, incl=2)
            for k in D.A: D.m(k, t0 + 1.95 + 0.12 * (k == r), "cartas"); D.g(k, t0 + 2.1, frunce=0.25, entrecierra=0.3)
        elif s.get("piensa"):
            D.m(q, t0 + 0.05, "cartas"); D.g(q, t0 + 0.1, frunce=0.45, entrecierra=0.35, ceja=0.05, sonrisa=0.05, lado=0, incl=3)
            if s["dv"] > 2.4: D.m(q, t0 + 0.55 * (t1 - t0), "arriba" if s["idx"] % 2 else "mesa"); D.g(q, t0 + 0.6 * (t1 - t0), frunce=0.2, ceja=0.35)
            D.m(j(q), t0 + 0.25, "rival"); D.g(j(q), t0 + 0.2, ceja=0.15, sorpresa=0)
        elif tp == "linea" and q in D.A and ("tira" not in s):
            if s.get("muestra"): D.m(q, t0 + 0.08, "mesa"); D.m(j(q), t0 + 0.4, "manos_rival"); D.g(q, t0 + 0.3, sonrisa=0.6, frunce=0, ceja=0.5); D.g(j(q), t0 + 0.8, sonrisa=-0.3, ceja=0.3)
            else:
                v = s["voz0"]; D.m(q, v - 0.12, "rival"); D.m(j(q), v + 0.1, "rival")
                if s.get("mazo"): D.g(q, v, frunce=0.2, ceja=-0.1, sonrisa=-0.45, incl=0); D.m(q, v + 0.5 * s["dv"], "mesa"); D.g(j(q), v + 0.5 * s["dv"], sonrisa=0.7, ceja=0.5)
                elif s.get("canto") and not s.get("respuesta"):
                    D.g(q, v - 0.05, frunce=0, ceja=0.75, ceja_izq=0.3 * (s["idx"] % 2), entrecierra=0.1, sonrisa=0.45, lado=0.4 * (s["idx"] % 3 == 0), incl=6.5); D.golpes.append((q, v + 0.10))
                    fu = "CUATRO" in s["canto"] or "FALTA" in s["canto"]; D.g(j(q), v + 0.35, sorpresa=0.85 if fu else 0.35, ceja=0.8 if fu else 0.45, sonrisa=-0.05 if fu else 0.1); D.g(j(q), v + 1.3, sorpresa=0, ceja=0.2)
                    D.g(q, t1 - 0.1, incl=3.5, ceja=0.3)
                elif s.get("respuesta") == "no_quiero": D.g(q, v, frunce=0.1, ceja=-0.15, sonrisa=-0.3, lado=-0.5, incl=0.5); D.g(j(q), v + 0.5, sonrisa=0.65, ceja=0.5)
                elif "son mejores" in (s.get("texto") or "").lower(): D.g(q, v, frunce=0, ceja=0.45, sonrisa=0.5, incl=4); D.g(j(q), v + 0.5, sonrisa=-0.3, ceja=0.15)
                elif "son_buenas" in s: D.g(q, v, sonrisa=-0.35, ceja=0.1, frunce=0.15); D.g(j(q), v + 0.4, sonrisa=0.6)
                elif s.get("final"): g = M.EQUIPOS[P["ganador"]][0] == q; D.g(q, v, sonrisa=0.95 if g else -0.2, ceja=0.8 if g else 0.0, frunce=0 if g else 0.35, incl=4 if g else 1)
                else: D.g(q, v, frunce=0, ceja=0.45, sonrisa=0.35, incl=4)
        elif "tira" in s:
            a = s["t_tiro"] + s["d_vuelo"]; D.m(q, a - 0.75, "mesa"); D.g(q, a - 0.7, frunce=0.1, ceja=0.2, sonrisa=0.15); D.m(j(q), a - 0.25, "manos_rival")
            if s.get("dv", 0) > 1.2: D.m(q, a + 0.3, "rival"); D.g(q, a + 0.2, ceja=0.5, sonrisa=0.4)
        elif tp == "baza" and s["gana"] != "parda": g = M.EQUIPOS[s["gana"]][0]; D.m(g, t0 + 0.1, "rival"); D.g(g, t0 + 0.1, sonrisa=0.55, ceja=0.4); D.g(j(g), t0 + 0.15, sonrisa=-0.2, ceja=0.05)
        elif tp == "puntos": g = M.EQUIPOS[s["eq"]][0]; D.m(g, t0 + 0.1, "rival"); D.m(j(g), t0 + 0.3, "vaso" if s["idx"] % 3 == 0 and not any(o is not s and o["tipo"] == "puntos" and abs(o["t0"] - s["t0"]) < 3 for o in SEGS) else "rival"); D.g(g, t0 + 0.1, sonrisa=0.6, ceja=0.35); D.g(j(g), t0 + 0.1, sonrisa=-0.2, ceja=0.1)
        elif tp == "cierre": g = M.EQUIPOS[P["ganador"]][0]; D.g(g, t0, sonrisa=0.9, ceja=0.6); D.g(j(g), t0, sonrisa=0.1)
    return D.armar(), D.golpes


MIRAR["mazo_i"] = (30, 28)


# ---------------------------------------------------------------- escena
def crear_escena(n, hora, fondo, detalle=1.0):
    """Escena de una mano. n = 0: todavía sin cartas (presentación)."""
    import bpy, escena1v1 as E, mesa
    from mathutils import Vector, Quaternion, Euler

    class EscenaPartido(E.Escena):
        def __init__(self, n):
            m = MOV.get(n); self.n, self.mov = n, m
            pl = type("Plan", (), dict(MANO={"claude": [], "gpt": []}, EN_MESA=[], TIRADAS=[], GOLPES=GOLPES, ACTORES=ACT))
            if m: pl.MANO = {k: [c for c in m["cartas"] if m["dueno"][c] == k] for k in M.ORDEN}
            super().__init__(pl, hora, fondo, detalle)
            r0 = (m or next(iter(MOV.values()), dict(reparte="claude")))["reparte"]          # antes de repartir, el mazo ya está del lado del que va a repartir
            if r0 == "gpt":
                for o in [o for o in bpy.data.objects if o.name.startswith("carta_dorso")]: o.location.x = -o.location.x
            if os.environ.get("SEDE") == "club": __import__("sedes").sin_sol()
            self.mz = Vector(((-0.36 if r0 == "claude" else 0.36), -0.52, mesa.TAPA + 0.031))
            # lugar en el abanico: se acomoda suave cuando sale una carta
            self.slot = {}
            for k in M.ORDEN:
                cs = pl.MANO[k]; sal = {c: next((x[0] for x in m["cartas"][c] if x[2] == "abanico"), 1e9) for c in cs} if m else {}
                for c in cs:
                    f = lambda t, c=c: (lambda q: q.index(c) - (len(q) - 1) / 2 if c in q else 0.0)([x for x in cs if sal[x] > t or x == c])
                    ts = sorted({sal[x] for x in cs if x != c and sal[x] < 1e8})
                    from animar import Pista
                    p = Pista(f(-1)); [p.a(t + 0.05, f(t + 0.01), 0.35) for t in ts]; self.slot[c] = p

        def local(self, k, donde, t, c):
            """Pose de la carta en coordenadas del jugador k."""
            inv = self.raiz[k].inverted(); iq = inv.to_quaternion()
            if donde == "abanico":
                off = float(self.slot[c](t)); i = self.plan.MANO[k].index(c); a = math.radians(off * 15); q = Euler((math.radians(68), 0, math.pi)).to_quaternion() @ Quaternion((0, 0, 1), -a)
                if getattr(self, "cam", "") in ("general", "alta"): q = Euler((0, 0, math.radians(GIRO_AB) * mesa.LADO[k])).to_quaternion() @ q          # en los planos abiertos, el abanico un poco abierto hacia la cámara: de canto parecía una varilla (31/12)
                return E.AB + Vector((0, 0, -0.085)) + (q @ Vector((0, 1, 0))) * 0.095 + (q @ Vector((0, 0, 1))) * 0.0016 * i, q
            i = self.plan.MANO[k].index(c); s = mesa.LADO[k]
            pila = 0.0011 * (5 - 2 * i - (k != self.mov["orden"][0])) if donde == "mazo" else 0          # en el mazo, una arriba de la otra: todas en el mismo lugar se veían negras
            if donde == "mazo": return inv @ (self.mz + Vector((0, 0, pila))), iq @ Euler((math.pi, 0, 0.15)).to_quaternion()
            if donde == "pila": return inv @ Vector((s * 0.33, 0.03 * s + 0.01 * i, mesa.TAPA + 0.0012 + 0.0011 * (2 - i))), iq @ Euler((math.pi, 0, mesa.YAW[k] + 0.25 * (i - 1))).to_quaternion()
            if donde == "aparte": return inv @ Vector((s * 0.338, 0.048, mesa.TAPA + 0.0010)), iq @ Euler((math.pi, 0, mesa.YAW[k] + 0.05)).to_quaternion()
            if donde == "tapada": p, y = mesa.lugar_muestra(k, 0); return inv @ (p + Vector((0, 0, 0.0011 * i))), iq @ Euler((math.pi, 0, y + 0.10 * (i - 1))).to_quaternion()
            p, y = (mesa.lugar_jugada if donde[0] == "mesa" else mesa.lugar_muestra)(k, donde[1]); return inv @ p, iq @ Euler((0, 0, y)).to_quaternion()

        def pose_carta(self, c, t):
            k = self.mov["dueno"][c]; L = self.mov["cartas"][c]; x = next((x for x in reversed(L) if t >= x[0]), None)
            if x is None: return self.local(k, "mazo", t, c)
            t0, t1, de, a, lado = x; u = min(1, (t - t0) / (t1 - t0)); (p0, q0), (p1, q1) = self.local(k, de, t, c), self.local(k, a, t, c)
            if u >= 1: return p1, q1
            if q0.dot(q1) < 0: q1 = -q1
            s_ = suave(u); alto = 0.05 if de == "mazo" else 0.055
            if de == "pila" and a == "abanico":          # las tres juntas, como un solo taco que se abre: cada una por su lado se atravesaban y una carta se veía mitad dorso, mitad frente (31/12)
                m = self.plan.MANO[k][1]; (c0, b0), (c1, b1) = self.local(k, de, t, m), self.local(k, a, t, m); b1 = -b1 if b0.dot(b1) < 0 else b1; i0, i1 = b0.inverted(), b1.inverted()
                g0, g1 = i0 @ q0, i1 @ q1; g1 = -g1 if g0.dot(g1) < 0 else g1; b = b0.slerp(b1, suave(min(1, u * 1.12)))
                return c0.lerp(c1, s_) + Vector((0, 0, alto * math.sin(math.pi * s_))) + b @ (i0 @ (p0 - c0)).lerp(i1 @ (p1 - c1), s_), b @ g0.slerp(g1, s_)
            return p0.lerp(p1, s_) + Vector((0, 0, alto * math.sin(math.pi * s_))), q0.slerp(q1, suave(min(1, u * 1.12)))

        def muneca(self, p, lado, u):
            """Dónde va la muñeca que lleva la carta, entre el abanico (u=0) y la mesa (u=1)."""
            s = -1 if lado == "der" else 1; d0, d1 = Vector((s * 0.075, 0.075, 0.020)), Vector((s * 0.012, 0.130, 0.052)); r0, r1 = Vector((math.radians(-14), math.radians(s * 25), math.radians(-s * 38))), Vector((math.radians(14), 0, math.radians(-s * 3)))
            return p + d0.lerp(d1, u), r0.lerp(r1, u)

        def poner(self, t):
            R = E.REPOSO; m = self.mov
            for k, Pj in self.P.items():
                d = ACT[k].pose(t); ext = 0.0; giro = 0.0; der = (Vector(R["der"][0]), "mesa", Vector(R["der"][2])); mesa_i = (Vector(R["izq_mesa"][0]), "mesa", Vector(R["izq_mesa"][2])); aba = (Vector(R["izq"][0]), "abanico", Vector(R["izq"][2])); izq = mesa_i
                mez = lambda a, b, u: (a[0].lerp(b[0], suave(u)), a[1] if suave(u) < 0.45 else b[1], a[2].lerp(b[2], suave(u)))
                if m:
                    cs = self.plan.MANO[k]; sube = m["sube"]
                    if any(x[3] == ("muestra", 1) and t >= x[0] for c in cs for x in m["cartas"][c]): mesa_i = (mesa_i[0] + Vector((-0.01, 0.075, 0)), mesa_i[1], mesa_i[2])          # con dos cartas del tanto en la mesa, la mano se apoya más cerca del cuerpo y no las tapa
                    # el que reparte: la mano del lado de la cámara va al mazo y larga las cartas
                    if m["reparte"] == k:
                        lado = "der" if k == "claude" else "izq"; mzl = self.raiz[k].inverted() @ self.mz; w, r = self.muneca(mzl, lado, 1.0); w = w + Vector((0, 0.0, 0.012)); t0 = m["t0"]; fin = t0 + B_REP + PASO * 6
                        if t0 - 0.35 <= t < fin + 0.45:
                            j = (t - t0 - B_REP) / PASO; pul = math.sin(math.pi * (j % 1)) if 0 <= j < 6 else 0; hacia = -0.055 if (int(j) % 2 == 0) == (m["orden"][0] != k) else 0.02
                            sobre = (w + Vector((-0.02 * pul * (1 if lado == "izq" else -1), hacia * pul, 0.018 * pul)), "pinza", r); rep = der if lado == "der" else mesa_i
                            u = (t - t0 + 0.35) / 0.45; v = (t - fin) / 0.40; x = mez(rep, sobre, u) if u < 1 else mez(sobre, rep, v) if v > 0 else sobre; ext = max(ext, 0.35 * min(suave(u), 1 - suave(v)))
                            if lado == "der": der = x
                            else: izq = x
                    if t >= sube: izq = mez(izq if izq is not mesa_i else mesa_i, aba, (t - sube) / 0.55)
                    ult_sal = 1e9
                    # cartas que lleva cada mano
                    for c in cs:
                        for (a, b, de, donde, lado) in m["cartas"][c]:
                            if de != "abanico" or donde == "aparte": continue
                            busca = 0.42 if lado == "der" else 0.10
                            if a - busca <= t < b + 0.62:
                                w0, r0 = self.muneca(self.local(k, "abanico", a, c)[0], lado, 0); w1, r1 = self.muneca(self.local(k, donde, b, c)[0], lado, 1); rep = der if lado == "der" else aba
                                if lado == "izq": w0, r0 = aba[0], aba[2]
                                if t < a: x = mez(rep, (w0, "pinza", r0), (t - a + busca) / busca); x = (x[0] + Vector((0, 0, 0.03 * math.sin(math.pi * suave((t - a + busca) / busca)))), x[1], x[2])
                                elif t < b:
                                    s_ = suave((t - a) / (b - a)); pc = self.pose_carta(c, t)[0]; w, r = self.muneca(pc, lado, s_)
                                    if lado == "izq": w = w0.lerp(w1, s_) + Vector((0, 0, 0.05 * math.sin(math.pi * s_))); r = r0.lerp(r1, s_)
                                    x = (w, "pinza", r)
                                else:
                                    v = (t - b - 0.08) / 0.5; dest = der if lado == "der" else mesa_i; x = mez((w1, "pinza", r1), dest, v); x = (x[0] + Vector((0, 0, 0.045 * math.sin(math.pi * suave(v)))), x[1], x[2])
                                e_ = suave((t - a + busca * 0.6) / 0.6) * (1 - suave((t - b - 0.05) / 0.55)); 
                                if e_ > ext: ext, giro = e_, 13.0 if lado == "der" else -13.0
                                if lado == "der": der = x
                                else: izq = x
                    # sin cartas en la mano: la izquierda descansa en la mesa
                    sal = [next((x for x in m["cartas"][c] if x[2] == "abanico"), None) for c in cs]
                    if all(sal):
                        f = max(x[1] if x[4] == "izq" else x[0] for x in sal); por = any(x[4] == "izq" for x in sal)
                        if por and t >= f + 0.62: izq = mesa_i
                        elif not por and t >= f + 0.2: izq = mez(aba, mesa_i, (t - f - 0.2) / 0.6)
                for q_, g in GOLPES:
                    if q_ == k and g - 0.34 <= t < g and der[1] == "mesa": u = (t - g + 0.34) / 0.34; der = (der[0] + Vector((0, -0.02, 0.085)) * math.sin(math.pi * u ** 1.7), der[1], der[2])
                d["der"], d["izq"] = (der[0], der[1], tuple(der[2])), (izq[0], izq[1], tuple(izq[2])); d["incl"] += 11.0 * ext; d["giro"] += giro * ext; ab = mesa.ABRE.get(CAM_FIJA or toma(t)[1][1], 0); d["abre"] = mesa.LADO[k] * (ab[k] if isinstance(ab, dict) else ab); Pj.posar(d)
                if m:
                    M_ = self.raiz[k]
                    for c in self.plan.MANO[k]: p, q = self.pose_carta(c, t); o = self.cartas[c]; o.rotation_mode = "QUATERNION"; o.location = M_ @ p; o.rotation_quaternion = M_.to_quaternion() @ q
            bpy.context.view_layer.update()
    return EscenaPartido(n)


CAM_FIJA = None                  # para probar encuadres: todas las tomas con esta cámara


def mano_en(t):
    n = 0
    for k, m in MOV.items():
        if t >= m["t0"] - (0.40 if n == 0 else 0) - 1e-6: n = k          # en la primera, un rato antes: la mano tiene que viajar hasta el mazo, no aparecer ahí
    return n


TOMAS, MOV = tomas(), movimientos()
ACT, GOLPES = dirigir()
fallas = [x for a in ACT.values() for x in revisar_cabeza(a)]
if fallas: raise SystemExit("CABEZAS: vaivén o giros sin motivo\n  " + "\n  ".join(fallas[:20]))


fallas = interfaz.revisar(M, TOMAS)
if fallas and not os.environ.get("PROBAR_ENCUADRE"): raise SystemExit("INTERFAZ: algo tapa una cara\n  " + "\n  ".join(fallas))


def toma(t):
    i = max(j for j, x in enumerate(TOMAS) if t >= x[0] - 1e-6); return i, TOMAS[i]


GIRO_AB = float(os.environ.get("GIRO_AB", 21))


def despejar(cam):
    """En los primeros planos, la botella y el vaso quedan justo atrás de las cartas del rival en el panel y asoma solo la tapita: ahí no van (31/12)."""
    import bpy, mesa
    for g in bpy.data.objects:
        if g.name.split(".")[0] in ("botella", "vaso") and g.type == "EMPTY" and abs(g.matrix_world.translation.x) < mesa.R and abs(g.matrix_world.translation.y) < 1:
            for h in g.children_recursive: h.hide_render = cam in ("claude", "gpt")


# ---------------------------------------------------------------- montaje
def base(nf):
    """Fondo + jugadores de ese cuadro, con la cámara empujando despacio."""
    import montaje1v1 as V
    from PIL import Image
    t = nf / M.FPS; f = min(int(t * FPS + 1e-6), int(TOTAL * FPS) - 1); t = f / FPS; i, (t0, cam, hora) = toma(t); t1 = TOMAS[i + 1][0] if i + 1 < len(TOMAS) else TOTAL
    r = f"{SAL}/f/fondo_{hora}_{cam}.png"
    vivo = os.environ["LUGAR"] == "salon"
    if not vivo and r not in _F: _F[r] = Image.open(r).convert("RGB").resize((M.W, M.H), Image.LANCZOS)
    if _B.get("f") != f:          # 29/12: el video va a 60 y los jugadores a 30: cada cuadro de jugadores se compone una sola vez
        if not os.path.exists(f"{SAL}/a/a{f:05d}.png") and f >= int(TOTAL * FPS) - 3: f = max(k for k in range(f - 3, f) if os.path.exists(f"{SAL}/a/a{k:05d}.png"))          # el total cambia un cuadro según los fps del video
        if VIAJE and f < int(VIAJE * FPS) and not os.path.exists(f"{SAL}/a/a{f:05d}.png"): f = int((VIAJE - 0.1) * FPS)          # tapado por la cámara que llega de la otra mesa: no se renderiza
        a = Image.open(f"{SAL}/a/a{f:05d}.png").convert("RGBA")
        if a.size != (M.W, M.H): a = a.resize((M.W, M.H), Image.LANCZOS)
        im = (fondo_vivo(hora, cam, t) if vivo else _F[r]).copy(); im.paste(a, (0, 0), a); _B.update(f=f, im=V.brillo(im))
    im = _B["im"]; s = M.seg_en(nf / M.FPS); z = acerca(nf / M.FPS)
    if s.get("canto") and not s.get("respuesta"): z += 0.05 * max(0, 1 - abs(nf / M.FPS - s["voz0"] - 0.12) / 0.16)
    return Image.fromarray(np.clip(np.asarray(M.zoom(im, z, 0.5, 0.45), float) * V.VIN, 0, 255).astype(np.uint8)).convert("RGBA")


_F, _B = {}, {}
LAZO, FPS_LAZO = int(os.environ.get("LAZO", 24)), int(os.environ.get("FPS_LAZO", 6))          # Mundial: las mesas de atrás son un lazo de 4 s que va y vuelve, a 6 cuadros por segundo y fundidos


def fondo_vivo(hora, cam, t):
    """Fondo del salón con las otras mesas jugando."""
    from PIL import Image
    r = f"{SAL}/f/fondo_{hora}_{cam}_%02d.jpg"; x = (t * FPS_LAZO) % (2 * (LAZO - 1)); x = x if x < LAZO - 1 else 2 * (LAZO - 1) - x; i = int(x); u = x - i
    for j in {i, min(i + 1, LAZO - 1)}:
        if (cam, j) not in _F:
            for q in [q for q in _F if isinstance(q, tuple) and q[0] != cam]: del _F[q]
            _F[(cam, j)] = Image.open(r % j).convert("RGB").resize((M.W, M.H), Image.LANCZOS)
    return Image.blend(_F[(cam, i)], _F[(cam, min(i + 1, LAZO - 1))], u) if u > 0.02 else _F[(cam, i)]


def _vertical():
    """VERT=1: los mismos efectos (brillo, bordes oscuros) y las caras de los íconos, a 1080x1920."""
    import montaje1v1 as V
    V.W, V.H = M.W, M.H; y, x = np.mgrid[0:M.H, 0:M.W]; V.VIN = (1 - 0.20 * np.clip(np.hypot((x - M.W / 2) / (M.W / 2), (y - M.H / 2) / (M.H / 2)) - 0.75, 0, 1) ** 1.5)[..., None]
    f0, i0 = M.foto, M.icono
    def foto(r):
        from PIL import Image
        return Image.open(r).convert("RGB").resize((1920, 1080), Image.LANCZOS) if os.path.basename(r).startswith("ret_") else f0(r)          # retratos: vienen en horizontal
    def icono(k, s):
        M.VERT = False
        try: return i0(k, s)
        finally: M.VERT = True
    M.foto, M.icono = foto, icono


if M.VERT: _vertical()


VIAJE = 1.6 if P.get("clip") and os.environ.get("SEDE") else 0.0


def acerca(t):
    """Cuánto se acercó la cámara en esta toma."""
    i, (t0, cam, _) = toma(t); t1 = TOMAS[i + 1][0] if i + 1 < len(TOMAS) else TOTAL; v = VIAJE if t0 == 0 else 0; u = min(1, max(0, t - t0 - v) / max(t1 - t0 - v, 3.0))          # mientras la cámara viene de la otra mesa, no empuja
    return 1.0 + (0.045 if cam not in ("muestra", "alta") else 0.02) * (u * u * (3 - 2 * u))


def cuadro(nf):
    from PIL import Image
    t = nf / M.FPS; ov = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); s = M.seg_en(t); tl, D, tp = t - s["t0"], s["t1"] - s["t0"], s["tipo"]; pts, p_ant, u_p = s["pts"], None, 1.0
    if tp == "cierre": return M.cierre(s, t, ov)
    lz = base(nf)
    if s.get("pts_nuevos"): pts, p_ant, u_p = s["pts_nuevos"], s["pts"], M.ease((tl - 0.15) / 0.9)
    if tp != "narra" or not s.get("solapa"): pass
    elif s.get("antes"): M.anotador(ov, s["pts"]); return M.fin(lz, t, ov)
    if s.get("intro") or tp == "narra" and not s.get("solapa"):
        if s.get("rotulo"): M.rotulo(lz, s, t)
        elif not s.get("intro"): M.anotador(ov, s["pts"])
        M.subt(ov, s, t, etiqueta=False); return M.fin(lz, t, ov)
    if s.get("final"): M.anotador(ov, s["pts"]); M.subt(ov, s, t); return M.fin(lz, t, ov)
    n = s["mano_n"]
    if tp == "reparto":
        lleg = M.llegada_reparto(n); pop = {c: (tl - ta) / 0.35 for c, (k, ta) in lleg.items() if 0 <= tl - ta < 0.35}; quedan = {c for c, (k, ta) in lleg.items() if tl >= ta}
        M.hud(ov, dict(s, turno=None), t, pts, pop=pop, quedan=quedan, jug=[]); M.aviso(ov, [(f"MANO {M.MANOS[n].get('n_real', n)}", (255, 236, 140), 30), (f"REPARTE {M.CORTO[M.MANOS[n]['reparte']]}", (255, 255, 255), 24)], tl, D, y=112); return M.fin(lz, t, ov)
    cam = toma(t)[1][1]
    if tp == "linea" and cam in ("alta", "general") and M.habla_de(s, t) and not s.get("piensa") and not s.get("muestra"): interfaz.parlante_cabeza(M, lz, cam, s["quien"], acerca(t), t)
    M.hud(ov, dict(s, turno=None) if tp == "narra" else s, t, pts, p_ant, u_p,          # mientras relata, ninguno iluminado: "¡se lo ganó por uno!" con el otro prendido se entiende al revés (31/12)
          baza_viva=s if tp == "baza" else None)
    if tp == "baza":
        x = [(f"{M.ORDINAL[s['n']]} MANO:", (255, 255, 255), 22), ("PARDA", (255, 236, 140), 26)] if s["gana"] == "parda" else [(f"{M.ORDINAL[s['n']]} MANO:", (255, 255, 255), 22), (M.NOM_EQ[s["gana"]], M.COL[s["jugador"]], 26)]; M.aviso(ov, x, tl, D)
    if s.get("muestra"): resalte_muestra(lz, s, t, nf)
    if tp == "linea": M.subt(ov, s, t)
    if tp == "puntos": lz.alpha_composite(ov); ov = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); M.resalte_puntos(lz, ov, s, t, pts, p_ant, u_p)
    return M.fin(lz, t, ov)


def resalte_muestra(lz, s, t, nf):
    """Las dos cartas del tanto quedan recuadradas con un brillo ahí, sobre la mesa (nada encima de la imagen)."""
    from PIL import Image, ImageDraw, ImageFilter
    from mesa_datos import CAMS, CW, CH, donde
    a = M.ease((t - s["t0"] - 0.95) / 0.3)
    if a <= 0: return
    cam, z = toma(t)[1][1], acerca(t)
    loc, mira, lens = CAMS[cam]; fw = np.array(mira, float) - loc; fw /= np.linalg.norm(fw); rt = np.cross(fw, [0, 0, 1.0]); rt /= np.linalg.norm(rt); up = np.cross(rt, fw); F = lens / 36 * max(M.W, M.H); g = Image.new("RGBA", lz.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for (x, y, yaw) in donde(MOV[s["mano_n"]], s["quien"], s["muestra"]):
        c, sn = math.cos(yaw), math.sin(yaw); q = []
        for ex, ey in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            px, py = ex * (CW / 2 + 0.006), ey * (CH / 2 + 0.006); v = np.array([x + px * c - py * sn, y + px * sn + py * c, 0.771]) - loc; zz = v @ fw; X, Y = M.W / 2 + F * (v @ rt) / zz, M.H / 2 - F * (v @ up) / zz; w, h = M.W / z, M.H / z; q.append(((X - (M.W * 0.5 - w / 2)) * z, (Y - min(max(0.45 * M.H - h / 2, 0), M.H - h)) * z))
        d.line(q + [q[0], q[1]], fill=(255, 226, 120, int(255 * a)), width=9, joint="curve")
    lz.alpha_composite(g.filter(ImageFilter.GaussianBlur(9))); lz.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.2)))


def _lleg(n):
    o = MOV[n]; return {c: (o["dueno"][c], x[0][1] - o["t0"]) for c, x in o["cartas"].items()}


def campo(N, desfase, patio=M.patio):
    """Fondo del campo, como en la prueba que aprobó: viento suave, los pájaros de siempre mientras hay sol y grillos a la noche."""
    SR = M.SR; T = np.arange(N) / SR + desfase; r = np.random.default_rng(5 + int(desfase)).normal(size=N); F = np.fft.rfft(r); fr = np.fft.rfftfreq(N, 1 / SR)
    v = np.fft.irfft(F * np.exp(-((np.log10(fr + 1) - 2.35) / 0.34) ** 2), N); v = v / np.sqrt((v ** 2).mean()) * (0.7 + 0.3 * np.sin(2 * np.pi * T / 7.3) * np.sin(2 * np.pi * T / 4.1 + 1))
    noche = min([x[0] for x in TOMAS if x[2] == "noche"], default=1e9); t = np.arange(N) / SR; n = np.clip((t - noche + 1) / 3, 0, 1); p = patio(N, desfase); p = p / (np.sqrt((p ** 2).mean()) + 1e-9)
    g = np.sin(2 * np.pi * 4300 * T) * np.clip(np.sin(2 * np.pi * 26 * T), 0, 1) * np.convolve((np.sin(2 * np.pi * 1.35 * T) > 0.1).astype(float), np.ones(960) / 960, "same"); g /= np.sqrt((g ** 2).mean())
    return (0.55 * v + p * (1 - n) + 0.45 * g * n).astype(np.float32)


def parque(N, desfase, patio=M.patio):
    """Fondo del parque: hojas con brisa, los pájaros de siempre mientras hay sol, la ciudad lejos y, de noche, apenas unos grillos."""
    SR = M.SR; T = np.arange(N) / SR + desfase; F = np.fft.rfft(np.random.default_rng(15 + int(desfase)).normal(size=N)); fr = np.fft.rfftfreq(N, 1 / SR)
    banda = lambda c, a: (lambda x: x / np.sqrt((x ** 2).mean()))(np.fft.irfft(F * np.exp(-((np.log10(fr + 1) - c) / a) ** 2), N))
    hojas = banda(3.35, 0.22) * (0.55 + 0.45 * np.sin(2 * np.pi * T / 9.1) * np.sin(2 * np.pi * T / 5.3 + 0.7)); ciudad = banda(2.05, 0.20) * (0.8 + 0.2 * np.sin(2 * np.pi * T / 13.7))
    noche = min([x[0] for x in TOMAS if x[2] == "noche"], default=1e9); t = np.arange(N) / SR; n = np.clip((t - noche + 1) / 3, 0, 1); p = patio(N, desfase); p = p / (np.sqrt((p ** 2).mean()) + 1e-9)
    g = np.sin(2 * np.pi * 4100 * T) * np.clip(np.sin(2 * np.pi * 24 * T), 0, 1) * np.convolve((np.sin(2 * np.pi * 0.9 * T) > 0.45).astype(float), np.ones(960) / 960, "same"); g /= np.sqrt((g ** 2).mean())
    return (0.30 * hojas + (0.40 + 0.15 * n) * ciudad + p * (1 - n) + 0.22 * g * n).astype(np.float32)


def bodegon(N, desfase, patio=M.patio):
    """Fondo del bodegón: gente, platos y copas (cafe/busy de earshot, aprendido de grabaciones reales).
    30/12: el murmullo con heladera hecho a mano con código le pareció feo a Valentín, y sin ambiente tampoco le gustó: quiere que se note el bodegón."""
    import wave
    with wave.open(os.path.join(M.K, "sonidos", "bodegon.wav")) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; sr = w.getframerate()
    assert sr == M.SR, sr; return np.resize(np.roll(x, -int(desfase * sr)), N).copy()


M.patio = {"campo": campo, "parque": parque, "bodegon": bodegon, "salon": bodegon}[os.environ.get("LUGAR", "campo")]
if os.environ.get("LUGAR") == "bodegon": M.FONDO = 0.022
M.llegada_reparto = _lleg
M.cu = lambda k, pose, b=0: f"{RET}/ret_{k}_{'sonrisa' if pose == 'sonrisa' else 'n'}.png"
M.alta = lambda n, e: f"{SAL}/final.png"


def parejo(w):
    """Volumen del video entero a -15 LUFS con una sola ganancia (nada que suba y baje solo) y un tope en los picos."""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", w, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return f"volume={-15 - float(e.rsplit('I:', 1)[1].split()[0]):.2f}dB,alimiter=limit=0.84:level=false"


def caras_mundial():
    """Las caritas de los paneles y la libreta salen de la lámina (mundial/caras), sin renderizar retratos."""
    from PIL import Image, ImageDraw
    quien = {"claude": os.environ["IZQUIERDA"], "gpt": os.environ["RIVAL"]}; hechas = {}
    def icono(k, s):
        if (k, s) not in hechas:
            q = 4; S = (s + 3) * q; c = Image.open(f"{K}/mundial/caras/{quien[k]}.png").convert("RGB").resize((S, S), Image.LANCZOS); o = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(o).ellipse((0, 0, S - 1, S - 1), fill=(255, 255, 255, 255)); m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((6, 6, S - 7, S - 7), fill=255); o.paste(c, (0, 0), m); hechas[(k, s)] = o.resize((s + 3, s + 3), Image.LANCZOS)
        return hechas[(k, s)]
    M.icono = icono


if os.environ["LUGAR"] == "salon": caras_mundial()


def main():
    i, n = (int(x) for x in ARG.split("/")) if "/" in ARG else (0, 1); NF = int(TOTAL * FPS)
    if MODO == "plan":          # lo que necesita mundial/armar.py para pegar esta mano con las demás
        import json
        json.dump(dict(total=TOTAL, acerca=acerca(TOTAL - 1e-3), reparte=next((s["t0"] for s in SEGS if s["tipo"] == "reparto"), 0), camaras=sorted({c for _, c, _ in TOMAS}), puntos=[(s["t0"] + 0.2, s["pts_nuevos"]) for s in SEGS if s["tipo"] == "puntos"], inicio=M.P["inicio"], relato=[dict(t=s["voz0"], d=s["dv"], texto=s["texto"], i=s["i"]) for s in SEGS if s["tipo"] == "narra"], voces=[(s["voz0"], s["voz0"] + s["dv"], s["quien"], s["texto"]) for s in SEGS if "i" in s and s["tipo"] != "narra"]), open(f"{SAL}/plan.json", "w"), ensure_ascii=False, indent=1); M.audio_clip = M.audio(); np.save(f"{SAL}/pista.npy", M.audio_clip); np.save(f"{SAL}/partes.npy", np.stack(M.PARTES).astype(np.float32)); print(f"{TOTAL:.2f} s", len(TOMAS), "tomas", sorted({c for _, c, _ in TOMAS})); return
    if MODO == "probar":
        print(f"{TOTAL:.1f} s, {NF} cuadros, {len(TOMAS)} tomas, fondos: {len({(h, c) for _, c, h in TOMAS})}"); print("cabezas OK")
        for k in [0] + list(MOV):
            if n > 1 and k % n != i: continue
            a = MOV[k]["t0"] if k else 0; b = MOV[k + 1]["t0"] if k + 1 in MOV else TOTAL
            if b - a < 0.05: continue
            E = crear_escena(k, "dorada", False); [E.poner(t) for t in np.arange(a, b, 0.1)]; print("mano", k, "brazos OK", flush=True)
    elif MODO == "fondos" and os.environ["LUGAR"] == "salon":          # un lazo por cámara, a media resolución (está fuera de foco)
        import bpy, mesa, salon
        os.makedirs(f"{SAL}/f", exist_ok=True); os.environ["ANCHO"] = os.environ.get("ANCHO_F", "960"); os.environ["MUESTRAS"] = os.environ.get("MUESTRAS_F", "20"); L = [(h, c, j) for h, c in sorted({(h, c) for q_, (t_, c, h) in enumerate(TOMAS) if not os.environ.get("TRAMO") or (t_ < float(os.environ["TRAMO"].split("-")[1]) and (TOMAS[q_ + 1][0] if q_ + 1 < len(TOMAS) else TOTAL) > float(os.environ["TRAMO"].split("-")[0]))}) for j in range(LAZO)]; L = [("dorada", c, j) for c in os.environ["CAMARAS"].split(",") for j in range(LAZO)] if os.environ.get("CAMARAS") else L; L = L[i * len(L) // n:(i + 1) * len(L) // n]; E = None
        for h, c, j in L:
            if E is None: E = crear_escena(0, h, True); E.poner(0.5); bpy.context.scene.render.image_settings.file_format = "JPEG"; bpy.context.scene.render.image_settings.quality = 93
            salon.posar_gente(j / FPS_LAZO, 38 if c in ("general", "alta", "muestra") else 24); mesa.camara(c); E.render(f"{SAL}/f/fondo_{h}_{c}_{j:02d}.jpg")
        print(len(L), "fondos")
    elif MODO == "fondos":
        import mesa
        pares = sorted({(h, c) for _, c, h in TOMAS} | {("dorada", "retrato_claude"), ("dorada", "retrato_gpt")}); os.makedirs(f"{SAL}/f", exist_ok=True)
        for h, c in pares[i::n]: E = crear_escena(0, h, True, float(os.environ.get("DETALLE", 1))); E.poner(0.5); mesa.camara(c); E.render(f"{SAL}/f/fondo_{h}_{c}.png"); print("fondo", h, c, flush=True)
    elif MODO in ("actores", "algunos"):
        import mesa
        os.makedirs(f"{SAL}/a", exist_ok=True); fr = [int(float(x) * FPS) for x in ARG.split(",")] if MODO == "algunos" else range(i * NF // n, min(NF, (i + 1) * NF // n + 1))      # +1: el montaje a 60 del mismo bloque pisa el primer cuadro del siguiente
        if MODO == "actores" and os.environ.get("TRAMO"):          # TRAMO=5.0-12.5 (segundos): solo ese pedazo de la mano, para una prueba corta
            a_, b_ = (float(x) for x in os.environ["TRAMO"].split("-")); fr = range(int(a_ * FPS), min(NF, int(b_ * FPS) + 2)); fr = fr[i * len(fr) // n:(i + 1) * len(fr) // n]
        if MODO == "actores" and os.environ.get("DESDE") and not os.environ.get("TRAMO"): fr = range(int(float(os.environ["DESDE"]) * FPS), NF); fr = fr[i * len(fr) // n:min(len(fr), (i + 1) * len(fr) // n + 1)]
        if MODO == "actores" and os.environ.get("REHACER"):
            fr = [f for x in os.environ["REHACER"].split(",") for f in range(int(x.split("-")[0]), int(x.split("-")[1]) + 1)]; fr = fr[i * len(fr) // n:(i + 1) * len(fr) // n]
        E = None; t0 = time.time()
        for f in fr:
            r = f"{SAL}/a/a{f:05d}.png"
            if os.path.exists(r) and MODO == "actores": continue
            t = f / FPS; _, (_, cam, hora) = toma(t); q = mano_en(t)
            if E is None or (E.n, E.hora) != (q, hora): E = crear_escena(q, hora, False)
            E.cam = cam; E.poner(t); mesa.camara(cam); despejar(cam); E.render(r)
        print(f"{len(fr)} cuadros en {time.time() - t0:.0f} s", flush=True)
    elif MODO == "retratos":
        import mesa
        from PIL import Image
        faltan = [k for k in M.ORDEN if not os.path.exists(f"{SAL}/f/fondo_dorada_retrato_{k}.png")]; os.makedirs(f"{SAL}/f", exist_ok=True)
        if faltan:          # 29/12: sin los fondos del largo (cuando se hacen solo los shorts) los renderiza acá
            E = crear_escena(0, "dorada", True, float(os.environ.get("DETALLE", 1))); E.poner(0.5)
            for k in faltan: mesa.camara("retrato_" + k); E.render(f"{SAL}/f/fondo_dorada_retrato_{k}.png")
        for nom, g in (("n", dict(ceja=0.35, boca=(0, 1, 0.25, 0))), ("sonrisa", dict(ceja=0.6, boca=(0.35, 1.05, 0.95, 0)))):
            E = crear_escena(0, "dorada", False)
            for k in M.ORDEN:
                for q, Pj in E.P.items(): d = ACT[q].pose(0.0); d.update(yaw=0, pitch=0, roll=0, giro=0, parp=0, mira=(0, 0), **g); d.update(yaw=(34 if k == "gpt" else -34), mira=(6 if k == "gpt" else -6, 0)); Pj.posar(d)
                mesa.camara("retrato_" + k); r = f"{SAL}/ret_{k}_{nom}.png"; E.render(r); a = Image.open(r).convert("RGBA"); f = Image.open(f"{SAL}/f/fondo_dorada_retrato_{k}.png").convert("RGB").resize(a.size); f.paste(a, (0, 0), a); f.save(r)
    elif MODO in ("cuadros", "montar", "unir"):
        if not os.path.exists(f"{SAL}/final.png"):
            try: base(int((TOTAL - 0.1) * M.FPS)).convert("RGB").save(f"{SAL}/final{os.getpid()}.png"); os.replace(f"{SAL}/final{os.getpid()}.png", f"{SAL}/final.png")
            except FileNotFoundError: pass
        if MODO == "cuadros":
            os.makedirs(f"{SAL}/control", exist_ok=True)
            for x in ARG.split(","): cuadro(int(round(float(x) * M.FPS))).save(f"{SAL}/control/t{float(x):07.2f}.jpg", quality=90)
        elif MODO == "montar":
            N = int(TOTAL * M.FPS); ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M.W}x{M.H}", "-r", str(M.FPS), "-i", "-", *os.environ.get("CODEC", "-c:v libx264 -preset medium -crf 19").split(), "-pix_fmt", "yuv420p", f"{M.SALIDA}.p{i:02d}.mp4"], stdin=subprocess.PIPE)
            a_, b_ = (float(x) for x in os.environ["TRAMO"].split("-")) if os.environ.get("TRAMO") else (0, 1e9); Q = range(int(a_ * M.FPS), min(N, int(b_ * M.FPS) + 1))
            for q in Q[i * len(Q) // n:(i + 1) * len(Q) // n]: ff.stdin.write(cuadro(q).tobytes())
            ff.stdin.close(); assert ff.wait() == 0
        else:
            w = M.audio(); l = M.SALIDA + ".txt"; open(l, "w").write("".join(f"file '{os.path.abspath(M.SALIDA)}.p{j:02d}.mp4'\n" for j in range(int(ARG))))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", l, "-i", w, "-c:v", "copy", "-af", parejo(w), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", M.SALIDA], check=True); print("OK", M.SALIDA)


if __name__ == "__main__": main()
