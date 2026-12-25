#!/usr/bin/env python3
"""Miniaturas de los Shorts (25/12, Valentín: TODOS salen con miniatura en YouTube e Instagram).
Un cuadro del video sin subtítulo + dos líneas cortas (la segunda amarilla), 1080x1920, sin puteadas (YouTube no paga
si la miniatura putea). Todo lo importante va entre y=240 y y=1680: la grilla de Instagram y TikTok recorta a 3:4.
Datos en miniaturas.json: {"206": {"t": 4.9, "texto": ["OJO GRANDE,", "CEREBRO CHICO"], "zoom": 1.1, "cx": 540, "cy": 800}}
Salen en manual/miniaturas/<id>.jpg; de ahí las toman miniaturas_yt.py (YouTube) y crosspost.py (Instagram).
Uso: python3 miniatura.py <id> [<id> …]   (video en manual/<id>.mp4)"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIR = ROOT / "manual" / "miniaturas"
W, H = 1080, 1920
FEO = r"p[u*#]ta|p[u*#]to|mierd|m[*#]erd|forr[oa]|conch|c[*#]nch|sorete|pelotud|bolud|cog[eé]|cag[aoó]|culo|verga|pij[ao]|\borto"


def datos():
    p = ROOT / "miniaturas.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def ruta(iid):
    return DIR / f"{iid}.jpg"


def _auto(iid):
    """Si nadie la diseñó: el gancho (segundo 2,6) y el título de YouTube partido en dos."""
    ideas = {str(i["id"]): i for i in json.loads((ROOT / "ideas.json").read_text(encoding="utf-8"))}
    i = ideas.get(iid, {})
    pal = re.sub(r"[^\w\s,.¿?¡!%áéíóúñü-]", "", i.get("yt_title") or i.get("title") or "").split()
    pal = [p for p in pal if not re.search(FEO, p.lower())][:7]
    m = (len(pal) + 1) // 2
    return {"t": 2.6, "texto": [" ".join(pal[:m]), " ".join(pal[m:])]}


def _cuadro(video, t):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-vf",
                          f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()


def hacer(iid, video=None):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    iid = str(iid)
    d = datos().get(iid) or _auto(iid)
    lineas = [x.upper() for x in d["texto"] if x]
    if re.search(FEO, " ".join(lineas).lower()):
        raise ValueError(f"{iid}: la miniatura no puede putear: {lineas}")
    a = _cuadro(video or ROOT / "manual" / f"{iid}.mp4", d["t"])
    y0, y1 = d.get("sub", [1400, 1690])   # borra el subtítulo: funde la fila de arriba con la de abajo
    k = np.linspace(0, 1, y1 - y0)[:, None, None]
    a[y0:y1] = (a[y0 - 6:y0].mean(0)[None] * (1 - k) + a[y1:y1 + 6].mean(0)[None] * k).astype(np.uint8)
    z = d.get("zoom", 1.12)
    w, h = W / z, H / z
    x = min(max(d.get("cx", 540) - w / 2, 0), W - w)
    y = min(max(d.get("cy", 860) - h / 2, 0), H - h)
    im = Image.fromarray(a).resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))
    g = np.clip((np.arange(H) - 1020) / 420, 0, 1) ** 1.2 * 215   # sombra de abajo, para que el texto se lea
    im.paste((8, 10, 26), (0, 0), Image.fromarray(np.repeat(g.astype(np.uint8)[:, None], W, 1)))
    dr = ImageDraw.Draw(im)

    def fuente(n):
        f = ImageFont.truetype(str(ROOT / "demo/plugin/hipopotamo/assets/Montserrat.ttf"), n)
        f.set_variation_by_axes([900])
        return f
    tam = []
    for s in lineas:
        n = 190
        while dr.textlength(s, font=fuente(n)) > 940:
            n -= 4
        tam.append(n)
    y = 1640
    for s, n, col in reversed(list(zip(lineas, tam, ["#FFFFFF", "#FFD22E"][-len(lineas):]))):
        dr.text((540, y), s, font=fuente(n), fill=col, anchor="ms", stroke_width=max(8, n // 14), stroke_fill="#0A0C1E")
        y -= int(n * .75) + 46
    if d.get("suscriptor"):   # regla del suscriptor: que se note
        dr.rounded_rectangle((14, 14, W - 14, H - 14), 40, outline="#FFD22E", width=12)
        dr.rounded_rectangle((190, 262, 890, 346), 42, fill="#FFD22E")
        dr.text((540, 304), "PEDIDO DE SUSCRIPTOR", font=fuente(44), fill="#0A0C1E", anchor="mm")
    DIR.mkdir(parents=True, exist_ok=True)
    im.save(ruta(iid), quality=93)
    return ruta(iid)


def asegurar(iid, video):
    """La usa generate.py al subir: si no hay miniatura diseñada, hace una automática. Nunca frena la publicación."""
    try:
        return ruta(iid) if ruta(iid).exists() else hacer(iid, video)
    except Exception as e:
        print(f"::warning::Miniatura {iid}: {e}", flush=True)


if __name__ == "__main__":
    for i in sys.argv[1:]:
        print(hacer(i))
