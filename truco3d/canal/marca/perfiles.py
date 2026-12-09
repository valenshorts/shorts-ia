import sys, os; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from marca import *
OUT = sys.argv[1]
S = 800

def circulo_preview(im):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((0, 0, im.width - 1, im.height - 1), fill=255)
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.paste(im, (0, 0), m); return o

res = {}
# 1. Versus: fondo partido naranja | verde en diagonal, los dos discos encarados
im = Image.new("RGBA", (S, S), COL["claude"] + (255,))
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(lay).polygon([(S * 0.62, 0), (S, 0), (S, S), (S * 0.38, S)], fill=COL["gpt"] + (255,))
im.alpha_composite(lay)
im = Image.fromarray if False else im
oscuro = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(oscuro).rectangle((0, 0, S, S), fill=(0, 0, 0, 70)); im.alpha_composite(oscuro)
ca = carta("1e", 300, ang=0)
pegar(im, ca, (S / 2 - ca.width / 2, 95), off=(0, 10), blur=14)
a = disco(165, COL["claude"], None, "angry")
b = disco(165, COL["gpt"], None, "smug")
pegar(im, a, (S * 0.30 - a.width / 2, S * 0.64 - a.height / 2), off=(0, 10), blur=16)
pegar(im, b, (S * 0.70 - b.width / 2, S * 0.64 - b.height / 2), off=(0, 10), blur=16)
res["perfil_1_versus"] = im

# 2. Ancho de espada sobre amarillo con los dos discos espiando abajo
im = radial(S, S, (255, 226, 60), (240, 170, 0)).convert("RGBA")
ca = carta("1e", 500, ang=-10)
pegar(im, ca, (S / 2 - ca.width / 2, 70), off=(0, 18), blur=22, op=140)
a = disco(125, COL["claude"], None, "smile"); b = disco(125, COL["gpt"], None, "surprise")
pegar(im, a, (S * 0.25 - a.width / 2, S * 0.70 - a.height / 2), blur=14)
pegar(im, b, (S * 0.75 - b.width / 2, S * 0.70 - b.height / 2), blur=14)
res["perfil_2_ancho"] = im

# 3. Logo de texto sobre la mesa
im = vineta(madera(S, S, 4), 0.95).convert("RGBA")
lg = logo(640)
pegar(im, lg, (S / 2 - lg.width / 2, S / 2 - lg.height / 2), blur=16)
res["perfil_3_logo"] = im

# 4. Monograma TM en una carta
im = Image.new("RGBA", (S, S), FONDO + (255,))
im = radial(S, S, (60, 40, 28), FONDO).convert("RGBA")
cw, ch = 470, 680
cc = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(cc)
d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=34, fill=CREMA + (255,))
d.rounded_rectangle((18, 18, cw - 19, ch - 19), radius=24, outline=(30, 20, 14, 255), width=5)
d.pieslice((-120, -120, 200, 200), 0, 90, fill=COL["claude"] + (255,))
d.pieslice((cw - 200, ch - 200, cw + 120, ch + 120), 180, 270, fill=COL["gpt"] + (255,))
texto(cc, (cw / 2, ch / 2 - 10), "TM", fnt("Anton", 330), (25, 18, 12), anchor="mm")
cc = cc.rotate(-8, resample=Image.BICUBIC, expand=True)
pegar(im, cc, (S / 2 - cc.width / 2, S / 2 - cc.height / 2), blur=20)
res["perfil_4_monograma"] = im

# 5. Primer plano 3D de Claude (render de la escena del video)
q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders", "q_claude.jpg")
if os.path.exists(q):
    res5 = Image.open(q).convert("RGB").crop((143, 93, 583, 533)).resize((S, S), Image.LANCZOS).convert("RGBA")
else:
    res5 = None

for k, v in res.items():
    v.convert("RGB").save(f"{OUT}/{k}.png")
# hoja comparativa: cómo se ve en circulito grande y chico
hoja = Image.new("RGBA", (len(res) * 300 + 40, 470), (250, 250, 250, 255))
for i, (k, v) in enumerate(res.items()):
    c = circulo_preview(v)
    hoja.alpha_composite(c.resize((260, 260), Image.LANCZOS), (40 + i * 300, 30))
    hoja.alpha_composite(c.resize((88, 88), Image.LANCZOS), (40 + i * 300 + 86, 310))
    hoja.alpha_composite(c.resize((36, 36), Image.LANCZOS), (40 + i * 300 + 112, 410))
hoja.convert("RGB").save(f"{OUT}/perfiles_como_se_ven.png")
if res5 is not None:
    res5.convert("RGB").save(f"{OUT}/perfil_5_claude3d.png")
