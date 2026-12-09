"""Kit de dibujo de la marca del canal de truco "Proyecto Truco" (PIL).
Discos-personaje planos iguales a los del 3D, cartas reales (Basquetteur, CC BY-SA 3.0), logo y paleta.
Generar todo: python3 truco3d/canal/marca/hacer_todo.py <carpeta_salida>"""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

import os
AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(AQUI, "fuentes") + "/"
CARTAS = os.path.join(AQUI, "..", "..", "cartas") + "/"
FONDO = (20, 15, 12)
MADERA = (110, 58, 28)
CREMA = (242, 232, 212)
AMARILLO = (255, 214, 10)
ROJO = (220, 35, 35)
COL = {"claude": (232, 110, 60), "gpt": (30, 170, 120), "gemini": (70, 110, 230), "grok": (40, 40, 46)}
NOMBRE = ("TRUCO", "PROYECTO")  # logo: línea grande y pastilla amarilla (la pastilla va arriba)
LOGO_3D = os.path.join(AQUI, "renders", "logo_3d.png")  # logo renderizado en Blender (marca3d.py logosolo)
NOM = {"claude": "CLAUDE", "gpt": "GPT", "gemini": "GEMINI", "grok": "GROK"}

def fnt(n, s):
    return ImageFont.truetype(F + n + ".ttf", int(s))

def mezcla(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

def radial(w, h, c_in, c_out, cx=None, cy=None, r=None):
    cx = w / 2 if cx is None else cx; cy = h / 2 if cy is None else cy
    r = r or math.hypot(w, h) / 2
    m = Image.radial_gradient("L").resize((int(r * 2), int(r * 2)))
    base = Image.new("RGB", (w, h), c_out)
    lay = Image.new("RGB", (w, h), c_in)
    mask = Image.new("L", (w, h), 255)
    mask.paste(m, (int(cx - r), int(cy - r)))
    return Image.composite(base, lay, mask)

def pegar(base, cap, xy, sh=True, off=(0, 14), blur=20, op=160):
    """Pega cap (RGBA) en base con sombra suave. Recorta solo si se sale del cuadro."""
    x, y = int(xy[0]), int(xy[1])
    if sh:
        pad = blur * 3
        a = cap.split()[-1].point(lambda v: v * op // 255)
        big = Image.new("L", (cap.width + pad * 2, cap.height + pad * 2), 0)
        big.paste(a, (pad, pad))
        s = Image.new("RGBA", big.size, (0, 0, 0, 0))
        s.putalpha(big.filter(ImageFilter.GaussianBlur(blur)))
        _pegar_seguro(base, s, (x - pad + off[0], y - pad + off[1]))
    _pegar_seguro(base, cap, (x, y))

def _pegar_seguro(base, cap, xy):
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    lay.paste(cap, xy, cap)
    base.alpha_composite(lay)

def disco(r, color, nombre=None, cara="neutral", aro=(200, 200, 200), ss=3):
    """Disco-personaje plano, igual al 3D: aro gris, ojos blancos, cejas negras."""
    R = r * ss
    S = int(R * 2.3)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    d.ellipse((c - R, c - R, c + R, c + R), fill=aro + (255,))
    ri = R * 0.93
    # relleno con volumen
    g = radial(int(ri * 2), int(ri * 2), mezcla(color, (255, 255, 255), 0.18), mezcla(color, (0, 0, 0), 0.28),
               cx=ri * 0.8, cy=ri * 0.7, r=ri * 1.5)
    m = Image.new("L", g.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, g.width - 1, g.height - 1), fill=255)
    im.paste(g, (int(c - ri), int(c - ri)), m)
    d = ImageDraw.Draw(im)
    ex, ey, er = R * 0.3, -R * 0.2, R * 0.16
    negro = (22, 18, 16, 255)
    mira = {"neutral": (0, 0), "angry": (0, 0.2), "smile": (0, 0), "surprise": (0, 0), "smug": (0.35, 0),
            "sweat": (0, 0.1), "wink": (0, 0)}[cara]
    for s in (-1, 1):
        x, y = c + s * ex, c + ey
        if cara == "wink" and s == 1:
            d.rounded_rectangle((x - er, y - er * 0.12, x + er, y + er * 0.12), radius=er * 0.12, fill=negro)
        else:
            d.ellipse((x - er, y - er, x + er, y + er), fill=(245, 245, 245, 255))
            ir = er * 0.55
            ix, iy = x + mira[0] * er * 0.4, y + mira[1] * er * 0.4
            d.ellipse((ix - ir, iy - ir, ix + ir, iy + ir), fill=(150, 160, 180, 255))
            pr = ir * 0.55
            d.ellipse((ix - pr, iy - pr, ix + pr, iy + pr), fill=negro)
            d.ellipse((ix - pr * 0.9 + pr * 0.6, iy - pr * 1.0, ix + pr * 0.1 + pr * 0.6, iy), fill=(255, 255, 255, 230))
        # ceja
        bw, bh = er * 1.15, er * 0.32
        by = y - er * (1.65 if cara in ("surprise",) else 1.45)
        ang = {"angry": 22, "smug": -12 if s == 1 else 6, "sweat": -14}.get(cara, 0) * (1 if s == 1 else -1)
        cej = Image.new("RGBA", (int(bw * 2.4), int(bw * 2.4)), (0, 0, 0, 0))
        ImageDraw.Draw(cej).rounded_rectangle((cej.width / 2 - bw, cej.height / 2 - bh / 2, cej.width / 2 + bw, cej.height / 2 + bh / 2), radius=bh / 2, fill=negro)
        cej = cej.rotate(ang, resample=Image.BICUBIC)
        im.alpha_composite(cej, (int(x - cej.width / 2), int(by - cej.height / 2)))
    d = ImageDraw.Draw(im)
    my = c + R * 0.2
    if cara == "angry":
        d.rounded_rectangle((c - R * 0.22, my - R * 0.03, c + R * 0.22, my + R * 0.03), radius=R * 0.03, fill=negro)
    elif cara == "surprise":
        d.ellipse((c - R * 0.15, my - R * 0.12, c + R * 0.15, my + R * 0.14), fill=(70, 20, 15, 255))
    elif cara in ("smile", "wink"):
        d.arc((c - R * 0.26, my - R * 0.22, c + R * 0.26, my + R * 0.1), 15, 165, fill=negro, width=int(R * 0.055))
    elif cara == "smug":
        d.arc((c - R * 0.1, my - R * 0.2, c + R * 0.3, my + R * 0.06), 20, 120, fill=negro, width=int(R * 0.05))
    else:
        d.rounded_rectangle((c - R * 0.2, my - R * 0.025, c + R * 0.2, my + R * 0.025), radius=R * 0.025, fill=negro)
    if cara == "sweat":
        for gx, gy, gs in ((c + R * 0.62, c - R * 0.35, 0.09), (c - R * 0.66, c - R * 0.1, 0.07)):
            gr = R * gs
            d.ellipse((gx - gr, gy - gr * 0.4, gx + gr, gy + gr * 1.6), fill=(170, 215, 255, 235))
    if nombre:
        f = fnt("ArchivoBlack", R * 0.2)
        tw = d.textlength(nombre, font=f)
        d.text((c - tw / 2, c + R * 0.42), nombre, font=f, fill=mezcla(color, (255, 255, 255), 0.45) + (255,))
    return im.resize((S // ss, S // ss), Image.LANCZOS)

def carta(n, alto, ang=0):
    im = Image.open(CARTAS + n + ".png").convert("RGBA")
    w = int(alto * im.width / im.height)
    im = im.resize((w, int(alto)), Image.LANCZOS)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, int(alto) - 1), radius=int(alto * 0.045), fill=255)
    im.putalpha(ImageChops.multiply(im.split()[-1], m))
    # borde fino
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, int(alto) - 1), radius=int(alto * 0.045), outline=(60, 50, 40, 120), width=max(1, int(alto * 0.006)))
    if ang:
        im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    return im

def texto(base, xy, txt, f, fill, stroke=0, sfill=(0, 0, 0), anchor="mm", sh=0, sh_op=180):
    if sh:
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((xy[0], xy[1] + sh), txt, font=f, fill=(0, 0, 0, sh_op), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, sh_op))
        lay = lay.filter(ImageFilter.GaussianBlur(sh * 0.6))
        base.alpha_composite(lay)
    ImageDraw.Draw(base).text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def caja_texto(d, f, txt):
    b = d.textbbox((0, 0), txt, font=f)
    return b[2] - b[0], b[3] - b[1]

def pildora(base, cx, cy, txt, f, bg, fg, padx=None, pady=None, r=None, sh=8):
    d = ImageDraw.Draw(base)
    b = d.textbbox((0, 0), txt, font=f, anchor="lt")
    tw, th = b[2] - b[0], b[3] - b[1]
    padx = padx if padx is not None else th * 0.7
    pady = pady if pady is not None else th * 0.45
    x0, y0, x1, y1 = cx - tw / 2 - padx, cy - th / 2 - pady, cx + tw / 2 + padx, cy + th / 2 + pady
    if sh:
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle((x0, y0 + sh, x1, y1 + sh), radius=r if r is not None else (y1 - y0) / 2, fill=(0, 0, 0, 150))
        base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(sh)))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x0, y0, x1, y1), radius=r if r is not None else (y1 - y0) / 2, fill=bg)
    d.text((cx - tw / 2 - b[0], cy - th / 2 - b[1]), txt, font=f, fill=fg)
    return (x0, y0, x1, y1)

def madera(w, h, seed=1):
    """Paño de madera de mesa de bar (vetas por código)."""
    random.seed(seed)
    im = Image.new("RGB", (w, h), MADERA)
    d = ImageDraw.Draw(im)
    for y in range(0, h, 2):
        k = 0.5 + 0.5 * math.sin(y * 0.045 + math.sin(y * 0.011) * 3)
        c = mezcla((92, 46, 20), (140, 78, 38), k * 0.8 + random.random() * 0.2)
        d.line((0, y, w, y), fill=c, width=2)
    return im.filter(ImageFilter.GaussianBlur(1.2))

def vineta(im, fuerza=0.75):
    w, h = im.size
    m = Image.radial_gradient("L").resize((w, h))
    m = m.point(lambda v: int(min(255, v * fuerza * 1.3)))
    neg = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(neg, im.convert("RGB"), m)

def logo(ancho, variante="apilado", nombre=None, col_arriba=CREMA):
    """Logo del canal. Usa el render 3D (renders/logo_3d.png) si existe; si no, lo dibuja plano."""
    if nombre is None and os.path.exists(LOGO_3D):
        im = Image.open(LOGO_3D).convert("RGBA")
        im = im.crop(im.getbbox())
        return im.resize((int(ancho), int(ancho * im.height / im.width)), Image.LANCZOS)
    S = 3
    W = ancho * S
    im = Image.new("RGBA", (W, int(W * 0.9)), (0, 0, 0, 0))
    a, b = nombre or NOMBRE
    f1 = fnt("Anton", W * 0.36 * (5 / max(5, len(a))))
    d = ImageDraw.Draw(im)
    tw, th = caja_texto(d, f1, a)
    if tw > W * 0.96:
        f1 = fnt("Anton", W * 0.36 * W * 0.96 / tw * (5 / max(5, len(a)))); tw, th = caja_texto(d, f1, a)
    f2 = fnt("ArchivoBlack", W * 0.085)
    tw2, th2 = caja_texto(d, f2, b)
    if tw2 > W * 0.8:
        f2 = fnt("ArchivoBlack", W * 0.085 * W * 0.8 / tw2)
    y2 = W * 0.03 + th2 + W * 0.03
    pildora(im, W / 2, y2, b, f2, AMARILLO + (255,), (20, 14, 10, 255), sh=int(W * 0.012))
    y1 = y2 + th2 + W * 0.05 + th * 0.62
    texto(im, (W / 2, y1), a, f1, col_arriba, stroke=int(W * 0.018), sfill=(20, 14, 10), sh=int(W * 0.02))
    # dos puntitos de color: naranja y verde (las dos IAs)
    bb = im.getbbox()
    im = im.crop(bb)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)
