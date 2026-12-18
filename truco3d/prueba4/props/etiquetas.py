"""Etiquetas propias para la mesa (18/12). Marcas inventadas: no se copian logos reales.
  python3 etiquetas.py   -> fernet_et.png, fernet_cuello.png, cola_et.png, puchos_*.png, termo.png"""
import os
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__))
FB = "/usr/share/fonts/truetype/google-fonts/ofl"
MK = "/home/claude/shorts-ia/truco3d/marcas"
def f(n, s):
    rutas = {"anton": f"{FB}/anton/Anton-Regular.ttf", "black": f"{FB}/archivoblack/ArchivoBlack-Regular.ttf",
             "mont": f"{FB}/montserrat/Montserrat[wght].ttf", "cinzel": f"{MK}/Cinzel.ttf",
             "play": f"{MK}/PlayfairDisplay.ttf", "script": f"{MK}/Yellowtail.ttf"}
    return ImageFont.truetype(rutas[n], s)
def centro(d, y, t, fo, fill, W):
    w = d.textlength(t, font=fo); d.text(((W - w) / 2, y), t, font=fo, fill=fill)

# fernet: etiqueta crema con espadas cruzadas (marca inventada "EL ANCHO"), dos frentes (u .25 y .75)
W, H = 2048, 760
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for cx in (W // 4, 3 * W // 4):
    x0 = cx - 300
    e = Image.new("RGBA", (600, 720), (238, 228, 200, 255)); d = ImageDraw.Draw(e)
    d.rectangle((10, 10, 589, 709), outline=(30, 26, 22), width=8); d.rectangle((26, 26, 573, 693), outline=(150, 30, 26), width=3)
    centro(d, 50, "AMARGO ARGENTINO", f("cinzel", 40), (30, 26, 22), 600)
    # dos espadas cruzadas y un sol
    d.ellipse((240, 150, 360, 270), outline=(160, 110, 30), width=8)
    for s in (-1, 1):
        d.line((300 - s * 150, 380, 300 + s * 120, 150), fill=(40, 40, 44), width=14)
        d.line((300 - s * 175, 345, 300 - s * 110, 400), fill=(120, 30, 24), width=16)
    centro(d, 420, "FERNET", f("play", 150), (25, 22, 20), 600)
    centro(d, 590, "EL ANCHO", f("anton", 80), (165, 28, 24), 600)
    im.paste(e, (x0, 20))
im.save(f"{AQ}/fernet_et.png")
c = Image.new("RGB", (512, 64), (165, 28, 24)); d = ImageDraw.Draw(c)
for x in range(0, 512, 128): d.text((x + 14, 8), "ANCHO", font=f("anton", 44), fill=(238, 228, 200))
c.save(f"{AQ}/fernet_cuello.png")

# cola: banda roja con letras blancas "COLA" en bloque y franja negra (sin olas ni letra cursiva)
W, H = 2048, 300
c = Image.new("RGB", (W, H), (196, 18, 24)); d = ImageDraw.Draw(c)
d.rectangle((0, 225, W, 260), fill=(20, 18, 18))
for cx in (W // 4, 3 * W // 4):
    centro(d, 20, "COLA", f("black", 140), (255, 255, 255), 2 * cx) if False else None
    t = "COLA"; fo = f("black", 140); w = d.textlength(t, font=fo); d.text((cx - w / 2, 18), t, font=fo, fill=(255, 255, 255))
    t = "SABOR ORIGINAL · 2,25 L"; fo = f("mont", 30); w = d.textlength(t, font=fo); d.text((cx - w / 2, 232), t, font=fo, fill=(255, 255, 255))
c.save(f"{AQ}/cola_et.png")

# paquete de cigarrillos inventado "PAMPA": frente, dorso y costados
def cara(w, h, frente=True):
    e = Image.new("RGB", (w, h), (246, 244, 238)); d = ImageDraw.Draw(e)
    d.rectangle((0, 0, w, int(h * 0.36)), fill=(26, 52, 110))
    d.polygon([(0, int(h * 0.36)), (w, int(h * 0.36)), (w, int(h * 0.44)), (0, int(h * 0.44))], fill=(214, 170, 60))
    d.ellipse((w * 0.36, h * 0.1, w * 0.64, h * 0.1 + w * 0.28), fill=(240, 200, 80))
    fo = f("anton", int(w * 0.26)); t = "PAMPA"; tw = d.textlength(t, font=fo)
    d.text(((w - tw) / 2, h * 0.5), t, font=fo, fill=(26, 52, 110))
    fo = f("mont", int(w * 0.07)); t = "20 CIGARRILLOS"; tw = d.textlength(t, font=fo)
    d.text(((w - tw) / 2, h * 0.82), t, font=fo, fill=(60, 60, 60))
    return e
cara(400, 620).save(f"{AQ}/puchos_frente.png")
Image.new("RGB", (64, 64), (246, 244, 238)).save(f"{AQ}/puchos_lado.png")
print("ok")
