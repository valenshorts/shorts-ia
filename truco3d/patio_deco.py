"""Patio argentino v2 (Valentín, 15/12): parrilla a la vista con asado, guirnalda de lamparitas, bandera, ropa colgada
de verdad (camiseta celeste y blanca), malvones, leña, conservadora, cajón de cerveza, reposera de fondo, sillas de lona
a rayas, y la BEBIDA de la mesa que cambia por video.

Lo usa escena.py cuando el guion tiene "set": "patio" (y no pide "decorado": 1, el patio viejo).
Bebida: campo "bebida" del guion: "fernet" (fernet con coca), "mate", "quilmes" (cerveza de litro) o "cerveza"
(la de antes, con sifón). Si no está, se elige sola según el nombre de la carpeta del partido (todas las manos de un
mismo partido llevan la misma) rotando fernet → mate → quilmes.
Sin marcas ni logos: etiquetas lisas con los colores de siempre.
"""
import math, os, random, zlib
import bpy

BEBIDAS = ["fernet", "mate", "quilmes"]


def elegir_bebida(G, ruta_guion):
    b = G.get("bebida")
    if b:
        return b
    partido = os.path.basename(os.path.dirname(os.path.abspath(ruta_guion)))
    return BEBIDAS[zlib.crc32(partido.encode()) % len(BEBIDAS)]


class Deco:
    def __init__(self, mat, caja, cil):
        self.mat, self.caja, self.cil = mat, caja, cil
        self._m = {}

    def m(self, nombre, *a, **k):
        if nombre not in self._m:
            self._m[nombre] = self.mat(nombre, *a, **k)
        return self._m[nombre]

    def esfera(self, loc, r, m, esc=(1, 1, 1), sub=None):
        if sub:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
        o = bpy.context.active_object
        o.scale = esc
        o.data.materials.append(m)
        if not sub:
            bpy.ops.object.shade_smooth()
        return o

    def tubo(self, a, b, r, m, v=12):
        """Cilindro de a a b (para caños, bombilla, atizador)."""
        from mathutils import Vector
        a, b = Vector(a), Vector(b)
        d = b - a
        o = self.cil(tuple((a + b) / 2), r, d.length, m, v=v)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        return o

    # ------------------------------------------------------------ parrilla
    def parrilla(self, lad):
        caja, cil, m = self.caja, self.cil, self.m
        # mesada de ladrillo con la boca abierta adelante, campana y chimenea
        caja((0, 3.72, 0.42), (2.5, 0.8, 0.84), lad)            # base
        caja((0, 3.33, 0.86), (2.56, 0.1, 0.06), m("revoque", (0.78, 0.74, 0.68), 0.9))   # borde de la mesada
        caja((-1.2, 3.72, 1.2), (0.12, 0.8, 0.72), lad)          # laterales de la boca
        caja((1.2, 3.72, 1.2), (0.12, 0.8, 0.72), lad)
        caja((0, 3.9, 1.9), (2.5, 0.5, 0.7), lad)                # campana
        caja((0, 3.64, 1.57), (2.56, 0.08, 0.06), m("revoque", (0.78, 0.74, 0.68), 0.9))
        caja((0, 3.98, 2.75), (0.6, 0.34, 1.1), lad)             # chimenea
        caja((0, 3.98, 3.33), (0.72, 0.44, 0.06), m("revoque", (0.78, 0.74, 0.68), 0.9))
        hollin = m("hollin", (0.02, 0.018, 0.016), 0.95)
        caja((0, 4.05, 1.2), (2.28, 0.04, 0.7), hollin)          # fondo negro de la boca
        # brasas: cama de carbón con brillo
        brasa = m("brasa2", (0.25, 0.04, 0.0), 0.8, emis=((1.0, 0.28, 0.04), 3.0))
        carbon = m("carbon", (0.03, 0.025, 0.02), 0.9)
        caja((0, 3.72, 0.87), (2.2, 0.66, 0.02), brasa)
        rnd = random.Random(7)
        for _ in range(70):
            x, y = rnd.uniform(-1.05, 1.05), rnd.uniform(3.42, 4.0)
            self.esfera((x, y, 0.9), rnd.uniform(0.03, 0.055), carbon if rnd.random() < 0.55 else brasa,
                        esc=(1, 1, 0.6), sub=1)
        # rejilla de fierro con las varillas en V
        fierro = m("fierro2", (0.04, 0.04, 0.04), 0.4, metal=0.85)
        caja((0, 3.38, 1.07), (2.2, 0.02, 0.02), fierro)
        caja((0, 4.0, 1.07), (2.2, 0.02, 0.02), fierro)
        for i in range(24):
            cil((-1.08 + i * 0.094, 3.69, 1.07), 0.007, 0.64, fierro, rot=(math.radians(90), 0, 0), v=8)
        # el asado: tira, vacío, chorizos, morcillas y una provoleta
        carne = m("carne", (0.32, 0.11, 0.05), 0.5)
        tostado = m("tostado", (0.18, 0.06, 0.03), 0.55)
        hueso = m("hueso", (0.8, 0.72, 0.6), 0.6)
        for k in range(2):
            x0 = -0.95 + k * 0.62
            caja((x0 + 0.25, 3.62 + k * 0.12, 1.1), (0.52, 0.16, 0.035), carne)
            for j in range(5):
                caja((x0 + 0.04 + j * 0.105, 3.62 + k * 0.12, 1.12), (0.02, 0.17, 0.02), hueso)
        caja((0.45, 3.75, 1.11), (0.4, 0.24, 0.05), tostado)       # vacío
        chori = m("chori2", (0.42, 0.13, 0.06), 0.4)
        morci = m("morci", (0.07, 0.03, 0.03), 0.5)
        for i in range(5):
            cil((0.78 + i * 0.075, 3.6, 1.105), 0.028, 0.24, chori, rot=(math.radians(90), 0, 0), v=14)
        for i in range(2):
            cil((-0.25 + i * 0.08, 3.86, 1.105), 0.03, 0.22, morci, rot=(math.radians(90), 0, 0), v=14)
        cil((-0.05, 3.55, 1.1), 0.08, 0.025, m("provoleta", (0.85, 0.6, 0.25), 0.5), v=24)
        # pala y atizador colgados del costado, leña apilada al lado
        self.tubo((1.32, 3.35, 1.55), (1.32, 3.35, 0.95), 0.01, fierro)
        caja((1.32, 3.35, 0.9), (0.1, 0.01, 0.12), fierro)
        self.tubo((1.38, 3.36, 1.55), (1.4, 3.36, 0.9), 0.008, fierro)
        lena = m("lena", (0.3, 0.18, 0.09), 0.9)
        corte = m("lena_corte", (0.62, 0.45, 0.28), 0.9)
        for fila in range(3):
            for j in range(4 - fila):
                x = 1.6 + j * 0.15 + fila * 0.075
                cil((x, 3.7, 0.07 + fila * 0.125), 0.065, 0.6, lena, rot=(math.radians(90), 0, 0), v=10)
                cil((x, 3.395, 0.07 + fila * 0.125), 0.055, 0.005, corte, rot=(math.radians(90), 0, 0), v=10)

    # ------------------------------------------------------------ paredes y adornos
    def guirnalda(self):
        cable = self.m("cable", (0.02, 0.02, 0.02), 0.6)
        foco = self.m("lamparita", (1.0, 0.85, 0.55), 0.3, emis=((1.0, 0.72, 0.38), 9.0))
        for y, z0, flecha in ((3.0, 2.78, 0.32), (1.6, 2.95, 0.38)):
            pts = []
            n = 26
            for i in range(n + 1):
                u = i / n
                x = -4.45 + 8.9 * u
                z = z0 - flecha * (1 - (2 * u - 1) ** 2)
                pts.append((x, y, z))
            for a, b in zip(pts, pts[1:]):
                self.tubo(a, b, 0.004, cable, v=6)
            for i, p in enumerate(pts[1:-1]):
                self.esfera((p[0], p[1], p[2] - 0.06), 0.03, foco, esc=(1, 1, 1.35))

    def bandera(self, loc, ancho=0.78):
        x, y, z = loc
        alto = ancho * 0.62
        celeste = self.m("celeste", (0.38, 0.65, 0.88), 0.85)
        blanco = self.m("tela_blanca", (0.93, 0.93, 0.9), 0.85)
        sol = self.m("sol_bandera", (0.95, 0.7, 0.1), 0.6)
        for k, mm in enumerate((celeste, blanco, celeste)):
            self.caja((x, y, z + alto / 3 - k * alto / 3), (ancho, 0.012, alto / 3), mm)
        self.cil((x, y - 0.01, z), alto * 0.09, 0.01, sol, rot=(math.radians(90), 0, 0), v=24)

    def ropa(self):
        soga = self.m("soga2", (0.8, 0.78, 0.7), 0.8)
        self.tubo((-4.45, 3.55, 2.4), (-1.5, 3.55, 2.32), 0.006, soga, v=6)
        celeste = self.m("celeste", (0.38, 0.65, 0.88), 0.85)
        blanco = self.m("tela_blanca", (0.93, 0.93, 0.9), 0.85)
        # camiseta a bastones celestes y blancos
        x0, z0 = -3.9, 2.02
        for i in range(5):
            self.caja((x0 - 0.2 + i * 0.1, 3.55, z0), (0.1, 0.02, 0.6), celeste if i % 2 == 0 else blanco)
        for s in (-1, 1):
            self.caja((x0 + s * 0.32, 3.55, z0 + 0.18), (0.18, 0.02, 0.2), blanco, rot=(0, math.radians(-25 * s), 0))
        # toalla, repasador y medias
        self.caja((-3.1, 3.55, 1.97), (0.55, 0.02, 0.72), self.m("toalla", (0.85, 0.3, 0.12), 0.95))
        for i in range(4):
            self.caja((-3.1, 3.54, 1.72 + i * 0.16), (0.55, 0.022, 0.04), self.m("toalla_raya", (0.95, 0.85, 0.3), 0.95))
        self.caja((-2.45, 3.55, 2.12), (0.36, 0.02, 0.4), self.m("repasador", (0.9, 0.88, 0.82), 0.95))
        for i in range(3):
            self.caja((-2.45, 3.54, 2.02 + i * 0.1), (0.36, 0.022, 0.025), self.m("repasador_raya", (0.7, 0.1, 0.1), 0.9))
        for i, c in enumerate(((0.1, 0.1, 0.12), (0.9, 0.9, 0.9))):
            self.caja((-1.95 + i * 0.16, 3.55, 2.16), (0.08, 0.02, 0.32), self.m(f"media{i}", c, 0.95))
        for x in (-3.9, -3.1, -2.45, -1.87):
            self.caja((x, 3.55, 2.36), (0.02, 0.03, 0.07), self.m("broche", (0.9, 0.75, 0.2), 0.5))

    def malvones(self):
        maceta = self.m("maceta2", (0.62, 0.27, 0.12), 0.8)
        hoja = self.m("hoja_malvon", (0.08, 0.32, 0.08), 0.7)
        flor = self.m("flor_malvon", (0.85, 0.05, 0.08), 0.6)
        rnd = random.Random(11)
        for (x, y) in ((-4.15, 1.2), (-4.15, 2.3), (-3.55, 3.6)):
            self.cil((x, y, 0.18), 0.2, 0.36, maceta, r2=0.15)
            for _ in range(6):
                self.esfera((x + rnd.uniform(-0.15, 0.15), y + rnd.uniform(-0.15, 0.15), 0.45 + rnd.uniform(0, 0.15)),
                            0.1, hoja, sub=1)
            for _ in range(5):
                self.esfera((x + rnd.uniform(-0.17, 0.17), y + rnd.uniform(-0.17, 0.17), 0.6 + rnd.uniform(0, 0.15)),
                            0.055, flor, sub=1)

    def conservadora(self, loc):
        x, y = loc
        self.caja((x, y, 0.2), (0.6, 0.38, 0.38), self.m("conserv", (0.92, 0.92, 0.9), 0.5))
        self.caja((x, y, 0.42), (0.62, 0.4, 0.07), self.m("conserv_tapa", (0.1, 0.35, 0.75), 0.4))
        self.caja((x, y - 0.2, 0.46), (0.36, 0.03, 0.03), self.m("conserv_tapa", (0.1, 0.35, 0.75), 0.4))

    def cajon(self, loc):
        x, y = loc
        cel = self.m("cajon", (0.25, 0.55, 0.85), 0.5)
        self.caja((x, y, 0.03), (0.5, 0.36, 0.06), cel)
        for dx, dy, w, d in ((0, -0.17, 0.5, 0.02), (0, 0.17, 0.5, 0.02), (-0.24, 0, 0.02, 0.36), (0.24, 0, 0.02, 0.36)):
            self.caja((x + dx, y + dy, 0.15), (w, d, 0.3), cel)
        ambar = self.m("vidrio_ambar2", (0.3, 0.12, 0.02), 0.15, trans=0.4)
        for i in range(4):
            for j in range(3):
                bx, by = x - 0.18 + i * 0.12, y - 0.11 + j * 0.11
                self.cil((bx, by, 0.2), 0.04, 0.36, ambar, v=14)
                self.cil((bx, by, 0.43), 0.04, 0.1, ambar, v=14, r2=0.014)

    def reposera_fondo(self, loc, giro):
        """Reposera de playa baja, reclinada, con una toalla."""
        x, y = loc
        alu = self.m("aluminio", (0.8, 0.8, 0.82), 0.3, metal=0.9)
        tela = [self.m("lona_a", (0.1, 0.4, 0.75), 0.9), self.m("lona_b", (0.95, 0.95, 0.92), 0.9),
                self.m("lona_c", (0.95, 0.75, 0.1), 0.9)]
        g = bpy.data.objects.new("reposera", None)
        bpy.context.scene.collection.objects.link(g)
        g.location = (x, y, 0)
        partes = []
        for i in range(6):          # asiento y respaldo a rayas
            partes.append(self.caja((-0.25 + i * 0.1, 0.1, 0.25), (0.1, 0.5, 0.02), tela[i % 3]))
            o = self.caja((-0.25 + i * 0.1, 0.48, 0.55), (0.1, 0.02, 0.62), tela[i % 3])
            o.rotation_euler = (math.radians(-28), 0, 0); partes.append(o)
        for sx in (-0.31, 0.31):
            partes.append(self.tubo((sx, -0.18, 0.0), (sx, 0.35, 0.3), 0.012, alu))
            partes.append(self.tubo((sx, 0.35, 0.0), (sx, -0.1, 0.3), 0.012, alu))
            partes.append(self.tubo((sx, 0.38, 0.25), (sx, 0.62, 0.85), 0.012, alu))
        for p in partes:
            p.parent = g
            p.location = p.location
        g.rotation_euler = (0, 0, math.radians(giro))
        toalla = self.caja((x + 0.05, y + 0.05, 0.28), (0.4, 0.3, 0.025), self.m("toalla", (0.85, 0.3, 0.12), 0.95))
        return g

    # ------------------------------------------------------------ silla de lona de cada jugador
    def silla_lona(self, x, s, colores):
        """Silla plegable de lona a rayas (tipo reposera de camping), asiento a 0.48 como la de plástico.
        s = +1 a la derecha (GPT), -1 a la izquierda (Claude): el respaldo va del lado de afuera."""
        alu = self.m("aluminio", (0.8, 0.8, 0.82), 0.3, metal=0.9)
        telas = [self.m(f"lona_{i}_{x}", c, 0.9) for i, c in enumerate(colores)]
        for i in range(6):          # asiento a rayas
            self.caja((x, -0.25 + i * 0.1, 0.47), (0.52, 0.1, 0.025), telas[i % len(telas)])
        for i in range(6):          # respaldo a rayas, apenas inclinado
            o = self.caja((x + s * 0.28, -0.25 + i * 0.1, 0.88), (0.025, 0.1, 0.62), telas[i % len(telas)])
            o.rotation_euler = (0, math.radians(-8 * s), 0)
        for dy in (-0.28, 0.28):    # patas en X, apoyabrazos y parantes del respaldo
            self.tubo((x - 0.25, dy, 0.0), (x + 0.25, dy, 0.46), 0.014, alu)
            self.tubo((x + 0.25, dy, 0.0), (x - 0.25, dy, 0.46), 0.014, alu)
            self.tubo((x - 0.26, dy, 0.46), (x + 0.26, dy, 0.46), 0.014, alu)
            self.tubo((x - 0.2, dy, 0.66), (x + 0.26, dy, 0.66), 0.016, alu)
            self.caja((x - 0.02, dy, 0.675), (0.42, 0.05, 0.02), self.m("apoyabrazos", (0.15, 0.1, 0.06), 0.6))
            self.tubo((x + s * 0.27, dy, 0.46), (x + s * 0.32, dy, 1.2), 0.014, alu)

    def borde_vaso(self, x, y, z, r):
        """El vaso se sugiere con el borde (un vaso de vidrio entero se ve gris con pocas muestras)."""
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.004, location=(x, y, z),
                                         major_segments=32, minor_segments=6)
        o = bpy.context.active_object
        o.data.materials.append(self.m("borde_vaso", (0.95, 0.95, 0.95), 0.1))
        return o

    def pared_izquierda(self):
        """Medianera: macetas colgadas, canilla con manguera enrollada y un farol."""
        maceta = self.m("maceta2", (0.62, 0.27, 0.12), 0.8)
        hoja = self.m("hoja_malvon", (0.08, 0.32, 0.08), 0.7)
        flor = self.m("flor_malvon", (0.85, 0.05, 0.08), 0.6)
        rnd = random.Random(5)
        for y, z in ((0.2, 1.9), (1.2, 2.1), (2.2, 1.9)):
            self.caja((-4.44, y, z - 0.12), (0.02, 0.03, 0.28), self.m("fierro2", (0.04, 0.04, 0.04), 0.4, metal=0.85))
            self.cil((-4.3, y, z), 0.13, 0.22, maceta, r2=0.1)
            for _ in range(5):
                self.esfera((-4.3 + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.12, 0.12), z + 0.17 + rnd.uniform(0, .08)),
                            0.08, hoja, sub=1)
            for _ in range(4):
                self.esfera((-4.3 + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.13, 0.13), z + 0.25 + rnd.uniform(0, .08)),
                            0.045, flor, sub=1)
        verde = self.m("manguera", (0.1, 0.5, 0.15), 0.5)
        bronce = self.m("bronce", (0.7, 0.5, 0.2), 0.3, metal=0.9)
        self.tubo((-4.47, -0.6, 0.75), (-4.38, -0.6, 0.75), 0.02, bronce)
        for k in range(4):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.2 - k * 0.012, minor_radius=0.016,
                                             location=(-4.42, -0.6, 0.5), rotation=(0, math.radians(90), 0),
                                             major_segments=32, minor_segments=8)
            bpy.context.active_object.data.materials.append(verde)
        self.caja((-4.42, -1.6, 2.2), (0.06, 0.18, 0.28), self.m("farol", (0.1, 0.1, 0.1), 0.4, metal=0.6))
        self.esfera((-4.36, -1.6, 2.2), 0.06, self.m("lamparita", (1.0, 0.85, 0.55), 0.3, emis=((1.0, 0.72, 0.38), 9.0)))

    # ------------------------------------------------------------ bebidas en la mesa (z = 0.77 la tapa)
    def bebida(self, cual, z=0.77):
        cil, caja, m = self.cil, self.caja, self.m
        vaso = m("vaso2", (0.92, 0.92, 0.92), 0.05, trans=0.9)
        hielo = m("hielo", (0.9, 0.95, 1.0), 0.1, trans=0.6)
        if cual == "fernet":
            # botella oscura de fernet con etiqueta clara + botella de cola de 2,25 + vasos con espuma
            if getattr(self, "marcas", False):
                import marcas3d
                marcas3d.fernet_branca(self.mat, (-0.12, 0.54, z))
                marcas3d.coca_cola(self.mat, (0.14, 0.56, z))
            else:
                oscuro = m("vidrio_fernet", (0.03, 0.02, 0.01), 0.15)
                cil((-0.12, 0.54, z + 0.17), 0.05, 0.34, oscuro, v=24)
                cil((-0.12, 0.54, z + 0.39), 0.05, 0.1, oscuro, v=24, r2=0.016)
                cil((-0.12, 0.54, z + 0.46), 0.018, 0.05, m("tapa_fernet", (0.6, 0.05, 0.05), 0.4), v=12)
                cil((-0.12, 0.54, z + 0.17), 0.0505, 0.14, m("etiqueta_fernet", (0.9, 0.85, 0.72), 0.7), v=24)
                cola = m("cola", (0.05, 0.015, 0.005), 0.1, trans=0.3)
                cil((0.14, 0.56, z + 0.17), 0.055, 0.34, cola, v=24)
                cil((0.14, 0.56, z + 0.39), 0.055, 0.1, m("pet", (0.1, 0.05, 0.03), 0.1, trans=0.6), v=24, r2=0.018)
                cil((0.14, 0.56, z + 0.455), 0.02, 0.035, m("tapa_roja", (0.8, 0.03, 0.03), 0.4), v=12)
                cil((0.14, 0.56, z + 0.2), 0.0555, 0.09, m("etiqueta_roja", (0.8, 0.03, 0.03), 0.5), v=24)
            liquido = m("fernet_coca", (0.08, 0.03, 0.01), 0.1, trans=0.2)
            espuma = m("espuma_fernet", (0.72, 0.55, 0.38), 0.9)
            for x, y in ((-0.8, 0.5), (0.8, -0.5)):
                cil((x, y, z + 0.09), 0.048, 0.18, liquido, v=24, r2=0.055)
                cil((x, y, z + 0.19), 0.055, 0.025, espuma, v=24)
                self.borde_vaso(x, y, z + 0.22, 0.064)
                for k in range(2):
                    self.caja((x - 0.015 + k * 0.03, y, z + 0.16), (0.03, 0.03, 0.03), hielo)
        elif cual == "mate":
            # mate de calabaza con virola y bombilla, termo, paquete de yerba y bizcochitos
            cuero = m("mate_cuero", (0.22, 0.1, 0.04), 0.6)
            self.esfera((-0.1, 0.5, z + 0.07), 0.07, cuero, esc=(1, 1, 1.05))
            plata = m("plata", (0.85, 0.85, 0.86), 0.2, metal=1.0)
            cil((-0.1, 0.5, z + 0.135), 0.05, 0.02, plata, v=24)
            cil((-0.1, 0.5, z + 0.143), 0.047, 0.004, m("yerba", (0.3, 0.42, 0.1), 0.9), v=24)
            self.tubo((-0.11, 0.5, z + 0.1), (-0.06, 0.48, z + 0.28), 0.005, plata)
            acero = m("termo", (0.12, 0.35, 0.22), 0.35, metal=0.6)
            cil((0.12, 0.56, z + 0.17), 0.055, 0.34, acero, v=24)
            cil((0.12, 0.56, z + 0.37), 0.04, 0.06, m("termo_tapa", (0.1, 0.1, 0.1), 0.4), v=24)
            caja((0.16, 0.56, z + 0.38), (0.06, 0.03, 0.03), m("termo_tapa", (0.1, 0.1, 0.1), 0.4))
            caja((0.38, 0.6, z + 0.1), (0.16, 0.08, 0.2), m("paquete_yerba", (0.85, 0.75, 0.2), 0.7))
            caja((0.38, 0.555, z + 0.12), (0.12, 0.005, 0.08), m("paquete_franja", (0.75, 0.1, 0.08), 0.7))
            plato = m("plato", (0.95, 0.95, 0.93), 0.3)
            cil((-0.4, 0.55, z + 0.01), 0.12, 0.02, plato, v=32)
            bizco = m("bizcochito", (0.78, 0.55, 0.25), 0.7)
            for k in range(6):
                a = k * math.pi / 3
                self.esfera((-0.4 + 0.06 * math.cos(a), 0.55 + 0.06 * math.sin(a), z + 0.035), 0.024, bizco,
                            esc=(1, 1, 0.6))
            self.esfera((-0.4, 0.55, z + 0.05), 0.024, bizco, esc=(1, 1, 0.6))
        elif cual == "quilmes":
            # dos botellas de litro ámbar con etiqueta celeste y blanca, vasos de cerveza con espuma
            ambar = m("vidrio_ambar3", (0.3, 0.12, 0.02), 0.12, trans=0.5)
            cel = m("etiqueta_celeste", (0.25, 0.55, 0.85), 0.6)
            bla = m("etiqueta_blanca", (0.95, 0.95, 0.92), 0.6)
            for bx in (-0.1, 0.14):
                cil((bx, 0.55, z + 0.18), 0.052, 0.36, ambar, v=24)
                cil((bx, 0.55, z + 0.41), 0.052, 0.12, ambar, v=24, r2=0.017)
                cil((bx, 0.55, z + 0.48), 0.019, 0.02, m("chapita", (0.8, 0.75, 0.6), 0.3, metal=0.9), v=12)
                cil((bx, 0.55, z + 0.17), 0.0525, 0.1, cel, v=24)
                cil((bx, 0.55, z + 0.17), 0.053, 0.03, bla, v=24)
            cerveza = m("cerveza2", (0.85, 0.45, 0.05), 0.05, trans=0.5, emis=((0.9, 0.5, 0.1), 0.1))
            espuma = m("espuma2", (0.95, 0.93, 0.85), 0.8)
            for x, y in ((-0.8, 0.5), (0.8, -0.5)):
                cil((x, y, z + 0.08), 0.05, 0.16, cerveza, v=24, r2=0.058)
                cil((x, y, z + 0.175), 0.058, 0.03, espuma, v=24)
                self.borde_vaso(x, y, z + 0.2, 0.064)
        else:   # "cerveza": la de antes (botella ámbar, sifón y dos vasos)
            ambar = m("vidrio_ambar3", (0.3, 0.12, 0.02), 0.12, trans=0.5)
            cil((0.13, 0.54, z + 0.2), 0.055, 0.4, ambar, v=24)
            cil((0.13, 0.54, z + 0.45), 0.055, 0.1, ambar, v=24, r2=0.02)
            cerveza = m("cerveza2", (0.85, 0.45, 0.05), 0.05, trans=0.5, emis=((0.9, 0.5, 0.1), 0.1))
            espuma = m("espuma2", (0.95, 0.93, 0.85), 0.8)
            for x, y in ((-0.8, 0.5), (0.8, -0.5)):
                cil((x, y, z + 0.07), 0.045, 0.14, cerveza, v=24, r2=0.052)
                cil((x, y, z + 0.15), 0.052, 0.02, espuma, v=24)
            sif = m("sifon2", (0.1, 0.3, 0.75), 0.08, trans=0.7)
            cromo = m("cromo2", (0.8, 0.8, 0.82), 0.15, metal=1.0)
            cil((-0.13, 0.54, z + 0.16), 0.06, 0.32, sif, v=24)
            cil((-0.13, 0.54, z + 0.36), 0.035, 0.08, cromo, v=16)
            caja((-0.08, 0.54, z + 0.38), (0.1, 0.02, 0.02), cromo)


def armar(G, ruta_guion, mat, caja, cil, lad):
    """Arma todo el decorado del patio v2 menos el piso, las paredes y la mesa (eso queda en escena.py)."""
    d = Deco(mat, caja, cil)
    d.marcas = G.get("marcas", G.get("estilo_video") == "santi")    # 16/12: Fernet-Branca y Coca-Cola con su marca
    d.parrilla(lad)
    d.guirnalda()
    d.bandera((0, 3.64, 2.0))          # en la campana de la parrilla, entre los dos
    d.ropa()
    d.malvones()
    if not d.marcas:
        d.pared_izquierda()          # en estilo Santi el tapial es bajo: las macetas colgadas quedarían en el aire
    d.conservadora((2.55, 1.35))
    d.cajon((-2.55, 1.55))
    d.reposera_fondo((-2.9, 2.55), 25)
    beb = elegir_bebida(G, ruta_guion)
    d.bebida(beb)
    print("patio v2, bebida:", beb)
    return d, beb
