"""Movimiento de los personajes (25/12, Valentín: "se mueven la cabeza de un lado para el otro como unos indios, eso no lo
hacen los humanos"). Acá la cabeza no tiene ningún vaivén: solo se mueve cuando algo la hace mirar.

Cómo mira una persona: primero saltan los ojos, un instante después la cabeza acompaña una parte del giro, llega y se
queda quieta. Mientras tanto los ojos compensan para no perder el punto. Al hablar hay algún cabeceo chico hacia abajo en la
sílaba fuerte, no de costado. revisar_cabeza() mide todo eso y frena el render si aparece un vaivén.
"""
import math, wave
import numpy as np

FPS = 30
#            giro, cabeceo (grados, desde el eje del jugador: + es hacia su izquierda y hacia abajo)
MIRAR = {"rival": (0, 0.5), "cartas": (17, 27), "mesa": (0, 30), "mazo": (-26, 28), "vaso": (34, 24), "lejos": (-24, -5), "arriba": (9, -9), "manos_rival": (0, 19)}


def suave(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (10 + u * (6 * u - 15))


class Pista:
    """Valor (número o vector) que se queda quieto y cambia con movimientos que arrancan y frenan suave."""
    def __init__(self, v): self.v0 = np.array(v, float); self.m = []
    def a(self, t, v, dur):
        if self.m and t < self.m[-1][0]: raise SystemExit(f"PISTA: movimientos fuera de orden ({t:.2f} s)")
        self.m.append((t, max(dur, 1e-3), self(t), np.array(v, float))); return self
    def __call__(self, t):
        for t0, d, a, b in reversed(self.m):
            if t >= t0: return a + (b - a) * suave((t - t0) / d)
        return self.v0.copy()


def leer_wav(ruta):
    with wave.open(ruta) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; sr = w.getframerate()
        if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(1)
    return x, sr


def boca_de_voz(ruta):
    """Apertura y forma de la boca, cuadro por cuadro, medidas del audio: volumen = cuánto abre; brillo = qué tan estirada."""
    x, sr = leer_wav(ruta); n = int(len(x) / sr * FPS) + 1; h = int(sr * 0.032); ab, an = np.zeros(n), np.ones(n)
    f = np.fft.rfftfreq(2 * h, 1 / sr); win = np.hanning(2 * h)
    xp = np.pad(x, (h, 2 * h))
    for i in range(n):
        s = xp[int(i / FPS * sr):][:2 * h] * win; e = np.abs(np.fft.rfft(s)) ** 2
        voz = e[(f > 120) & (f < 3500)].sum(); ab[i] = math.sqrt(voz)
        cen = (e * f)[(f > 250) & (f < 3200)].sum() / (e[(f > 250) & (f < 3200)].sum() + 1e-9); an[i] = cen
    ref = np.percentile(ab, 92) + 1e-9; ab = np.clip(ab / ref, 0, 1.15) ** 0.75; ab[ab < 0.10] = 0
    c0, c1 = np.percentile(an[ab > 0.2], [15, 85]) if (ab > 0.2).any() else (600, 1500)
    ancho = np.where(ab > 0.1, 0.74 + 0.40 * np.clip((an - c0) / (c1 - c0 + 1e-6), 0, 1), 0.95)
    k = np.array([0.22, 0.56, 0.22]); ab = np.convolve(np.pad(ab, 1, "edge"), k, "valid"); ancho = np.convolve(np.pad(ancho, 2, "edge"), np.ones(5) / 5, "valid")
    return ab * 0.82, ancho


class Actor:
    def __init__(self, k, semilla, dur, mira="rival"):
        self.k, self.dur = k, dur; self.rng = np.random.default_rng(semilla)
        y, p = MIRAR[mira]
        self.cab = Pista((y * 0.72, p * 0.62)); self.ojo = Pista((y, p)); self.causas = []
        self.incl, self.giro = Pista(2.0), Pista(0.0)
        self.expr = {n: Pista(v) for n, v in dict(ceja=0.1, ceja_izq=0, frunce=0, entrecierra=0.15, sorpresa=0, sonrisa=0.12, lado=0, roll=0).items()}
        self.habla, self.acentos, self.guinos, self.manos, self.cartas = [], [], [], {"der": [], "izq": []}, []
        self.caras = []            # [((t0, t1), {gestos})]
        self.grito = None          # (t0, t1): el canto con el que arranca un short vivo, con la cara más jugada
        self.fase = self.rng.uniform(0, 6.28, 12); self.donde = [(0.0, mira)]
        t = self.rng.uniform(0.8, 2.6); self.parp = []
        while t < dur: self.parp.append(t); t += self.rng.uniform(2.4, 5.6)

    # ---- órdenes (en orden de tiempo)
    def mirar(self, t, donde, cuanto=0.72):
        y, p = MIRAR[donde] if isinstance(donde, str) else donde
        act = self.ojo(t); g = math.hypot(y - act[0], p - act[1])
        self.ojo.a(t, (y, p), 0.055 + 0.0012 * g)
        if g > 3: self.cab.a(t + 0.07, (y * cuanto, p * 0.62), 0.30 + 0.009 * g); self.causas.append((t, donde if isinstance(donde, str) else "punto"))
        if g > 14 and not any(abs(b - t) < 0.7 for b in self.parp): self.parp.append(t + 0.03)
        return self

    def gesto(self, t, dur=0.22, **k):
        for n, v in k.items(): (self.incl if n == "incl" else self.expr[n]).a(t, v, dur if n != "incl" else max(dur, 0.45))
        return self

    def decir(self, t, ruta):
        ab, an = boca_de_voz(ruta); self.habla.append((t, ab, an))
        picos = [i for i in range(2, len(ab) - 2) if ab[i] == ab[max(0, i - 6):i + 7].max() and ab[i] > 0.55]; ult = -9
        for i in picos:                      # cabeceo de énfasis: pocos, hacia abajo y distintos entre sí
            if i / FPS - ult > 0.62: self.acentos.append((t + i / FPS - 0.06, self.rng.uniform(1.2, 2.9))); ult = i / FPS
        return t + len(ab) / FPS

    def decir_mudo(self, t, d):
        """Todavía no hay audio (muestra sin voces nuevas): la boca se mueve con sílabas inventadas."""
        n = int(d * FPS) + 1; r = np.random.default_rng(int(t * 100)); f = r.uniform(4.2, 5.4); x = np.arange(n) / FPS; ab = np.clip(np.abs(np.sin(np.pi * f * x)) * (0.55 + 0.35 * np.sin(2.1 * x + r.uniform(0, 6))), 0, 0.9); ab[-3:] = 0
        self.habla.append((t, ab, np.full(n, 0.95)))

    def mano(self, lado, t, pos, pose, rot, dur):
        """Mueve la muñeca (local del jugador)."""
        L = self.manos[lado]
        if not L: L.append((0.0, 0.0, None, None, None, None))
        L.append((t, dur, np.array(pos, float), pose, np.array(rot, float), 0.0)); return self

    # ---- cuadro
    def _emb(self, t):
        for t0, ab, an in self.habla:
            i = (t - t0) * FPS
            if 0 <= i < len(ab) - 1: j = int(i); u = i - j; return ab[j] * (1 - u) + ab[j + 1] * u, an[j] * (1 - u) + an[j + 1] * u
        return 0.0, 1.0

    def cabeza(self, t):
        """(giro, cabeceo, ladeo) de la cabeza, con el temblor mínimo de alguien vivo (menos de medio grado)."""
        y, p = self.cab(t); f = self.fase
        mic = lambda a, i: a * (math.sin(2 * math.pi * 0.11 * t + f[i]) + 0.6 * math.sin(2 * math.pi * 0.19 * t + f[i + 1])) / 1.6
        for ta, am in self.acentos:
            u = t - ta
            if 0 < u < 0.55: p += am * (suave(u / 0.13) if u < 0.13 else 1 - suave((u - 0.13) / 0.42))
        return y + mic(0.30, 0), p + mic(0.35, 2), float(self.expr["roll"](t)) + mic(0.25, 4)

    def pose(self, t):
        y, p, r = self.cabeza(t); oy, op = self.ojo(t); f = self.fase; e = {n: float(q(t)) for n, q in self.expr.items()}
        pp = 0.0
        for b in self.parp:
            u = t - b
            if 0 <= u < 0.075: pp = max(pp, suave(u / 0.075))
            elif 0.075 <= u < 0.105: pp = 1.0
            elif 0.105 <= u < 0.25: pp = max(pp, 1 - suave((u - 0.105) / 0.145))
        ab, an = self._emb(t); aire = math.sin(2 * math.pi * t / 3.9 + f[6]); inc = float(self.incl(t)) + 0.22 * aire
        en = lambda v, e_=0.14, s_=0.3: suave((t - v[0] + 0.12) / e_) * (1 - suave((t - v[1] + 0.05) / s_)) if v and v[0] - 0.12 < t < v[1] + 0.25 else 0.0
        g = en(self.grito)
        if g: ab = min(1.0, max(ab * (1 + 0.6 * g), 0.45 * g * (self.grito[0] - 0.12 < t < self.grito[0] + 0.16))); inc += 6.0 * g; e["ceja"] = e["ceja"] * (1 - g) - 0.35 * g; e["frunce"] = max(e["frunce"], 1.05 * g); e["sorpresa"] *= 1 - g; e["sonrisa"] = min(e["sonrisa"], 0.2); e["entrecierra"] *= 1 - g; e["ceja_izq"] *= 1 - g
        for v, cara in self.caras:          # 31/12, shorts vivos: la cara fija de un plano suelto (pillo, hundido), sin hablar
            if v[0] <= t <= v[1]: ab = 0.0; e.update(cara); y += cara.get("yaw", 0); p += cara.get("pitch", 0); inc += cara.get("inc", 0)
        sac = 0.7 * math.sin(math.floor(t * 1.3 + f[7]) * 12.9898)        # microsaltos de los ojos
        return dict(yaw=y, pitch=p, roll=r, mira=(max(-26, min(26, oy - y + sac)), max(-16, min(20, -(op - p)))), parp=pp, incl=inc, giro=float(self.giro(t)), aire=aire,
                    ceja=e["ceja"] + 0.25 * ab, ceja_izq=e["ceja_izq"], frunce=e["frunce"], entrecierra=e["entrecierra"], sorpresa=e["sorpresa"],
                    boca=(ab, an if ab > 0.05 else 0.96, e["sonrisa"], e["lado"] * (1 - 0.6 * ab)))


# ---------------------------------------------------------------- la validación
def giros(serie, umbral):
    """Extremos del movimiento con amplitud mayor que el umbral: [(índice, valor)]."""
    ext = [(0, serie[0])]; hi = lo = (0, serie[0]); dirr = 0
    for i, v in enumerate(serie):
        if v > hi[1]: hi = (i, v)
        if v < lo[1]: lo = (i, v)
        if dirr >= 0 and hi[1] - v > umbral: ext.append(hi); dirr = -1; lo = (i, v)
        elif dirr <= 0 and v - lo[1] > umbral: ext.append(lo); dirr = 1; hi = (i, v)
    ext.append((len(serie) - 1, serie[-1])); return ext


def revisar_cabeza(actor, funcion=None, desde=0.0, hasta=None):
    """Lista de problemas de vaivén. Vacía = cabeza natural. funcion(t) -> (giro, cabeceo, ladeo)."""
    f = funcion or actor.cabeza; hasta = hasta or actor.dur; T = np.arange(desde, hasta, 1 / FPS); C = np.array([f(t) for t in T]); out = []
    for eje, nom, um in ((0, "giro", 1.5), (2, "ladeo", 1.5)):
        s = C[:, eje]; ex = giros(s, um); vueltas = [(T[i], v) for i, v in ex[1:-1]]
        for a, b, c in zip(vueltas, vueltas[1:], vueltas[2:]):
            if c[0] - a[0] < 2.6: out.append(f"{actor.k}: {nom} va y viene en {c[0] - a[0]:.1f} s (t={a[0]:.1f})")
        # cada giro tiene que tener un motivo: algo que lo hizo mirar
        i = 0
        while eje == 0 and i < len(s) - 1:
            if abs(s[min(i + 6, len(s) - 1)] - s[i]) > 1.2:
                if not any(-0.15 <= T[i] - c <= 0.45 for c, _ in actor.causas): out.append(f"{actor.k}: giro sin motivo en t={T[i]:.1f}")
                while i < len(s) - 7 and abs(s[i + 6] - s[i]) > 0.6: i += 1
            i += 1
    vel = np.abs(np.diff(C[:, 0])) * FPS
    if len(vel) and vel.max() > 260: out.append(f"{actor.k}: giro demasiado brusco ({vel.max():.0f} grados por segundo)")
    q = [t for t, _ in actor.causas]
    for t in q:
        if sum(t <= x < t + 6 for x in q) > 6: out.append(f"{actor.k}: demasiadas miradas seguidas desde t={t:.1f}"); break
    return out


if __name__ == "__main__":       # la validación tiene que frenar el vaivén viejo y dejar pasar el movimiento nuevo
    a = Actor("prueba", 1, 20); a.mirar(1.0, "cartas").mirar(3.2, "rival").mirar(7, "mesa").mirar(9, "rival").mirar(14, "lejos").mirar(16.5, "rival")
    viejo = lambda t: (6 * math.sin(2 * math.pi * t / 1.6), 0, 3 * math.sin(2 * math.pi * t / 1.9)); lento = lambda t: (4 * math.sin(2 * math.pi * t / 2.4), 0, 0)
    n, v, l = revisar_cabeza(a), revisar_cabeza(a, viejo), revisar_cabeza(a, lento)
    print("nuevo:", n or "bien"); print("vaivén viejo frenado:", len(v), "| vaivén lento frenado:", len(l))
    raise SystemExit(0 if not n and v and l else 1)
