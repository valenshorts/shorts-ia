"""Portadas de los shorts verticales (para TikTok), con el estilo de las del partido de a 6: la cara grande y dos renglones.
VERT=1 PARTIDO=sonnet1 python3 portadas.py <voces> <carpeta> render i/n | armar <Montserrat.ttf>
El fondo sale de los fondos verticales de la toma del que está en la portada (FONDOS=<carpeta f>), agrandado a la lente de la portada."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); os.environ["VERT"] = "1"
VOCES, SAL, MODO, ARG = sys.argv[1:5]; sys.argv = ["p", VOCES, SAL, "nada"]
import partido as X
P = [("M9", 376.5, "claude", "VALE CUATRO", "Y DOS ANCHOS"), ("M2", 74.5, "claude", "UN SEIS", "DE CARNADA"), ("M7", 272.0, "gpt", "TRUCO", "CON UN CUATRO"), ("M4", 161.0, "claude", "RETRUCO", "DE MENTIRA"),
     ("M8", 289.6, "claude", "SE HIZO", "EL MUERTO"), ("M5", 177.0, "claude", "A LA PESCA", "CON 29"), ("M1", 53.0, "claude", "MINTIÓ Y LE", "SALIÓ MAL"), ("M6", 230.4, "claude", "28 SON", "MEJORES")]
os.makedirs(SAL, exist_ok=True)
if MODO == "render":
    import mesa
    i, n = (int(x) for x in ARG.split("/"))
    for s, k in ((1, "claude"), (-1, "gpt")): mesa.CAMS[f"portada_{k}"] = ((0.66 * s, -1.10, 1.46), (-0.74 * s, 0.0, 1.174), 42.9); mesa.ABRE[f"portada_{k}"] = 30
    for idn, t, k, *_ in P[i::n]:
        X.CAM_FIJA = f"portada_{k}"; h = X.toma(t)[1][2]
        r = f"{SAL}/{idn}.png"
        if not os.path.exists(r): os.environ.update(ANCHO="1080", MUESTRAS="16"); E = X.crear_escena(X.mano_en(t), h, False); E.poner(t); mesa.camara(f"portada_{k}"); E.render(r)
else:
    from PIL import Image, ImageDraw, ImageFont
    def fuente(txt, ancho, tope):
        for z in range(tope, 40, -2):
            f = ImageFont.truetype(ARG, z); f.set_variation_by_axes([900])
            if f.getlength(txt) <= ancho: return f
    for idn, t, k, a, b in P:
        f0 = Image.open(f"{os.environ['FONDOS']}/fondo_{X.toma(t)[1][2]}_{k}.png").convert("RGB"); W, H = f0.size; w, h = W / 1.435, H / 1.435; im = f0.resize((1080, 1920), Image.LANCZOS, box=((W - w) / 2, (H - h) * 0.47, (W + w) / 2, (H - h) * 0.47 + h)); c = Image.open(f"{SAL}/{idn}.png").convert("RGBA"); im.paste(c, (0, 0), c)
        m = Image.new("L", (1, 1920), 0); [m.putpixel((0, y), int(255 * min(1, max(0, (y - 1090) / 190)))) for y in range(1920)]; im.paste(Image.new("RGB", im.size, (22, 18, 34)), (0, 0), m.resize(im.size)); d = ImageDraw.Draw(im); y = 1310
        for tx, col in ((a, (255, 255, 255)), (b, (255, 212, 48))):
            f = fuente(tx, 900, 200); d.text((540, y), tx, font=f, fill=col, anchor="ma", stroke_width=14, stroke_fill=(14, 11, 22)); y += int(f.size * 1.08)
        im.save(f"{SAL}/SONNET1-{idn}.jpg", quality=93)
