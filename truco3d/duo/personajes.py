"""Personajes con cuerpo (25/12, Valentín: "ahora son un disco, boludo, cada uno"): cabeza con volumen, orejas, nariz,
párpados, cejas de pelo, boca con dientes y lengua, manos con dedos y ropa propia. Cada uno se mueve con posar().

Local de cada uno: mira hacia -Y, X a su izquierda, Z arriba; el origen está en el piso, debajo del asiento.
"""
import math
from base import *

CUELLO_Z = 1.13          # articulación del cuello (el eje de la cabeza)
HOMBRO = (0.205, 0.0, 1.03)
BRAZO, ANTE = 0.27, 0.27   # largo fijo: nunca se estiran

FICHAS = {
    # Opus 5.6: naranja, sombrero de paja y anteojos redondos (el de siempre), camisa arremangada, chaleco y moño
    "claude": dict(piel=(0.83, 0.29, 0.10), oscura=(0.42, 0.10, 0.03), iris=(0.10, 0.05, 0.03), cara=(0.205, 0.195, 0.235),
                   cachete=0.028, menton=0.14, nariz=(0.040, 0.046, 0.036), ceja=(0.13, 0.05, 0.02), pelo=(0.16, 0.06, 0.025)),
    # Sonnet 5.6, el payador (soneto): bordó rosado, chambergo negro, pelo largo, bigote fino, poncho y pañuelo
    "gpt": dict(piel=(0.62, 0.16, 0.24), oscura=(0.26, 0.04, 0.08), iris=(0.03, 0.10, 0.07), cara=(0.182, 0.185, 0.248),
                cachete=0.014, menton=0.25, nariz=(0.030, 0.055, 0.045), ceja=(0.02, 0.016, 0.02), pelo=(0.010, 0.008, 0.011)),
}


def _cabeza_np(f, nu=64, nv=48):
    v, c = esfera_np(nu, nv)
    a, b, h = f["cara"]
    x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy()
    baja = np.clip(-z, 0, 1)
    fx = 1 - f["menton"] * baja ** 1.6
    # un poco más cuadrada que una esfera: se lee como una cabeza y no como una pelota
    px, py, pz = np.sign(x) * np.abs(x) ** 0.92, np.sign(y) * np.abs(y) ** 0.95, np.sign(z) * np.abs(z) ** 0.96
    P = np.stack([px * a * fx, py * b * (1 - 0.10 * baja), pz * h], 1)
    for s in (-1, 1):        # cachetes
        d = ((x - s * 0.55) ** 2 + (y + 0.72) ** 2 + (z + 0.28) ** 2)
        P += v * (f["cachete"] * np.exp(-d / 0.10))[:, None]
    d = (x ** 2 / 0.5 + (y + 0.85) ** 2 + (z - 0.42) ** 2 * 3)      # arco de las cejas
    P += v * (0.012 * np.exp(-d / 0.18))[:, None]
    return P, c


class Personaje:
    def __init__(self, k, loc, yaw, cartas_fn=None):
        self.k, f = k, FICHAS[k]
        self.f = f
        self.raiz = vacio("raiz_" + k, loc); self.raiz.rotation_euler = (0, 0, yaw)
        self.torso = vacio("torso_" + k, (0, 0.03, 0.55), self.raiz)          # gira desde la cadera
        self.cab = vacio("cab_" + k, (0, 0, CUELLO_Z - 0.55), self.torso)
        self.piel = mat("piel_" + k, f["piel"], 0.48, sss=0.12, capa=0.12, bump=(55, 0.10))
        self.labio = mat("labio_" + k, f["oscura"], 0.4, capa=0.2)
        self.mpelo = mat("pelo_" + k, f["pelo"], 0.55, bump=(140, 0.5))
        self._cabeza(); self._ojos(); self._cejas(); self._boca(); self._ropa(); self._piernas(); self._brazos()
        (self._opus if k == "claude" else self._sonnet)()
        self.objetos = [o for o in bpy.data.objects if self._mio(o)]

    def _mio(self, o):
        while o:
            if o == self.raiz:
                return True
            o = o.parent
        return False

    # ---------------------------------------------------------------- cabeza
    HZ = 0.245             # centro de la cabeza arriba del cuello

    def _cabeza(self):
        f = self.f
        P, c = _cabeza_np(f)
        a, b, h = f["cara"]
        piezas = [(P, c)]
        nx, ny, nz = f["nariz"]
        piezas.append(elipsoide((0, -b - ny * 0.32, -0.035), (nx, ny, nz)))
        piezas.append(capsula((0, -b * 0.98, 0.045), (0, -b - ny * 0.25, -0.02), nx * 0.5, nx * 0.72))
        for s in (-1, 1):
            piezas.append(elipsoide((s * nx * 0.75, -b - ny * 0.12, -0.045), (nx * 0.5, ny * 0.45, nz * 0.5)))
            piezas.append(elipsoide((s * a * 1.02, 0.015, -0.01), (0.022, 0.040, 0.058), (0, 0, s * -22)))
        self.cabeza = fundir("cabeza_" + self.k, piezas, self.piel, 0.0055, 5, self.cab)
        self.cabeza.location = (0, 0, self.HZ)
        for s in (-1, 1):     # hueco de la oreja
            esfera("oreja_in", 1, (s * (a * 1.02 + 0.014), 0.0, self.HZ - 0.01), self.labio, (0.010, 0.022, 0.036), self.cab)
        me = self.cabeza.data
        self.bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        # grilla de la superficie de la cara para apoyar boca y cejas sin tirar rayos en cada cuadro
        gx, gz = np.linspace(-0.17, 0.17, 69), np.linspace(-0.23, 0.20, 87)
        P0 = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(q) for q in c])       # sin nariz ni orejas
        self.gx, self.gz = gx, gz
        self.gy = np.array([[(lambda r: r[0].y if r[0] else 0.0)(P0.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))) for x in gx] for z in gz])
        # el cuello va en dos partes: la de abajo es del cuerpo, así no asoma de la camisa cuando baja la cabeza
        curva("cuello", [(0, 0.008, -0.030), (0, 0.008, 0.020), (0, 0.0, 0.10)], [0.064, 0.066, 0.070], self.piel, self.cab)
        curva("cuello_b", [(0, 0.004, 0.44), (0, 0.006, 0.52), (0, 0.008, CUELLO_Z - 0.55 + 0.012)], [0.074, 0.068, 0.0645], self.piel, self.torso)

    def sup(self, x, z):
        """y de la cara en (x, z), con interpolación."""
        i = np.clip((np.asarray(x) - self.gx[0]) / (self.gx[1] - self.gx[0]), 0, len(self.gx) - 1.001)
        j = np.clip((np.asarray(z) - self.gz[0]) / (self.gz[1] - self.gz[0]), 0, len(self.gz) - 1.001)
        i0, j0 = i.astype(int), j.astype(int); u, v = i - i0, j - j0; g = self.gy
        return (g[j0, i0] * (1 - u) + g[j0, i0 + 1] * u) * (1 - v) + (g[j0 + 1, i0] * (1 - u) + g[j0 + 1, i0 + 1] * u) * v

    # ---------------------------------------------------------------- ojos: esfera con iris, párpados de verdad
    R_OJO = 0.050

    def _ojos(self):
        m = bpy.data.materials.new("ojo_" + self.k)
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        ent(b, "Roughness").default_value = 0.12; ent(b, "Coat Weight").default_value = 1.0; ent(b, "Coat Roughness").default_value = 0.02
        tc = nt.nodes.new("ShaderNodeTexCoord")
        no = nt.nodes.new("ShaderNodeVectorMath"); no.operation = "NORMALIZE"
        dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = (0, -1, 0)
        nt.links.new(tc.outputs["Object"], no.inputs[0]); nt.links.new(no.outputs[0], dt.inputs[0])
        ir = self.f["iris"]
        r = rampa(nt, [(0.0, (0.86, 0.84, 0.80)), (0.862, (0.90, 0.88, 0.85)), (0.872, tuple(c * 0.4 for c in ir)), (0.90, tuple(min(1, c * 3.2) for c in ir)),
                       (0.955, tuple(min(1, c * 1.6) for c in ir)), (0.962, (0.004, 0.004, 0.004))])
        nt.links.new(dt.outputs["Value"], r.inputs[0]); nt.links.new(r.outputs[0], ent(b, "Base Color"))
        self.ojos, self.parp = [], []
        R = self.R_OJO
        for s in (-1, 1):
            x, z = s * 0.074, 0.048
            c = (x, float(self.sup(x, z)) + 0.024, self.HZ + z)
            g = vacio("cuenca", c, self.cab)
            o = esfera("ojo", R, (0, 0, 0), m, padre=g, nu=40, nv=28)
            self.ojos.append(o)
            v, f = esfera_np(40, 28)
            for arriba in (1, -1):
                sel = v[:, 2] * arriba >= -0.02
                idx = {i: n for n, i in enumerate(np.where(sel)[0])}
                cs = [tuple(idx[i] for i in q) for q in f if all(i in idx for i in q)]
                p = malla("parpado", v[sel] * R * 1.075, cs, self.piel, padre=g)
                so = p.modifiers.new("g", "SOLIDIFY"); so.thickness = 0.005; so.offset = -1
                self.parp.append((p, arriba, s))

    # ---------------------------------------------------------------- cejas
    def _cejas(self):
        m = mat("ceja_" + self.k, self.f["ceja"], 0.7, bump=(160, 0.9))
        self.cejas = [(curva("ceja", [(0, 0, 0)] * 5, [0.004, 0.010, 0.0115, 0.009, 0.003], m, self.cab, 3), s) for s in (-1, 1)]

    # ---------------------------------------------------------------- boca
    NB = 26
    Z_BOCA = -0.125

    def _boca(self):
        n, k = self.NB, 7
        fs = []
        for r in range(k):
            for i in range(n):
                fs.append((r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i))
        z = [(0, 0, 0)] * ((k + 1) * n)
        self.b_in = malla("boca_in", [(math.cos(i), 0, math.sin(i)) for i in range(len(z))], fs, mat("boca_" + self.k, (0.07, 0.008, 0.008), 0.6), padre=self.cab)
        grilla = [(r * 13 + i, r * 13 + i + 1, (r + 1) * 13 + i + 1, (r + 1) * 13 + i) for r in range(4) for i in range(12)]
        base = [(i * 0.001, 0, r * 0.001) for r in range(5) for i in range(13)]
        self.b_di = malla("dientes", base, grilla, mat("diente_" + self.k, (0.90, 0.88, 0.80), 0.2, capa=0.5), padre=self.cab)
        self.b_le = malla("lengua", base, grilla, mat("lengua_" + self.k, (0.62, 0.12, 0.12), 0.35, capa=0.4), padre=self.cab)
        self.b_la = curva("labios", [(0, 0, 0)] * (n + 1), [0.006] * (n + 1), self.labio, self.cab, 3, "POLY")
        self.b_la.data.splines[0].use_cyclic_u = False
        self.arruga = [curva("comisura", [(0, 0, 0)] * 4, [0.0004, 0.0016, 0.0016, 0.0004], self.piel, self.cab, 2) for _ in (0, 1)]

    def _contorno(self, abre, ancho, sonrisa, lado):
        t = np.linspace(0, 2 * np.pi, self.NB, endpoint=False)
        hw = 0.066 * ancho
        x = hw * np.cos(t)
        u = np.cos(t)
        arr = np.sin(t) > 0
        curvo = sonrisa * 0.026 * (u ** 2 - 0.35) + lado * 0.016 * u
        al = np.abs(np.sin(t)) ** 0.85
        z = curvo + np.where(arr, al * (0.0015 + abre * 0.016), -al * (0.0015 + abre * 0.066 * (1 + 0.25 * max(sonrisa, 0))))
        return x, z + self.Z_BOCA

    def poner_boca(self, abre=0.0, ancho=1.0, sonrisa=0.15, lado=0.0):
        x, z = self._contorno(abre, ancho, sonrisa, lado)
        zc = float(z.mean()); n = self.NB
        co = []
        for r in range(8):
            q = r / 7
            xx, zz = x * (1 - q), zc + (z - zc) * (1 - q)
            y = self.sup(xx, zz) - 0.0008 + 0.010 * q * min(1, abre * 3)       # el medio, un poco hundido
            co.append(np.stack([xx, y, zz + self.HZ], 1))
        self._poner(self.b_in, np.concatenate(co))
        yl = self.sup(x, z) - 0.0030
        pts = [(x[i % n], yl[i % n], z[i % n] + self.HZ) for i in range(n + 1)]
        fino = 0.0052 if abre > 0.04 else 0.0042
        mover_curva(self.b_la, pts, [fino * (0.75 + 0.35 * abs(math.sin(2 * math.pi * i / n))) for i in range(n + 1)])
        # dientes de arriba y lengua, recortados adentro del contorno
        i_ar = np.argsort(x)
        xs, zs = x[i_ar], z[i_ar]
        arr = np.array([z[(np.sin(np.linspace(0, 2 * np.pi, n, endpoint=False)) >= -1e-9)][k] for k in range((np.sin(np.linspace(0, 2 * np.pi, n, endpoint=False)) >= -1e-9).sum())])
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)
        ai, bi = np.where(np.sin(t) >= -1e-9)[0], np.where(np.sin(t) <= 1e-9)[0]
        oa, ob = ai[np.argsort(x[ai])], bi[np.argsort(x[bi])]
        ver = abre > 0.10
        ux = np.linspace(-0.86, 0.86, 13) * x.max()
        za, zb = np.interp(ux, x[oa], z[oa]), np.interp(ux, x[ob], z[ob])
        alto = np.minimum(0.017, (za - zb) * 0.42)
        co = []
        for r in range(5):
            zz = za - alto * r / 4
            co.append(np.stack([ux, self.sup(ux, zz) + (0.0008 if ver else 0.03) - 0.0016 * math.sin(math.pi * r / 4), zz + self.HZ], 1))
        self._poner(self.b_di, np.concatenate(co))
        ux2 = np.linspace(-0.62, 0.62, 13) * x.max()
        zb2, za2 = np.interp(ux2, x[ob], z[ob]), np.interp(ux2, x[oa], z[oa])
        lom = np.sqrt(np.clip(1 - (np.linspace(-1, 1, 13)) ** 2, 0, 1))
        co = []
        for r in range(5):
            zz = zb2 + 0.002 + (za2 - zb2) * 0.40 * lom * r / 4
            co.append(np.stack([ux2, self.sup(ux2, zz) + (0.0012 if ver else 0.03) - 0.004 * math.sin(math.pi * r / 5) * lom, zz + self.HZ], 1))
        self._poner(self.b_le, np.concatenate(co))
        for c, s in zip(self.arruga, (-1, 1)):
            xe = s * x.max() * 1.04; ze = float(z[np.argmax(x * s)])
            p = [(xe + s * 0.003 * i, ze + 0.006 - i * 0.006) for i in range(4)]
            mover_curva(c, [(a, float(self.sup(a, b)) + (0.004 if self.k == "gpt" else 0.0002), b + self.HZ) for a, b in p])

    @staticmethod
    def _poner(o, co):
        o.data.vertices.foreach_set("co", np.asarray(co, np.float32).ravel()); o.data.update()

    # ---------------------------------------------------------------- cuerpo
    def _ropa(self):
        k = self.k
        if k == "claude":
            self.tela = mat("camisa", (0.80, 0.77, 0.68), 0.8, tela=0.3, bump=(260, 0.35))
            ch = mat("chaleco", (0.10, 0.075, 0.055), 0.75, tela=0.4, bump=(200, 0.6))
            perfil = [(0.150, -0.10), (0.172, 0.0), (0.178, 0.12), (0.188, 0.26), (0.196, 0.38), (0.180, 0.455), (0.125, 0.505), (0.078, 0.535), (0.072, 0.56)]
            torno("camisa", perfil, self.tela, (1.10, 0.78), padre=self.torso)

            nt = ch.node_tree; bs = nt.nodes["Principled BSDF"]      # abierto en V adelante y sin mangas: recorte por fórmula, borde limpio
            tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
            def op(o, a, b, c=None):
                n = nt.nodes.new("ShaderNodeMath"); n.operation = o
                for i_, v in enumerate((a, b, c)):
                    if v is None: continue
                    if isinstance(v, (int, float)): n.inputs[i_].default_value = v
                    else: nt.links.new(v, n.inputs[i_])
                return n.outputs[0]
            X, Y, Z = sp.outputs
            ax = op("ABSOLUTE", X, None)
            borde = op("ADD", op("MULTIPLY", op("MAXIMUM", op("SUBTRACT", Z, 0.10), 0.0), 0.30), 0.006)
            tapa_v = op("MAXIMUM", op("GREATER_THAN", ax, borde), op("GREATER_THAN", Y, 0.0))
            sisa = op("SUBTRACT", 0.205, op("MULTIPLY", op("MAXIMUM", op("SUBTRACT", Z, 0.36), 0.0), 0.75))
            sis = op("MAXIMUM", op("LESS_THAN", ax, sisa), op("LESS_THAN", Z, 0.36))
            nt.links.new(op("MULTIPLY", tapa_v, sis), ent(bs, "Alpha"))
            fino = [(np.interp(z, [q[1] for q in perfil], [q[0] for q in perfil]) * 1.045 + 0.004, z) for z in np.linspace(-0.10, 0.492, 40)]
            torno("chaleco", fino, ch, (1.10, 0.78), padre=self.torso, tapas=False, n=128)
            vivo = mat("vivo", (0.055, 0.035, 0.022), 0.7)
            rz = lambda z: float(np.interp(z, [q[1] for q in fino], [q[0] for q in fino]))
            for s in (-1, 1):
                pts = []
                for z in np.linspace(-0.10, 0.485, 22):
                    x = 0.006 + max(0, z - 0.10) * 0.30; r_ = rz(z)
                    pts.append((s * x, -math.sqrt(max(0, 1 - (x / (r_ * 1.10)) ** 2)) * r_ * 0.78 - 0.001, z))
                curva("vivo", pts, [0.0045] * 22, vivo, self.torso, 2)
            bot = mat("boton", (0.55, 0.42, 0.22), 0.3, metal=0.6)
            for z in (0.02, 0.07):
                esfera("boton", 0.009, (0.020, -rz(z) * 0.78 - 0.002, z), bot, (1, 0.5, 1), self.torso, 12, 8)
            mo = mat("mono", (0.50, 0.03, 0.035), 0.6, tela=0.3)
            for s in (-1, 1):
                p, c = elipsoide((s * 0.036, -0.088, 0.520), (0.036, 0.014, 0.024), (0, s * -8, 0))
                malla("mono", p, c, mo, padre=self.torso)
            esfera("nudo", 0.013, (0, -0.095, 0.520), mo, padre=self.torso)
            cu = [(math.cos(a) * 0.078, math.sin(a) * 0.068, 0.548 + 0.012 * math.sin(a)) for a in np.linspace(-math.pi * 0.42, math.pi * 1.42, 14)]
            curva("cuello_camisa", cu, [0.016] * 14, self.tela, self.torso)
        else:
            m = bpy.data.materials.new("poncho"); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
            ent(b, "Roughness").default_value = 0.9; ent(b, "Sheen Weight").default_value = 0.35
            tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["UV"], sp.inputs[0])
            R, C, N = (0.055, 0.075, 0.13), (0.72, 0.62, 0.45), (0.36, 0.045, 0.045)
            pa = [(0, R)]
            for z0, z1, c in ((0.10, 0.115, C), (0.14, 0.20, N), (0.225, 0.24, C), (0.60, 0.612, C), (0.63, 0.66, N), (0.678, 0.69, C)):
                pa += [(z0, c), (z1, R)]
            r = rampa(nt, pa); r.color_ramp.interpolation = "CONSTANT"
            nt.links.new(sp.outputs["Y"], r.inputs[0]); nt.links.new(r.outputs[0], ent(b, "Base Color"))
            wv = nt.nodes.new("ShaderNodeTexWave"); ent(wv, "Scale").default_value = 90; ent(wv, "Distortion").default_value = 1.5
            bu = nt.nodes.new("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.5; ent(bu, "Distance").default_value = 0.003
            nt.links.new(tc.outputs["Object"], ent(wv, "Vector")); nt.links.new(wv.outputs["Fac"], ent(bu, "Height")); nt.links.new(bu.outputs["Normal"], ent(b, "Normal"))
            self.tela = mat("manga", (0.70, 0.66, 0.58), 0.8, bump=(260, 0.3))
            torno("cuerpo", [(0.13, -0.10), (0.15, 0.1), (0.16, 0.3), (0.13, 0.45), (0.07, 0.55)], self.tela, (1.05, 0.8), padre=self.torso)
            self.poncho = torno("poncho", [(0.075, 0.565), (0.100, 0.555), (0.165, 0.542), (0.232, 0.520), (0.282, 0.478), (0.312, 0.410), (0.330, 0.330),
                                           (0.345, 0.250), (0.357, 0.175), (0.366, 0.110)], m, (1.0, 0.70), padre=self.torso, n=120, tapas=False,
                                fn=lambda x, y, z, a, i: (x * (1 + 0.030 * math.sin(a * 11 + 0.6) * (i / 9) ** 1.6), y * (1 + 0.045 * math.sin(a * 11 + 0.6) * (i / 9) ** 1.6),
                                                          z - 0.10 * (i / 9) ** 2 * abs(math.sin(a)) + 0.05 * (i / 9) ** 2 * math.cos(a) ** 2))
            uv = self.poncho.data.uv_layers.new(name="u")
            for li, l in enumerate(self.poncho.data.loops):
                uv.data[li].uv = (0, 1 - (l.vertex_index // 120) / 9)
            so = self.poncho.modifiers.new("g", "SOLIDIFY"); so.thickness = 0.008
            pn = mat("panuelo", (0.80, 0.045, 0.035), 0.55, tela=0.4, bump=(60, 0.5))
            cu = [(math.cos(a) * 0.082, math.sin(a) * 0.074, 0.560 + 0.010 * math.sin(3 * a)) for a in np.linspace(-math.pi * 0.5, math.pi * 1.5, 18)]
            curva("panuelo", cu, [0.020 + 0.004 * math.sin(i * 1.7) for i in range(18)], pn, self.torso)
            esfera("nudo", 0.019, (0, -0.088, 0.548), pn, padre=self.torso)
            for s in (-1, 1):
                curva("punta", [(0, -0.092, 0.545), (s * 0.018, -0.115, 0.515), (s * 0.034, -0.138, 0.470)], [0.010, 0.016, 0.004], pn, self.torso)

    def _piernas(self):
        pa = mat("pantalon_" + self.k, (0.075, 0.062, 0.055) if self.k == "claude" else (0.045, 0.042, 0.050), 0.85, tela=0.3, bump=(240, 0.4))
        za = mat("zapato_" + self.k, (0.11, 0.045, 0.02) if self.k == "claude" else (0.025, 0.02, 0.02), 0.4, capa=0.3, bump=(60, 0.2))
        pz = [elipsoide((0, 0.03, 0.555), (0.165, 0.135, 0.105))]
        for s in (-1, 1):
            r = 0.078; c, k, t = (s * 0.085, 0.0, 0.545), (s * 0.125, -0.345, 0.525), (s * 0.130, -0.335, 0.10)
            pz += [capsula(c, k, r * 1.08, r * 0.86, 16), capsula(k, t, r * 0.86, r * (0.78 if self.k == "claude" else 0.95), 16)]
            zz = [elipsoide((s * 0.135, -0.415, 0.040), (0.048, 0.098, 0.040)), capsula((s * 0.132, -0.335, 0.045), (s * 0.130, -0.335, 0.13), 0.044, 0.042)]
            fundir("zapato", zz, za, 0.007, 4, self.raiz)
        fundir("pantalon", pz, pa, 0.010, 6, self.raiz)

    # ---------------------------------------------------------------- manos y brazos
    def _mano(self, pose, espejo):
        """Mano de cuatro dedos (como los dibujos), con la muñeca en el origen, los dedos hacia -Y y la palma hacia -Z."""
        e = espejo
        pz = [elipsoide((0, -0.040, 0), (0.037, 0.046, 0.020)), capsula((0, 0.035, 0.002), (0, -0.015, 0), 0.026, 0.028)]
        if pose == "mesa":          # apoyada, relajada
            dedos = [((-0.025, -0.075, 0.0), 8, 26, 30), ((0.0, -0.082, 0.002), 6, 24, 28), ((0.025, -0.076, 0.0), 8, 28, 32)]
            pulgar = [(e * 0.032, -0.030, -0.004), (e * 0.058, -0.052, -0.008), (e * 0.060, -0.078, -0.013)]
        elif pose == "abanico":     # agarra las cartas: dedos cerrados y pulgar adelante
            dedos = [((-0.025, -0.072, 0.0), 35, 80, 70), ((0.0, -0.078, 0.0), 35, 80, 70), ((0.025, -0.072, 0.0), 35, 80, 70)]
            pulgar = [(e * 0.032, -0.030, -0.006), (e * 0.050, -0.052, -0.026), (e * 0.030, -0.074, -0.040)]
        else:                       # pinza: lleva una carta entre el pulgar y los dedos
            dedos = [((-0.025, -0.075, 0.0), 22, 34, 22), ((0.0, -0.080, 0.002), 20, 32, 20), ((0.025, -0.075, 0.0), 26, 44, 34)]
            pulgar = [(e * 0.030, -0.030, -0.010), (e * 0.036, -0.062, -0.030), (e * 0.016, -0.092, -0.042)]
        for (x, y, z), a, b, c in dedos:
            p = Vector((x, y, z)); ang = 0
            for g, L, r in ((a, 0.032, 0.0145), (b, 0.026, 0.0135), (c, 0.022, 0.0125)):
                ang += math.radians(g)
                q = p + Vector((x * 0.10, -math.cos(ang) * L, -math.sin(ang) * L))
                pz.append(capsula(p, q, r, r * 0.95)); p = q
        for a, b, r in ((pulgar[0], pulgar[1], 0.0165), (pulgar[1], pulgar[2], 0.0150)):
            pz.append(capsula(a, b, r, r * 0.92))
        return fundir(f"mano_{pose}_{self.k}", pz, self.piel, 0.0042, 4)

    def _brazos(self):
        self.br = {}
        for lado, s in (("izq", 1), ("der", -1)):      # izq: tiene el abanico; der: la mano libre
            man = {p: self._mano(p, -s) for p in ("mesa", "abanico", "pinza")}
            for o in man.values():
                o.parent = self.raiz
                o.scale = (1.12,) * 3
            manga = curva("manga", [(0, 0, 0)] * 5, [0.062, 0.058, 0.055, 0.050, 0.046], self.tela, self.raiz, 5)
            ante = curva("ante", [(0, 0, 0)] * 3, [0.034, 0.032, 0.029], self.piel, self.raiz, 5)
            if self.k == "claude":
                fundir("hombro", [capsula((s * 0.09, 0, 0.462), (s * (HOMBRO[0] - 0.012), 0, HOMBRO[2] - 0.562), 0.074, 0.064, 18)], self.tela, 0.008, 3, self.torso)
            puno = curva("puno", [(0, 0, 0)] * 2, [0.049, 0.049], self.tela, self.raiz, 5)
            self.br[lado] = dict(s=s, manos=man, manga=manga, ante=ante, puno=puno)
        self.reposo = dict(izq=((0.150, -0.330, 0.865), "abanico"), der=((-0.215, -0.335, 0.822), "mesa"))

    def _brazo(self, lado, mano, pose, rot):
        """Muñeca en 'mano' (local de raíz). El codo sale de los largos fijos; si no llega, avisa."""
        b = self.br[lado]; s = b["s"]
        H = self.torso.matrix_basis @ Vector((s * HOMBRO[0], HOMBRO[1], HOMBRO[2] - 0.55))
        M = Vector(mano); d = M - H; L = d.length
        if L > BRAZO + ANTE - 0.002:
            raise SystemExit(f"BRAZO: {self.k} no llega a {tuple(round(v, 3) for v in M)} (faltan {L - BRAZO - ANTE:.3f} m): inclinar más el torso")
        a = (BRAZO ** 2 - ANTE ** 2 + L * L) / (2 * L); hh = math.sqrt(max(BRAZO ** 2 - a * a, 0))
        eje = d.normalized(); abajo = Vector((s * (0.55 if self.k == "claude" else 0.12), 0.10, -1)); abajo = (abajo - abajo.dot(eje) * eje).normalized()
        C = H + eje * a + abajo * hh
        corte = 0.30 if self.k == "claude" else 0.62       # hasta dónde llega la manga en el antebrazo (él va arremangado)
        F = C.lerp(M, corte)
        mover_curva(b["manga"], [H, H.lerp(C, 0.45), C.lerp(H, 0.10), C.lerp(M, corte * 0.45), F])
        mover_curva(b["puno"], [C.lerp(M, corte - 0.05), C.lerp(M, corte + 0.04)])
        mover_curva(b["ante"], [C.lerp(M, corte - 0.10), C.lerp(M, 0.7), M])
        for p, o in b["manos"].items():
            o.hide_render = o.hide_viewport = p != pose
        o = b["manos"][pose]; o.location = M
        if rot is None:      # la mano sigue la línea del antebrazo, con la palma para abajo
            dd = (M - C); yaw = math.atan2(dd.x, -dd.y)
            rot = (math.radians(-6 if pose == "mesa" else 0), 0, yaw * 0.75)
        o.rotation_euler = rot

    # ---------------------------------------------------------------- accesorios
    def _capa_pelo(self, borde):
        HZ = self.HZ
        v, _ = esfera_np(128, 96); P, c = _cabeza_np(self.f, 128, 96)
        x, y, z = v[:, 0], v[:, 1], v[:, 2]; ang = np.arctan2(y, np.abs(x))          # -90 frente, 0 costado, 90 nuca
        zmin = np.interp(np.degrees(ang), [-40, -22, -8, 12, 40, 90], borde)       # borde de abajo en: frente, sien, patilla, oreja, atrás de la oreja y nuca
        zmin = zmin + 0.035 * np.sin(np.degrees(ang) * 0.9) + 0.02 * np.sin(np.degrees(ang) * 2.3)
        m_ = np.clip((z - zmin) / 0.10, 0, 1) * np.clip((np.degrees(ang) + 34) / 8, 0, 1); m_ = m_ * m_ * (3 - 2 * m_)
        mech = 0.0028 * np.sin(np.degrees(ang) * 1.7 + z * 9) + 0.0018 * np.sin(np.degrees(ang) * 3.9 - z * 14)
        P = P + v / np.linalg.norm(v, axis=1)[:, None] * (0.021 * m_ - 0.006 + mech * m_)[:, None]
        mp = self.mpelo; nt = mp.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); mm = nt.nodes.new("ShaderNodeMapping"); mm.inputs["Scale"].default_value = (95, 95, 9)
        no = nt.nodes.new("ShaderNodeTexNoise"); ent(no, "Scale").default_value = 1.0; ent(no, "Detail").default_value = 5; bu = nt.nodes.new("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.9; ent(bu, "Distance").default_value = 0.006
        nt.links.new(tc.outputs["Object"], mm.inputs[0]); nt.links.new(mm.outputs[0], ent(no, "Vector")); nt.links.new(no.outputs[0], ent(bu, "Height")); nt.links.new(bu.outputs[0], ent(nt.nodes["Principled BSDF"], "Normal"))
        malla("pelo", P, c, mp, padre=self.cab).location = (0, 0, HZ)

    def _opus(self):
        a, b, h = self.f["cara"]; HZ = self.HZ
        marco = mat("marco", (0.02, 0.018, 0.016), 0.25, capa=0.6)
        vid = mat("lente", (1, 1, 1), 0.02, trans=1.0, alfa=0.16)
        for s in (-1, 1):
            cx, cz = s * 0.078, HZ + 0.046
            cy = float(self.sup(cx, 0.046)) - 0.040
            pts = [(cx + 0.063 * math.cos(t), cy + 0.010 * (math.cos(t) * s + 1), cz + 0.060 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 29)]
            curva("marco", pts, [0.0048] * 29, marco, self.cab, 3, "POLY")
            curva("patilla", [(cx + s * 0.063, cy + 0.020, cz), (s * a * 1.03, -0.09, cz + 0.004), (s * a * 1.05, 0.02, cz + 0.002)], [0.004] * 3, marco, self.cab, 3)
        y0 = float(self.sup(0.0, 0.05)) - 0.042
        curva("puente", [(-0.017, y0, HZ + 0.05), (0, y0 - 0.006, HZ + 0.060), (0.017, y0, HZ + 0.05)], [0.0045] * 3, marco, self.cab, 3)
        # sombrero de paja (rancho), con trama
        m = bpy.data.materials.new("paja"); nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
        ent(bs, "Roughness").default_value = 0.75
        tc = nt.nodes.new("ShaderNodeTexCoord")
        w1 = nt.nodes.new("ShaderNodeTexWave"); w1.wave_type = "RINGS"; w1.rings_direction = "Z"; ent(w1, "Scale").default_value = 30
        w2 = nt.nodes.new("ShaderNodeTexNoise"); ent(w2, "Scale").default_value = 70
        nt.links.new(tc.outputs["Object"], ent(w1, "Vector")); nt.links.new(tc.outputs["Object"], ent(w2, "Vector"))
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"
        nt.links.new(w1.outputs["Fac"], mx.inputs[0]); nt.links.new(w2.outputs["Fac"], mx.inputs[1])
        r = rampa(nt, [(0.05, (0.42, 0.27, 0.10)), (0.45, (0.80, 0.62, 0.32))])
        nt.links.new(mx.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], ent(bs, "Base Color"))
        bu = nt.nodes.new("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.6; ent(bu, "Distance").default_value = 0.003
        nt.links.new(mx.outputs[0], ent(bu, "Height")); nt.links.new(bu.outputs["Normal"], ent(bs, "Normal"))
        g = vacio("sombrero", (0, 0.012, HZ + h * 0.70), self.cab); g.rotation_euler = (math.radians(-7), math.radians(4), 0)
        torno("ala", [(0.150, 0.004), (0.200, 0.0), (0.262, -0.004), (0.300, 0.002), (0.304, 0.009), (0.300, 0.014), (0.262, 0.010), (0.200, 0.014), (0.150, 0.016)],
              m, (1.0, 1.06), 96, g, tapas=False)
        torno("copa", [(0.190, 0.0), (0.187, 0.05), (0.183, 0.098), (0.176, 0.110), (0.150, 0.114), (0.02, 0.114)], m, (1.0, 1.06), 72, g)
        torno("cinta", [(0.193, 0.010), (0.1925, 0.030), (0.191, 0.050)], mat("cinta", (0.055, 0.02, 0.018), 0.5, tela=0.3), (1.0, 1.06), 72, g, tapas=False)
        # pelo a los costados y atrás: una capa que nace de la propia cabeza, con el borde irregular y mechitas finas
        self._capa_pelo([0.60, 0.05, -0.12, 0.06, -0.30, -0.50])

    def _sonnet(self):
        a, b, h = self.f["cara"]; HZ = self.HZ
        fiel = mat("fieltro", (0.014, 0.012, 0.014), 0.85, tela=0.12, bump=(150, 0.5))
        cue = mat("cuero", (0.20, 0.085, 0.03), 0.45, bump=(90, 0.4))
        g = vacio("chambergo", (0, 0.015, HZ + h * 0.66), self.cab); g.rotation_euler = (math.radians(-9), math.radians(-5), 0)
        ala = lambda x, y, z, an, i: (x, y, z + 0.030 * math.cos(an) ** 2 * (math.hypot(x, y) / 0.33) ** 3 - 0.018 * max(0, -math.sin(an)) * (math.hypot(x, y) / 0.33) ** 2)
        torno("ala", [(0.140, 0.002), (0.200, -0.002), (0.270, -0.002), (0.325, 0.004), (0.330, 0.009), (0.325, 0.013), (0.270, 0.008), (0.200, 0.010), (0.140, 0.014)],
              fiel, (1.0, 1.02), 96, g, ala, tapas=False)
        copa = lambda x, y, z, an, i: (x * (1 - 0.10 * max(0, -math.sin(an)) * (z / 0.14)), y, z - (0.030 * math.exp(-(x / 0.05) ** 2) if z > 0.115 else 0))
        torno("copa", [(0.176, 0.0), (0.172, 0.05), (0.160, 0.105), (0.140, 0.135), (0.105, 0.148), (0.06, 0.150), (0.01, 0.150)], fiel, (1.0, 1.05), 72, g, copa)
        torno("tira", [(0.179, 0.006), (0.178, 0.018), (0.176, 0.030)], cue, (1.0, 1.05), 72, g, tapas=False)
        # pelo largo: una capa pegada a la cabeza y encima mechones finos, ondulados, que caen hasta los hombros
        self._capa_pelo([0.60, 0.10, -0.05, -0.25, -0.50, -0.70])
        rng = np.random.default_rng(4)
        for capa_, n_, r_ in ((0, 34, 0.0175), (1, 30, 0.0145)):
            for i, an in enumerate(np.linspace(-0.09 * math.pi, 1.09 * math.pi, n_)):
                an += rng.normal(0, 0.03); c, s = math.cos(an), math.sin(an)
                lar = 0.335 + 0.055 * rng.random() - 0.045 * abs(c) - 0.03 * capa_; f1, f2, am = rng.uniform(0, 6.28), rng.uniform(4.5, 7), 0.011 + 0.008 * rng.random()
                p = []
                for j in range(9):
                    q = j / 8; rr = 1.03 - 0.16 * max(0, 1 - q / 0.16) ** 1.5 + 0.012 * capa_ + 0.05 * math.sin(q * math.pi) + 0.10 * max(0, q - 0.75)
                    on = am * q * math.sin(f1 + f2 * q)
                    p.append((a * rr * c - s * on, b * rr * s * (1.03 if s > 0 else 0.9) + 0.012 + c * on, HZ + 0.172 - (lar + 0.037) * q))
                curva("mechon", p, [r_ * u for u in (0.9, 1.0, 1.05, 1.05, 1.0, 0.92, 0.78, 0.52, 0.12)], self.mpelo, self.cab, 3)
        # bigote fino y mosca, van con la boca
        self.big = [curva("bigote", [(0, 0, 0)] * 5, [0.003, 0.0085, 0.0085, 0.006, 0.0012], self.mpelo, self.cab, 3) for _ in (0, 1)]
        self.mosca = curva("mosca", [(0, 0, 0)] * 3, [0.004, 0.0085, 0.002], self.mpelo, self.cab, 3)

    # ---------------------------------------------------------------- pose de un cuadro
    def posar(self, p):
        """p: dict con lo que cambia: yaw/pitch/roll (grados), mira (x, y en grados), parp (0 abierto..1 cerrado), ceja, frunce,
        boca (abre, ancho, sonrisa, lado), incl (torso adelante), giro (torso), aire (respiración), der/izq = (pos, pose, rot)."""
        g = p.get
        self.torso.rotation_euler = (math.radians(g("incl", 0) + 3), 0, math.radians(g("giro", 0)))
        self.torso.scale = (1 + 0.004 * g("aire", 0), 1 + 0.012 * g("aire", 0), 1 + 0.003 * g("aire", 0))
        # la cabeza compensa la inclinación del torso (la cara queda donde mira)
        self.cab.rotation_euler = Euler((math.radians(g("pitch", 0) - g("incl", 0) * 0.75 - 3), math.radians(g("roll", 0)), math.radians(g("yaw", 0) - g("giro", 0))), "XYZ")
        mx, my = g("mira", (0, 0))
        for o, s in zip(self.ojos, (-1, 1)):
            o.rotation_euler = (math.radians(-my), 0, math.radians(mx - s * 2.0))
        pp = g("parp", 0.0); ent_ = g("entrecierra", 0.0)
        for o, arriba, s in self.parp:
            pc = min(1, pp)
            if arriba == 1:
                ab = -34 + ent_ * 22 + my * -0.35 + g("sorpresa", 0) * -16
                o.rotation_euler = (math.radians(ab * (1 - pc) + 26 * pc), math.radians(s * 5), 0)
            else:
                ab = 38 - ent_ * 14 - max(g("boca", (0, 1, 0, 0))[2], 0) * 6
                o.rotation_euler = (math.radians(ab * (1 - pc) - 6 * pc * 0 + 16 * pc), 0, 0)
        for c, s in self.cejas:
            su = g("ceja", 0.0) + (g("ceja_izq", 0.0) if s > 0 else 0.0); fr = g("frunce", 0.0)
            pts = []
            for i, u in enumerate(np.linspace(-1, 1, 5)):        # u=-1 adentro, 1 afuera
                x = s * (0.076 + 0.046 * u)
                z = 0.112 + su * 0.024 - 0.010 * u * u + (0.018 * u if fr > 0 else 0) * fr - (0.010 * fr) * (u < 0) - 0.004 * u
                pts.append((x, float(self.sup(x, z)) - 0.010, z + self.HZ))
            mover_curva(c, pts)
        bo = g("boca", (0, 1, 0.12, 0))
        self.poner_boca(*bo)
        if hasattr(self, "big"):
            ab, an, so, la = bo
            for c, s in zip(self.big, (-1, 1)):
                pts = []
                for u in np.linspace(0.04, 1.12, 5):
                    x = s * 0.062 * (0.75 + 0.25 * an) * u
                    z = self.Z_BOCA + 0.030 + ab * 0.014 - 0.022 * u * u + so * 0.022 * (u * u - 0.2) + (0.014 * (u - 0.8) * 4 if u > 0.8 else 0)
                    pts.append((x, float(self.sup(x, z)) - 0.007, z + self.HZ))
                mover_curva(c, pts)
            z = self.Z_BOCA - 0.026 - ab * 0.066
            mover_curva(self.mosca, [(0, float(self.sup(0, z - d)) - 0.004, z - d + self.HZ) for d in (0, 0.014, 0.034)])
        for lado in ("izq", "der"):
            v = g(lado) or (*self.reposo[lado], None)
            self._brazo(lado, v[0], v[1], v[2] if len(v) > 2 else None)
