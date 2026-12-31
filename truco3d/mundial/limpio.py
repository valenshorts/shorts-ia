"""La interfaz del Mundial, minimalista (31/12, Valentín: "que sea más minimalista todo"). Pisa las piezas del a 6 que ya puso duo/interfaz.py:
sin apodos, sin "HABLA", sin carteles. Quedan el nombre con sus cartas y las cartas jugadas. El subtítulo, la libreta y los textos de los puntos son los del pica pica, sin tocar."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(AQUI, "..", "canal", "marca", "fuentes"); _f = {}


def letra(s, peso=800):
    if (s, peso) not in _f: _f[s, peso] = ImageFont.truetype(f"{FU}/Mont{peso}.ttf", s)
    return _f[s, peso]


def texto(im, xy, t, f, col, a=1.0, ancla="la", sombra=1.0):          # lo usa armar.py (título y grupos)
    """Texto liso con sombra suave: se lee sobre cualquier fondo sin borde negro."""
    if a <= 0 or not t: return
    x0, y0, x1, y1 = f.getbbox(t, anchor=ancla); m = 16; w, h = int(x1 - x0) + 2 * m, int(y1 - y0) + 2 * m; X, Y = int(xy[0] + x0) - m, int(xy[1] + y0) - m
    s = Image.new("L", (w, h), 0); ImageDraw.Draw(s).text((m - x0, m - y0), t, font=f, fill=255, anchor=ancla, stroke_width=2); s = s.filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, int(v * 1.9 * sombra * a)))
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); c.paste((8, 12, 24, 255), (0, 0), s); n = Image.new("RGBA", (w, h), col[:3] + (0,)); ImageDraw.Draw(n).text((m - x0, m - y0), t, font=f, fill=col[:3] + (int(255 * a),), anchor=ancla); c.alpha_composite(n)
    p = Image.new("RGBA", im.size, (0, 0, 0, 0)) if X < 0 or Y < 0 or X + w > im.width or Y + h > im.height else None
    if p is None: im.alpha_composite(c, (X, Y))
    else: p.paste(c, (X, Y)); im.alpha_composite(p)


def aplicar(M):
    g = M.__dict__; import importlib, clip
    nuevo = getattr(importlib.import_module(clip.EP), "FECHA", 1) > 1          # 31/12 (Valentín): desde el episodio 2, una sola letra (la de los subtítulos) y cada nombre con el color de su personaje
    if nuevo:
        base = g["fuente"]; g["fuente"] = lambda n, s: base("vt", s if n == "vt" else round(s * (1.6 if s <= 26 else 1.34))); quien = {"claude": os.environ.get("IZQUIERDA"), "gpt": os.environ.get("RIVAL")}

    def color(k, vivo):
        if not nuevo: return (255, 255, 255, 255) if vivo else (176, 182, 196, 255)
        c = clip.COLOR[quien[k]][:3]
        while 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] < 118: c = tuple(v + (255 - v) * 0.12 for v in c)
        return tuple(int(v * (1 if vivo else 0.72)) for v in c) + (255,)

    def panel(lz, k, s, t, quedan, act, hab, pop=None):
        z = g["medidas"](s["mano_n"]); CP, SEP = z["cp"], z["sep"]; x0, y0, w = g["caja_panel"](k, s["mano_n"]); izq = g["PANEL"][k][0] == "izq"; yc = y0 + z["yc"]; vivo = act is None or act == k
        nom = M.CORTO[k]; f = g["fuente"]("silkb", 32 if nuevo else 26); d = ImageDraw.Draw(lz)          # 31/12 (Valentín): el nombre, con la misma letra que los textos de los puntos
        g["texto_borde"](d, (x0 if izq else x0 + w - d.textlength(nom, font=f), y0 + z["ico"] / 2 - (24 if nuevo else 14)), nom, f, color(k, vivo), borde=3)
        cs = [c for c in M.MANOS[s["mano_n"]]["cartas"][k] if c in quedan]
        for i, c in enumerate(cs):
            x = x0 + i * (CP + SEP) if izq else x0 + w - (len(cs) - i) * (CP + SEP) + SEP; im = g["carta"](c, CP) if vivo else g["tono"](c, CP, 0.55)
            if pop and c in pop:
                u = pop[c]; e = 0.6 + 0.4 * M.salir(u); j = M.con_alfa(im.resize((max(1, int(im.width * e)), max(1, int(im.height * e))), Image.BICUBIC), M.ease(u / 0.4)); lz.alpha_composite(j, (int(x + (im.width - j.width) / 2), int(yc + (im.height - j.height) / 2)))
            else: lz.alpha_composite(im, (int(x), int(yc)))

    # 31/12 (Valentín, con el episodio visto): "para sumarle los puntos, quiero que estén los textos que estuvieron en los anteriores videos, no este nuevo".
    # El "+N", quién suma, el porqué y la libreta quedan como en el pica pica (montaje6.resalte_puntos y anotador): no pisarlos acá.
    g.update(panel=panel, aviso=lambda *a, **k: None)
