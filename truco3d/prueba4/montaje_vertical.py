"""Shorts verticales de verdad (1080x1920) del partido de a 4 estilo Santi (19/12, pedido de Valentín).

Valentín no quería un recuadro horizontal con texto: "quiero que se vea todo vertical, se vean todas las cartas, se
vean los puntos, se vea todo". Así que el montaje es el mismo (montaje_santi5.py) en modo VERT: renders verticales
de la mesa (render_partido.py VERT=1, cámaras VERT/VERT2 de escena4.py), el anotador y las cartas jugadas arriba,
los subtítulos y las cartas de cada uno abajo. El audio sale del video largo ya mezclado (mismo tiempo).

  PARTIDO=p9_partido.json GUION=lineas_p9 CARPETA_VOCES=prueba9_partido MESA=6 R6=/tmp/rv \
  python3 montaje_vertical.py <voces> <video_largo.mp4> <desde> <hasta> <salida.mp4> [cortes]
  cortes: "a-b,c-d" tramos (en segundos del largo) que se sacan, por ejemplo una línea que no va
  SOLO=t1,t2 deja cuadros sueltos en <salida>.<t>.jpg
"""
import os, sys, subprocess

VOCES, LARGO, DESDE, HASTA, SALIDA = sys.argv[1:6]
CORTES = [tuple(float(x) for x in c.split("-")) for c in (sys.argv[6].split(",") if len(sys.argv) > 6 else []) if c]
DESDE, HASTA = float(DESDE), float(HASTA)
os.environ["VERT"] = "1"
sys.argv = [sys.argv[0], VOCES, SALIDA]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
M = importlib.import_module(os.environ.get("MONTAJE", "montaje_santi5"))      # 25/12: MONTAJE=montaje6 para los partidos de a 6
from PIL import Image

assert (M.W, M.H) == (1080, 1920)
assert DESDE >= 0 and HASTA <= M.TOTAL + 0.01, (DESDE, HASTA, M.TOTAL)
for s in M.SEGS:          # sin el giro del reparto (no está renderizado en vertical): arranca con las cartas repartidas
    if s["tipo"] == "reparto" and M.con_giro(s["mano_n"]):
        assert not (s["t0"] <= DESDE < s["t1"] - 1e-6), ("arranca en medio de un reparto", s["t0"], s["t1"])

M.validar_vertical(DESDE, HASTA, CORTES)   # paneles que no se pisan, zona segura de Shorts, ningún texto cortado

def tramos():
    a = DESDE
    for c0, c1 in sorted(CORTES):
        yield a, c0
        a = c1
    yield a, HASTA

def vertical(nf, a, b):
    t = nf / M.FPS
    M.FUERA_ZONA.clear()
    im = M.cuadro(nf).convert("RGBA")
    # pedido 20/12: nada importante debajo de los botones de TikTok y Shorts, ni en los bordes que se recortan
    assert not M.FUERA_ZONA, f"t={t:.2f}: texto fuera de la zona segura de TikTok y Shorts: {M.FUERA_ZONA[:3]}"
    tl, tr = t - a, b - t
    if a == DESDE and tl < 0.25:
        im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * (1 - tl / 0.25)))))
    if b == HASTA and tr < 0.4:
        im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * min(1, 1 - tr / 0.4)))))
    return im.convert("RGB")

if __name__ == "__main__":
    if os.environ.get("SOLO"):
        for x in os.environ["SOLO"].split(","):
            vertical(int(float(x) * M.FPS), DESDE, HASTA).save(f"{SALIDA}.{float(x):07.2f}.jpg", quality=88)
        sys.exit()
    partes = list(tramos())
    wavs = []
    for j, (a, b) in enumerate(partes):
        w = f"{SALIDA}.{j}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(b - a), "-i", LARGO, "-vn",
                        "-ar", "48000", w], check=True)
        wavs.append(w)
    wav = SALIDA + ".wav"
    if len(wavs) == 1:
        os.rename(wavs[0], wav)
    else:       # entre tramos, un fundido cortito para que no haga clic
        ins = sum([["-i", w] for w in wavs], [])
        cad = "[0][1]acrossfade=d=0.04" + "".join(f"[x{i}];[x{i}][{i + 1}]acrossfade=d=0.04" for i in range(1, len(wavs) - 1))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", cad, wav], check=True)
        for w in wavs:
            os.remove(w)
    dur = sum(b - a for a, b in partes)
    w2 = SALIDA + ".f.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af",
                    f"afade=t=in:d=0.25,afade=t=out:st={dur - 0.4:.3f}:d=0.4", w2], check=True)
    os.replace(w2, wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           "1080x1920", "-r", str(M.FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                           "-shortest", SALIDA], stdin=subprocess.PIPE)
    for a, b in partes:
        for nf in range(round(a * M.FPS), round(b * M.FPS)):
            ff.stdin.write(vertical(nf, a, b).tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav)
    print("OK", SALIDA, f"{dur:.1f} s")
