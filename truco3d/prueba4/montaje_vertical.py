"""Shorts verticales (1080x1920) sacados del partido de a 4 estilo Santi (19/12, pedido de Valentín).

Usa el mismo montaje 16:9 (montaje_santi5.py) cuadro por cuadro, sin sus subtítulos, y lo arma en vertical:
  - fondo: el mismo cuadro, desenfocado y oscuro
  - arriba (debajo de las pestañas, y >= 230): el gancho en dos líneas
  - al medio: el cuadro 16:9 entero (1080x608), con anotador, paneles y cartas
  - abajo (y <= 1500, antes del texto de la app): los subtítulos grandes al ritmo de la voz, con quién habla
  - el crédito de las cartas siempre visible, chiquito, debajo del cuadro
El audio sale del video largo ya mezclado (mismo tiempo), con fundidos de entrada y salida.

  PARTIDO=p9_partido.json GUION=lineas_p9 CARPETA_VOCES=prueba9_partido R6=/tmp/r9 MESA=6 \
  python3 montaje_vertical.py <voces> <video_largo.mp4> <desde> <hasta> "<gancho>" <salida.mp4>
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter

VOCES, LARGO, DESDE, HASTA, GANCHO, SALIDA = sys.argv[1:7]
DESDE, HASTA = float(DESDE), float(HASTA)
sys.argv = [sys.argv[0], VOCES, SALIDA]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montaje_santi5 as M

VW, VH = 1080, 1920
FY = 400                       # arriba del cuadro 16:9
FH = round(VW * M.H / M.W)     # 608
CREDITO = "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"

# el cuadro 16:9 va sin subtítulos: acá se escriben grandes, abajo
_subt_original = M.subt
M.subt = lambda *a, **k: None
assert DESDE >= 0 and HASTA <= M.TOTAL + 0.01, (DESDE, HASTA, M.TOTAL)

def lineas(d, txt, f, ancho):
    out, cur = [], []
    for p in txt.split():
        if cur and d.textlength(" ".join(cur + [p]), font=f) > ancho:
            out.append(cur); cur = []
        cur.append(p)
    if cur:
        out.append(cur)
    return out

def gancho(im):
    d = ImageDraw.Draw(im)
    for tam in range(68, 30, -2):
        f = M.fuente("silkb", tam)
        ls = lineas(d, GANCHO.upper(), f, 1000)
        if len(ls) <= 2:
            break
    paso = int(tam * 1.25)
    y0 = 300 - paso * len(ls) // 2 + 10
    for j, ln in enumerate(ls):
        tx = " ".join(ln)
        x = VW / 2 - d.textlength(tx, font=f) / 2
        M.texto_borde(d, (x, y0 + j * paso), tx, f, (255, 236, 140, 255), borde=5)

def subtitulos(im, t):
    s = M.seg_en(t)
    if s["tipo"] not in ("linea", "narra") or not s.get("texto"):
        return
    q = s["quien"]
    texto = f"({s['texto']})" if s.get("piensa") else s["texto"]
    canto = s.get("canto") and not s.get("respuesta")
    pal = texto.split()
    d = ImageDraw.Draw(im)
    f = M.fuente("vt", 88 if canto else 74)
    idx, k0 = [], 0
    for ln in lineas(d, texto, f, 980):
        idx.append((k0, ln)); k0 += len(ln)
    vis = M.palabras_vistas(s, t, len(pal))
    act = max(0, vis - 1)
    li = next((j for j, (k0, ln) in enumerate(idx) if k0 <= act < k0 + len(ln)), len(idx) - 1)
    ini = min(max(0, li - li % 3), max(0, len(idx) - 3))
    mostrar = idx[ini:ini + 3]
    paso = int(f.size * 0.95)
    a = M.ease((t - s["t0"]) / 0.12)
    y0 = 1150
    if s["tipo"] == "linea" and q != "narrador":
        verbo = M.habla_de(s, t) or ("PIENSA" if s.get("piensa") else "HABLA")
        fl = M.fuente("silkb", 30)
        lab1, lab2 = M.APODO[q], f" - {verbo}"
        if s.get("a") and not s.get("piensa"):
            ap = M.APODO[s["a"]]
            lab2 = " LE HABLA " + ("AL " + ap[3:] if ap.startswith("EL ") else "A " + ap)
        tw = d.textlength(lab1 + lab2, font=fl)
        xl = VW / 2 - tw / 2
        M.texto_borde(d, (xl, y0 - 52), lab1, fl, M.COL[q] + (int(255 * a),), borde=3)
        M.texto_borde(d, (xl + d.textlength(lab1, font=fl), y0 - 52), lab2, fl, (255, 255, 255, int(255 * a)), borde=3)
    for j, (k0, ln) in enumerate(mostrar):
        n = max(0, min(len(ln), vis - k0))
        if n <= 0:
            continue
        x = VW / 2 - d.textlength(" ".join(ln), font=f) / 2
        M.texto_borde(d, (x, y0 + j * paso), " ".join(ln[:n]), f, (255, 255, 255, int(255 * a)), borde=5)

def vertical(nf):
    t = nf / M.FPS
    c = M.cuadro(nf)                                     # 1920x1080 RGB, sin subtítulos
    chico = c.resize((96, 54), Image.BILINEAR)
    fondo = chico.crop((48 - 15, 0, 48 + 15, 54)).resize((VW, VH), Image.BILINEAR).filter(ImageFilter.GaussianBlur(30))
    fondo = Image.blend(fondo, Image.new("RGB", (VW, VH), (0, 0, 0)), 0.55).convert("RGBA")
    fondo.paste(c.resize((VW, FH), Image.LANCZOS), (0, FY))
    d = ImageDraw.Draw(fondo)
    d.rectangle((0, FY - 3, VW, FY - 1), fill=(255, 236, 140, 120))
    d.rectangle((0, FY + FH + 1, VW, FY + FH + 3), fill=(255, 236, 140, 120))
    fc = M.fuente("silk", 18)
    d.text((VW / 2 - d.textlength(CREDITO, font=fc) / 2, FY + FH + 14), CREDITO, font=fc, fill=(200, 200, 200, 255))
    gancho(fondo)
    subtitulos(fondo, t)
    tl, tr = t - DESDE, HASTA - t
    if tl < 0.25:
        fondo.alpha_composite(Image.new("RGBA", fondo.size, (0, 0, 0, int(255 * (1 - tl / 0.25)))))
    if tr < 0.4:
        fondo.alpha_composite(Image.new("RGBA", fondo.size, (0, 0, 0, int(255 * min(1, 1 - tr / 0.4)))))
    return fondo.convert("RGB")

if __name__ == "__main__":
    M.preparar_giros()
    if os.environ.get("SOLO"):
        for x in os.environ["SOLO"].split(","):
            vertical(int(float(x) * M.FPS)).save(f"{SALIDA}.{float(x):07.2f}.jpg", quality=88)
        sys.exit()
    dur = HASTA - DESDE
    wav = SALIDA + ".wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(DESDE), "-t", str(dur), "-i", LARGO, "-vn",
                    "-af", f"afade=t=in:d=0.25,afade=t=out:st={dur - 0.4:.3f}:d=0.4", "-ar", "48000", wav], check=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{VW}x{VH}", "-r", str(M.FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                           "-shortest", SALIDA], stdin=subprocess.PIPE)
    for nf in range(round(DESDE * M.FPS), round(HASTA * M.FPS)):
        ff.stdin.write(vertical(nf).tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav)
    print("OK", SALIDA, f"{dur:.1f} s")
