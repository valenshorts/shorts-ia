"""Arma la escena del mano a mano y renderiza en dos capas: el fondo (una vez por cámara y por hora, con las sombras de los
jugadores) y los jugadores con la mesa (cuadro por cuadro, sobre transparente).

  python3 escena1v1.py <plan.py> fondos <carpeta>            un PNG por cámara y hora
  python3 escena1v1.py <plan.py> actores <carpeta> [i/n]      los cuadros (parte i de n)
  CUADROS=10,200 ...  solo esos      ANCHO=960 MUESTRAS=16 ...   más chico para probar
"""
import importlib.util, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Quaternion
from base import *
import bodegon, lugares, mesa, parque
from personajes import Personaje
from animar import Actor, FPS, revisar_cabeza, suave

LUGAR = os.environ.get("LUGAR", "campo")       # campo | parque | bodegon
LUGARES = {"campo": (lugares.campo, lugares.luces, (0.26, 0.19, 0.08)), "parque": (parque.parque, parque.luces, (0.24, 0.14, 0.07)), "bodegon": (bodegon.bodegon, bodegon.luces, (0.16, 0.12, 0.08))}
if LUGAR == "salon":          # 30/12: el Mundial (mundial/salon.py)
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundial")); import salon; LUGARES["salon"] = (salon.salon, salon.luces, (0.05, 0.07, 0.16))
    if os.environ.get("SEDE"): import sede_motor; sede_motor.conectar(LUGARES)          # 31/12: club, plaza, teatro, estadio o cancha (mundial/sede_motor.py)
REPOSO = {"der": ((-0.215, -0.335, 0.822), "mesa", (math.radians(-6), 0, 0.10)), "izq": ((0.165, -0.345, 0.868), "abanico", (math.radians(-22), math.radians(62), 0.12)),
          "izq_mesa": ((0.200, -0.340, 0.822), "mesa", (math.radians(-6), 0, -0.10))}
AB = Vector((0.110, -0.425, 0.985))       # centro del abanico (local del jugador)


def cargar_plan(ruta):
    e = importlib.util.spec_from_file_location("plan", ruta); m = importlib.util.module_from_spec(e); e.loader.exec_module(m); return m


def pose_abanico(j, n):
    """Pose local de la carta j de n en la mano: de frente a su dueño, un poco inclinada."""
    a = math.radians((j - (n - 1) / 2) * 15)
    q = Euler((math.radians(68), 0, math.pi)).to_quaternion() @ Quaternion((0, 0, 1), -a)
    piv = AB + Vector((0, 0, -0.085)); arriba = q @ Vector((0, 1, 0))
    return piv + arriba * 0.095 + (q @ Vector((0, 0, 1))) * (0.0016 * j), q


class Tirada:
    """Una carta que va de la mano a la mesa. t0: la mano sale a buscarla."""
    BUSCA, LLEVA, VUELVE = 0.50, 0.62, 0.50
    def __init__(self, k, t0, carta, lugar, slot=0, de=1): self.k, self.t0, self.carta, self.lugar, self.slot, self.de = k, t0, carta, lugar, slot, de
    @property
    def t1(self): return self.t0 + self.BUSCA
    @property
    def t2(self): return self.t1 + self.LLEVA
    @property
    def t3(self): return self.t2 + 0.10 + self.VUELVE


class Escena:
    def __init__(self, plan, hora, fondo, detalle=1.0):
        bpy.ops.wm.read_factory_settings(use_empty=True); self.plan = plan; self.hora = hora; mesa._mat.clear()
        antes = set(bpy.data.objects)
        if fondo: LUGARES[LUGAR][0](hora, detalle)
        else:
            LUGARES[LUGAR][1](hora)
            p = malla("rebote", [(-12, -6, 0), (12, -6, 0), (12, 14, 0), (-12, 14, 0)], [(0, 1, 2, 3)], mat("rebote", LUGARES[LUGAR][2], 1.0)); p.visible_camera = False
        medio = set(bpy.data.objects)
        mesa.mesa(); mesa.bebidas(); mesa.mazo()
        self.P = {k: Personaje(k, (mesa.LADO[k] * mesa.R, 0, 0), mesa.YAW[k]) for k in ("claude", "gpt")}
        for k in self.P: mesa.silla(k)
        self.raiz = {k: Matrix.Translation((mesa.LADO[k] * mesa.R, 0, 0)) @ Matrix.Rotation(mesa.YAW[k], 4, "Z") for k in self.P}
        self.cartas = {}
        for k, mano in plan.MANO.items():
            for j, c in enumerate(mano): self.cartas[c] = mesa.carta(c)
        for k, i, c in plan.EN_MESA:
            o = mesa.carta(c); p, y = mesa.lugar_jugada(k, i); o.location = p; o.rotation_euler = (0, 0, y); self.cartas[c] = o
        self.nuestros = set(bpy.data.objects) - medio
        if fondo:
            for o in self.nuestros: o.visible_camera = False
        sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; V_ = bool(os.environ.get("VERT")); W = int(os.environ.get("ANCHO", 1080 if V_ else 1920)); r.resolution_x, r.resolution_y = W, W * 16 // 9 if V_ else W * 9 // 16
        c = sc.cycles; c.samples = int(os.environ.get("MUESTRAS", 64 if fondo else 20)); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = os.environ.get("LIMPIEZA", "HIGH"); c.max_bounces = 6; c.transparent_max_bounces = 16; c.seed = 7
        c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
        sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = sede_motor.EXPO if os.environ.get("SEDE") else dict(dorada=0.38, ocaso=0.45, noche=0.55)[hora]
        r.film_transparent = not fondo; c.film_transparent_glass = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB" if fondo else "RGBA"; r.image_settings.compression = 40

    # ---------------------------------------------------------------- un instante
    def _carta_u(self, tr, u):
        """Pose local de la carta en vuelo (u de 0 a 1) y de la muñeca que la lleva."""
        p0, q0 = pose_abanico(tr.slot, tr.de)
        pm, ym = mesa.lugar_jugada(tr.k, tr.lugar); inv = self.raiz[tr.k].inverted()
        p1 = inv @ pm; q1 = (inv.to_quaternion() @ Euler((0, 0, ym)).to_quaternion())
        if q0.dot(q1) < 0: q1 = -q1
        s = suave(u); p = p0.lerp(p1, s) + Vector((0, 0, 0.055 * math.sin(math.pi * s)))
        giro = suave(min(1, u * 1.12)); q = q0.slerp(q1, giro)
        d0, d1 = Vector((-0.075, 0.075, 0.020)), Vector((-0.012, 0.130, 0.052))
        r0, r1 = Vector((math.radians(-14), math.radians(-25), math.radians(38))), Vector((math.radians(14), 0, math.radians(3)))
        return p, q, p + d0.lerp(d1, s), r0.lerp(r1, s)

    def poner(self, t):
        pl = self.plan; abre = mesa.ABRE.get(toma(pl, t)[1], 0)
        for k, P in self.P.items():
            A = pl.ACTORES[k]; d = A.pose(t); tiros = [x for x in pl.TIRADAS if x.k == k]
            quedan = [c for c in pl.MANO[k] if not any(x.carta == c and t >= x.t1 for x in tiros)]
            # mano libre
            p, ps, r = [Vector(REPOSO["der"][0]), "mesa", Vector(REPOSO["der"][2])]
            for x in tiros:
                if x.t0 <= t < x.t3:
                    _, _, w0, r0 = self._carta_u(x, 0); _, _, w1, r1 = self._carta_u(x, 1)
                    if t < x.t1: s = suave((t - x.t0) / x.BUSCA); p, ps, r = p.lerp(w0, s) + Vector((0, 0, 0.03 * math.sin(math.pi * s))), "pinza" if s > 0.25 else "mesa", r.lerp(r0, s)
                    elif t < x.t2: _, _, p, r = self._carta_u(x, (t - x.t1) / x.LLEVA); ps = "pinza"
                    else: s = suave((t - x.t2 - 0.10) / x.VUELVE); p, ps, r = w1.lerp(p, s) + Vector((0, 0, 0.045 * math.sin(math.pi * s))), "pinza" if s < 0.55 else "mesa", r1.lerp(r, s)
            for g in getattr(pl, "GOLPES", []):      # palmada en la mesa al cantar: sube un poco y cae justo con la palabra
                if g[0] == k and g[1] - 0.34 <= t < g[1] + 0.05: u = (t - g[1] + 0.34) / 0.34; p = p + Vector((0, -0.02, 0.085)) * (math.sin(math.pi * min(1, u) ** 1.7) if u < 1 else 0)
            d["der"] = (p, ps, tuple(r))
            # mano del abanico: cuando se queda sin cartas se apoya
            fin = max([x.t1 for x in tiros], default=1e9) if not quedan or len(tiros) == len(pl.MANO[k]) else 1e9
            a, b = REPOSO["izq"], REPOSO["izq_mesa"]; s = suave((t - fin - 0.25) / 0.6)
            d["izq"] = (Vector(a[0]).lerp(Vector(b[0]), s), a[1] if s < 0.45 else b[1], tuple(Vector(a[2]).lerp(Vector(b[2]), s)))
            # el cuerpo acompaña a la mano que se estira
            ext = 0
            for x in tiros:
                ext = max(ext, suave((t - x.t0 - 0.1) / 0.7) * (1 - suave((t - x.t2 - 0.08) / 0.6)))
            d["incl"] += 14.0 * ext; d["giro"] += 13.0 * ext; d["abre"] = mesa.LADO[k] * (abre[k] if isinstance(abre, dict) else abre); P.posar(d)       # se inclina y adelanta el hombro
            for c in pl.MANO[k]:
                o = self.cartas[c]; x = next((x for x in tiros if x.carta == c), None); M = self.raiz[k]
                if x is None or t < x.t1: j = quedan.index(c); pp, q = pose_abanico(j, len(quedan))
                else: pp, q, _, _ = self._carta_u(x, min(1, (t - x.t1) / x.LLEVA))
                o.rotation_mode = "QUATERNION"; o.location = M @ pp; o.rotation_quaternion = M.to_quaternion() @ q
        bpy.context.view_layer.update()

    def render(self, ruta):
        bpy.context.scene.render.filepath = ruta; bpy.ops.render.render(write_still=True)


def toma(plan, t):
    return next(x for x in reversed(plan.TOMAS) if t >= x[0] - 1e-6)


def main():
    plan = cargar_plan(sys.argv[1]); modo, sal = sys.argv[2], sys.argv[3]; os.makedirs(sal, exist_ok=True)
    fallas = [x for A in plan.ACTORES.values() for x in revisar_cabeza(A)]
    if fallas: raise SystemExit("CABEZAS: vaivén o giros sin motivo\n  " + "\n  ".join(fallas))
    print("cabezas OK", flush=True)
    i, n = (int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "0/1").split("/"))
    if modo == "fondos":
        pares = sorted({(x[2], x[1]) for x in plan.TOMAS}); mios = pares[i::n]
        for h in sorted({h for h, _ in mios}):
            E = Escena(plan, h, True, float(os.environ.get("DETALLE", 1)))
            for hh, c in mios:
                if hh == h: t = time.time(); E.poner(next(x[0] for x in plan.TOMAS if x[1] == c and x[2] == h) + 0.5); mesa.camara(c); E.render(f"{sal}/fondo_{h}_{c}.png"); print("fondo", h, c, round(time.time() - t, 1), flush=True)
        return
    N = int(round(plan.DUR * FPS)); fr = [int(x) for x in os.environ["CUADROS"].split(",")] if os.environ.get("CUADROS") else list(range(i * N // n, (i + 1) * N // n))
    E = None; t0 = time.time()
    for f in fr:
        t = f / FPS; _, cam, hora = toma(plan, t)[:3]; ruta = f"{sal}/a{f:05d}.png"
        if os.path.exists(ruta) and not os.environ.get("CUADROS"): continue
        if E is None or E.hora != hora: E = Escena(plan, hora, False)
        E.poner(t); mesa.camara(cam); E.render(ruta)
    print(f"{len(fr)} cuadros en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__": main()
