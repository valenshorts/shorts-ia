"""Miniatura del partido de a 6: los dos equipos enfrentados, tres de cada lado, con el quincho atrás (como la del partido
de los Opus). Reusa escena6.py con otras sillas. Uso: python3 miniatura6.py salida.png [ancho alto muestras]"""
import sys, os, json, re
A = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.abspath(sys.argv[1]); dims = sys.argv[2:5] or ["1280", "720", "64"]
SITIO = {  # th, R, edge, off: adelante Claude y DeepSeek, al medio ChatGPT y Qwen, atrás Gemini y Mistral
    "claude": (180, 1.66, 1.17, 0.62), "gpt": (180, 1.5, 1.12, -0.5), "gemini": (90, 1.15, 0.725, 0.56),
    "deepseek": (0, 1.66, 1.17, -0.62), "qwen": (0, 1.5, 1.12, 0.5), "mistral": (90, 1.15, 0.725, -0.56)}
s = open(os.path.join(A, "escena6.py")).read()
for k, (th, R, e, o) in SITIO.items():
    s, n = re.subn(r'("%s":\s+dict\()th=-?\d+, R=[\d.]+, edge=[\d.]+, off=-?[\d.]+' % k,
                   lambda m: f"{m.group(1)}th={th}, R={R}, edge={e}, off={o}", s)
    assert n == 1, k
g = json.load(open(os.environ["GUION_ESCENA"]))
g["hora"] = 0
g["manos"] = {k: [] for k in SITIO}
gp = SAL[:-4] + "_g.json"; json.dump(g, open(gp, "w")); os.environ["GUION"] = gp
hacia = {k: 0 for k in SITIO}
tr = {"out": SAL, "cam": [[0, -3.75, 1.62], [0, 0.6, 0.86], 27.5], "jugadas": [], "repartido": False, "sin_mazo": True,
      "pose": {"claude": {"cara": "enojo", "giro": -34}, "gpt": {"cara": "picaro", "giro": -22}, "gemini": {"cara": "picaro", "giro": 0},
               "deepseek": {"sorpresa": 1, "sudor": 1, "ceja": -1, "giro": 34}, "qwen": {"cara": "enojo", "giro": 22}, "mistral": {"cara": "enojo", "giro": 0}}}
tp = SAL[:-4] + "_t.json"; json.dump([tr], open(tp, "w"))
sys.argv = [os.path.join(A, "escena6.py"), tp, os.path.join(A, "..", "cartas"), *dims]
if os.path.exists(SAL): os.remove(SAL)
exec(compile(s, os.path.join(A, "escena6.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(A, "escena6.py")})

# ---- composición: color un poco más vivo y las dos cartas bravas adelante (como la miniatura de los Opus)
if dims[0] == "1280":
    from PIL import Image, ImageEnhance, ImageFilter, ImageDraw
    im = Image.open(SAL).convert("RGB")
    im = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.16)).enhance(1.06)).enhance(1.12).convert("RGBA")
    def pega(n, cx, y, ang, ancho=292):
        c = Image.open(os.path.join(A, "..", "cartas", n + ".png")).convert("RGBA")
        c = c.resize((ancho * 2, int(c.height * ancho * 2 / c.width)), Image.LANCZOS)
        m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 34, fill=255)
        b = Image.new("RGBA", c.size, (255, 255, 255, 255)); b.alpha_composite(c); b.putalpha(m)
        b = b.rotate(ang, Image.BICUBIC, expand=True); b = b.resize((b.width // 2, b.height // 2), Image.LANCZOS)
        so = Image.new("RGBA", im.size, (0, 0, 0, 0)); neg = Image.new("RGBA", b.size, (0, 0, 0, 190)); neg.putalpha(b.getchannel("A").point(lambda v: v * 190 // 255))
        so.paste(neg, (int(cx - b.width / 2), y + 12), neg); im.alpha_composite(so.filter(ImageFilter.GaussianBlur(16)))
        im.alpha_composite(b, (int(cx - b.width / 2), y)) if y + b.height <= 720 else im.alpha_composite(b.crop((0, 0, b.width, 720 - y)), (int(cx - b.width / 2), y))
    pega("7e", 500, 338, 9); pega("1e", 778, 338, -9)
    im.convert("RGB").save(SAL[:-4] + "_final.jpg", quality=94)
