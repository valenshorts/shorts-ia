"""La interfaz del Mundial, minimalista (31/12, Valentín: "que sea más minimalista todo"). Pisa las piezas del a 6 que ya puso duo/interfaz.py:
sin apodos, sin "HABLA", sin carteles. Quedan el nombre con sus cartas y las cartas jugadas. El subtítulo, la libreta y los textos de los puntos son los del pica pica, sin tocar."""
from PIL import Image, ImageDraw


def aplicar(M):
    g = M.__dict__

    def panel(lz, k, s, t, quedan, act, hab, pop=None):
        z = g["medidas"](s["mano_n"]); CP, SEP = z["cp"], z["sep"]; x0, y0, w = g["caja_panel"](k, s["mano_n"]); izq = g["PANEL"][k][0] == "izq"; yc = y0 + z["yc"]; vivo = act is None or act == k
        nom = M.CORTO[k]; f = g["fuente"]("silkb", 26); d = ImageDraw.Draw(lz)          # 31/12 (Valentín): el nombre, con la misma letra que los textos de los puntos
        g["texto_borde"](d, (x0 if izq else x0 + w - d.textlength(nom, font=f), y0 + z["ico"] / 2 - 14), nom, f, (255, 255, 255, 255) if vivo else (176, 182, 196, 255), borde=3)
        cs = [c for c in M.MANOS[s["mano_n"]]["cartas"][k] if c in quedan]
        for i, c in enumerate(cs):
            x = x0 + i * (CP + SEP) if izq else x0 + w - (len(cs) - i) * (CP + SEP) + SEP; im = g["carta"](c, CP) if vivo else g["tono"](c, CP, 0.55)
            if pop and c in pop:
                u = pop[c]; e = 0.6 + 0.4 * M.salir(u); j = M.con_alfa(im.resize((max(1, int(im.width * e)), max(1, int(im.height * e))), Image.BICUBIC), M.ease(u / 0.4)); lz.alpha_composite(j, (int(x + (im.width - j.width) / 2), int(yc + (im.height - j.height) / 2)))
            else: lz.alpha_composite(im, (int(x), int(yc)))

    # 31/12 (Valentín, con el episodio visto): "para sumarle los puntos, quiero que estén los textos que estuvieron en los anteriores videos, no este nuevo".
    # El "+N", quién suma, el porqué y la libreta quedan como en el pica pica (montaje6.resalte_puntos y anotador): no pisarlos acá.
    g.update(panel=panel, aviso=lambda *a, **k: None)
