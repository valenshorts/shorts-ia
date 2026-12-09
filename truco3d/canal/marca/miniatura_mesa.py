"""Miniatura estilo mesa (cartas grandes en primer plano). Renders: escena.py con cámara a medida ("cam": [loc, mira, lens, dof])."""
import sys; sys.path.insert(0, "/home/user/shorts-ia/truco3d/canal/marca")
from marca import *
from PIL import ImageEnhance
W, H = 1280, 720
def base(p, zoom=1.0, cx=.5, cy=.5):
    im = Image.open(p).convert("RGB")
    k = max(W / im.width, H / im.height) * zoom
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    x = min(max(0, int(cx * im.width - W / 2)), im.width - W); y = min(max(0, int(cy * im.height - H / 2)), im.height - H)
    im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Contrast(im).enhance(1.12)
    return vineta(im, .35).convert("RGBA")
def abanico(im, cartas, cx, cy, alto, angs, dx):
    for i, (n, a) in enumerate(zip(cartas, angs)):
        c = carta(n, alto, a)
        pegar(im, c, (int(cx + i * dx - c.width / 2), int(cy - c.height / 2)), off=(10, 18), blur=18, op=170)
def titulo(im, x, y, partes, s, anchor="lm"):
    f = fnt("Anton", s); d = ImageDraw.Draw(im)
    for i, (txt, col) in enumerate(partes):
        texto(im, (x, y + i * s * 1.0), txt, f, col, stroke=int(s * .08), sfill=(12, 8, 6), anchor=anchor, sh=int(s * .07))
O = "/tmp/mini2/op/"; import os; os.makedirs(O, exist_ok=True)
# A: punto de vista de Claude, cartas bravas en mano, GPT transpirando enfrente
im = base("/tmp/mini2/r/pov.png", 1.0)
abanico(im, ["7o", "7e", "1e"], 830, 610, 460, [16, 4, -9], 112)
titulo(im, 40, 110, [("¡TRUCO!", ROJO)], 150)
im.convert("RGB").save(O + "nueva_A_cartas_en_mano.jpg", quality=94)
# B: la mesa desde arriba con los dos
im = base("/tmp/mini2/r/alta.png", 1.08, .55, .55)
f = fnt("Anton", 100); d = ImageDraw.Draw(im); x = 1240
for txt, col in [("GPT", COL["gpt"]), (" VS ", CREMA), ("CLAUDE", COL["claude"])]:
    texto(im, (x, 80), txt, f, col, stroke=8, sfill=(12, 8, 6), anchor="rm", sh=7); x -= d.textlength(txt, font=f)
im.convert("RGB").save(O + "nueva_B_mesa.jpg", quality=94)
# C: plano bajo de la mesa, cartas en primer plano y GPT asustado
im = base("/tmp/mini2/r/baja.png", 1.0)
abanico(im, ["3o", "7e", "1e"], 230, 610, 430, [14, 2, -10], 115)
lg = logo(200); pegar(im, lg, (30, 24), off=(0, 6), blur=10, op=170)
im.convert("RGB").save(O + "nueva_C_mesa_baja.jpg", quality=94)
