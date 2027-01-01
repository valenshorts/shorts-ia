"""La mezcla del sonido de un episodio y su control (Valentín, 31/12: "que no sea tan fuerte para que no mate a mi voz", "que concuerde con cada setting", "doble revisión").
La voz manda. Como se sabe cuándo empieza y termina cada frase, el fondo baja ANTES de que alguien hable y vuelve después: no bombea.
Se mide frase por frase, no el promedio: una sola frase tapada frena el video, igual que un error de puntos.

  mezclar(voz, efectos, musica, ambiente, frases) -> (voz, fondo estéreo)      controlar(voz, fondo, frases, sede, archivo) -> fallas
  python3 mezcla.py probar           errores puestos a propósito: los tiene que agarrar todos
Niveles: LUFS (peso K). frases = [(empieza, termina, quién, texto)]; el relator es quién == "relator"."""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(AQUI); SR = 48000
VOZ = dict(relator=-16.0, otro=-17.0)          # cada frase queda a este volumen
ABAJO = dict(relator=20.0, otro=18.0)          # el fondo entero, tantos dB por debajo de esa frase (20 dB es lo que pide la norma de accesibilidad para voz con fondo)
def mas_abajo(txt):          # MAS_ABAJO del guion: frases que la segunda revisión (oír con el fondo puesto) entendió peor. Ahí el fondo baja otros tantos dB
    import importlib; return getattr(importlib.import_module(os.environ["EPISODIO"]), "MAS_ABAJO", {}).get(txt, 0.0) if os.environ.get("EPISODIO") else 0.0
PICO = 9.0          # ningún golpe del fondo (0,1 s) se acerca a menos de esto de la frase que tapa
BANDAS = [(250, 700, 9.0), (700, 1800, 11.0), (1800, 4500, 11.0)]          # donde se entienden las palabras: dB que la voz tiene que llevarle al fondo
AMB_LIBRE, AMB_HABLAN, MUS_LIBRE, MUS_HABLAN, FX_HABLAN = -33.0, -40.0, -27.0, -39.0, -5.0          # LUFS del ambiente y de la música cuando nadie habla / cuando hablan; dB que bajan los efectos
SE_OYE = (-42.0, -26.0)          # sin nadie hablando, el lugar se tiene que oír, y no más que esto


def _K(f):
    """Peso K (BS.1770) como ganancia por frecuencia, para usarlo con la transformada entera."""
    s = 2j * np.pi * np.maximum(f, 1e-3); w1 = 2 * np.pi * 1681.97; Vh, Vb, Q = 10 ** (3.99984 / 20), 10 ** (3.99984 / 20 * 0.4996667), 0.7071752; a = (Vh * s ** 2 + Vb * w1 / Q * s + w1 ** 2) / (s ** 2 + w1 / Q * s + w1 ** 2); w2 = 2 * np.pi * 38.1355; b = s ** 2 / (s ** 2 + w2 / 0.5003270 * s + w2 ** 2); return np.abs(a * b)


def _filtra(x, g):
    n = len(x); m = 1 << int(np.ceil(np.log2(n + SR))); return np.fft.irfft(np.fft.rfft(x, m) * g(np.fft.rfftfreq(m, 1 / SR)), m)[:n].astype(np.float32)


def pesada(x): return _filtra(x, _K)
def banda(x, a, b): return _filtra(x, lambda f: ((f >= a) & (f < b)).astype(float))
db = lambda e: 10 * np.log10(e + 1e-12) - 0.691


class Energia:
    """Energía media de un tramo, rápido (suma acumulada). Con canales, se suman."""
    def __init__(s, *ch): s.c = [np.concatenate([[0], np.cumsum(x.astype(np.float64) ** 2)]) for x in ch]; s.n = len(ch[0])
    def media(s, a, b): i, j = max(0, int(a * SR)), min(s.n, int(b * SR)); return sum(c[j] - c[i] for c in s.c) / max(1, j - i)
    def ventanas(s, a, b, w=0.1, p=0.05): return np.array([s.media(t, t + w) for t in np.arange(a, max(a + 1e-3, b - w + 1e-3), p)])


def nivel_voz(E, a, b):
    """Volumen de una frase sin contar sus silencios: solo las ventanas a menos de 12 dB de las más fuertes."""
    v = E.ventanas(a, b); v = v[v > np.percentile(v, 90) * 10 ** -1.2]; return db(v.mean()) if len(v) else -99.0


def hablando(F, N, antes=0.25, despues=0.45, junta=0.9):
    """0 = nadie habla, 1 = alguien habla. Baja antes de cada frase y vuelve después; las pausas cortas quedan abajo."""
    J = []
    for a, b, *_ in sorted(F):
        if J and a - J[-1][1] < junta: J[-1][1] = max(b, J[-1][1])
        else: J.append([a, b])
    X, Y = [0.0], [0.0]
    for a, b in J: X += [max(X[-1] + 1e-4, a - antes), max(X[-1] + 2e-4, a - 0.03), b + 0.08, b + 0.08 + despues]; Y += [0, 1, 1, 0]
    u = np.interp(np.arange(N) / SR, X, Y).astype(np.float32); return u * u * (3 - 2 * u)


def lazo(x, N, xf=1.0, corre=0.0):
    """El ambiente en bucle, con fundido en la unión para que no se note (x: estéreo 2xn)."""
    n = int(xf * SR); L = x.shape[1] - n; r = np.sqrt(np.linspace(0, 1, n, dtype=np.float32)); y = x[:, :L].copy(); y[:, :n] = y[:, :n] * r + x[:, L:] * r[::-1]; i = (np.arange(N) + int(corre * SR)) % L; return y[:, i]


def leer(r, ch=2):
    import subprocess as sp; x = np.frombuffer(sp.run(["ffmpeg", "-loglevel", "error", "-i", r, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).T; return x.copy()


def quien(q): return "relator" if q == "relator" else "otro"


def radio(x):
    """Copilot habla por la radio de la cabina: tiene la misma voz grabada que Grok y se cruzan en la final (31/12). Filtra, comprime un poco y agrega el clic del micrófono."""
    y = _filtra(x, lambda f: 1 / np.sqrt(1 + (330 / np.maximum(f, 1)) ** 6) / np.sqrt(1 + (f / 3300) ** 8) * (1 + 0.9 * np.exp(-((np.log2(np.maximum(f, 1) / 1900)) / 0.8) ** 2))); m = np.abs(y).max() + 1e-9; y = np.tanh(y / m * 3.2); n = min(len(y) // 4, int(0.012 * SR)); y[:n] += np.random.default_rng(len(x)).normal(0, 0.18, n) * np.hanning(n)
    return (y * np.sqrt((x ** 2).mean() / ((y ** 2).mean() + 1e-12))).astype(np.float32)


EFECTO = dict(copilot=radio)


def mezclar(voz, fx, mus, amb, F):
    """voz, fx, mus: mono; amb: estéreo del largo del video. Devuelve la voz pareja y el fondo estéreo ya acomodado frase por frase."""
    N = len(voz); voz = voz.astype(np.float32).copy(); F = sorted(F)
    for a, b, q, _ in F:
        if q in EFECTO: i, j = int(a * SR), min(N, int(b * SR)); voz[i:j] = EFECTO[q](voz[i:j])
    Ev = Energia(pesada(voz))
    for a, b, q, _ in F:          # cada frase a su volumen
        d = np.clip(VOZ[quien(q)] - nivel_voz(Ev, a, b), -12, 12); i, j = int(a * SR), min(N, int(b * SR)); voz[i:j] *= 10 ** (d / 20)
    h = hablando(F, N); est = lambda x, libre, baja: x * 10 ** ((libre + (baja - libre) * h) / 20)
    def parejo(x, ch): e = db(sum((pesada(c).astype(np.float64) ** 2).mean() for c in ch)); return x * 10 ** (-e / 20)
    A = est(parejo(amb, list(amb)), AMB_LIBRE, AMB_HABLAN); m = mus if np.abs(mus).max() > 0 else None; L = np.stack([fx * 10 ** (FX_HABLAN * h / 20)] * 2) * 0.7071
    if m is not None:
        on = np.abs(mus) > 1e-5; e = db(2 * (pesada(mus).astype(np.float64)[on] ** 2).mean() * 0.5); L = L + np.stack([est(mus * 10 ** (-e / 20), MUS_LIBRE, MUS_HABLAN)] * 2) * 0.7071
    L = (L + A).astype(np.float32); Ev = Energia(pesada(voz)); Bv = [Energia(banda(voz, a, b)) for a, b, _ in BANDAS]
    for vuelta in range(4):          # lo que falte, se baja en esa frase
        El = Energia(*[pesada(c) for c in L]); Bl = [Energia(*[banda(c, a, b) for c in L]) for a, b, _ in BANDAS]; g = np.zeros(N, np.float32); algo = False
        for f in F:
            falta = max([0.0] + [m_ for _, m_ in faltan(Ev, El, Bv, Bl, f)])
            if falta > 0: algo = True; i, j = int((f[0] - 0.05) * SR), int((f[1] + 0.05) * SR); g[max(0, i):j] = np.maximum(g[max(0, i):j], falta + 0.7)
        if not algo: break
        w = int(0.06 * SR) | 1; c = np.concatenate([[0], np.cumsum(np.pad(g, w // 2, "edge").astype(np.float64))]); L *= 10 ** (-((c[w:] - c[:-w]) / w) / 20).astype(np.float32)
    return voz, L


def faltan(Ev, El, Bv, Bl, f):
    """[(qué, cuántos dB faltan)] de una frase."""
    a, b, q, x_ = f; v = nivel_voz(Ev, a, b); out = [("el fondo", ABAJO[quien(q)] + mas_abajo(x_) - (v - db(El.media(a, b)))), ("un golpe del fondo", PICO - (v - db(El.ventanas(a, b).max())))]
    for (lo, hi, pide), V, B in zip(BANDAS, Bv, Bl): w = V.ventanas(a, b); w = w[w > np.percentile(w, 90) * 10 ** -1.5]; out.append((f"el fondo entre {lo} y {hi} Hz", pide - (10 * np.log10(w.mean() + 1e-12) - 10 * np.log10(B.media(a, b) + 1e-12))))
    return out


def ambiente(sede): return f"{K}/sonidos/sedes/{sede}.ogg"


def detalles(sede, N, F, cada=38.0, hueco=1.1):
    """Los sonidos sueltos del lugar (un vaso del buffet, una tabla que cruje): solo donde nadie habla, uno cada tanto."""
    import glob; R = [leer(f, 1)[0] for f in sorted(glob.glob(f"{K}/sonidos/sedes/{sede}_detalle_*.ogg"))]; o = np.zeros(N, np.float32); puestos = []
    if not R: return o, puestos
    h = hablando(F, N)[::480]; ult = 6.0 - cada; c = 0; n = int(hueco * 100)
    for i in range(0, len(h) - n, 10):
        t = i / 100
        if t - ult < cada or t > N / SR - 4 or h[i:i + n].max() > 0.01: continue
        x = R[c % len(R)].copy(); e = max(db(np.array([(pesada(x)[a:a + 4800] ** 2).mean() for a in range(0, max(1, len(x) - 4800), 2400)] or [1e-9]))); x *= 10 ** ((AMB_LIBRE + 6 - e) / 20); j = int((t + 0.1) * SR); m = min(len(x), N - j); o[j:j + m] += x[:m]; puestos.append(round(t + 0.1, 1)); ult = t; c += 1
    return o, puestos


def controlar(voz, fondo, F, sede=None, archivo=None):
    """[fallas]. Una frase tapada, un lugar que no se oye o el sonido de otra sede: no se arma."""
    MAL, TAB = [], []; Ev, El = Energia(pesada(voz)), Energia(*[pesada(c) for c in fondo]); Bv = [Energia(banda(voz, a, b)) for a, b, _ in BANDAS]; Bl = [Energia(*[banda(c, a, b) for c in fondo]) for a, b, _ in BANDAS]; T = len(voz) / SR
    for f in sorted(F):
        a, b, q, tx = f; v = nivel_voz(Ev, a, b); TAB.append((a, q, tx, v, v - db(El.media(a, b))))
        if v < -30: MAL.append(f"{a:7.1f} s  no se oye la voz de {q}: {tx}"); continue
        if abs(v - VOZ[quien(q)]) > 2.5: MAL.append(f"{a:7.1f} s  la voz de {q} quedó a {v:.1f} y va a {VOZ[quien(q)]:.0f}: {tx}")
        MAL += [f"{a:7.1f} s  {que} tapa a {q} por {x:.1f} dB: {tx}" for que, x in faltan(Ev, El, Bv, Bl, f) if x > 0.3]
    h = hablando(F, len(voz)); libres = [i * 0.5 for i in range(int(T * 2) - 1) if h[int(i * 0.5 * SR):int((i * 0.5 + 0.5) * SR)].max() < 0.01 and 1 < i * 0.5 < T - 1.5]
    if len(libres) >= 4:
        n = float(np.median([db(El.media(t, t + 0.5)) for t in libres]))
        if not SE_OYE[0] <= n <= SE_OYE[1]: MAL.append(f"cuando nadie habla el fondo queda a {n:.1f} LUFS (tiene que estar entre {SE_OYE[0]:.0f} y {SE_OYE[1]:.0f})")
    if sede and archivo is not None:
        if os.path.basename(archivo) != sede + ".ogg": MAL.append(f"el ambiente es {os.path.basename(archivo)} y el episodio se juega en {sede}")
        elif not os.path.exists(archivo): MAL.append(f"falta el ambiente de {sede}: {archivo}")
    if np.abs(voz + fondo).max() > 4: MAL.append("la mezcla satura")
    return MAL, TAB


# ------------------------------------------------------------------ prueba con errores puestos a propósito
def _falso(T=40.0, seed=1):
    r = np.random.default_rng(seed); N = int(T * SR); t = np.arange(N) / SR; F = []; voz = np.zeros(N, np.float32); a = 3.0; k = 0
    while a < T - 5:
        d = r.uniform(0.6, 3.5); F.append((a, a + d, "relator" if k % 2 == 0 else "grok", f"frase {k}")); i, j = int(a * SR), int((a + d) * SR); u = t[:j - i]; f0 = 120 + 25 * np.sin(2 * np.pi * 0.7 * u)
        x = sum(np.sin(2 * np.pi * h_ * np.cumsum(f0) / SR) / h_ ** 0.8 for h_ in range(1, 30)) * np.clip(np.sin(2 * np.pi * 4.3 * u) + 0.5, 0, 1); voz[i:j] = x * 0.05; a += d + r.uniform(0.3, 3.0); k += 1
    amb = np.stack([banda(r.normal(0, 1, N).astype(np.float32), 150, 2500) for _ in "ab"]); fx = np.zeros(N, np.float32)
    for s in np.arange(1.0, T - 1, 1.3): i = int(s * SR); fx[i:i + 2400] += (r.normal(0, 1, 2400) * np.exp(-np.arange(2400) / 500) * 0.25).astype(np.float32)
    m = np.zeros(N, np.float32); m[:int(9 * SR)] = (0.1 * np.sin(2 * np.pi * 440 * t) * np.sin(2 * np.pi * 2 * t))[:int(9 * SR)]; return voz, fx, m, amb, F


def probar():
    v, fx, m, amb, F = _falso(); V, L = mezclar(v, fx, m, amb, F); base, tab = controlar(V, L, F); OK = [not base]; print("LIMPIA" if not base else "FALLA LA BUENA", base[:3], "margen mínimo", round(min(x[4] for x in tab), 1), "dB")
    def caso(nom, busca, V_, L_, *z): r = controlar(V_, L_, F, *z)[0]; h = [x for x in r if busca in x]; OK.append(bool(h)); print("AGARRA" if h else "SE ESCAPA", nom, "->", (h or r or ["nada"])[0])
    rel = [f for f in F if f[2] == "relator"]; f = rel[1]; g = L.copy(); i, j = int(f[0] * SR), int(f[1] * SR); g[:, i:j] *= 10 ** (8 / 20); caso("fondo fuerte en una sola frase", f[3], V, g)
    caso("todo el fondo más fuerte", "el fondo tapa", V, L * 3); g = L.copy(); k = int((f[0] + 0.3) * SR); g[:, k:k + 4800] += (np.random.default_rng(3).normal(0, 0.12, 4800)).astype(np.float32); caso("un golpe encima de una palabra", "un golpe", V, g)
    g = L.copy(); n = np.arange(j - i) / SR; g[:, i:j] += (0.016 * np.sin(2 * np.pi * 2500 * n)).astype(np.float32); caso("un grillo justo donde se entienden las palabras", "1800 y 4500", V, g)
    x = V.copy(); x[i:j] *= 0.35; caso("la voz del relator muy baja", "la voz de relator", x, L); x[i:j] = 0; caso("falta una frase", "no se oye", x, L); caso("el lugar no se oye", "nadie habla", V, L * 0.05)
    caso("sonido de otra sede", "se juega en club", V, L, "club", ambiente("plaza")); caso("no está el ambiente", "falta el ambiente", V, L, "nada", ambiente("nada")); print(sum(OK), "de", len(OK)); return all(OK)


if __name__ == "__main__" and sys.argv[1:] == ["probar"]: sys.exit(not probar())
