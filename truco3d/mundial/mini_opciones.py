"""Las tres miniaturas con aire (31/12, Valentín: la copa tiene que resaltar y nada comprimido).  python3 mini_opciones.py <carpeta con mini3d.py> <salida>"""
import os, sys
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); S, SAL = sys.argv[1:3]; W, H = 1920, 1080; os.makedirs(SAL, exist_ok=True)
B = lambda im, r: im.filter(ImageFilter.GaussianBlur(r))

def fondo(cx, cy, oscuro=0.30, haz=True):
    """El salón, muy desenfocado y oscuro, con un haz de luz y un resplandor detrás de la copa."""
    f = ImageEnhance.Brightness(B(Image.open(f"{S}/fondo.jpg").convert("RGB").resize((W, H), Image.LANCZOS), 22)).enhance(oscuro); v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse((cx - 1150, cy - 800, cx + 1150, cy + 800), fill=255); f = Image.composite(f, Image.new("RGB", (W, H), (5, 8, 22)), B(v, 220))
    def suma(m, c): nonlocal f; f = ImageChops.screen(f, Image.composite(Image.new("RGB", (W, H), c), Image.new("RGB", (W, H)), m))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((cx - 430, cy - 430, cx + 430, cy + 430), fill=235); suma(B(g, 130), (255, 176, 58))
    if haz: g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).polygon([(cx - 70, -40), (cx + 70, -40), (cx + 520, 800), (cx - 520, 800)], fill=105); suma(B(g, 34), (255, 226, 170))
    return f.convert("RGBA")

def capa(im, a, x, y, sombra=0.6, r=18, dy=14):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.paste(a, (int(x), int(y)))
    if sombra: m = Image.new("L", (W, H), 0); m.paste(a.split()[3], (int(x), int(y + dy))); s = Image.new("RGBA", (W, H), (3, 5, 14, 0)); s.putalpha(B(m, r).point(lambda v: int(v * sombra))); im.alpha_composite(s)
    im.alpha_composite(c)

def cara(im, k, x, y, t, luz=1.0, borroso=0):
    a = Image.open(f"{S}/{k}.png").convert("RGBA").resize((t, t), Image.LANCZOS)
    if luz != 1: q = a.split()[3]; a = ImageEnhance.Brightness(a).enhance(luz); a.putalpha(q)
    capa(im, B(a, borroso) if borroso else a, x - t / 2, y, 0.5)

def carta(im, n, x, y, h, g, luz=True):
    c = Image.open(f"{AQUI}/../cartas/{n}.png").convert("RGBA"); c = c.resize((round(c.width * h / c.height), h), Image.LANCZOS); b = Image.new("RGBA", (c.width + 60, h + 60), (0, 0, 0, 0)); b.alpha_composite(c, (30, 30)); b = b.rotate(g, Image.BICUBIC, expand=True); capa(im, b, x - b.width / 2, y - b.height / 2, 0.75, 22, 20)

def copa(im, nombre, cx, dx=0):
    z = Image.open(f"{S}/{nombre}.png").convert("RGBA"); a = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a.paste(z, (dx, 82)); q = a.split()[3]; m = Image.new("L", (W, H), 255); d = ImageDraw.Draw(m)          # la mesa se apaga hacia los costados: la luz es de la copa
    v = Image.new("L", (W, H), 105); ImageDraw.Draw(v).ellipse((cx - 620, 640, cx + 620, 1200), fill=235); ImageDraw.Draw(v).rectangle((cx - 420, 0, cx + 420, 940), fill=255); a = ImageChops.multiply(ImageEnhance.Brightness(ImageEnhance.Color(a.convert("RGB")).enhance(1.18)).enhance(1.12), Image.merge("RGB", [B(v, 90)] * 3)).convert("RGBA"); a.putalpha(q); im.alpha_composite(a)

def brillo(im, cx, cy):
    g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g)
    for x, y, r in ((cx - 150, cy, 74), (cx + 190, cy - 60, 46)): d.polygon([(x, y - r), (x + r * .11, y - r * .11), (x + r, y), (x + r * .11, y + r * .11), (x, y + r), (x - r * .11, y + r * .11), (x - r, y), (x - r * .11, y - r * .11)], fill=255)
    g = ImageChops.lighter(g, B(g, 9)); im.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), z) for z in (255, 250, 230)] + [g]))

a = fondo(960, 420); cara(a, "claude", 285, 40, 1010, 1.3); cara(a, "gpt", 1635, 40, 1010, 1.3); copa(a, "copa", 960); carta(a, "7o", 575, 872, 372, 7); carta(a, "3o", 1345, 872, 372, -7); brillo(a, 960, 170); a.convert("RGB").save(f"{SAL}/1.jpg", quality=94)
a = fondo(960, 420, 0.22); copa(a, "copa", 960); carta(a, "12o", 300, 560, 740, 6); carta(a, "12e", 1620, 560, 740, -6); brillo(a, 960, 170); a.convert("RGB").save(f"{SAL}/2.jpg", quality=94)
a = fondo(1390, 420, 0.26); cara(a, "gemini", 880, 90, 900, 1.25); copa(a, "copa_d", 1390); carta(a, "1c", 195, 345, 500, 7); carta(a, "2e", 478, 832, 420, -8); brillo(a, 1390, 170); a.convert("RGB").save(f"{SAL}/3.jpg", quality=94)
o = Image.new("RGB", (3 * 660, 372 + 130), (15, 15, 15))
for i in (1, 2, 3): im = Image.open(f"{SAL}/{i}.jpg"); o.paste(im.resize((650, 366), Image.LANCZOS), ((i - 1) * 660, 0)); o.paste(im.resize((210, 118), Image.LANCZOS), ((i - 1) * 660 + 200, 376))
o.save(f"{SAL}/hoja.jpg", quality=92)
