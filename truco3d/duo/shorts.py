"""Shorts verticales de verdad (1080x1920) de un partido mano a mano del motor nuevo (26/12): otro render, con cámaras propias
(mesa.CAMS_V), y la misma interfaz del pica pica de a 6 en vertical. Una mano entera por short, sin el reparto.

  PARTIDO=sonnet1 VERT=1 RETRATOS=demo/truco/sonnet1/retratos python3 shorts.py <voces> <carpeta> probar
  ... fondos i/n | actores i/n | cuadros 12.5,80 | hoja <id> | montar <id> [largo.mp4]
Los tramos, ganchos y cierres están en shorts_<PARTIDO>.json. El sonido sale del largo ya mezclado (mismos tiempos).
"""
import json, math, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); os.environ["VERT"] = "1"
VOCES, SAL, MODO = sys.argv[1:4]; ARG = sys.argv[4:]
sys.argv = ["shorts.py", VOCES, SAL, "nada"]
import partido as X
from PIL import Image, ImageDraw, ImageFilter
M, FPS = X.M, X.FPS
D_GANCHO, D_FIN = 2.6, 1.8


def cargar():
    b = sorted({s["t0"] for s in M.SEGS} | {s["t1"] for s in M.SEGS}); cerca = lambda x: min(b, key=lambda y: abs(y - x)); out = {}
    for c in json.load(open(os.path.join(AQUI, f"shorts_{os.environ.get('PARTIDO', 'sonnet1')}.json"), encoding="utf-8")):
        assert abs(cerca(c["de"]) - c["de"]) < 0.02 and abs(cerca(c["a"]) - c["a"]) < 0.02, f"{c['id']}: el tramo no empieza y termina en una toma"
        c["de"], c["a"] = cerca(c["de"]), cerca(c["a"]); out[c["id"]] = c
    return out


CORTOS = cargar()


def cuadros_3d():
    return sorted({f for c in CORTOS.values() for f in range(int(c["de"] * FPS), min(int(c["a"] * FPS) + 1, int(X.TOTAL * FPS)))})


def centrado(d, cx, y, txt, tam, col, borde, ancho):
    f = M.fuente("silkb", tam)
    while d.textlength(txt, font=f) > ancho: tam -= 2; f = M.fuente("silkb", tam)
    M.texto_borde(d, (cx - d.textlength(txt, font=f) / 2, y), txt, f, col, borde=borde); return tam


def cuadro(c, nf):
    t = nf / M.FPS; rel = t - c["de"]; M.FUERA_ZONA.clear(); im = X.cuadro(nf).convert("RGBA")
    if rel < D_GANCHO:          # el gancho, arriba, entre la libreta y las cartas jugadas: no tapa la cara
        a = M.ease((rel + 0.12) / 0.2) * (1 - M.ease((rel - D_GANCHO + 0.25) / 0.25)); capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa); y = 262
        for l in c["gancho"]: y += int(centrado(d, 536, y, l, 58, (255, 236, 140, 255), 6, 520) * 1.12)
        im.alpha_composite(M.con_alfa(capa, a))
    assert not M.FUERA_ZONA, f"{c['id']}, t={t:.2f}: texto fuera de la zona segura: {M.FUERA_ZONA[:3]}"
    return im.convert("RGB")


def renglones(txt, tam, ancho):
    f = M.fuente("silkb", tam); d = ImageDraw.Draw(Image.new("RGB", (4, 4))); return [" ".join(l) for l in M.lineas_texto(d, txt.split(), f, ancho)]


def final(c, u, base):
    M.FUERA_ZONA.clear(); im = base.copy(); d = ImageDraw.Draw(im); y = 640
    for l in renglones(c["cierre"], 72, 780): centrado(d, M.CX, y, l, 72, (255, 236, 140, 255), 7, 780); y += 84
    if u > 0.25:
        y = max(y + 60, 850)
        centrado(d, M.CX, y, "PARTIDO COMPLETO", 50, (255, 255, 255, 255), 5, 780); centrado(d, M.CX, y + 74, "EN YOUTUBE", 50, (255, 255, 255, 255), 5, 780); centrado(d, M.CX, y + 170, "PROYECTO TRUCO", 40, M.COL["gpt"] + (255,), 5, 780)
    assert not M.FUERA_ZONA, M.FUERA_ZONA[:3]
    return im.convert("RGB")


def cierre_de(c):
    u = X.cuadro(round(c["a"] * M.FPS) - 1).convert("RGB"); return Image.blend(u.filter(ImageFilter.GaussianBlur(16)), Image.new("RGB", u.size, (8, 8, 12)), 0.6).convert("RGBA")


def main():
    i, n = (int(x) for x in ARG[0].split("/")) if ARG and "/" in ARG[0] else (0, 1)
    for c in CORTOS.values(): M.validar_vertical(c["de"], c["a"])
    usados = sorted({(x[2], x[1]) for f in cuadros_3d() for x in [X.toma(f / FPS)[1]]} | {(X.toma(p["t"])[1][2], p["quien"]) for c in CORTOS.values() for p in [c.get("portada")] if p}); fr = cuadros_3d()          # con los fondos de las portadas
    if MODO == "probar":
        for c in CORTOS.values(): print(c["id"], f"{c['a'] - c['de'] + D_FIN:.1f} s")
        print(len(fr), "cuadros;", len(usados), "fondos:", usados)
    elif MODO == "fondos":
        import mesa
        os.makedirs(f"{SAL}/f", exist_ok=True)
        for h, c in usados[i::n]: E = X.crear_escena(0, h, True, float(os.environ.get("DETALLE", 1))); X.CAM_FIJA = c; E.poner(0.5); mesa.camara(c); E.render(f"{SAL}/f/fondo_{h}_{c}.png"); print("fondo", h, c, flush=True)
    elif MODO in ("actores", "algunos"):
        import mesa
        os.makedirs(f"{SAL}/a", exist_ok=True); E = None; t0 = time.time()
        fr = [int(float(x) * FPS) for x in ARG[0].split(",")] if MODO == "algunos" else [f for j, f in enumerate(fr) if (j // 58) % n == i]          # de a bloques, así los primeros planos (que tardan más) se reparten parejo
        for f in fr:
            r = f"{SAL}/a/a{f:05d}.png"; t = f / FPS; _, (_, cam, hora) = X.toma(t); q = X.mano_en(t)
            if os.path.exists(r) and MODO == "actores": continue
            if E is None or (E.n, E.hora) != (q, hora): E = X.crear_escena(q, hora, False)
            E.poner(t); mesa.camara(cam); E.render(r)
        print(f"{len(fr)} cuadros en {time.time() - t0:.0f} s", flush=True)
    elif MODO == "cuadros":
        os.makedirs(f"{SAL}/control", exist_ok=True)
        for x in ARG[0].split(","):
            t = float(x); c = next(c for c in CORTOS.values() if c["de"] <= t <= c["a"]); cuadro(c, int(round(t * M.FPS))).save(f"{SAL}/control/v{t:07.2f}.jpg", quality=90)
            if t >= c["a"] - 0.05: final(c, 1, cierre_de(c)).save(f"{SAL}/control/v{t:07.2f}fin.jpg", quality=90)
    elif MODO == "montar":
        c = CORTOS[ARG[0]]; a, b = round(c["de"] * M.FPS), round(c["a"] * M.FPS); dur = (b - a) / M.FPS; sale = f"{SAL}/{c['id']}.mp4"
        son = ["-ss", f"{c['de']:.4f}", "-t", f"{dur:.4f}", "-i", ARG[1], "-map", "0:v", "-map", "1:a", "-af", f"afade=t=in:d=0.08,afade=t=out:st={dur - 0.25:.3f}:d=0.25,apad=pad_dur={D_FIN}", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"] if len(ARG) > 1 else []
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M.W}x{M.H}", "-r", str(M.FPS), "-i", "-", *son, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sale], stdin=subprocess.PIPE)
        for nf in range(a, b): ff.stdin.write(cuadro(c, nf).tobytes())
        base = cierre_de(c)
        for j in range(int(D_FIN * M.FPS)): ff.stdin.write(final(c, j / M.FPS, base).tobytes())
        ff.stdin.close(); assert ff.wait() == 0; print("OK", sale, f"{dur + D_FIN:.1f} s")


if __name__ == "__main__": main()
