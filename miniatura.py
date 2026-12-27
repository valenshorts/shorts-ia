#!/usr/bin/env python3
"""Miniaturas de los Shorts (25/12, Valentín: TODOS salen con miniatura en YouTube e Instagram).
ESTILO C desde el 26/12 (lo eligió Valentín): fondo crema, círculo de color, el bicho DIBUJADO a propósito y una palabra.
Los dibujos salen de demo/papel_nuevo/2d/minic.js; este archivo es el respaldo: un cuadro del video adentro del círculo.
1080x1920, sin puteadas (YouTube no paga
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
    if d.get("estilo") == "C" and ruta(iid).exists():
        print(f"{iid}: tiene dibujo propio (demo/papel_nuevo/2d/minic.js), no la piso")
        return ruta(iid)
    lineas = [x.upper() for x in d["texto"] if x]
    if re.search(FEO, " ".join(lineas).lower()):
        raise ValueError(f"{iid}: la miniatura no puede putear: {lineas}")
    a = _cuadro(video or ROOT / "manual" / f"{iid}.mp4", d["t"])
    y0, y1 = d.get("sub", [1400, 1690])   # borra el subtítulo: funde la fila de arriba con la de abajo
    k = np.linspace(0, 1, y1 - y0)[:, None, None]
    a[y0:y1] = (a[y0 - 6:y0].mean(0)[None] * (1 - k) + a[y1:y1 + 6].mean(0)[None] * k).astype(np.uint8)
    # 26/12: estilo C (elegido por Valentín): fondo crema, el cuadro adentro de un círculo y una palabra chica arriba.
    z = d.get("zoom", 1.0)
    lado = min(W, H) / z
    x = min(max(d.get("cx", 540) - lado / 2, 0), W - lado)
    y = min(max(d.get("cy", 860) - lado / 2, 0), H - lado)
    foto = Image.fromarray(a).resize((880, 880), Image.LANCZOS, box=(x, y, x + lado, y + lado))
    g = np.linspace(0, 1, H)[:, None, None]
    im = Image.fromarray(np.broadcast_to(np.array([251, 243, 228]) * (1 - g) + np.array([243, 228, 200]) * g, (H, W, 3)).astype(np.uint8))
    masc = Image.new("L", (1760, 1760), 0)
    ImageDraw.Draw(masc).ellipse((0, 0, 1759, 1759), fill=255)
    im.paste(foto, (100, 570), masc.resize((880, 880), Image.LANCZOS))
    dr = ImageDraw.Draw(im)

    def fuente(n, peso=900):
        f = ImageFont.truetype(str(ROOT / "demo/plugin/hipopotamo/assets/Montserrat.ttf"), n)
        f.set_variation_by_axes([peso])
        return f
    palabra, n = " ".join(d["texto"]).strip().lower(), 140
    while dr.textlength(palabra, font=fuente(n, 800)) > 860:
        n -= 4
    dr.text((540, 430), palabra, font=fuente(n, 800), fill="#231A26", anchor="ms")
    dr.text((540, 1650), "B O L U D A T O S", font=fuente(22, 800), fill="#968A84", anchor="ms")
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
