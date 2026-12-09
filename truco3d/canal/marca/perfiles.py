"""Fotos de perfil 800x800 de Proyecto Truco a partir de los renders 3D (marca3d.py) + lámina de cómo se ven."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import *
OUT = sys.argv[1]
R = os.path.join(AQUI, "renders")
S = 800

def circulo(im):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((0, 0, im.width - 1, im.height - 1), fill=255)
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.paste(im, (0, 0), m); return o

def aro(im, grosor=0.045):
    """Aro degradé naranja -> amarillo -> verde por el borde del círculo (se ve en el avatar redondo)."""
    im = im.convert("RGBA"); w = im.width
    g = Image.new("RGBA", (w, w))
    px = g.load()
    for x in range(w):
        k = x / (w - 1)
        c = mezcla(COL["claude"], AMARILLO, k * 2) if k < 0.5 else mezcla(AMARILLO, COL["gpt"], (k - 0.5) * 2)
        for y in range(w):
            px[x, y] = c + (255,)
    m = Image.new("L", (w, w), 0); d = ImageDraw.Draw(m)
    t = int(w * grosor)
    d.ellipse((0, 0, w - 1, w - 1), fill=255); d.ellipse((t, t, w - 1 - t, w - 1 - t), fill=0)
    im.paste(g, (0, 0), m)
    return im

def cargar(n, zoom=1.0, dy=0):
    im = Image.open(os.path.join(R, n)).convert("RGB")
    if zoom != 1.0:
        w = im.width; c = int(w / zoom)
        x0 = (w - c) // 2; y0 = (w - c) // 2 + dy
        im = im.crop((x0, y0, x0 + c, y0 + c))
    return im.resize((S, S), Image.LANCZOS).convert("RGBA")

res = {
    "perfil_1_logo3d": cargar("perfil_logo.jpg", 1.08, 20),
    "perfil_2_versus3d": cargar("perfil_versus.jpg", 1.05),
    "perfil_3_pt3d": cargar("perfil_pt.jpg", 1.12),
}
res["perfil_4_logo3d_aro"] = aro(res["perfil_1_logo3d"])
res["perfil_5_versus3d_aro"] = aro(res["perfil_2_versus3d"])
for k, v in res.items():
    v.convert("RGB").save(f"{OUT}/{k}.png")
hoja = Image.new("RGBA", (len(res) * 300 + 40, 470), (250, 250, 250, 255))
for i, (k, v) in enumerate(res.items()):
    c = circulo(v)
    hoja.alpha_composite(c.resize((260, 260), Image.LANCZOS), (40 + i * 300, 30))
    hoja.alpha_composite(c.resize((88, 88), Image.LANCZOS), (40 + i * 300 + 86, 310))
    hoja.alpha_composite(c.resize((36, 36), Image.LANCZOS), (40 + i * 300 + 112, 410))
hoja.convert("RGB").save(f"{OUT}/perfiles_como_se_ven.png")
