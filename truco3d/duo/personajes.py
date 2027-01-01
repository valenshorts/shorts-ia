"""Los personajes de siempre (25/12, Valentín: "no me gustaron esos personajes. volvé a lo de antes"): el disco redondo con el
nombre en la cara, ojos saltones, cejas y boca que cambia, cuerpo liso del color de cada uno, brazos de tubo y guantes blancos.
Son las mismas medidas y materiales de prueba4/escena_duelo.py (Opus contra Opus) y escena6.py. No rediseñarlos.

Lo que se mantiene de la versión nueva es el movimiento: la cabeza solo gira para mirar (animar.py) y el brazo tiene largo fijo.
Local de cada uno: mira hacia -Y, X a su izquierda, Z arriba; el origen está en el piso, debajo del asiento.
"""
import math, os
from base import *

HOMBRO = (0.19, -0.04, 0.88)
BRAZO, ANTE = 0.27, 0.27        # largo fijo: nunca se estiran
CUELLO_Z = 1.02                 # donde se apoya la cabeza: sobre ese punto cabecea
ESCALA = 0.72                   # tamaño del disco (antes 0.80, con una mesa más grande)
FUENTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "canal", "marca", "fuentes", "ArchivoBlack.ttf")

EXTRA = {}          # accesorios que suma otro módulo: nombre -> función(personaje, bola, cubo, P)
FICHAS = {
    "claude": dict(color=(0.74, 0.17, 0.035), aro=(0.98, 0.85, 0.75), nombre="OPUS 5.6", tam=0.075, gorro="paja"),       # anteojos redondos y sombrero de paja
    "gpt": dict(color=(0.60, 0.028, 0.16), aro=(1.0, 0.86, 0.90), nombre="SONNET 5.6", tam=0.066),         # la boina de siempre, con color y nombre propios
}
# Quién se sienta a la derecha: RIVAL=gemini (lo pone partido.py con el RIVAL de lineas_<partido>.py). Sin nada, Sonnet.
RIVALES = {
    "sonnet": FICHAS["gpt"],
    "gemini": dict(color=(0.16, 0.30, 0.85), aro=(0.82, 0.88, 1.0), nombre="GEMINI", tam=0.08, gorro="memoriosa"),   # la Memoriosa del a 6
    "haiku": dict(color=(0.015, 0.36, 0.33), aro=(0.80, 1.0, 0.95), nombre="HAIKU 5.5", tam=0.072, gorro="gorra"),      # el Pibe (30/12): gorra de costado y pecas
    "opus": FICHAS["claude"],
}
# Quién se sienta a la izquierda: IZQUIERDA=sonnet (de lineas_<partido>.py). Sin nada, Opus.
if os.environ.get("MUNDIAL"):          # 30/12: los 16 del Mundial (mundial/gorros.py), por su id
    import sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundial")); import gorros; from equipos import IAS as _I
    EXTRA.update({k: getattr(gorros, k) for k in gorros.FICHAS if hasattr(gorros, k)}); RIVALES.update({k: dict(color=c, aro=a, nombre=_I[k]["nombre"], tam=t, gorro=g) for k, (c, a, t, g) in gorros.FICHAS.items()})
FICHAS = {"claude": RIVALES[os.environ.get("IZQUIERDA", "opus")], "gpt": RIVALES[os.environ.get("RIVAL", "sonnet")]}


class Personaje:
    def __init__(self, k, loc, yaw, cartas_fn=None):
        self.k, f = k, FICHAS[k]; self.f = f
        self.raiz = vacio("raiz_" + k, loc); self.raiz.rotation_euler = (0, 0, yaw)
        self.torso = vacio("torso_" + k, (0, 0.03, 0.55), self.raiz)          # se inclina desde la cadera
        self.cab = vacio("cab_" + k, (0, -0.03, CUELLO_Z - 0.55), self.torso)
        self.cuerpo = mat("cuerpo_" + k, tuple(c * 0.55 for c in f["color"]), 0.5); self.guante = mat("guante_" + k, (0.95, 0.95, 0.93), 0.4)
        T = lambda o: self._a(o, self.torso, (0, -0.03, -0.55))
        T(self._cil(0.2, 0.34, (0, 0, 0.72), self.cuerpo)); T(esfera("hombros", 0.2, (0, 0, 0.89), self.cuerpo, (1, 1, 0.55), nu=48))
        T(self._cil(0.06, 0.12, (0, 0, 0.98), self.cuerpo))
        for s in (-1, 1): T(esfera("hombro", 0.052, (s * HOMBRO[0], HOMBRO[1], HOMBRO[2]), self.cuerpo))
        self.br = {}
        for lado, s in (("izq", 1), ("der", -1)):
            tr = [self._cil(r, BRAZO, (0, 0, 0), self.cuerpo, 24) for r in (0.046, 0.042)]
            codo = esfera("codo", 0.047, (0, 0, 0), self.cuerpo); gu = esfera("guante", 0.060, (0, 0, 0), self.guante, (1.0, 1.2, 0.7))
            mu = esfera("codo", 0.042, (0, 0, 0), self.cuerpo)          # la punta del antebrazo, redondeada: sin esto se veía un corte plano
            for o in (*tr, codo, gu, mu): o.parent = self.raiz
            self.br[lado] = dict(s=s, a=tr[0], b=tr[1], codo=codo, guante=gu, mu=mu)
        self.reposo = dict(izq=((0.165, -0.345, 0.868), "abanico"), der=((-0.215, -0.335, 0.822), "mesa"))
        self._cara()

    # ---------------------------------------------------------------- piezas
    def _a(self, o, padre, corre=(0, 0, 0)):
        o.parent = padre; o.location = Vector(o.location) + Vector(corre); return o

    def _cil(self, r, h, loc, m, n=48, rot=(0, 0, 0), esc=(1, 1, 1)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.active_object
        o.scale = esc; o.data.materials.append(m); bpy.ops.object.shade_auto_smooth(angle=math.radians(40)); return o

    def _toro(self, R, r, loc, m, corte=None, n=64):
        """Aro (o medio aro: corte = función de y que dice qué puntos se quedan)."""
        us, vs = n, 10; pts = [(((R + r * math.cos(b)) * math.cos(a)), ((R + r * math.cos(b)) * math.sin(a)), r * math.sin(b)) for a in np.linspace(0, 2 * math.pi, us, False) for b in np.linspace(0, 2 * math.pi, vs, False)]
        cs = [(i * vs + j, ((i + 1) % us) * vs + j, ((i + 1) % us) * vs + (j + 1) % vs, i * vs + (j + 1) % vs) for i in range(us) for j in range(vs)]
        if corte: cs = [c for c in cs if all(corte(pts[q][1]) for q in c)]
        o = malla("aro", pts, cs, m); o.location = loc; return o

    def _cara(self):
        """Todo lo de la cabeza, en el plano del disco: X a su izquierda, Y arriba, Z hacia afuera."""
        f = self.f; k = self.k
        g = vacio("disco_" + k, (0, 0, 0.44 * ESCALA - 0.035), self.cab); g.rotation_euler = (math.radians(90), 0, 0); g.scale = (ESCALA,) * 3; self.g = g
        D = mat("disco_" + k, f["color"], 0.5, emis=(f["color"], 0.05)); A = mat("aro_" + k, f["aro"], 0.3, emis=(f["aro"], 0.10))
        B = mat("ojo_" + k, (0.97, 0.97, 0.97), 0.3); N = mat("pupila_" + k, (0.01, 0.01, 0.01), 0.3); M = mat("boca_" + k, (0.12, 0.02, 0.02), 0.5)
        oc = tuple(c * 0.62 for c in f["color"]); Z = mat("nariz_" + k, oc, 0.4, emis=(oc, 0.05)); DI = mat("diente_" + k, (0.98, 0.98, 0.96), 0.3); LE = mat("lengua_" + k, (0.75, 0.16, 0.16), 0.5)
        P = lambda o: self._a(o, g)
        cubo = lambda loc, esc, m, rz=0: P(self._cubo(loc, esc, m, rz)); bola = lambda r, loc, esc, m: P(esfera("p", r, loc, m, esc, nu=40, nv=24))
        P(self._cil(0.44, 0.06, (0, 0, 0), D, 96)); P(self._toro(0.44, 0.025, (0, 0, 0), A, n=96))
        self.blancos, self.pupilas, self.cejas, self.parpados, self.ojos_risa = [], [], [], [], []
        for ex in (-0.13, 0.13):
            self.blancos.append(bola(0.075, (ex, 0.08, 0.04), (1, 1.25, 0.35), B)); self.pupilas.append((bola(0.035, (ex, 0.075, 0.065), (1, 1, 0.4), N), ex))
            self.cejas.append((cubo((ex, 0.2, 0.045), (0.08, 0.016, 0.01), N), ex))
            self.parpados += [bola(0.077, (ex, 0.08, 0.04), (1.02, 1.27, 0.36), D), cubo((ex, 0.055, 0.069), (0.066, 0.007, 0.006), N)]
            self.ojos_risa.append(P(self._toro(0.062, 0.013, (ex, 0.045, 0.06), N, lambda y: y > 0.010, 40)))
        bola(0.05, (0, 0, 0.05), (0.75, 0.9, 0.55), Z)
        self.cerrada = cubo((0, -0.12, 0.04), (0.12, 0.014, 0.01), M); self.abierta = bola(0.1, (0, -0.13, 0.04), (1.15, 0.75, 0.25), M)
        self.sonrisa = P(self._toro(0.1, 0.016, (0, -0.08, 0.04), M, lambda y: y < -0.018)); self.triste = P(self._toro(0.1, 0.016, (0, -0.2, 0.04), M, lambda y: y > 0.033))
        self.bocao = P(self._toro(0.06, 0.022, (0, -0.14, 0.045), M)); self.bocao.scale = (0.9, 1.2, 1)
        n = 40; an = np.linspace(math.pi, 2 * math.pi, n); r = 0.15
        self.risa = P(malla("risa", [(r * math.cos(a), r * math.sin(a), z) for z in (0.0, 0.010) for a in an], [tuple(range(n, 2 * n))] + [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n - 1, 0, n, 2 * n - 1)], M, False)); self.risa.location = (0, -0.07, 0.045)
        self.risa_d = cubo((0, -0.088, 0.053), (0.112, 0.016, 0.006), DI); self.risa_l = bola(0.06, (0, -0.185, 0.05), (1.15, 0.42, 0.15), LE)
        cu = bpy.data.curves.new("nombre", "FONT"); cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = f["nombre"], f["tam"], "CENTER", "CENTER", 0.006
        cu.font = bpy.data.fonts.load(FUENTE, check_existing=True); o = bpy.data.objects.new("nombre", cu); bpy.context.scene.collection.objects.link(o); o.location = (0, -0.3, 0.035); cu.materials.append(A); P(o)
        if f.get("gorro") == "paja":        # anteojos redondos y sombrero de paja
            MA = mat("marco", (0.03, 0.03, 0.03), 0.3, metal=0.3); PA = mat("paja", (0.86, 0.72, 0.42), 0.8); CI = mat("cinta", (0.12, 0.12, 0.14), 0.5)
            for ex in (-0.13, 0.13): P(self._toro(0.105, 0.013, (ex, 0.08, 0.075), MA, n=48))
            cubo((0, 0.1, 0.075), (0.03, 0.008, 0.008), MA)
            for r_, h_, y_, m_ in ((0.36, 0.02, 0.45, PA), (0.2, 0.18, 0.55, PA), (0.205, 0.045, 0.485, CI)): P(self._cil(r_, h_, (0, y_, 0), m_, 64, (math.radians(90), 0, 0)))
        elif f.get("gorro") == "memoriosa":      # boina azul con palito, lápiz en la oreja y pelo castaño (escena6.py)
            BO = mat("boina", (0.05, 0.07, 0.25), 0.8); o = bola(0.3, (0.06, 0.43, 0), (1.05, 0.33, 1.0), BO); o.rotation_euler = (0, 0, math.radians(-12))
            P(self._cil(0.015, 0.07, (0.08, 0.54, 0), BO, 12, (math.radians(90), 0, 0)))
            LA = mat("lapiz", (0.95, 0.75, 0.10), 0.5); PU = mat("punta_lapiz", (0.85, 0.65, 0.45), 0.6); r_ = (0, math.radians(90), math.radians(25))
            P(self._cil(0.022, 0.34, (-0.36, 0.2, 0.04), LA, 6, r_))
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.022, radius2=0.0, depth=0.06, location=(-0.215, 0.268, 0.04), rotation=r_); o = bpy.context.active_object; o.data.materials.append(PU); P(o)
            PE = mat("pelo", (0.20, 0.075, 0.03), 0.55)
            for loc, esc in (((0, -0.11, -0.06), (0.60, 0.575, 0.06)), ((-0.47, -0.22, -0.01), (0.055, 0.42, 0.04)), ((0.47, -0.22, -0.01), (0.055, 0.42, 0.04))): bola(1, loc, esc, PE)
        elif f.get("gorro") == "gorra":          # gorra con visera de costado, botón arriba, pecas y una curita
            GO = mat("gorra", (0.80, 0.42, 0.03), 0.75, bump=(140, 0.5)); VI = mat("visera", (0.55, 0.055, 0.04), 0.65); PC = mat("pecas", tuple(c * 0.45 for c in f["color"]), 0.6); CU = mat("curita", (0.80, 0.55, 0.36), 0.7)
            o = bola(0.3, (0, 0.455, -0.01), (1.12, 0.56, 0.95), GO); o.rotation_euler = (0, 0, math.radians(7)); bola(0.026, (-0.021, 0.625, 0), (1, 0.7, 1), VI)
            o = bola(0.2, (0.33, 0.385, 0.13), (1.25, 0.10, 1.05), VI); o.rotation_euler = (math.radians(10), 0, math.radians(-13))
            for a, b in ((-0.215, -0.030), (-0.262, -0.008), (-0.255, -0.058), (0.215, -0.030), (0.262, -0.008), (0.255, -0.058)): bola(0.0105, (a, b, 0.031), (1, 1, 0.35), PC)
            cubo((-0.30, 0.165, 0.034), (0.046, 0.016, 0.004), CU, math.radians(35))
        elif f.get("gorro") in EXTRA:          # 30/12: los del mundial (mundial/gorros.py)
            EXTRA[f["gorro"]](self, bola, cubo, P)
        else:                    # boina de paño
            BO = mat("boina", (0.05, 0.05, 0.07), 0.8); o = bola(0.3, (0.06, 0.43, 0), (1.15, 0.36, 1.0), BO); o.rotation_euler = (0, 0, math.radians(-12))
            P(self._cil(0.015, 0.07, (0.08, 0.55, 0), BO, 12, (math.radians(90), 0, 0)))

    def _cubo(self, loc, esc, m, rz=0):
        o = malla("c", [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False)
        o.location = loc; o.scale = esc; o.rotation_euler = (0, 0, rz); return o

    # ---------------------------------------------------------------- brazos
    def _pisa(self, H, C, M):
        """¿El brazo atraviesa la tapa de la mesa? (borde a 0,29 m del asiento, tapa a 0,77 m de alto y 6 cm de espesor)"""
        for p0, p1, n in ((H, C, 8), (C, M, 14)):
            for i in range(n + 1):
                p = p0.lerp(p1, i / n)
                if p.y < -0.25 and 0.68 < p.z < 0.77 + 0.036: return True
        return False

    def _brazo(self, lado, mano, pose, rot):
        """Muñeca en 'mano' (local de raíz). Dos tramos de largo fijo; si no llega, frena."""
        b = self.br[lado]; s = b["s"]
        H = self.torso.matrix_basis @ Vector((s * HOMBRO[0], HOMBRO[1] - 0.03, HOMBRO[2] - 0.55))
        M = Vector(mano); d = M - H; L = d.length
        if L > BRAZO + ANTE - 0.002: raise SystemExit(f"BRAZO: {self.k} no llega a {tuple(round(v, 3) for v in M)} (faltan {L - BRAZO - ANTE:.3f} m): inclinar más el torso")
        a = L / 2; eje = d.normalized(); alto = math.sqrt(max(BRAZO ** 2 - a * a, 0)); C = None
        for z in np.arange(-0.8, 1.6, 0.02):          # el codo cae, y sube lo justo para que el brazo no se meta en la mesa
            ab = Vector((s * 0.80, 0.18, z)); ab = (ab - ab.dot(eje) * eje).normalized(); C = H + eje * a + ab * alto
            if not self._pisa(H, C, M): break
        else: raise SystemExit(f"BRAZO: el brazo de {self.k} se mete en la mesa")
        for o, p, q in ((b["a"], H, C), (b["b"], C, M)):
            o.location = (p + q) / 2; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
        b["codo"].location = C; b["mu"].location = M
        R = Euler(rot if rot is not None else (0, 0, 0)).to_matrix(); b["guante"].rotation_euler = rot or (0, 0, 0)
        b["guante"].location = M + R @ Vector((0, -0.045, 0.0)) if pose != "abanico" else M + Vector((-0.040, -0.052, 0.012))

    # ---------------------------------------------------------------- pose de un cuadro
    def posar(self, p):
        """Mismas entradas que antes (ver animar.Actor.pose). 'abre' (grados) = cuánto se abre el jugador hacia la cámara de la toma."""
        g = p.get; inc = g("incl", 0)
        self.torso.rotation_euler = (math.radians(inc + 1), 0, math.radians(g("giro", 0))); a = g("aire", 0); self.torso.scale = (1 + 0.004 * a, 1 + 0.010 * a, 1 + 0.003 * a)
        abre = g("abre", 0.0); yaw = g("yaw", 0) + abre
        if abs(abre) >= 38: yaw = min(yaw, -26) if abre < 0 else max(yaw, 26)       # nunca de canto a la cámara
        self.cab.rotation_euler = Euler((math.radians(g("pitch", 0) * 0.62 - inc * 0.75 - 1), math.radians(g("roll", 0)), math.radians(yaw - g("giro", 0))), "XYZ")
        # ojos: miran a donde mira el personaje aunque la cara esté abierta a la cámara
        mx, my = g("mira", (0, 0)); hx = max(-1, min(1, (mx - abre * 0.75) / 26)); hy = max(-1, min(1, (my - g("pitch", 0) * 0.38) / 22))
        ab, an, so, la = g("boca", (0, 1, 0.12, 0)); sor = g("sorpresa", 0) > 0.5; fr, ce = g("frunce", 0), g("ceja", 0)
        ver = lambda o, v: setattr(o, "hide_render", not v)
        rie = so >= 0.6 and not sor; cerr = g("parp", 0) > 0.45 and not (rie and so >= 0.9)
        guina = rie and so >= 0.9          # carcajada: ojos en arco
        for o in self.blancos: ver(o, not cerr and not guina)
        for o, ex in self.pupilas: ver(o, not cerr and not guina); o.location = (ex + 0.036 * hx, 0.075 + 0.040 * hy, 0.065)
        for o in self.parpados: ver(o, cerr)
        for o in self.ojos_risa: ver(o, guina)
        for o, ex in self.cejas:
            su = ce + (g("ceja_izq", 0) if ex > 0 else 0) + 0.8 * g("sorpresa", 0); o.location.y = 0.2 + 0.042 * max(-0.6, min(1.3, su)) - 0.022 * fr
            o.rotation_euler = (0, 0, math.radians((22 if ex > 0 else -22) * fr + (-8 if ex > 0 else 8) * g("ceja_izq", 0) * (ex > 0)))
        habla = ab > 0.10
        ver(self.bocao, sor and not habla); ver(self.abierta, habla and not rie); ver(self.cerrada, not habla and not sor and -0.25 < so < 0.3)
        ver(self.sonrisa, not habla and not sor and 0.3 <= so < 0.6); ver(self.triste, not habla and not sor and so <= -0.25)
        for o in (self.risa, self.risa_d, self.risa_l): ver(o, rie)
        self.abierta.scale = (0.80 + 0.34 * (an - 0.74) / 0.40 + 0.10 * ab, 0.18 + 0.66 * min(1.1, ab), 0.25)
        q = 0.62 + 0.42 * min(1, ab); self.risa.scale = (1, 0.95 * q, 1); self.risa_l.location.y = -0.07 - 0.115 * q
        self.sonrisa.location.x = 0.035 * la; self.sonrisa.rotation_euler = (0, 0, math.radians(12 * la))
        for lado in ("izq", "der"):
            v = g(lado) or (*self.reposo[lado], None); self._brazo(lado, v[0], v[1], v[2] if len(v) > 2 else None)
