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

# 2. Plano: mesa de madera, torneo de 4 IAs, logo al medio
def banner_plano():
    im = vineta(madera(W, H, 7), 0.9).convert("RGBA")
    # paño verde de truco al centro (franja)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((SX0 - 140, SY0 - 40, SX1 + 140, SY1 + 40), radius=60, fill=(18, 70, 48, 235))
    im.alpha_composite(lay)
    # cartas desparramadas a los costados (fuera del centro)
    random.seed(5)
    for n, x, y, a in (("4c", 380, 470, 25), ("12b", 2120, 520, -20), ("5o", 250, 900, -12), ("6e", 2260, 880, 15)):
        c = carta(n, 300, a); pegar(im, c, (x - c.width / 2, y - c.height / 2), blur=16)
    lg = logo(500)
    pegar(im, lg, (W / 2 - lg.width / 2, CY - lg.height / 2 - 34), blur=18)
    pos = [(SX0 + 120, "claude", "angry"), (SX0 + 360, "gpt", "smug"), (SX1 - 360, "gemini", "surprise"), (SX1 - 120, "grok", "sweat")]
    for x, k, cara in pos:
        dd = disco(104, COL[k], NOM[k], cara, aro=(90, 90, 96) if k == "grok" else (200, 200, 200))
        pegar(im, dd, (x - dd.width / 2, CY - dd.height / 2 - 20), blur=14)
    tagline(im, SY1 - 40, "CLAUDE · CHATGPT · GEMINI · GROK  —  PARTIDO NUEVO CADA SEMANA", 34)
    return im

# 3. Versus: diagonal naranja | verde
def banner_versus():
    im = Image.new("RGBA", (W, H), COL["claude"] + (255,))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon([(W * 0.56, 0), (W, 0), (W, H), (W * 0.44, H)], fill=COL["gpt"] + (255,))
    im.alpha_composite(lay)
    # rayitas de velocidad
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(-20, 40):
        x = i * 90
        d.line((x, H, x + 700, 0), fill=(255, 255, 255, 14), width=18)
    im.alpha_composite(lay)
    im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 60)))
    vs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(vs).text((W / 2, CY), "VS", font=fnt("Anton", 1250), fill=(0, 0, 0, 45), anchor="mm")
    im.alpha_composite(vs)
    a = disco(160, COL["claude"], "CLAUDE", "angry"); b = disco(160, COL["gpt"], "GPT", "smug")
    pegar(im, a, (SX0 + 40, CY - a.height / 2), blur=18)
    pegar(im, b, (SX1 - 40 - b.width, CY - b.height / 2), blur=18)
    lg = logo(500)
    pegar(im, lg, (W / 2 - lg.width / 2, CY - lg.height / 2 - 50), blur=18)
    f = fnt("Anton", 60)
    texto(im, (W / 2, SY1 - 50), "¿QUIÉN GANA?", f, AMARILLO, stroke=6, sfill=(15, 10, 8), sh=5)
    for n, x, a2 in (("1e", 330, -18), ("7e", 2230, 18)):
        c = carta(n, 380, a2); pegar(im, c, (x - c.width / 2, CY - c.height / 2), blur=16)
    return im

# 1. 3D: render de la mesa de fondo
def banner_3d(src):
    from PIL import ImageEnhance
    r = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    fondo = ImageEnhance.Brightness(r.filter(ImageFilter.GaussianBlur(30))).enhance(0.55)
    k = 0.8
    chico = r.resize((int(W * k), int(H * k)), Image.LANCZOS)
    m = Image.new("L", chico.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, chico.width, chico.height), radius=1, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(0))
    # fundido en los bordes para que no se note el pegado
    borde = Image.new("L", chico.size, 0)
    ImageDraw.Draw(borde).rectangle((60, 60, chico.width - 60, chico.height - 60), fill=255)
    borde = borde.filter(ImageFilter.GaussianBlur(50))
    fondo.paste(chico, ((W - chico.width) // 2, 200), borde)
    im = fondo.convert("RGBA")
    lg = logo(470)
    pegar(im, lg, (W / 2 - lg.width / 2, SY0 + 20), blur=22, op=200)
    f = fnt("Mont900", 34)
    yl = SY0 + 20 + lg.height + 50
    texto(im, (W / 2, yl), "LAS IAs JUEGAN AL TRUCO", f, CREMA, stroke=4, sfill=(15, 10, 8), sh=4)
    texto(im, (W / 2, yl + 46), "Y SE MIENTEN EN LA CARA", f, CREMA, stroke=4, sfill=(15, 10, 8), sh=4)
    return im

res["banner_2_torneo"] = banner_plano()
res["banner_3_versus"] = banner_versus()
for extra in sys.argv[2:]:
    res["banner_1_mesa3d"] = banner_3d(extra)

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
