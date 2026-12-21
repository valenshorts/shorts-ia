"""Miniatura de video LARGO (partido completo) a 1280x720, sobre renders limpios del set (sin HUD).
Estilos: "versus" (Claude | GPT en primer plano, VS al medio), "mesa" (plano general del set) y "cara" (una cara grande).
Para la cola del canal (lo que hay que correr con cada partido largo nuevo):
  python3 largo.py cola <id> <guion.json>
  → estilo "cartas" (pedido de Valentín 09/12: SIN TEXTO, mesa baja + cartas grandes de la mano del ganador). Renderiza el set (~7 min) y deja truco3d/canal/miniaturas/<id>.jpg; subir.py la carga sola con thumbnails.set.
Uso suelto: python3 largo.py salida.jpg estilo carpeta_renders "LÍNEA 1" "LÍNEA 2" ["SELLO"] [cara=gpt|claude]
Renders esperados en la carpeta: wide.png, cu_claude.png, cu_gpt.png (los arma renders_largo() con escena.py)."""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import *
from PIL import ImageEnhance

W, H = 1280, 720
TRUCO3D = os.path.abspath(os.path.join(AQUI, "..", ".."))

def _abrir(p, w, h, cx, cy, zoom=1.0, brillo=1.0):
    """Recorta un render (1920x1080) alrededor de (cx, cy) en coordenadas 0-1 y lo lleva a w x h."""
    im = Image.open(p).convert("RGB")
    k = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    x = min(max(0, int(cx * im.width - w / 2)), im.width - w)
    y = min(max(0, int(cy * im.height - h / 2)), im.height - h)
    im = im.crop((x, y, x + w, y + h))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.08)
    return ImageEnhance.Brightness(im).enhance(brillo).convert("RGBA")

def _ajustar(txt, fuente, s, ancho_max):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while s > 40 and d.textlength(txt, font=fnt(fuente, s)) > ancho_max:
        s -= 4
    return s

def _titulo(im, x, y, l1, l2, s, anchor="mm", ancho_max=1200):
    s1 = _ajustar(l1, "Anton", s, ancho_max); s2 = _ajustar(l2, "Anton", s, ancho_max)
    s = min(s1, s2) if l1 and l2 else (s1 if l1 else s2)
    f = fnt("Anton", s)
    if l1:
        texto(im, (x, y), l1, f, CREMA, stroke=int(s * .075), sfill=(12, 8, 6), anchor=anchor, sh=int(s * .07))
    if l2:
        texto(im, (x, y + s * (1.0 if l1 else 0)), l2, f, AMARILLO, stroke=int(s * .075), sfill=(12, 8, 6), anchor=anchor, sh=int(s * .07))
    return s

def _sello(im, cx, cy, txt, s=52, ang=-4, bg=ROJO):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    pildora(lay, cx, cy, txt, fnt("Anton", s), bg + (255,), (255, 255, 255, 255), r=s * .25, sh=6)
    im.alpha_composite(lay.rotate(ang, center=(cx, cy), resample=Image.BICUBIC))

def _logo(im, x, y, ancho=210, anchor="rb"):
    lg = logo(ancho)
    px = x - lg.width if anchor[0] == "r" else (x - lg.width // 2 if anchor[0] == "m" else x)
    py = y - lg.height if anchor[1] == "b" else y
    pegar(im, lg, (int(px), int(py)), off=(0, 6), blur=10, op=170)

def miniatura_largo(salida, R, l1="A 15 PUNTOS", l2="¿QUIÉN GANA?", sello="CLAUDE vs GPT", estilo="cartas", cara="gpt",
                    cartas=("3o", "7e", "1e")):
    r = lambda n: os.path.join(R, n)
    if estilo == "cartas":  # EL DE SIEMPRE (Valentín, 09/12): sin texto, mesa baja y cartas grandes en primer plano
        im = _abrir(r("baja.png"), W, H, .5, .5, 1.0)
        im = ImageEnhance.Color(im).enhance(1.15)
        im = vineta(im, .35).convert("RGBA")
        for i, (n, a) in enumerate(zip(cartas, (14, 2, -10))):
            c = carta(n, 430, a)
            pegar(im, c, (int(230 + i * 115 - c.width / 2), int(610 - c.height / 2)), off=(10, 18), blur=18, op=170)
    elif estilo == "versus":
        im = Image.new("RGBA", (W, H))
        a = _abrir(r("cu_claude.png"), 700, H, .42, .47, 1.1)
        b = _abrir(r("cu_gpt.png"), 700, H, .58, .44, 1.1)
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon([(0, 0), (700, 0), (580, H), (0, H)], fill=255)
        im.paste(b, (W - 700, 0)); im.paste(a, (0, 0), m.crop((0, 0, 700, H)))
        d = ImageDraw.Draw(im)
        d.line([(700, 0), (580, H)], fill=AMARILLO, width=12)
        im = vineta(im, .45).convert("RGBA")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle((0, 0, W, 190), fill=(0, 0, 0, 150))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))
        texto(im, (640, 410), "VS", fnt("Anton", 135), CREMA, stroke=12, sfill=(12, 8, 6), sh=12)
        _titulo(im, 640, 62, l1, "", 104)
        if l2:
            pildora(im, 640, 640, l2, fnt("Anton", 70), AMARILLO + (255,), (20, 14, 10, 255), sh=10)
        _logo(im, 18, 18, 170, "lt")
    elif estilo == "mesa":
        im = _abrir(r("wide.png"), W, H, .5, .3, 1.25, 1.0)
        im = vineta(im, .5).convert("RGBA")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle((0, 0, W, 230), fill=(0, 0, 0, 120))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))
        _titulo(im, 640, 74, l1, l2, 96, ancho_max=1100)
        if sello:
            _sello(im, 640, 640, sello, 54, -3)
        _logo(im, 1262, 702, 190)
    else:  # cara: una cara gigante a la derecha (o izquierda) y el texto del otro lado
        derecha = cara == "gpt"
        im = _abrir(r(f"cu_{cara}.png"), W, H, .55 if derecha else .45, .45, 1.25, 1.0)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        for i in range(560):
            x = i if derecha else W - 1 - i
            dd.line([(x, 0), (x, H)], fill=(10, 6, 4, int(215 * (1 - i / 560) ** 1.3)))
        im.alpha_composite(lay); im = vineta(im, .45).convert("RGBA")
        x = 44 if derecha else W - 44
        an = "lm" if derecha else "rm"
        s = _titulo(im, x, 300, l1, l2, 138, anchor=an, ancho_max=390)
        if sello:
            f = fnt("Anton", 48); tw = ImageDraw.Draw(im).textlength(sello, font=f)
            _sello(im, x + tw / 2 + 26 if derecha else x - tw / 2 - 26, 300 + s * 2 + 20, sello, 48, -4)
        _logo(im, 40 if derecha else W - 40, 26, 190, "lt" if derecha else "rt")
    im.convert("RGB").save(salida, quality=94)
    return salida

def renders_largo(guion, carpeta, muestras=40, ancho=1920, alto=1080):
    """Renderiza en Blender los fondos limpios (wide, cu_claude, cu_gpt) con las cartas de la última mano del guion.
    guion: dict con "set" y "manos" (como los guiones de truco3d). ~7 min en 4 núcleos."""
    os.makedirs(carpeta, exist_ok=True)
    g = {"formato": "h", "set": guion.get("set", "patio"), "manos": guion["manos"]}
    mc, mg = g["manos"]["claude"], g["manos"]["gpt"]
    gp = os.path.join(carpeta, "guion.json"); json.dump(g, open(gp, "w"))
    gana = guion.get("ganador", "claude"); pierde = "gpt" if gana == "claude" else "claude"
    pose = {gana: {"sonrisa": 1, "ceja": 1}, pierde: {"sorpresa": 1, "sudor": 1, "ceja": -1}}
    trab = [
        {"out": os.path.join(carpeta, "wide.png"), "cam": "WIDE", "jugadas": [mc[0], mg[0]], "repartido": True, "pose": pose},
        {"out": os.path.join(carpeta, "cu_gpt.png"), "cam": "CU_gpt", "jugadas": [mc[0]], "repartido": True,
         "pose": {"gpt": {"sorpresa": 1, "sudor": 1, "ceja": -1}}},
        {"out": os.path.join(carpeta, "cu_claude.png"), "cam": "CU_claude", "jugadas": [mc[0]], "repartido": True,
         "pose": {"claude": {"ceja": 1}}, "boca": {"claude": 1}},
    ]
    trab.append({"out": os.path.join(carpeta, "baja.png"), "cam": [[-0.35, -1.45, 0.98], [0.75, 0.15, 1.05], 24, 0],
                 "jugadas": [mc[0], mg[0], mc[1], mg[1]], "repartido": True, "pose": pose})
    tp = os.path.join(carpeta, "trabajos.json"); json.dump(trab, open(tp, "w"))
    subprocess.run([sys.executable, os.path.join(TRUCO3D, "escena.py"), tp, os.path.join(TRUCO3D, "cartas"),
                    str(ancho), str(alto), str(muestras)], check=True, env={**os.environ, "GUION": gp})
    return carpeta

def para_cola(vid, guion_path, l1="", l2="", estilo="cartas", sello="", cara="gpt"):
    """Renderiza los fondos con las cartas del guion y deja truco3d/canal/miniaturas/<vid>.jpg (subir.py la carga sola)."""
    g = json.load(open(guion_path))
    R = renders_largo(g, f"/tmp/miniatura_{vid}")
    dest = os.path.join(TRUCO3D, "canal", "miniaturas"); os.makedirs(dest, exist_ok=True)
    mano = g["manos"].get(g.get("ganador", "claude"), ["3o", "7e", "1e"])
    return miniatura_largo(os.path.join(dest, f"{vid}.jpg"), R, l1, l2, sello, estilo, cara, tuple(mano))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "cola":  # python3 largo.py cola <id> <guion.json>   (sin texto; estilos con texto: ver miniatura_largo)
        print(para_cola(a[1], a[2]))
        sys.exit()
    miniatura_largo(a[0], a[2], a[3], a[4], a[5] if len(a) > 5 else "CLAUDE vs GPT", a[1], a[6] if len(a) > 6 else "gpt")
