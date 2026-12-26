"""Retoque final y láminas de control: python3 armar.py <carpeta con los renders> <carpeta de salida>"""
import sys, os
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
R, S = sys.argv[1], sys.argv[2]; os.makedirs(S, exist_ok=True)
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fuentes")
N = {"1 - La seña": ("guino", "mesa"), "2 - Los dos anchos": ("anchos", "anchos")}

def brillo(im, umbral, fuerza):
    """Resplandor de las luces, a un cuarto de tamaño."""
    w, h = im.size; c = im.resize((w // 4, h // 4), Image.BOX); k = 255 / (255 - umbral)
    c = c.point(lambda v: max(0, int((v - umbral) * k))).filter(ImageFilter.GaussianBlur(w / 4 / 90))
    return ImageChops.screen(im, c.resize((w, h), Image.BICUBIC).point(lambda v: int(v * fuerza)))

def redonda(im, d):
    m = Image.new("L", (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    return im.resize((d, d), Image.LANCZOS), m.resize((d, d), Image.LANCZOS)

L = Image.new("RGB", (2000, 1800), "white"); d = ImageDraw.Draw(L); f = lambda t, n="Mont800": ImageFont.truetype(f"{F}/{n}.ttf", t)
for k, (nombre, (p, b)) in enumerate(N.items()):
    pf = Image.open(f"{R}/perfil_{p}.png").convert("RGB"); ba = brillo(Image.open(f"{R}/banner_{b}.png").convert("RGB"), 228 if b == "mesa" else 245, .45 if b == "mesa" else .2)
    assert ba.size == (2560, 1440) and pf.size == (1600, 1600), (ba.size, pf.size)
    pf.save(f"{S}/{nombre} - perfil.png"); ba.save(f"{S}/{nombre} - banner.jpg", quality=95, subsampling=0)
    assert os.path.getsize(f"{S}/{nombre} - banner.jpg") < 6e6
    y = 900 * k; d.text((40, y + 26), nombre, font=f(40), fill="#111")
    compu = ba.crop((0, 508, 2560, 932)).resize((1300, 215), Image.LANCZOS); L.paste(compu, (40, y + 130)); d.text((40, y + 92), "En la compu", font=f(24), fill="#666")
    im, m = redonda(pf, 200); L.paste(im, (40, y + 375), m); d.text((265, y + 400), "Proyecto Truco", font=f(44), fill="#111"); d.text((265, y + 460), "En chiquito, como en los comentarios:", font=f(24), fill="#666")
    x = 265
    for t in (88, 48, 32): im, m = redonda(pf, t); L.paste(im, (x, y + 505), m); x += t + 24
    tv = ba.resize((480, 270), Image.LANCZOS); L.paste(tv, (860, y + 420)); d.text((860, y + 382), "En la tele", font=f(24), fill="#666")
    celu = ba.crop((507, 508, 2053, 932)).resize((560, 154), Image.LANCZOS); L.paste(celu, (1400, y + 130)); d.text((1400, y + 92), "En el celu", font=f(24), fill="#666")
    im, m = redonda(pf, 130); L.paste(im, (1400, y + 305), m); d.text((1550, y + 345), "Proyecto Truco", font=f(36), fill="#111")
    if not k: d.line((40, 890, 1960, 890), fill="#ddd", width=2)
L.crop((0, 0, 2000, 1640)).save(f"{S}/Cómo se ven en YouTube.png")
