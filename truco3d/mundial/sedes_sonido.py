"""Sonido ambiente de cada sede hecho por código (31/12): cero créditos, sin música, sin hinchada cantando.
  python3 sedes_sonido.py <sede> salida.wav   |   python3 sedes_sonido.py <sede> salida.mp4 video_mudo.mp4   (le pone el sonido y lo deja para iPhone)"""
import subprocess, sys, wave
import numpy as np
SR = 48000; D = 10.0; N = int(SR * D); T = np.arange(N) / SR
R = lambda s: np.random.default_rng(s)


def banda(x, a, b, suave=0.35):
    """Filtro pasabanda en frecuencia, con bordes suaves (en octavas)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; g = 1 / (1 + (a / f) ** (2 / suave)) / (1 + (f / b) ** (2 / suave)); return np.fft.irfft(X * g, len(x))


def pan(x, p): a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)])


def lenta(rng, hz, lo=0.0, hi=1.0):
    k = max(3, int(D * hz) + 3); v = rng.random(k); u = np.linspace(0, k - 1, N); i = np.minimum(u.astype(int), k - 2); w = u - i; w = w * w * (3 - 2 * w); return lo + (hi - lo) * (v[i] * (1 - w) + v[i + 1] * w)


def murmullo(rng, n, lejos=2600, silaba=4.2):
    """Gente charlando: n voces sin palabras, cada una con su tono, sus sílabas y sus pausas."""
    out = np.zeros((2, N))
    for i in range(n):
        f0 = rng.uniform(95, 215) * (1 + 0.10 * (lenta(rng, 2.2) - 0.5)); ph = 2 * np.pi * np.cumsum(f0) / SR; v = sum(np.sin(k * ph + rng.uniform(0, 6)) / k ** 0.9 for k in range(1, 14)) * 0.25 + rng.normal(0, 0.10, N); a, b = rng.uniform(380, 700), rng.uniform(1000, 1900); v = banda(v, a * 0.75, a * 1.3) + 0.55 * banda(v, b * 0.85, b * 1.2)
        s = np.clip(lenta(rng, silaba * rng.uniform(0.85, 1.2)) * 1.7 - 0.45, 0, 1) * (lenta(rng, 0.45) > 0.42); s = np.convolve(s, np.hanning(1600) / 800, "same"); out += pan(v * s * rng.uniform(0.35, 1.0), rng.uniform(-0.9, 0.9))
    return np.stack([banda(c, 140, lejos) for c in out]) / max(1, n) ** 0.5


def golpe(out, t, f, dur, amp, p=0.0, ruido=0.5, rng=None, corte=5000):
    """Un golpe seco: cuerpo grave que cae y un poco de ruido."""
    n = int(SR * dur * 5); i = int(t * SR); n = min(n, N - i)
    if n <= 0: return
    u = np.arange(n) / SR; rng = rng or R(int(t * 1000)); x = np.sin(2 * np.pi * f * u * (1 - 0.25 * np.minimum(1, u / dur))) * np.exp(-u / dur) + ruido * banda(np.pad(rng.normal(0, 1, n), (0, 4096)), 300, corte)[:n] * np.exp(-u / (dur * 0.35)); x *= np.minimum(1, u / 0.0015); out[:, i:i + n] += pan(x * amp, p)


def tono(out, t, parciales, dur, amp, p=0.0):
    i = int(t * SR); n = N - i; u = np.arange(n) / SR; x = sum(a * np.sin(2 * np.pi * f * u) * np.exp(-u / (dur * d)) for f, a, d in parciales) * np.minimum(1, u / 0.002); out[:, i:] += pan(x * amp, p)


def sala(x, rt, mezcla, seed=9, corte=5200):
    """Eco del lugar: cola de ruido que cae en rt segundos."""
    n = int(SR * min(rt * 1.1, 3.5)); out = []
    for c in range(2):
        h = banda(R(seed + c).normal(0, 1, n), 180, corte) * 10 ** (-3 * np.arange(n) / SR / rt); h[:int(0.012 * SR)] = 0; h /= np.sqrt((h ** 2).sum()); L = 1 << int(np.ceil(np.log2(N + n))); out.append(np.fft.irfft(np.fft.rfft(x[c], L) * np.fft.rfft(h, L), L)[:N])
    return x * (1 - mezcla) + np.stack(out) * mezcla


def carta(o, t, amp=0.16, p=0.0): golpe(o, t, 170, 0.020, amp * 0.7, p, 0.9, R(int(t * 977)), 6500)


def club():
    r = R(1); o = murmullo(r, 16) * 0.50; e = np.zeros((2, N))
    for t, p in ((1.4, -0.7), (4.1, 0.5), (8.6, 0.8)): tono(e, t, [(2650, 1, 0.5), (4210, 0.5, 0.3), (6900, 0.25, 0.2)], 0.22, 0.018, p)          # vasos del buffet
    for t, p in ((2.9, 0.6), (6.9, -0.5)): x = banda(r.normal(0, 1, N), 220, 900) * np.exp(-((T - t) / 0.10) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 47 * T)); e += pan(x * 0.22, p)          # silla sobre madera
    for t in (4.75, 5.55): carta(e, t, 0.22, -0.1)
    carta(e, 9.35, 0.22, 0.1); return sala(o + e, 1.3, 0.42)


def plaza():
    r = R(2); o = murmullo(r, 18, 3000) * 0.42 * (0.45 + 0.55 / (1 + np.exp(-(T - 1.7) * 6))); g = np.zeros((2, N))
    for f, p, a in ((4150, -0.8, 0.010), (4620, 0.7, 0.009), (3890, 0.2, 0.006)): c = np.clip(np.sin(2 * np.pi * 17 * T + p * 3), 0, 1) ** 2 * (np.sin(2 * np.pi * (0.72 + 0.1 * p) * T + p) > -0.2); g += pan(np.sin(2 * np.pi * f * T) * np.convolve(c, np.hanning(500) / 250, "same") * a, p)
    e = np.zeros((2, N)); golpe(e, 1.28, 85, 0.05, 0.28, 0, 1.0, r, 3500); golpe(e, 1.31, 1300, 0.008, 0.16, 0.1, 1.0, r, 8000)          # la llave que prende todo
    tono(e, 0.15, [(392, 1, 1), (788, 0.6, 0.7), (936, 0.45, 0.6), (1180, 0.3, 0.45), (1570, 0.2, 0.3)], 2.2, 0.050, 0.35)          # campana de la iglesia, lejos
    h = np.sin(2 * np.pi * 100 * T) * 0.004 / (1 + np.exp(-(T - 1.4) * 20)); e += pan(h, 0); [carta(e, t, 0.20) for t in (5.4, 6.2, 9.5)]; return sala(o + e, 0.6, 0.18) + g


def teatro():
    r = R(3); o = murmullo(r, 20, 1700) * 0.30 * np.clip(1.15 - T / 4.2, 0.16, 1); e = np.zeros((2, N)); env = np.clip((T - 0.5) / 0.7, 0, 1) * np.clip((3.6 - T) / 0.8, 0, 1); x = banda(r.normal(0, 1, N), 350, 2600) * env * (0.7 + 0.3 * lenta(r, 9)); y = banda(r.normal(0, 1, N), 350, 2600) * env * (0.7 + 0.3 * lenta(r, 9)); e += np.stack([x, y]) * 0.06          # el telón corriendo
    golpe(e, 3.5, 70, 0.09, 0.22, 0, 0.3, r, 1500)
    for t, p in ((4.9, -0.2), (7.7, 0.25)): q = np.sin(2 * np.pi * np.cumsum(310 + 60 * np.sin(2 * np.pi * 3 * T)) / SR) * np.clip(np.sin(2 * np.pi * 38 * T), 0, 1) * np.exp(-((T - t) / 0.12) ** 2); e += pan(banda(q, 250, 1800) * 0.05, p)          # madera que cruje
    x = banda(r.normal(0, 1, N), 300, 1700) * (np.exp(-((T - 8.35) / 0.05) ** 2) + 0.7 * np.exp(-((T - 8.62) / 0.06) ** 2)); e += pan(x * 0.12, 0.7)          # una tos en la platea
    [carta(e, t, 0.24) for t in (5.9, 6.5, 9.4)]; return sala(o + e, 1.9, 0.45)


def estadio():
    r = R(4); viva = np.where(T < 0.9, 1.0, 0.0); viva = np.convolve(viva, np.ones(9600) / 9600, "same") + 0.55 / (1 + np.exp(-(T - 3.0) * 4)); o = murmullo(r, 30, 1500) * 0.42 * viva; g = np.stack([banda(R(40 + c).normal(0, 1, N), 28, 140) for c in range(2)]) * 0.16 * (0.35 + 0.65 * viva); e = np.zeros((2, N))
    golpe(e, 0.95, 52, 0.30, 0.55, 0, 0.35, r, 1200); f = 190 * np.exp(-np.clip(T - 0.95, 0, 9) / 0.35) + 30; w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-np.clip(T - 0.95, 0, 9) / 0.30) * (T > 0.95); e += pan(w * 0.20, 0)          # apagón
    for p in (-0.6, 0.6): golpe(e, 1.95, 62, 0.22, 0.42, p, 0.8, R(int(p * 10) + 50), 5000)          # los dos focos
    [carta(e, t, 0.24) for t in (5.4, 6.1, 9.5)]; return sala(o + e, 2.6, 0.50) + g


def cancha():
    """Hinchada (ruido de estadio, sin cantitos), bombos a 1,9 golpes por segundo como en la imagen, torres que se apagan y el estallido cuando queda prendida la mesa."""
    r = R(5); q = np.interp(T, [0, 1.5, 5.8, 7.6, 7.85, 8.6, 10], [0.9, 1.0, 0.85, 0.22, 0.35, 1.25, 1.05]); m = np.stack([banda(R(60 + c).normal(0, 1, N), 240, 1900) for c in range(2)]) * (0.75 + 0.25 * lenta(r, 0.8)) * 0.32 * q; o = murmullo(r, 34, 1700) * 0.32 * q; v = np.stack([banda(R(70 + c).normal(0, 1, N), 90, 420) for c in range(2)]) * lenta(r, 0.5, 0.3, 1.0) * 0.06; e = np.zeros((2, N)); b = np.zeros((2, N))
    for n in range(20):          # el acento cada cuatro
        t = (0.25 + n) / 1.9 - 0.06
        if 0.02 < t < 9.7: f = float(np.interp(t, [0, 5.8, 7.4, 7.9, 8.1], [1, 1, 0.12, 0.2, 1.15])) * (1.0 if n % 4 == 0 else 0.62); golpe(b, t, 62, 0.20, 0.34 * f, -0.35, 0.35, R(500 + n), 900); golpe(b, t + 0.018, 78, 0.16, 0.22 * f, 0.4, 0.35, R(600 + n), 1100)
    for t, p in ((6.0, -0.6), (6.5, 0.6), (7.0, -0.8), (7.5, 0.8)): golpe(e, t, 58, 0.22, 0.42, p, 0.9, R(int(t * 10)), 2600)          # cada torre que se apaga
    return sala(o + e + m + b, 2.8, 0.40) + v


def main():
    sede, sal = sys.argv[1:3]; x = globals()[sede](); x = x * np.clip(T / 0.06, 0, 1) * np.clip((D - T) / 0.25, 0, 1); x = np.tanh(x / np.abs(x).max() * 1.1) * 0.85; w = sal if sal.endswith(".wav") else sal + ".wav"
    with wave.open(w, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").T.tobytes())
    if len(sys.argv) > 3: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sys.argv[3], "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-19:TP=-2:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", sal], check=True)


if __name__ == "__main__": main()
