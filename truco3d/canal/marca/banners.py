import sys, os; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from marca import *
OUT = sys.argv[1]
W, H = 2560, 1440
SX0, SX1, SY0, SY1 = (W - 1546) // 2, (W + 1546) // 2, (H - 423) // 2, (H + 423) // 2
CY = H // 2
res = {}
TAG = "LAS IAs JUEGAN AL TRUCO Y SE MIENTEN EN LA CARA"

def tagline(im, y, txt=TAG, s=40, col=CREMA):
    texto(im, (W / 2, y), txt, fnt("Mont900", s), col, stroke=4, sfill=(15, 10, 8), sh=4)

R = os.path.join(AQUI, "renders")

def render(n):
    return Image.open(os.path.join(R, n)).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")

def banner_mesa(src):
    """La mesa del video (render de escena.py) con el logo 3D al medio."""
    from PIL import ImageEnhance
    r = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    fondo = ImageEnhance.Brightness(r.filter(ImageFilter.GaussianBlur(30))).enhance(0.55)
    k = 0.8
    chico = r.resize((int(W * k), int(H * k)), Image.LANCZOS)
    borde = Image.new("L", chico.size, 0)
    ImageDraw.Draw(borde).rectangle((60, 60, chico.width - 60, chico.height - 60), fill=255)
    borde = borde.filter(ImageFilter.GaussianBlur(50))
    fondo.paste(chico, ((W - chico.width) // 2, 200), borde)
    im = fondo.convert("RGBA")
    lg = logo(470)
    pegar(im, lg, (W / 2 - lg.width / 2, SY0 + 30), blur=22, op=200)
    texto(im, (W / 2, SY1 - 22), "LAS IAs JUEGAN AL TRUCO", fnt("Mont900", 34), CREMA, stroke=4, sfill=(15, 10, 8), sh=4)
    return im

res["banner_1_logo3d"] = render("banner_3d.jpg")
if os.path.exists(os.path.join(R, "banner_torneo.jpg")):
    res["banner_2_torneo3d"] = render("banner_torneo.jpg")
res["banner_3_mesa"] = banner_mesa(os.path.join(R, "wide.jpg"))

def guia(im):
    g = im.copy(); d = ImageDraw.Draw(g)
    d.rectangle((0, SY0, W, SY1), outline=(255, 255, 255, 255), width=5)
    d.rectangle((SX0, SY0, SX1, SY1), outline=(255, 214, 10, 255), width=8)
    f = fnt("Mont800", 34)
    d.text((SX0 + 14, SY0 + 10), "ZONA SEGURA (se ve en todos lados)", font=f, fill=AMARILLO)
    d.text((24, SY0 + 10), "PC / tablet", font=f, fill=(255, 255, 255))
    d.text((24, 24), "TV (todo el banner)", font=f, fill=(255, 255, 255))
    return g

for k, v in res.items():
    v.convert("RGB").save(f"{OUT}/{k}.jpg", quality=93)
    guia(v).convert("RGB").resize((1280, 720), Image.LANCZOS).save(f"{OUT}/guia_{k}.jpg", quality=88)
    # cómo se ve en el celu (solo la zona segura)
    v.crop((SX0, SY0, SX1, SY1)).convert("RGB").save(f"{OUT}/celu_{k}.jpg", quality=90)
