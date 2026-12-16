"""Música de fondo del sitio (sin IA ni licencias: se sintetiza acá).

Tres loops en La menor con ACORDEÓN (musette sintetizado: tres lengüetas que tiemblan):
  - lobby.mp3: vals criollo / chamamé en 3/4, acordeón a dúo en terceras + guitarra + bajo, ~55 s.
  - mesa.mp3:  milonga despojada y suave para jugar sin que moleste, ~80 s.
  - final.mp3: versión con más empuje para las finales de torneo.

Uso: python3 sitio_truco/herramientas/musica.py sitio_truco/audio/musica
"""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
rng = np.random.default_rng(7)


def hz(nota):
    """'A3', 'C#4', 'Bb2' → frecuencia."""
    nombres = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    n = nombres[nota[0]]
    i = 1
    if nota[i] == '#': n += 1; i += 1
    elif nota[i] == 'b': n -= 1; i += 1
    o = int(nota[i:])
    return 440.0 * 2 ** ((n + 12 * (o + 1) - 69) / 12)


def cuerda(f, dur, brillo=0.5, amort=0.996):
    """Karplus-Strong: cuerda de nylon punteada."""
    n = int(SR * dur)
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    # ataque más suave: filtrar el ruido inicial
    for _ in range(int((1 - brillo) * 4)):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.empty(n)
    b = buf.copy()
    idx = 0
    for i in range(n):
        out[i] = b[idx]
        nxt = (idx + 1) % p
        b[idx] = amort * 0.5 * (b[idx] + b[nxt])
        idx = nxt
    env = np.minimum(1, np.arange(n) / (0.004 * SR))
    return out * env


def bandoneon(f, dur, vol=1.0):
    """Lengüetas: dos dientes de sierra levemente desafinados + filtro + vibrato y respiración del fuelle."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.4)
    ph1 = np.cumsum(f * vib) / SR
    ph2 = np.cumsum(f * 1.0035 * vib) / SR
    ph3 = np.cumsum(f * 2 * 0.998 * vib) / SR
    saw = lambda ph: 2 * (ph % 1) - 1
    s = saw(ph1) + 0.8 * saw(ph2) + 0.25 * saw(ph3)
    sos = butter(2, min(3200, f * 6), 'low', fs=SR, output='sos')
    s = sosfilt(sos, s)
    ataque = np.minimum(1, t / 0.06)
    salida = np.minimum(1, (dur - t) / 0.12).clip(0, 1)
    fuelle = 0.85 + 0.15 * np.sin(np.pi * np.minimum(1, t / max(dur, 0.01)))
    return s * ataque * salida * fuelle * vol * 0.22


def acordeon(f, dur, vol=1.0, musette=True):
    """Acordeón: tres lengüetas (una afinada, una +14 y otra -12 cents: el 'musette' que tiembla),
    onda de lengüeta (pulso angosto + sierra), formantes de la caja y fuelle que respira."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    det = [1.0, 2 ** (14 / 1200), 2 ** (-12 / 1200)] if musette else [1.0, 2 ** (5 / 1200)]
    s = np.zeros(n)
    for k, d in enumerate(det):
        ph = (np.cumsum(np.full(n, f * d)) / SR + rng.uniform()) % 1
        pulso = np.where(ph < 0.18, 1.0, -0.22)
        sierra = 2 * ph - 1
        s += (0.55 * pulso + 0.45 * sierra) * (1.0 if k == 0 else 0.8)
    s -= s.mean()
    # caja: realce de formantes y corte de agudos
    b1 = sosfilt(butter(2, [900, 1700], 'band', fs=SR, output='sos'), s)
    b2 = sosfilt(butter(2, [2200, 3400], 'band', fs=SR, output='sos'), s)
    s = sosfilt(butter(2, min(5200, f * 9), 'low', fs=SR, output='sos'), s) + 0.6 * b1 + 0.3 * b2
    ataque = np.minimum(1, t / 0.035) ** 1.5
    salida = np.clip((dur - t) / 0.07, 0, 1)
    fuelle = 0.9 + 0.1 * np.sin(2 * np.pi * 0.9 * t + rng.uniform(0, 6))
    return s * ataque * salida * fuelle * vol * 0.16


ESCALA = ['A', 'B', 'C', 'D', 'E', 'F', 'G#']


def tercera_abajo(nota):
    """Nota diatónica una tercera abajo (La menor armónica): el dúo de chamamé/vals."""
    nombre = nota[:-1]; o = int(nota[-1])
    i = ESCALA.index('G#' if nombre == 'G' else nombre)
    nueva = ESCALA[(i - 2) % 7]
    if nombre in ('C', 'D', 'F', 'G', 'A') and nueva == 'G#': nueva = 'G'   # en los pasajes de Do/Sol, sol natural
    # la octava cambia al pasar por C
    orden = lambda n_, o_: o_ * 12 + {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'G#': 8, 'A': 9, 'B': 11}[n_]
    o2 = o
    while orden(nueva, o2) >= orden(nombre, o): o2 -= 1
    while orden(nueva, o2) < orden(nombre, o) - 5: o2 += 1
    return f"{nueva}{o2}"


def bombo(dur=0.35):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 90 * np.exp(-t * 18) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)


def escobilla(dur=0.18):
    n = int(SR * dur); t = np.arange(n) / SR
    s = rng.uniform(-1, 1, n)
    s = sosfilt(butter(2, [2500, 9000], 'band', fs=SR, output='sos'), s)
    return s * np.exp(-t * 28) * 0.6


def reverb(x, seg=1.6, mezcla=0.22):
    n = int(SR * seg); t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * 4.2)
    ir = sosfilt(butter(1, 5000, 'low', fs=SR, output='sos'), ir)
    ir /= np.sqrt((ir ** 2).sum())
    húmedo = fftconvolve(x, ir)[: len(x)]
    return x * (1 - mezcla) + húmedo * mezcla * 2.2


# Milonga en La menor, compás de 2/4, 8 semicorcheas por compás, ritmo 3-3-2
BPM = 96
SEMI = 60 / BPM / 4
ACORDES = {
    'Am': ['A2', 'E3', 'A3', 'C4', 'E4'], 'E7': ['E2', 'B2', 'D3', 'G#3', 'B3'], 'Dm': ['D3', 'A3', 'D4', 'F4'],
    'F': ['F2', 'C3', 'F3', 'A3', 'C4'], 'G7': ['G2', 'D3', 'F3', 'B3', 'D4'], 'C': ['C3', 'G3', 'C4', 'E4'],
    'B7': ['B2', 'D#3', 'A3', 'B3', 'F#4'],
}
PROG = ['Am', 'Am', 'E7', 'E7', 'E7', 'E7', 'Am', 'Am', 'Dm', 'Dm', 'Am', 'Am', 'E7', 'E7', 'Am', 'Am',
        'C', 'G7', 'C', 'C', 'F', 'F', 'E7', 'E7', 'Am', 'Dm', 'Am', 'F', 'E7', 'E7', 'Am', 'Am']

# melodía (nota, semicorcheas) por compás; '-' = silencio. Una frase cada 2 compases.
MEL = [
    [('E5', 3), ('D5', 3), ('C5', 2)], [('B4', 3), ('A4', 5)],
    [('G#4', 3), ('A4', 3), ('B4', 2)], [('D5', 6), ('-', 2)],
    [('D5', 3), ('C5', 3), ('B4', 2)], [('E5', 3), ('B4', 5)],
    [('C5', 3), ('B4', 3), ('A4', 2)], [('A4', 6), ('-', 2)],
    [('F5', 3), ('E5', 3), ('D5', 2)], [('F5', 3), ('A4', 5)],
    [('C5', 3), ('B4', 3), ('A4', 2)], [('E5', 6), ('-', 2)],
    [('D5', 3), ('B4', 3), ('G#4', 2)], [('B4', 3), ('E4', 5)],
    [('A4', 3), ('C5', 3), ('E5', 2)], [('A5', 6), ('-', 2)],
    [('G5', 3), ('E5', 3), ('C5', 2)], [('F5', 3), ('D5', 5)],
    [('E5', 3), ('G5', 3), ('E5', 2)], [('C5', 6), ('-', 2)],
    [('A5', 3), ('F5', 3), ('C5', 2)], [('A4', 3), ('C5', 5)],
    [('B4', 3), ('D5', 3), ('G#4', 2)], [('B4', 6), ('-', 2)],
    [('C5', 3), ('E5', 3), ('A5', 2)], [('F5', 3), ('D5', 5)],
    [('E5', 3), ('C5', 3), ('A4', 2)], [('A4', 3), ('C5', 5)],
    [('B4', 3), ('A4', 3), ('G#4', 2)], [('E4', 3), ('B4', 5)],
    [('A4', 8)], [('-', 8)],
]


def pista(modo):
    compases = len(PROG)
    vueltas = 2
    largo = int(SR * SEMI * 8 * compases * vueltas) + SR * 2
    guit = np.zeros(largo); bajo = np.zeros(largo); mel = np.zeros(largo); perc = np.zeros(largo)

    def poner(dest, señal, t0, vol=1.0):
        i = int(t0 * SR)
        j = min(len(dest), i + len(señal))
        dest[i:j] += señal[: j - i] * vol

    cache = {}
    def c(f, d, br, am):
        k = (round(f, 2), round(d, 2), br, am)
        if k not in cache: cache[k] = cuerda(f, d, br, am)
        return cache[k]

    for v in range(vueltas):
        for k, ac in enumerate(PROG):
            t0 = (v * compases + k) * SEMI * 8
            notas = ACORDES[ac]
            # bajo en el 1 y el 3-3-2 en la guitarra
            poner(bajo, c(hz(notas[0]) , 1.2, 0.3, 0.9975), t0, 0.9)
            if modo != 'mesa':
                poner(bajo, c(hz(notas[1 if len(notas) > 4 else 0]), 0.8, 0.3, 0.997), t0 + 6 * SEMI, 0.55)
            for s, (pos, acento) in enumerate([(0, 1.0), (3, 0.75), (6, 0.85)]):
                arriba = notas[1:] if s else notas[2:]
                for m, nt in enumerate(arriba):  # rasguido: cuerdas apenas desfasadas
                    poner(guit, c(hz(nt), 0.9, 0.55, 0.9965), t0 + pos * SEMI + m * 0.012, 0.35 * acento)
            if modo == 'final':
                for p in (3, 6):
                    for nt in notas[2:5]: poner(mel, acordeon(hz(nt), SEMI * 1.2, 0.28, musette=False), t0 + p * SEMI)
                poner(perc, bombo(), t0, 0.8); poner(perc, bombo(), t0 + 3 * SEMI, 0.45); poner(perc, bombo(), t0 + 6 * SEMI, 0.6)
                for p in (2, 4, 7): poner(perc, escobilla(), t0 + p * SEMI, 0.35)
            elif modo == 'lobby':
                poner(perc, escobilla(), t0 + 3 * SEMI, 0.18); poner(perc, escobilla(), t0 + 6 * SEMI, 0.22)
            # melodía (en mesa, solo en la segunda vuelta y más baja)
            if modo == 'mesa' and v == 0:
                continue
            tt = t0
            for nota, dur in MEL[k]:
                d = dur * SEMI
                if nota != '-':
                    f = hz(nota) * (0.5 if modo == 'mesa' else 1)
                    poner(mel, acordeon(f, d * 0.95, 0.55 if modo == 'mesa' else 1.0, musette=modo != 'mesa'), tt)
                    if modo == 'final':  # dúo en terceras
                        poner(mel, acordeon(hz(tercera_abajo(nota)), d * 0.95, 0.6), tt)
                tt += d

    lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
    guit = lp(guit, 3800); bajo = lp(bajo, 900)
    mezcla = guit * 0.55 + bajo * 0.6 + mel * 0.8 + perc * 0.5
    mezcla = lp(mezcla, 9000)
    mezcla = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), mezcla)
    mezcla = reverb(mezcla, mezcla=0.28 if modo == 'mesa' else 0.22)
    # loop sin costura: cortar justo al final de la segunda vuelta y cruzar la cola del reverb con el principio
    fin = int(SR * SEMI * 8 * compases * vueltas)
    cola = mezcla[fin:fin + SR]
    mezcla = mezcla[:fin].copy()
    mezcla[: len(cola)] += cola
    mezcla /= np.abs(mezcla).max() + 1e-9
    return (mezcla * 0.89).astype(np.float32)


# ===== Lobby: vals criollo / chamamé en 3/4, acordeón a dúo en terceras =====
PROG_V = ['Am', 'Am', 'E7', 'E7', 'E7', 'E7', 'Am', 'Am', 'Am', 'Am', 'Dm', 'Dm', 'E7', 'E7', 'Am', 'Am',
          'C', 'C', 'G7', 'G7', 'G7', 'G7', 'C', 'C', 'F', 'F', 'Am', 'Am', 'E7', 'E7', 'Am', 'Am']
# corcheas por compás (6)
MEL_V = [
    [('E5', 2), ('A5', 2), ('G#5', 1), ('A5', 1)], [('B5', 3), ('A5', 1), ('E5', 2)],
    [('D5', 2), ('G#5', 2), ('F5', 1), ('E5', 1)], [('D5', 4), ('-', 2)],
    [('B4', 2), ('E5', 2), ('D5', 1), ('C5', 1)], [('B4', 3), ('C5', 1), ('D5', 2)],
    [('C5', 2), ('B4', 2), ('A4', 2)], [('A4', 4), ('-', 2)],
    [('A4', 2), ('C5', 2), ('E5', 2)], [('A5', 3), ('G#5', 1), ('A5', 2)],
    [('F5', 2), ('E5', 2), ('D5', 2)], [('A5', 4), ('F5', 2)],
    [('E5', 2), ('D5', 2), ('C5', 1), ('B4', 1)], [('G#4', 2), ('B4', 2), ('E5', 2)],
    [('A4', 6)], [('-', 2), ('E5', 2), ('G#4', 2)],
    [('G5', 2), ('E5', 2), ('C5', 2)], [('E5', 3), ('D5', 1), ('C5', 2)],
    [('D5', 2), ('F5', 2), ('B4', 2)], [('D5', 4), ('-', 2)],
    [('F5', 2), ('D5', 2), ('B4', 1), ('G5', 1)], [('F5', 3), ('E5', 1), ('D5', 2)],
    [('E5', 2), ('C5', 2), ('G5', 2)], [('E5', 4), ('-', 2)],
    [('A5', 2), ('F5', 2), ('C5', 2)], [('A5', 3), ('G#5', 1), ('F5', 2)],
    [('E5', 2), ('C5', 2), ('A4', 2)], [('C5', 3), ('D5', 1), ('E5', 2)],
    [('D5', 2), ('B4', 2), ('G#4', 2)], [('B4', 3), ('C5', 1), ('D5', 2)],
    [('C5', 2), ('B4', 2), ('A4', 2)], [('A4', 6)],
]
BPM_V = 138


def vals():
    corchea = 60 / BPM_V / 2
    compases = len(PROG_V); vueltas = 2
    largo = int(SR * corchea * 6 * compases * vueltas) + SR * 2
    guit = np.zeros(largo); bajo = np.zeros(largo); mel = np.zeros(largo); izq = np.zeros(largo)

    def poner(dest, señal, t0, vol=1.0):
        i = int(t0 * SR); j = min(len(dest), i + len(señal)); dest[i:j] += señal[: j - i] * vol

    cache = {}
    def c(f, d, br, am):
        k = (round(f, 2), round(d, 2), br, am)
        if k not in cache: cache[k] = cuerda(f, d, br, am)
        return cache[k]

    for v in range(vueltas):
        for k, ac in enumerate(PROG_V):
            t0 = (v * compases + k) * corchea * 6
            notas = ACORDES[ac]
            # bajo en el 1 (alterna fundamental y quinta), acordes del acordeón y rasguido en el 2 y el 3
            poner(bajo, c(hz(notas[0] if k % 2 == 0 else notas[1]), 1.0, 0.3, 0.9975), t0, 0.9)
            for p in (2, 4):
                for nt in notas[2:5]: poner(izq, acordeon(hz(nt), corchea * 1.1, 0.3, musette=False), t0 + p * corchea)
                for m, nt in enumerate(notas[1:]): poner(guit, c(hz(nt), 0.6, 0.5, 0.996), t0 + p * corchea + m * 0.01, 0.22)
            tt = t0
            for nota, dur in MEL_V[k]:
                d = dur * corchea
                if nota != '-' and not (v == 0 and k < 2 and False):
                    poner(mel, acordeon(hz(nota), d * 0.93, 1.0), tt)
                    if v == 1 or k >= 16:  # la segunda parte y la segunda vuelta, a dúo
                        poner(mel, acordeon(hz(tercera_abajo(nota)), d * 0.93, 0.62), tt)
                tt += d
    lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
    mezcla = lp(guit, 3800) * 0.45 + lp(bajo, 900) * 0.6 + mel * 0.85 + izq * 0.55
    mezcla = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), lp(mezcla, 9000))
    mezcla = reverb(mezcla, mezcla=0.2)
    fin = int(SR * corchea * 6 * compases * vueltas)
    cola = mezcla[fin:fin + SR]; mezcla = mezcla[:fin].copy(); mezcla[: len(cola)] += cola
    mezcla /= np.abs(mezcla).max() + 1e-9
    return (mezcla * 0.89).astype(np.float32)


def guardar(x, ruta):
    tmp = ruta.with_suffix('.raw')
    tmp.write_bytes(x.tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', str(tmp),
                    '-af', 'loudnorm=I=-20:TP=-2', '-ar', '44100', '-b:a', '96k', str(ruta)], check=True)
    tmp.unlink()


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'sitio_truco/audio/musica')
    out.mkdir(parents=True, exist_ok=True)
    guardar(vals(), out / 'lobby.mp3'); print('ok lobby')
    for modo in ('mesa', 'final'):
        guardar(pista(modo), out / f'{modo}.mp3')
        print('ok', modo)
