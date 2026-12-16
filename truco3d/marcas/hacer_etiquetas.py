"""Etiquetas de Fernet-Branca y Coca-Cola para las botellas 3D (Valentín 16/12: "con la marca, como Santi").
Genera los PNG al lado de este archivo (se commitean, así el render en GitHub no necesita las fuentes).
Fuentes OFL de Google Fonts: Yellowtail (parecida al logo de Coca), Playfair Display y Cinzel.
Uso: python3 truco3d/marcas/hacer_etiquetas.py"""
import math, os
from PIL import Image, ImageDraw, ImageFont

AQ = os.path.dirname(os.path.abspath(__file__))
F = lambda n, s: ImageFont.truetype(os.path.join(AQ, n), s)
ROJO, BLANCO, NEGRO, CREMA = (228, 30, 43), (255, 255, 255), (20, 20, 20), (246, 240, 222)


def centrado(d, x, y, txt, f, fill, sw=0, sf=None):
    w = d.textlength(txt, font=f)
    d.text((x - w / 2, y), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=sf)


def coca():
    # envuelve toda la botella: banda roja con el logo dos veces y la cinta blanca ondulada
    W, H = 2048, 420
    im = Image.new("RGB", (W, H), ROJO)
    d = ImageDraw.Draw(im)
    pts_a = [(x, 300 + 38 * math.sin(x / W * 4 * math.pi)) for x in range(0, W + 1, 8)]
    pts_b = [(x, 330 + 30 * math.sin(x / W * 4 * math.pi + 0.5)) for x in range(W, -1, -8)]
    d.polygon(pts_a + pts_b, fill=BLANCO)
    f = F("Yellowtail.ttf", 205)
    for cx in (W * 0.25, W * 0.75):
        centrado(d, cx, 40, "Coca-Cola", f, BLANCO)
    im.save(os.path.join(AQ, "coca_etiqueta.png"))
    # tapa: roja lisa con el logo chiquito arriba
    t = Image.new("RGB", (256, 256), ROJO)
    centrado(ImageDraw.Draw(t), 128, 90, "Coca-Cola", F("Yellowtail.ttf", 52), BLANCO)
    t.save(os.path.join(AQ, "coca_tapa.png"))


def aguila(d, cx, cy, s):
    """Águila sobre el globo, en silueta (como la etiqueta de Fernet-Branca)."""
    d.ellipse((cx - 0.55 * s, cy - 0.1 * s, cx + 0.55 * s, cy + 1.0 * s), outline=NEGRO, width=int(s * 0.05))
    for k in (-0.3, 0, 0.3):                        # meridianos y paralelos
        d.arc((cx - 0.55 * s * (1 - abs(k)), cy - 0.1 * s, cx + 0.55 * s * (1 - abs(k)), cy + 1.0 * s), 0, 360,
              fill=NEGRO, width=int(s * 0.025))
        y = cy + 0.45 * s + k * 0.55 * s
        r = 0.55 * s * math.sqrt(max(0, 1 - (k * 1.0) ** 2))
        d.line((cx - r, y, cx + r, y), fill=NEGRO, width=int(s * 0.025))
    # alas abiertas
    ala = [(0, -0.05), (0.25, -0.35), (0.55, -0.75), (0.9, -0.95), (0.8, -0.6), (1.0, -0.62), (0.75, -0.35),
           (0.9, -0.3), (0.55, -0.12), (0.3, 0.02)]
    for sg in (1, -1):
        d.polygon([(cx + sg * x * s, cy + y * s) for x, y in ala], fill=NEGRO)
    d.ellipse((cx - 0.16 * s, cy - 0.45 * s, cx + 0.16 * s, cy + 0.05 * s), fill=NEGRO)       # cuerpo
    d.ellipse((cx - 0.1 * s, cy - 0.62 * s, cx + 0.1 * s, cy - 0.4 * s), fill=NEGRO)          # cabeza
    d.polygon([(cx + 0.08 * s, cy - 0.56 * s), (cx + 0.22 * s, cy - 0.5 * s), (cx + 0.08 * s, cy - 0.47 * s)],
              fill=NEGRO)                                                                  # pico


def fernet():
    # etiqueta de adelante (un tercio de la vuelta); el resto transparente
    W, H = 2048, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x0 in (188, 1212):          # adelante y atrás (se ve de las dos cámaras en primera persona)
        etiqueta_frente(d, x0, x0 + 648, H)
    im.save(os.path.join(AQ, "fernet_etiqueta.png"))
    cuello()


def etiqueta_frente(d, x0, x1, H):
    d.rectangle((x0, 0, x1, H - 1), fill=CREMA + (255,))
    d.rectangle((x0 + 14, 14, x1 - 14, H - 15), outline=NEGRO + (255,), width=5)
    d.rectangle((x0 + 26, 26, x1 - 26, H - 27), outline=ROJO + (255,), width=2)
    cx = (x0 + x1) / 2
    centrado(d, cx, 50, "FRATELLI BRANCA", F("Cinzel.ttf", 40), NEGRO)
    aguila(d, cx, 250, 150)
    centrado(d, cx, 455, "FERNET", F("PlayfairDisplay.ttf", 118), NEGRO)
    centrado(d, cx, 585, "BRANCA", F("PlayfairDisplay.ttf", 92), ROJO)
    centrado(d, cx, 695, "DISTILLERIE · MILANO", F("Cinzel.ttf", 30), NEGRO)


def cuello():
    # cuello: banda que da toda la vuelta
    c = Image.new("RGB", (1024, 200), CREMA)
    dc = ImageDraw.Draw(c)
    dc.rectangle((0, 0, 1023, 18), fill=ROJO); dc.rectangle((0, 181, 1023, 199), fill=ROJO)
    for cx in (256, 768):
        centrado(dc, cx, 55, "FERNET-BRANCA", F("Cinzel.ttf", 64), NEGRO)
    c.save(os.path.join(AQ, "fernet_cuello.png"))


def sombrilla():
    # faldón de la sombrilla: rojo con el logo 8 veces; respaldo de silla: logo solo
    W, H = 4096, 256
    im = Image.new("RGB", (W, H), ROJO)
    d = ImageDraw.Draw(im)
    for k in range(8):
        centrado(d, (k + 0.5) * W / 8, 50, "Coca-Cola", F("Yellowtail.ttf", 112), BLANCO)
    d.rectangle((0, H - 22, W, H), fill=BLANCO)
    im.save(os.path.join(AQ, "sombrilla_faldon.png"))
    r = Image.new("RGB", (512, 300), ROJO)
    centrado(ImageDraw.Draw(r), 256, 70, "Coca-Cola", F("Yellowtail.ttf", 120), BLANCO)
    r.save(os.path.join(AQ, "silla_logo.png"))


if __name__ == "__main__":
    coca(); fernet(); sombrilla(); print("ok")
