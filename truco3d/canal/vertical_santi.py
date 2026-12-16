"""Shorts verticales sacados de un largo "estilo Santi" ya renderizado, SIN volver a renderizar (16/12).

Toma un tramo del largo 16:9 (una mano entera), lo pone al centro de un cuadro 1080x1920 con el mismo video
desenfocado de fondo, un gancho arriba y el nombre del canal abajo. Cero Blender, cero ElevenLabs.

Uso:
  python3 truco3d/canal/vertical_santi.py <largo.mp4> <desde_s> <dura_s> "<GANCHO arriba>" <salida.mp4>
Los tiempos de cada mano salen de truco3d/canal/tiempos_manos.py <partido>.
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
VH = 608                              # alto del 16:9 a 1080 de ancho
Y0 = (H - VH) // 2 - 40               # un poco arriba del centro (abajo va la UI de Shorts/Reels)
FUENTE = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"


def envolver(d, txt, f, ancho):
    lineas, cur = [], ""
    for p in txt.split():
        prueba = (cur + " " + p).strip()
        if d.textlength(prueba, font=f) <= ancho:
            cur = prueba
        else:
            lineas.append(cur)
            cur = p
    return lineas + [cur]


def capa(gancho, ruta):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tam = 74
    while True:
        f = ImageFont.truetype(FUENTE, tam)
        lin = envolver(d, gancho.upper(), f, W - 120)
        if len(lin) <= 3 or tam <= 52:
            break
        tam -= 4
    alto = tam * 1.18
    y = Y0 - 60 - alto * len(lin)
    for l in lin:
        w = d.textlength(l, font=f)
        d.text(((W - w) / 2, y), l, font=f, fill="white", stroke_width=6, stroke_fill=(20, 20, 20))
        y += alto
    fm = ImageFont.truetype(MONT, 40)
    fm.set_variation_by_name("ExtraBold")
    t = "PROYECTO TRUCO"
    d.text(((W - d.textlength(t, font=fm)) / 2, Y0 + VH + 70), t, font=fm, fill=(255, 214, 64),
           stroke_width=3, stroke_fill=(20, 20, 20))
    im.save(ruta)


def main():
    largo, desde, dura, gancho, salida = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, "capa.png")
        capa(gancho, png)
        fil = (f"[0:v]split=2[a][b];"
               f"[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=12:2,"
               f"eq=brightness=-0.12,scale={W}:{H}[fondo];"
               f"[b]scale={W}:{VH}[v];[fondo][v]overlay=0:{Y0}[c];[c][1:v]overlay=0:0,format=yuv420p[out]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{desde:.3f}", "-t", f"{dura:.3f}", "-i", largo,
                        "-i", png, "-filter_complex", fil, "-map", "[out]", "-map", "0:a",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-r", "24",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida], check=True)
    print("OK", salida)


if __name__ == "__main__":
    main()
