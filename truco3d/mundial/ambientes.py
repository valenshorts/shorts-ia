"""El sonido de fondo de cada sede (31/12, Valentín: "que concuerde con cada setting" y "que no sea tan fuerte para que no mate a mi voz").
Las piezas salen de earshot (tomas nuevas aprendidas de grabaciones de dominio público, sin créditos ni licencias que citar):
  earshot make --spec ambientes_piezas.json -o piezas
  python ambientes.py bucles piezas salida           un bucle de casi un minuto por sede, sin costura, ya a su volumen final
  python ambientes.py detalles piezas salida         los sonidos sueltos de cada lugar (telón, apagón, campana...)
  python ambientes.py video <sede> piezas mudo.mp4 salida.mp4     el paseo de 10 segundos con su ambiente y sus detalles
Todo se arma en círculo (filtros, eco y bordes), por eso el bucle no tiene corte. Necesita numpy, scipy y soundfile."""
import glob, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import lfilter
SR = 48000
# volumen final de cada bucle, para sumar SIN tocar debajo de una voz a -15,5 LUFS
NIVEL = dict(club=-39.5, plaza=-41.0, teatro=-42.0, estadio=-41.5, cancha=-41.0)
SEG = dict(club=56.0, plaza=56.0, teatro=56.0, estadio=56.0, cancha=108 / 1.9)          # cancha: 108 golpes de bombo justos, a 1,9 por segundo como en la imagen


def leer(p): x, sr = sf.read(p, always_2d=True); assert sr == SR, p; x = x.T; return x if len(x) == 2 else np.repeat(x, 2, 0)
def piezas(d, n): return [leer(p) for p in sorted(glob.glob(f"{d}/{n}_*.wav")) or [f"{d}/{n}.wav"]]


def forma(x, pasa=(0, 24000), realces=()):
    """Filtro en círculo. pasa = (grave, agudo) en Hz con caída suave; realces = (Hz, ancho en octavas, dB)."""
    n = x.shape[-1]; f = np.fft.rfftfreq(n, 1 / SR) + 1e-3; g = 1 / np.sqrt(1 + (pasa[0] / f) ** 6) / np.sqrt(1 + (f / pasa[1]) ** 5)
    for c, a, db in realces: g = g * 10 ** (db / 20 * np.exp(-0.5 * (np.log2(f / c) / a) ** 2))
    return np.fft.irfft(np.fft.rfft(x) * g, n)


VOZ = [(2000, 1.1, -7.0), (700, 0.8, -4.0)]          # el lugar que le deja a la voz


def eco(x, rt, mezcla, corte=4500, semilla=9, pre=0.018):
    n = x.shape[1]; m = min(n, int(SR * rt * 1.3)); r = np.random.default_rng(semilla); h = r.normal(0, 1, (2, m)) * 10 ** (-3 * np.arange(m) / SR / rt); h[:, :int(pre * SR)] = 0; h = np.pad(h, ((0, 0), (0, n - m))); h = forma(h, (150, corte)); h /= np.sqrt((h ** 2).sum(1, keepdims=True))
    return x * np.sqrt(1 - mezcla) + np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h), n) * np.sqrt(mezcla)


def cama(x, n, corr=0.0):
    """Un fondo largo llevado a n muestras, con el final fundido en el principio."""
    c = min(int(3 * SR), x.shape[1] - n)
    if c <= 0: raise SystemExit("la cama es más corta que el bucle")
    y = x[:, :n].copy(); u = np.linspace(0, np.pi / 2, c); y[:, :c] = y[:, :c] * np.sin(u) + x[:, n:n + c] * np.cos(u); return np.roll(y, int(corr * SR), 1) / (np.sqrt((y ** 2).mean()) + 1e-9)


def poner(o, x, t, db=0.0, p=0.0, vuelta=True):
    """Suma x en el segundo t. p = -1 izquierda, 1 derecha."""
    a = (p + 1) * np.pi / 4; m = x.mean(0); y = (0.55 * np.stack([m, m]) + 0.45 * x) * np.array([[np.cos(a)], [np.sin(a)]]) * 1.41 * 10 ** (db / 20); i = int(t * SR); n = o.shape[1]
    if vuelta: o[:, (i + np.arange(y.shape[1])) % n] += y
    else: k = min(y.shape[1], n - i); o[:, i:i + k] += y[:, :k]


def tomas(x): return x / (np.abs(x).max() + 1e-9)


def gentio(P, n, densidad, r, suave=1.0):
    """Miles de personas: muchas tomas de la hinchada, corridas y a distinto volumen, hasta que ninguna se distingue."""
    o = np.zeros((2, n)); k = int(densidad * n / SR)
    for i in range(k):
        x = tomas(P[r.integers(len(P))]); v = 2 ** (r.uniform(-2.5, 1.0) / 12); m = int(x.shape[1] / v); u = np.linspace(0, x.shape[1] - 1, m); x = np.stack([np.interp(u, np.arange(x.shape[1]), c) for c in x]); x = x * np.hanning(m) ** 0.5; poner(o, x, (i + r.uniform(0, 1)) * n / SR / k, r.uniform(-9, 0) * suave, r.uniform(-1, 1))
    return o / np.sqrt((o ** 2).mean())


def parejo(x, tope=6.0):
    """Baja lo que sobresale: ningún momento del fondo pasa de tope dB sobre su nivel medio (medido en ventanas de 50 ms)."""
    e = np.sqrt(uniform_filter1d((x ** 2).mean(0), int(0.05 * SR), mode="wrap")); m = np.median(e); g = np.minimum(1, m * 10 ** (tope / 20) / (e + 1e-12)); k = int(0.06 * SR); g = uniform_filter1d(uniform_filter1d(g, k, mode="wrap"), k, mode="wrap"); return x * g


def bucle(sede, d):
    r = np.random.default_rng(dict(club=1, plaza=2, teatro=3, estadio=4, cancha=5)[sede]); n = int(round(SEG[sede] * SR)); P = lambda k: piezas(d, k); B = lambda k, i=0, c=0.0: cama(P(k)[i], n, c); o = np.zeros((2, n))
    if sede == "club":          # gimnasio de barrio a la tarde: charla en las tablas, vajilla del buffet, eco de parquet y chapa
        o = B("cafe", 0) + 0.7 * B("cafe", 1, 21); o = eco(forma(o, (130, 4200)), 1.3, 0.55); e = np.zeros((2, n)); V = P("vaso"); M = P("madera")
        for i, t in enumerate(np.sort(r.uniform(1, n / SR - 1, 6))): poner(e, forma(tomas(V[i % len(V)]), (900, 6500)), t, -13 + r.uniform(-4, 0), -0.75)
        for i, t in enumerate((13.5, 37.0)): poner(e, tomas(M[i]), t, -16, 0.6 - 1.1 * i)
        o = o + eco(e, 1.3, 0.75) * 3.0
    if sede == "plaza":          # noche de pueblo al aire libre: grillos, hojas y la gente lejos, sin eco de paredes
        o = 0.30 * forma(B("grillos", 0), (300, 9000), [(5600, 0.7, -3.0)]) + 0.55 * forma(B("arboles"), (150, 3500)) + 0.75 * forma(B("cafe", 1, 5) + 0.8 * B("cafe", 2, 33), (180, 1900))
    if sede == "teatro":          # sala grande y llena que se calla: aire de sala, un murmullo tapado y algún crujido del escenario
        o = 0.8 * forma(B("sala"), (60, 3000)) + 0.6 * eco(forma(B("cafe", 2) + B("cafe", 0, 17), (160, 1000)), 2.1, 0.85, 2200); e = np.zeros((2, n)); M = P("madera")
        for i, t in enumerate((9.0, 26.5, 44.0)): poner(e, forma(tomas(M[i % 3]), (120, 2500)), t, -20 - i, (-0.3, 0.35, 0.0)[i])
        o = o + eco(e, 2.0, 0.6) * 2.4
    if sede == "estadio":          # cuatro mil personas a oscuras, adentro: un rumor grave y ancho, con cola larga
        o = eco(forma(gentio(P("grito"), n, 9, r), (110, 900), [(700, 0.8, -3.0)]), 3.0, 0.90, 1800) + 0.45 * eco(forma(B("cafe", 0) + B("cafe", 2, 29), (160, 1300)), 3.0, 0.85, 2200); a = np.stack([r.normal(0, 1, n) for _ in "ab"]); o = o + 0.35 * tomas(forma(a, (32, 95))) * 3
    if sede == "cancha":          # la hinchada al aire libre y los bombos, en ronda de cuatro
        o = eco(forma(gentio(P("grito"), n, 14, r), (170, 2400)), 1.9, 0.60, 3000); e = np.zeros((2, n)); K = P("bombo")
        for i in range(108):
            t = (0.25 + i) / 1.9; f = 0 if i % 4 == 0 else -5
            for j, (q, dt) in enumerate(((-0.5, 0.0), (0.45, 0.012), (0.1, 0.021))): poner(e, forma(tomas(K[(i + 2 * j) % len(K)]), (45, 420)), t + dt + r.normal(0, 0.004), f - 3 * j + r.uniform(-1.5, 0), q)
        o = forma(o, (0, 24000), [(750, 0.9, -5.0)]) + eco(e, 1.7, 0.45, 900) * 4.2
    return parejo(forma(o, (45, 9500), VOZ), 5.0 if sede != "cancha" else 7.0)


def lufs(x):
    """BS.1770 con compuerta, igual que ebur128."""
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x); y = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], y); k, s = int(0.4 * SR), int(0.1 * SR); c = np.cumsum(np.pad((y ** 2).sum(0), (1, 0))); L = np.array([(c[i + k] - c[i]) / k for i in range(0, max(1, y.shape[1] - k + 1), s)]); q = -0.691 + 10 * np.log10(L + 1e-14); a = L[q > -70]; g = -0.691 + 10 * np.log10(a.mean()) - 10; return -0.691 + 10 * np.log10(L[q > max(-70, g)].mean())


def a_nivel(x, l): return x * 10 ** ((l - lufs(x)) / 20)


def detalles(d):
    """Sonidos sueltos, ya con el eco de su lugar. Van más arriba que el ambiente, en los huecos de la voz."""
    P = lambda k: piezas(d, k); O = {}
    def uno(n, x, rt, mz, l, pasa=(60, 8000), cola=None):
        y = np.zeros((2, x.shape[1] + int(SR * (cola if cola is not None else rt * 1.1)))); y[:, :x.shape[1]] = tomas(x); y = eco(np.pad(forma(y, pasa), ((0, 0), (0, int(rt * SR)))), rt, mz)[:, :y.shape[1]]; k = int(0.25 * SR); y[:, -k:] *= np.linspace(1, 0, k) ** 2; y = a_nivel(y, l); m = 10 ** ((l + 14) / 20); O[n] = a_nivel(m * np.tanh(y / m), l)          # sin picos que asusten
    uno("club - vasos del buffet", P("vaso")[1], 1.3, 0.6, -36, (700, 7000)); uno("club - tabla que cruje", P("madera")[0], 1.3, 0.55, -36)
    uno("plaza - campana lejana", forma(P("campana")[0], (150, 1500)), 2.0, 0.55, -38, (150, 1500)); uno("plaza - se prenden las guirnaldas", P("guirnalda")[0], 0.5, 0.15, -28)
    uno("teatro - telon que corre", P("telon")[0], 1.8, 0.35, -32, (120, 4500)); uno("teatro - una tos en la platea", forma(P("tos")[0], (180, 2200)), 2.0, 0.75, -40, (180, 2200)); uno("teatro - tabla del escenario", P("madera")[1], 1.9, 0.5, -38)
    x = P("llave")[0]; uno("estadio - apagon", x, 3.0, 0.45, -26, (35, 2600)); y = P("llave")[1][:, :int(1.2 * SR)].copy(); y[:, -4800:] *= np.linspace(1, 0, 4800); uno("estadio - se prende un foco", y, 2.6, 0.35, -28, (80, 6000)); uno("cancha - se apaga una torre", y, 1.6, 0.4, -28, (45, 3000))
    r = np.random.default_rng(8); n = int(6 * SR); g = eco(forma(gentio(P("grito"), n, 16, r), (170, 3200)), 1.9, 0.45, 3500); t = np.arange(n) / SR; O["cancha - estallido de la hinchada"] = a_nivel(g * np.interp(t, [0, 0.5, 2.2, 6], [0, 1, 0.8, 0]), -28)
    uno("carta sobre la mesa", P("carta")[0], 0.4, 0.12, -30); return O


CARTAS = dict(club=(4.75, 5.55, 9.35), plaza=(5.4, 6.2, 9.5), teatro=(5.9, 6.5, 9.4))
def video(sede, d, mudo, sal, total=-24.0):
    """Los 10 segundos del paseo. Sin voz arriba, el ambiente va más fuerte que en el episodio (total, en LUFS), con los mismos sonidos."""
    n = 10 * SR; T = np.arange(n) / SR; a = a_nivel(bucle(sede, d), -26.0)[:, 2 * SR:12 * SR].copy() if sede != "cancha" else a_nivel(bucle(sede, d), -25.0)[:, :n].copy(); D = detalles(d); o = np.zeros((2, n)); S = lambda k, t, db=8.0, p=0.0: poner(o, D[k], t, db, p, False)
    if sede == "club": S("club - vasos del buffet", 1.4, 8, -0.7); S("club - tabla que cruje", 6.6, 6, 0.3)
    if sede == "plaza": a *= np.interp(T, [0, 1.3, 1.9], [0.45, 0.45, 1.0]); S("plaza - campana lejana", 0.12, 9, 0.35); S("plaza - se prenden las guirnaldas", 1.24, 1)
    if sede == "teatro": a *= np.interp(T, [0, 0.8, 3.6, 5], [1.5, 1.5, 1.0, 0.9]); S("teatro - telon que corre", 0.35, 11); S("teatro - tabla del escenario", 5.0, 7, -0.2); S("teatro - una tos en la platea", 8.2, 9, 0.7)
    if sede == "estadio": a *= np.interp(T, [0, 0.9, 1.05, 1.9, 3.2], [1.3, 1.3, 0.22, 0.22, 1.0]); S("estadio - apagon", 0.93, 5); [S("estadio - se prende un foco", 1.90, 3, p) for p in (-0.7, 0.7)]
    if sede == "cancha": a *= np.interp(T, [0, 5.8, 7.6, 7.85, 8.4, 10], [1.0, 0.9, 0.35, 0.4, 1.1, 1.0]); [S("cancha - se apaga una torre", t, 0, p) for t, p in ((5.98, -0.6), (6.48, 0.6), (6.98, -0.8), (7.48, 0.8))]; S("cancha - estallido de la hinchada", 7.75, 8)
    for t in CARTAS.get(sede, ()): S("carta sobre la mesa", t - 0.10, 5)
    x = a_nivel(o + a, total) * np.clip(T / 0.08, 0, 1) * np.clip((10 - T) / 0.35, 0, 1); pico = np.abs(x).max(); x *= min(1, 0.70 / pico); w = sal + ".wav"; sf.write(w, x.T, SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mudo, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", sal], check=True)


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "video": video(*sys.argv[2:6])
    else:
        d, sal = sys.argv[2:4]; os.makedirs(sal, exist_ok=True); G = {f"{s} - ambiente (bucle)": a_nivel(bucle(s, d), NIVEL[s]) for s in NIVEL} if m == "bucles" else detalles(d)
        for k, x in G.items(): sf.write(f"{sal}/{k}.wav", x.T, SR, subtype="PCM_24"); print(k, round(x.shape[1] / SR, 2), "s", round(lufs(x), 1), "LUFS, pico", round(20 * np.log10(np.abs(x).max()), 1), "dBFS")
