"""Fondo de la miniatura con cartas: mesa de adelante de frente, la copa atrás.  ANCHO=1920 MUESTRAS=40 python3 mini_mesa.py salida.jpg"""
import sys, os
SAL = sys.argv[1]; sys.argv = ["planos.py", "nada"]
import planos
planos.PLANOS["mini"] = (1.0, ((0.0, -3.30, 2.12), (0.0, 3.0, 0.86), 31), ((0.0, -3.30, 2.12), (0.0, 3.0, 0.86), 31))
if not os.environ.get("SOLO_CARTAS"):
    import bpy
    S = planos.armar(); S.posar_gente(1.3, 40); planos.camara("mini", 0)
    c = bpy.data.objects["copa"]; c.location = (0, 3.1, -0.06); c.scale = (1.25,) * 3
    bpy.context.scene.render.filepath = SAL; bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter, ImageEnhance
im = ImageEnhance.Color(Image.open(SAL).convert("RGB").resize((2080, 1170), Image.LANCZOS).crop((80, 55, 2000, 1135))).enhance(1.12).convert("RGBA")
for n, x, y, g in (("7o", 848, 765, 8), ("3o", 1072, 765, -8)):          # las del canal: cartas grandes, y ninguna repetida de otra miniatura (canal/miniaturas/cartas.json)
    c = Image.open(f"{planos.AQUI}/../cartas/{n}.png").convert("RGBA"); h = 435; c = c.resize((round(c.width * h / c.height), h), Image.LANCZOS)
    b = Image.new("RGBA", (c.width + 60, h + 60), (0, 0, 0, 0)); b.alpha_composite(c, (30, 30)); b = b.rotate(g, Image.BICUBIC, expand=True); s = Image.new("RGBA", im.size, (4, 8, 18, 0)); m = Image.new("L", im.size, 0); m.paste(b.split()[3], (x - b.width // 2 + 8, y - b.height // 2 + 14)); s.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.7))); im.alpha_composite(s); im.alpha_composite(b, (x - b.width // 2, y - b.height // 2))
im.convert("RGB").save(SAL.replace(".jpg", "_cartas.jpg"), quality=93)
