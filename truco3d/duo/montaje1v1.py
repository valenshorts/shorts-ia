"""Junta fondo + jugadores + subtítulos + sonido. python3 montaje1v1.py <plan.py> <fondos> <cuadros> <salida.mp4>
SOLO=100,500 ... guarda esos cuadros como PNG en vez de armar el video."""
import math, os, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from animar import FPS, leer_wav

AQUI = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(AQUI, "..", "prueba4", "fuentes"); SON = os.path.join(AQUI, "..", "sonidos"); W, H, SR = 1920, 1080, 48000
COL = {"claude": (242, 126, 70), "gpt": (226, 84, 116)}; NOM = {"claude": "OPUS 5.6", "gpt": "SONNET 5.6"}


def cargar(ruta):
    import types
    f = open(ruta, encoding="utf-8").read().replace("from escena1v1 import Tirada", "from collections import namedtuple\nTirada = lambda k, t0, c, l, slot=0, de=1: type('T', (), dict(k=k, t0=t0, carta=c, lugar=l, t1=t0 + .5, t2=t0 + 1.12))")
    m = types.ModuleType("plan"); m.__file__ = ruta; exec(compile(f, ruta, "exec"), m.__dict__); return m


_f = {}
def fuente(n, s):
    if (n, s) not in _f: _f[n, s] = ImageFont.truetype(os.path.join(FU, n), s)
    return _f[n, s]


def brillo(im):
    """Halo de lo que brilla (llama, luciérnagas, sol): se suma apenas, para no lavar cartas ni caras."""
    c = np.asarray(im.resize((W // 4, H // 4), Image.BILINEAR), float) / 255; l = c.max(2, keepdims=True); x = c * np.clip((l - 0.90) / 0.10, 0, 1)
    g = Image.fromarray((x * 255).astype(np.uint8)); a = sum(np.asarray(g.filter(ImageFilter.GaussianBlur(r)), float) * k for r, k in ((4, 0.30), (14, 0.35)))
    halo = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float); b = np.asarray(im, float)
    return Image.fromarray(np.clip(255 - (255 - b) * (1 - halo / 255), 0, 255).astype(np.uint8))


yy, xx = np.mgrid[0:H, 0:W]; VIN = (1 - 0.20 * np.clip(np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.55, 0, 1) ** 1.5)[..., None]


def subtitulo(im, k, txt, u):
    f = fuente("PixelNegrita.ttf", 46) if os.path.exists(os.path.join(FU, "PixelNegrita.ttf")) else ImageFont.load_default(46); d = ImageDraw.Draw(im, "RGBA"); pal = txt.split(); lin, act = [], ""
    for p in pal:
        if d.textlength((act + " " + p).strip(), f) > 1560: lin.append(act); act = p
        else: act = (act + " " + p).strip()
    lin.append(act); n = max(1, math.ceil(u * len(pal))); y = H - 74 - 60 * len(lin); c = 0
    for l in lin:
        x = (W - d.textlength(l, f)) / 2
        for p in l.split():
            c += 1; a = 255 if c <= n else 120
            d.text((x, y), p, font=f, fill=(*(COL[k] if c == n and u < 1 else (255, 255, 255)), a), stroke_width=5, stroke_fill=(20, 14, 10, 235)); x += d.textlength(p + " ", f)
        y += 60


def cuadro(pl, fd, cu, n, cache={}):
    t = n / FPS; i = max(j for j, x in enumerate(pl.TOMAS) if t >= x[0] - 1e-6); t0, cam, hora = pl.TOMAS[i][:3]; t1 = pl.TOMAS[i + 1][0] if i + 1 < len(pl.TOMAS) else pl.DUR
    def capa(hh):
        r = f"{fd}/fondo_{hh}_{cam}.png"
        if r not in cache: cache[r] = Image.open(r).convert("RGB").resize((W, H), Image.LANCZOS)
        return cache[r]
    a = Image.open(f"{cu}/a{n:05d}.png").convert("RGBA").resize((W, H), Image.LANCZOS); im = capa(hora).copy(); im.paste(a, (0, 0), a); im = brillo(im)
    u = (t - t0) / (t1 - t0); z = 1 + (0.035 if cam not in ("mesa", "alta") else 0.018) * (u * u * (3 - 2 * u)); cw, ch = W / z, H / z
    im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * 0.45, (W + cw) / 2, (H - ch) * 0.45 + ch)); im = Image.fromarray(np.clip(np.asarray(im, float) * VIN, 0, 255).astype(np.uint8))
    for v0, k, v, txt in pl.VOZ:
        dv = pl._dv[v]
        if v0 - 0.05 <= t < v0 + dv + 0.35: subtitulo(im, k, txt, min(1, (t - v0) / (dv * 0.92) + 0.02))
    d = ImageDraw.Draw(im, "RGBA")
    if t < 4.2 and cam == "general" and i == 0 or (hora != "dorada"):
        f = fuente("PixelNegrita.ttf", 34)
        for k, x in (("claude", 0.24), ("gpt", 0.80)):
            tx = NOM[k]; w = d.textlength(tx, f); X = W * x - w / 2; d.rounded_rectangle((X - 20, 40, X + w + 20, 96), 12, fill=(18, 14, 12, 190)); d.text((X, 48), tx, font=f, fill=COL[k])
    return im


def audio(pl, sal):
    N = int((pl.DUR + 0.02) * SR); m = np.zeros(N); rng = np.random.default_rng(5)
    def poner(x, t, g):
        i = int(t * SR); x = x[:max(0, N - i)]; m[i:i + len(x)] += x * g
    # campo: viento suave, pájaros a la tarde, grillos a la noche
    r = rng.normal(size=N); F = np.fft.rfft(r); fr = np.fft.rfftfreq(N, 1 / SR); v = np.fft.irfft(F * np.exp(-((np.log10(fr + 1) - 2.35) / 0.34) ** 2), N); v /= np.abs(v).max(); T = np.arange(N) / SR
    m += v * 0.050 * (0.7 + 0.3 * np.sin(2 * np.pi * T / 7.3) * np.sin(2 * np.pi * T / 4.1 + 1))
    noche = min([x[0] for x in pl.TOMAS if x[2] == "noche"], default=1e9); p, sr = leer_wav(f"{SON}/pajaro.wav"); p = np.interp(np.arange(0, len(p), sr / SR), np.arange(len(p)), p)
    for t in np.arange(0.6, min(pl.DUR, noche) - 1, 4.7): poner(p, t + rng.uniform(0, 1.6), 0.05 + 0.03 * rng.random())
    if noche < pl.DUR:
        g = np.sin(2 * np.pi * 4300 * T) * np.clip(np.sin(2 * np.pi * 26 * T), 0, 1) * (np.sin(2 * np.pi * 1.35 * T) > 0.1) * np.clip((T - noche + 0.4) / 1.2, 0, 1); k = np.ones(200) / 200; m += np.convolve(g, [1.0], "same") * 0.012
    for t0, k, v_, _ in pl.VOZ:
        x, sr = leer_wav(f"{pl.V}/{v_}.wav"); x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x) if sr != SR else x; r_ = np.sqrt((x[np.abs(x) > 0.02] ** 2).mean()); poner(x, t0, 0.125 / r_)
    for nom, ts, g in (("carta", [x.t2 - 0.03 for x in pl.TIRADAS], 0.55), ("roce", [x.t1 for x in pl.TIRADAS], 0.35), ("golpe", [g[1] for g in pl.GOLPES], 0.45)):
        x, sr = leer_wav(f"{SON}/{nom}.wav"); x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
        for t in ts: poner(x, t, g)
    m = np.tanh(m * 1.1) / 1.1; k = int(0.4 * SR); m[:k] *= np.linspace(0, 1, k); m[-k:] *= np.linspace(1, 0, k)
    with wave.open(sal, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32000).astype(np.int16).tobytes())


def main():
    pl = cargar(sys.argv[1]); fd, cu, sal = sys.argv[2:5]; pl._dv = {}
    for _, _, v, _ in pl.VOZ: x, sr = leer_wav(f"{pl.V}/{v}.wav"); pl._dv[v] = len(x) / sr
    if os.environ.get("SOLO"):
        os.makedirs("control", exist_ok=True)
        for n in map(int, os.environ["SOLO"].split(",")): cuadro(pl, fd, cu, n).save(f"control/c{n:05d}.png")
        return
    N = int(round(pl.DUR * FPS)); i, n = (int(x) for x in os.environ.get("PARTE", "0/1").split("/"))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", f"{sal}.p{i:02d}.mp4"], stdin=subprocess.PIPE)
    for q in range(i * N // n, (i + 1) * N // n): ff.stdin.write(cuadro(pl, fd, cu, q).tobytes())
    ff.stdin.close(); assert ff.wait() == 0


def unir(pl_ruta, sal, n):
    pl = cargar(pl_ruta); audio(pl, sal + ".wav"); open(sal + ".txt", "w").write("".join(f"file '{os.path.abspath(sal)}.p{i:02d}.mp4'\n" for i in range(n)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", sal + ".txt", "-i", sal + ".wav", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", sal], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "unir": unir(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else: main()
