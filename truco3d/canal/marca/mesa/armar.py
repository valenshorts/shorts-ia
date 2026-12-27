"""Archivos finales y láminas: python3 armar.py <renders> <salida>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
R, S = sys.argv[1:3]; os.makedirs(S, exist_ok=True); AQ = os.path.dirname(os.path.abspath(__file__))
B = [("1 - Las IAs jugando", "manos"), ("2 - Noche de patio", "noche"), ("3 - El anotador", "anotador")]
P = [("A - La mano del robot", "p_mano"), ("B - El ancho de espada", "p_ancho"), ("C - Los dos anchos", "p_cruz"), ("D - Lo que esconde", "p_orejear")]
f = lambda t: ImageFont.truetype(f"{AQ}/../fuentes/Mont800.ttf", t)
def red(L, im, t, x, y):
    m = Image.new("L", (t * 4, t * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, t * 4 - 1, t * 4 - 1), fill=255); L.paste(im.resize((t, t), Image.LANCZOS), (x, y), m.resize((t, t), Image.LANCZOS))
L = Image.new("RGB", (2000, 3 * 560 + 20), "white"); d = ImageDraw.Draw(L)
for k, (n, a) in enumerate(B):
    im = Image.open(f"{R}/{a}.png").convert("RGB"); assert im.size == (2560, 1440); im.save(f"{S}/Banner {n}.jpg", quality=95, subsampling=0); assert os.path.getsize(f"{S}/Banner {n}.jpg") < 6e6
    y = 560 * k; d.text((40, y + 24), "Banner " + n, font=f(38), fill="#111"); L.paste(im.crop((0, 508, 2560, 932)).resize((1920, 318), Image.LANCZOS), (40, y + 84))
    d.text((40, y + 430), "En el celu", font=f(24), fill="#777"); L.paste(im.crop((507, 508, 2053, 932)).resize((470, 129), Image.LANCZOS), (190, y + 416))
    d.text((760, y + 430), "En la tele, completo", font=f(24), fill="#777"); L.paste(im.resize((230, 129), Image.LANCZOS), (1060, y + 416))
L.save(f"{S}/Los 3 banners.png")
L = Image.new("RGB", (2000, 800), "white"); d = ImageDraw.Draw(L)
for k, (n, a) in enumerate(P):
    im = Image.open(f"{R}/{a}.png").convert("RGB"); im.save(f"{S}/Perfil {n}.png"); x = 40 + 490 * k
    d.text((x, 24), n, font=f(30), fill="#111"); red(L, im, 450, x, 90); q = x
    for t in (120, 88, 48, 32): red(L, im, t, q, 590); q += t + 22
d.text((40, 735), "Abajo, en los tamaños en que se ven en el canal y en los comentarios.", font=f(24), fill="#777"); L.save(f"{S}/Las 4 fotos de perfil.png")
