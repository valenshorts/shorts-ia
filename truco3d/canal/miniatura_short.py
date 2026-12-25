#!/usr/bin/env python3
"""Miniaturas verticales de los Shorts de truco (Valentín, 25/12: TODOS los Shorts llevan).
Uso: python3 truco3d/canal/miniatura_short.py OPUS1-M5 [...]  →  truco3d/canal/miniaturas/<id>.jpg (MIRARLA y subirla)
Segundo y texto en miniaturas/textos.json: lo que va entre *asteriscos* sale amarillo; "patio2" = partido de a dos
(tapa el anotador y la carta). Elegir un segundo con la cara de cerca. Al subir el jpg, subir.py la pone en YouTube e
instagram.py la usa de portada del Reel. En TikTok la API solo deja elegir un cuadro del video."""
import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

C = Path(__file__).resolve().parent
AMARILLO, BLANCO, TINTA, BASE = (255, 210, 46), (255, 255, 255), (12, 12, 24), 1650


def tapar(im, caja, desde):
    """Tapa una caja repitiendo la columna x=desde (el fondo del patio de truco es de franjas horizontales)."""
    x0, y0, x1, y1 = caja
    col = im.crop((desde, y0, desde + 25, y1)).filter(ImageFilter.MedianFilter(15)).crop((12, 0, 13, y1 - y0))
    im.paste(col.resize((x1 - x0, y1 - y0)), (x0, y0))


def fondo(im, patio2=False):
    if patio2:
        tapar(im, (40, 215, 275, 520), 10)
        tapar(im, (830, 230, 1030, 480), 1040)
    out = Image.new("RGB", (1080, 1920), (22, 18, 34))
    out.paste(im.crop((130, 60, 950, 1062)).resize((1080, 1320), Image.LANCZOS), (0, 0))
    osc = Image.new("L", (1, 1920), 0)
    for y in range(1920):
        osc.putpixel((0, y), int(max(0, min(1, (y - 980) / 330)) * 255))
    return Image.composite(Image.new("RGB", out.size, (22, 18, 34)), out, osc.resize(out.size))


def letra(tam):
    f = ImageFont.truetype(str(C.parents[1] / "fonts" / "Montserrat.ttf"), tam)
    f.set_variation_by_axes([900])
    return f


def escribir(im, texto):
    d = ImageDraw.Draw(im)
    lineas = [l for l in texto.split("\n") if l.strip()]
    y = BASE
    for l in reversed(lineas):
        limpio = l.replace("*", "")
        tam = 230 if len(lineas) < 3 else 185
        while d.textlength(limpio, font=letra(tam)) > 960:
            tam -= 4
        f = letra(tam)
        x = 540 - d.textlength(limpio, font=f) / 2
        partes, xs = l.split("*"), []
        for n, p in enumerate(partes):
            xs.append((p, x, AMARILLO if n % 2 else BLANCO)); x += d.textlength(p, font=f)
        borde = max(10, tam // 11)
        for p, px, _ in xs:  # primero todos los bordes, después el relleno: así un borde no pisa la letra de al lado
            d.text((px, y + borde * 0.6), p, font=f, fill=TINTA, anchor="ls", stroke_width=borde, stroke_fill=TINTA)
        for p, px, col in xs:
            d.text((px, y), p, font=f, fill=col, anchor="ls")
        alto = -d.textbbox((0, 0), limpio, font=f, anchor="ls")[1]
        y -= alto + 48
    return im


if __name__ == "__main__":
    textos = json.loads((C / "miniaturas" / "textos.json").read_text(encoding="utf-8"))
    for k in sys.argv[1:]:
        d = textos[k]
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "c.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(d["t"]), "-i", str(C / "videos" / f"{k}.mp4"),
                            "-frames:v", "1", str(f)], check=True)
            im = Image.open(f).convert("RGB").resize((1080, 1920), Image.LANCZOS)
        escribir(fondo(im, d.get("patio2")), d["texto"]).save(C / "miniaturas" / f"{k}.jpg", quality=92)
        print(C / "miniaturas" / f"{k}.jpg")
