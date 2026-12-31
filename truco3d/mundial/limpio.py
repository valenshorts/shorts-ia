"""La interfaz del Mundial, minimalista (31/12, Valentín: "que sea más minimalista todo"). Pisa las piezas del a 6 que ya puso duo/interfaz.py:
sin letra pixelada, sin apodos, sin "HABLA", sin carteles. Quedan el nombre con sus cartas, las cartas jugadas, la libreta y el subtítulo."""
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(AQUI, "..", "canal", "marca", "fuentes"); _f = {}


def letra(s, peso=800):
    if (s, peso) not in _f: _f[s, peso] = ImageFont.truetype(f"{FU}/Mont{peso}.ttf", s)
    return _f[s, peso]


def texto(im, xy, t, f, col, a=1.0, ancla="la", sombra=1.0):
    """Texto liso con sombra suave: se lee sobre cualquier fondo sin borde negro."""
    if a <= 0 or not t: return
    x0, y0, x1, y1 = f.getbbox(t, anchor=ancla); m = 16; w, h = int(x1 - x0) + 2 * m, int(y1 - y0) + 2 * m; X, Y = int(xy[0] + x0) - m, int(xy[1] + y0) - m
    s = Image.new("L", (w, h), 0); ImageDraw.Draw(s).text((m - x0, m - y0), t, font=f, fill=255, anchor=ancla, stroke_width=2); s = s.filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, int(v * 1.9 * sombra * a)))
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); c.paste((8, 12, 24, 255), (0, 0), s); n = Image.new("RGBA", (w, h), col[:3] + (0,)); ImageDraw.Draw(n).text((m - x0, m - y0), t, font=f, fill=col[:3] + (int(255 * a),), anchor=ancla); c.alpha_composite(n)
    p = Image.new("RGBA", im.size, (0, 0, 0, 0)) if X < 0 or Y < 0 or X + w > im.width or Y + h > im.height else None
    if p is None: im.alpha_composite(c, (X, Y))
    else: p.paste(c, (X, Y)); im.alpha_composite(p)


def aplicar(M):
    g = M.__dict__

    def panel(lz, k, s, t, quedan, act, hab, pop=None):
        z = g["medidas"](s["mano_n"]); CP, SEP = z["cp"], z["sep"]; x0, y0, w = g["caja_panel"](k, s["mano_n"]); izq = g["PANEL"][k][0] == "izq"; yc = y0 + z["yc"]; vivo = act is None or act == k
        texto(lz, (x0 if izq else x0 + w, y0 + z["ico"] / 2 + 2), g["NOMBRE_LINDO"][k], letra(25), (255, 255, 255) if vivo else (176, 182, 196), ancla="lm" if izq else "rm")
        cs = [c for c in M.MANOS[s["mano_n"]]["cartas"][k] if c in quedan]
        for i, c in enumerate(cs):
            x = x0 + i * (CP + SEP) if izq else x0 + w - (len(cs) - i) * (CP + SEP) + SEP; im = g["carta"](c, CP) if vivo else g["tono"](c, CP, 0.55)
            if pop and c in pop:
                u = pop[c]; e = 0.6 + 0.4 * M.salir(u); j = M.con_alfa(im.resize((max(1, int(im.width * e)), max(1, int(im.height * e))), Image.BICUBIC), M.ease(u / 0.4)); lz.alpha_composite(j, (int(x + (im.width - j.width) / 2), int(yc + (im.height - j.height) / 2)))
            else: lz.alpha_composite(im, (int(x), int(yc)))

    def subt(lz, s, t, etiqueta=True, y1=None):
        p = s["texto"].split(); d = ImageDraw.Draw(lz); f = letra(50 if s.get("canto") and not s.get("respuesta") else 43); L = g["lineas_texto"](d, p, f, g["ANCHO_SUBT"]); vis = g["palabras_vistas"](s, t, len(p)); y1 = y1 or 1040; a = M.ease((t - s["t0"]) / 0.12); n0 = 0; paso = int(f.size * 1.18)
        for j, l in enumerate(L[-2:] if len(L) > 2 else L):
            n = max(0, min(len(l), vis - n0)); n0 += len(l)
            if n: x = g["CX_SUBT"] - d.textlength(" ".join(l), font=f) / 2; texto(lz, (x, y1 - paso * (min(2, len(L)) - j)), " ".join(l[:n]), f, (255, 255, 255), a)

    def resalte_puntos(lz, ov, s, t, pts, p_ant, u_p):
        a, b = s["tramo"]; k = M.ease((t - a) / 0.25) * (1 - M.ease((t - (b - 0.3)) / 0.3)); eq = s["eq"]; col = M.COL[M.EQUIPOS[eq][0]]; AX, AY, AW, AH = g["AX"], g["AY"], g["AW"], g["AH"]
        capa = Image.new("RGBA", (M.W, M.H), (0, 0, 0, int(95 * k))); ImageDraw.Draw(capa).rectangle((AX - 14, AY - 10, AX + AW + 14, AY + AH + 14), fill=(0, 0, 0, 0)); lz.alpha_composite(capa.filter(ImageFilter.GaussianBlur(10))); g["anotador"](ov, pts, p_ant, u_p, resalta=eq, brillo=k * 0.6)
        tl, D = t - s["t0"], s["t1"] - s["t0"]; sig = s is not M.SEGS[-1] and M.SEGS[M.SEGS.index(s) + 1]["tipo"] == "puntos"; al = M.ease(tl / 0.22) * (1 if not sig else 1 - M.ease((tl - (D - 0.15)) / 0.15)) * k; xr = AX - 34 + 30 * (1 - M.ease(tl / 0.3))
        texto(ov, (xr, AY + 66), f"+{s['suma']}", letra(84, 900), col, al, "ra"); m = (s.get("motivo") or "").lower(); texto(ov, (xr, AY + 168), m[:1].upper() + m[1:], letra(27, 500), (255, 255, 255), al, "ra")

    g["NOMBRE_LINDO"] = {k: M.CORTO[k] for k in M.ORDEN}
    try:
        import sys; sys.path.append(AQUI); from equipos import IAS; g["NOMBRE_LINDO"] = {k: next((v["dice"] for v in IAS.values() if v["nombre"] == M.CORTO[k]), M.CORTO[k]) for k in M.ORDEN}
    except ImportError: pass
    g["fuente"] = lambda n, z: letra(int(z * (1.0 if n == "vt" else 0.95)), 500 if n in ("vt", "silk") else 800)
    g.update(panel=panel, subt=subt, resalte_puntos=resalte_puntos, aviso=lambda *a, **k: None)
