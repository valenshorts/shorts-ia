"""Shorts verticales de verdad (1080x1920) de un partido mano a mano (22/12). Una mano entera por short.

  PARTIDO=opus1 R6=<renders verticales> python3 short_duelo.py <voces> <largo.mp4> <carpeta_salida> [mano,mano]
  HOJA=1 deja un cuadro por segundo y medio de cada short en <carpeta_salida>/control/

Los shorts y su gancho salen de shorts_<partido>.json: {"5": {"gancho": ["VALE CUATRO", "CON EL ANCHO DE BASTO"],
"cierre": "¿VOS QUERÍAS?"}}. El audio sale del video largo ya mezclado (mismos tiempos).
"""
import json, os, subprocess, sys

VOCES, LARGO, SALIDA = sys.argv[1:4]
SOLO_MANOS = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
os.environ["VERT"] = "1"
sys.argv = [sys.argv[0], VOCES, os.path.join(SALIDA, "x.mp4")]
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import montaje_duelo as M
from PIL import Image, ImageDraw, ImageFilter

CFG = json.load(open(os.path.join(AQUI, f"shorts_{os.environ.get('PARTIDO', 'opus1')}.json")))
D_FIN, D_GANCHO = 1.8, 2.6


def limites(n):
    """Desde que terminó el reparto (en vertical no está renderizado) hasta el último segmento de la mano."""
    seg = [s for s in M.SEGS if s.get("mano_n") == n and s["tipo"] not in ("reparto", "cierre") and s.get("plano") != "mesa"]
    return seg[0]["t0"], seg[-1]["t1"]


def centrado(d, y, txt, tam, col, borde=5, ancho=780):
    f = M.fuente("silkb", tam)
    while d.textlength(txt, font=f) > ancho:
        tam -= 2
        f = M.fuente("silkb", tam)
    M.texto_borde(d, (M.CX - d.textlength(txt, font=f) / 2, y), txt, f, col, borde=borde)


def cuadro(n, nf, desde, hasta):
    t = nf / M.FPS
    M.FUERA_ZONA.clear()
    im = M.cuadro(nf).convert("RGBA")
    rel = t - desde
    if rel < D_GANCHO:      # el gancho, sobre la mesa vacía y sin tapar caras ni cartas
        a = M.ease((rel + 0.1) / 0.2) * (1 - M.ease((rel - D_GANCHO + 0.25) / 0.25))
        capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        l1, l2 = CFG[str(n)]["gancho"]
        centrado(d, 800, l1, 72, (255, 236, 140, 255), 7)
        centrado(d, 895, l2, 44, (255, 255, 255, 255))
        im.alpha_composite(M.con_alfa(capa, a))
    assert not M.FUERA_ZONA, f"mano {n}, t={t:.2f}: texto fuera de la zona segura: {M.FUERA_ZONA[:3]}"
    return im.convert("RGB")


def final(n, u, base):
    M.FUERA_ZONA.clear()
    im = base.copy()
    d = ImageDraw.Draw(im)
    centrado(d, 640, CFG[str(n)]["cierre"], 72, (255, 236, 140, 255), 7)
    if u > 0.25:
        centrado(d, 850, "PARTIDO COMPLETO", 50, (255, 255, 255, 255))
        centrado(d, 930, "EN YOUTUBE", 50, (255, 255, 255, 255))
        centrado(d, 1030, "PROYECTO TRUCO", 40, M.COL["gpt"] + (255,))
    assert not M.FUERA_ZONA, M.FUERA_ZONA[:3]
    return im.convert("RGB")


def hacer(n):
    desde, hasta = limites(n)
    M.validar_vertical(desde, hasta)
    a, b = round(desde * M.FPS), round(hasta * M.FPS)
    ult = M.cuadro(b - 1)
    base = Image.blend(ult.filter(ImageFilter.GaussianBlur(16)), Image.new("RGB", ult.size, (8, 8, 12)), 0.6).convert("RGBA")
    nfin = int(D_FIN * M.FPS)
    if os.environ.get("HOJA"):
        os.makedirs(f"{SALIDA}/control", exist_ok=True)
        for nf in range(a + 30, b, int(1.5 * M.FPS)):
            cuadro(n, nf, desde, hasta).resize((360, 640)).save(f"{SALIDA}/control/m{n:02d}_{nf:06d}.jpg", quality=85)
        final(n, 1, base).resize((360, 640)).save(f"{SALIDA}/control/m{n:02d}_{b + 90:06d}.jpg", quality=85)
        return
    out, dur = f"{SALIDA}/m{n}.mp4", (b - a) / M.FPS
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M.W}x{M.H}",
                           "-r", str(M.FPS), "-i", "-", "-ss", f"{desde:.4f}", "-t", f"{dur:.4f}", "-i", LARGO,
                           "-map", "0:v", "-map", "1:a", "-af", f"afade=t=in:d=0.08,afade=t=out:st={dur - 0.25:.3f}:d=0.25,"
                           f"apad=pad_dur={D_FIN}", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out],
                          stdin=subprocess.PIPE)
    for nf in range(a, b):
        ff.stdin.write(cuadro(n, nf, desde, hasta).tobytes())
    for j in range(nfin):
        ff.stdin.write(final(n, j / M.FPS, base).tobytes())
    ff.stdin.close()
    assert ff.wait() == 0, f"ffmpeg falló en la mano {n}"
    print("OK", out, f"{dur + D_FIN:.1f} s", flush=True)


if __name__ == "__main__":
    os.makedirs(SALIDA, exist_ok=True)
    for k in CFG:
        if not SOLO_MANOS or k in SOLO_MANOS:
            hacer(int(k))
