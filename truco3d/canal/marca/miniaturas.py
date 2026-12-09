"""Plantillas de miniatura del canal de truco.
Uso como módulo: miniatura_partido(...), miniatura_torneo(...), miniatura_mano(...), portada_short(...)
Uso por consola: python3 miniaturas.py salida_carpeta  (genera los ejemplos)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca import *
from PIL import ImageEnhance

def _fondo(w, h, fondo=None, oscurecer=0.55):
    if fondo and os.path.exists(fondo):
        bg = Image.open(fondo).convert("RGB")
        k = max(w / bg.width, h / bg.height)
        bg = bg.resize((int(bg.width * k + 1), int(bg.height * k + 1)), Image.LANCZOS)
        x, y = (bg.width - w) // 2, (bg.height - h) // 2
        bg = bg.crop((x, y, x + w, y + h))
        bg = ImageEnhance.Brightness(bg).enhance(oscurecer)
        return vineta(bg, 0.6).convert("RGBA")
    return vineta(madera(w, h, 3), 0.95).convert("RGBA")

def _sello(im, cx, cy, txt, s=70, ang=-8, bg=ROJO, fg=(255, 255, 255)):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    pildora(lay, cx, cy, txt, fnt("Anton", s), bg + (255,), fg + (255,), r=s * 0.25, sh=6)
    lay = lay.rotate(ang, center=(cx, cy), resample=Image.BICUBIC)
    im.alpha_composite(lay)

def _titulo(im, x, y, lineas, s, cols=(CREMA, AMARILLO), anchor="lm", gap=0.98):
    f = fnt("Anton", s)
    for i, l in enumerate(lineas):
        texto(im, (x, y + i * s * gap), l, f, cols[i % len(cols)], stroke=int(s * 0.07), sfill=(12, 8, 6), anchor=anchor, sh=int(s * 0.06))

def miniatura_partido(salida, titulo=("EL ENVIDO", "ESTÁ PRIMERO"), marcador=("CLAUDE", 30, 28, "GPT"),
                      izq=("claude", "angry"), der=("gpt", "sweat"), sello="¡GANÓ CLAUDE!", carta_n="1e", fondo=None):
    """Partido completo (video largo). 1280x720. Títulos de 2 líneas, 2-4 palabras cada una."""
    W, H = 1280, 720
    im = _fondo(W, H, fondo)
    # disco protagonista grande a la derecha, rival chico
    a = disco(250, COL[izq[0]], NOM[izq[0]], izq[1])
    b = disco(130, COL[der[0]], NOM[der[0]], der[1])
    pegar(im, a, (W - a.width + 70, H - a.height + 90), blur=22)
    pegar(im, b, (W - 640, H - b.height + 30), blur=16)
    if carta_n:
        c = carta(carta_n, 300, -14)
        pegar(im, c, (W - 470, 20), blur=18)
    _titulo(im, 50, 120, titulo, 128)
    n1, p1, p2, n2 = marcador
    txt = f"{n1} {p1} - {p2} {n2}"
    pildora(im, 50 + ImageDraw.Draw(im).textlength(txt, font=fnt("ArchivoBlack", 42)) / 2 + 26, 400, txt,
            fnt("ArchivoBlack", 42), (15, 12, 10, 235), CREMA + (255,), sh=6)
    if sello:
        _sello(im, 250, 520, sello, 62, -6)
    im.convert("RGB").save(salida, quality=93)
    return salida

def miniatura_torneo(salida, ronda="SEMIFINAL", a=("claude", "angry"), b=("gemini", "smug"), sub="TORNEO DE IAs · TEMPORADA 1", fondo=None):
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), COL[a[0]] + (255,))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon([(W * 0.58, 0), (W, 0), (W, H), (W * 0.42, H)], fill=COL[b[0]] + (255,))
    im.alpha_composite(lay)
    im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 70)))
    vs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(vs).text((W / 2, H / 2 + 40), "VS", font=fnt("Anton", 520), fill=(0, 0, 0, 60), anchor="mm")
    im.alpha_composite(vs)
    da = disco(200, COL[a[0]], NOM[a[0]], a[1], aro=(90, 90, 96) if a[0] == "grok" else (200, 200, 200))
    db = disco(200, COL[b[0]], NOM[b[0]], b[1], aro=(90, 90, 96) if b[0] == "grok" else (200, 200, 200))
    pegar(im, da, (40 - 30, H - da.height + 40), blur=20)
    pegar(im, db, (W - db.width + 30, H - db.height + 40), blur=20)
    _titulo(im, W / 2, 95, (ronda,), 130, cols=(CREMA,), anchor="mm")
    pildora(im, W / 2, 205, sub, fnt("ArchivoBlack", 30), AMARILLO + (255,), (15, 10, 8, 255), sh=6)
    im.convert("RGB").save(salida, quality=93)
    return salida

def miniatura_mano(salida, canto="VALE CUATRO", pregunta="¿LO QUIERE?", quien=("gpt", "sweat"), cartas_n=("1e", "7e", "3o"), fondo=None):
    """Una mano picante: canto gigante + cara de pánico + las cartas."""
    W, H = 1280, 720
    im = _fondo(W, H, fondo, 0.5)
    dd = disco(230, COL[quien[0]], NOM[quien[0]], quien[1])
    pegar(im, dd, (-60, H - dd.height + 100), blur=22)
    for i, n in enumerate(cartas_n):
        c = carta(n, 235, -16 + i * 16)
        pegar(im, c, (730 + i * 140 - c.width / 2, 265 + abs(i - 1) * 18), blur=16)
    _sello(im, 860, 150, canto, 120, -5)
    _titulo(im, 860, 640, (pregunta,), 92, cols=(AMARILLO,), anchor="mm")
    im.convert("RGB").save(salida, quality=93)
    return salida

def portada_short(salida, canto="FALTA ENVIDO", arriba="27 IGUALES", abajo="¿QUIÉN GANA?", a=("claude", "angry"), b=("gpt", "smug"), fondo=None):
    """Portada vertical 1080x1920 (TikTok/Reels/Shorts). Todo dentro de la zona segura (y 260-1500, x < 920)."""
    W, H = 1080, 1920
    im = _fondo(W, H, fondo, 0.55)
    _titulo(im, W / 2 - 40, 360, (arriba,), 110, cols=(CREMA,), anchor="mm")
    da = disco(230, COL[a[0]], NOM[a[0]], a[1]); db = disco(230, COL[b[0]], NOM[b[0]], b[1])
    pegar(im, da, (W / 2 - 40 - da.width + 40, 560), blur=20)
    pegar(im, db, (W / 2 - 40 - 40, 560), blur=20)
    _sello(im, W / 2 - 40, 1240, canto, 130, -6)
    _titulo(im, W / 2 - 40, 1440, (abajo,), 96, cols=(AMARILLO,), anchor="mm")
    im.convert("RGB").save(salida, quality=93)
    return salida

def pantalla_final(salida, fondo=None):
    """Pantalla final 1280x720 (los últimos 20 s del largo): huecos para 2 videos + suscribirse."""
    W, H = 1280, 720
    im = _fondo(W, H, fondo, 0.4)
    lg = logo(330)
    pegar(im, lg, (W / 2 - lg.width / 2, 40), blur=14)
    d = ImageDraw.Draw(im)
    # huecos (YouTube pone ahí los videos; esto es guía, se ve detrás)
    for x in (60, 790):
        d.rounded_rectangle((x, 300, x + 430, 542), radius=18, outline=CREMA + (160,), width=4)
    d.ellipse((W / 2 - 75, 330, W / 2 + 75, 480), outline=AMARILLO + (220,), width=5)
    texto(im, (W / 2, 520), "SUSCRIBITE", fnt("ArchivoBlack", 30), AMARILLO, stroke=3, sfill=(10, 8, 6))
    texto(im, (W / 2, 640), "¿QUIÉN QUERÉS QUE JUEGUE EL PRÓXIMO? COMENTÁ 👇".replace(" 👇", ""), fnt("Mont900", 30), CREMA, stroke=3, sfill=(10, 8, 6))
    im.convert("RGB").save(salida, quality=93)
    return salida

def marca_de_agua(salida, tam=300, tipo="discos"):
    """Marca de agua de YouTube: PNG cuadrado con transparencia (YouTube pide 150x150 mínimo, < 1 MB)."""
    S = tam
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if tipo == "discos":
        a = disco(int(S * 0.27), COL["claude"], None, "angry"); b = disco(int(S * 0.27), COL["gpt"], None, "smug")
        im.alpha_composite(a, (int(S * 0.02), int(S / 2 - a.height / 2)))
        im.alpha_composite(b, (int(S - b.width - S * 0.02), int(S / 2 - b.height / 2)))
    elif tipo == "logo":
        lg = logo(int(S * 0.95))
        im.alpha_composite(lg, (S // 2 - lg.width // 2, S // 2 - lg.height // 2))
    elif tipo == "perfil":
        p = Image.open(os.path.join(AQUI, "renders", "perfil_versus.jpg")).convert("RGBA").resize((S, S), Image.LANCZOS)
        m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((S * 0.03, S * 0.03, S * 0.97, S * 0.97), fill=255)
        im.paste(p, (0, 0), m)
        ImageDraw.Draw(im).ellipse((S * 0.03, S * 0.03, S * 0.97, S * 0.97), outline=AMARILLO + (255,), width=int(S * 0.03))
    elif tipo == "suscribite":
        d = ImageDraw.Draw(im)
        d.ellipse((S * 0.04, S * 0.04, S * 0.96, S * 0.96), fill=(15, 12, 10, 230), outline=AMARILLO + (255,), width=int(S * 0.03))
        c = carta("1e", S * 0.5, -10)
        im.alpha_composite(c, (int(S / 2 - c.width / 2), int(S * 0.1)))
        pildora(im, S / 2, S * 0.76, "SUSCRIBITE", fnt("ArchivoBlack", S * 0.085), ROJO + (255,), (255, 255, 255, 255), sh=0)
    im.save(salida)
    return salida

def miniatura_3d(salida, fondo, titulo=("¡33 TENGO!", "(MENTIRA)"), sello="CLAUDE vs GPT", lado="izq", tam=125):
    """Miniatura sobre un primer plano 3D del render (cara real del video). lado = dónde va el texto."""
    W, H = 1280, 720
    im = _fondo(W, H, fondo, 1.05)
    x = 40 if lado == "izq" else W - 60
    anchor = "lm" if lado == "izq" else "rm"
    _titulo(im, x, 170, titulo, tam, anchor=anchor)
    if sello:
        d = ImageDraw.Draw(im); f = fnt("Anton", min(56, tam * 0.45))
        tw = d.textlength(sello, font=f)
        cx = x + tw / 2 + 30 if lado == "izq" else x - tw / 2 - 30
        _sello(im, cx, 470, sello, min(56, tam * 0.45), -5)
    im.convert("RGB").save(salida, quality=93)
    return salida

if __name__ == "__main__":
    # python3 miniaturas.py carpeta_salida [carpeta_renders]   (renders: wide.jpg, mesa.jpg, cu_claude.jpg, cu_gpt.jpg)
    out = sys.argv[1]
    R = sys.argv[2] if len(sys.argv) > 2 else ""
    rf = lambda n: os.path.join(R, n) if R and os.path.exists(os.path.join(R, n)) else None
    os.makedirs(out, exist_ok=True)
    miniatura_partido(f"{out}/mini_partido_ejemplo.jpg", fondo=rf("mesa.jpg"))
    miniatura_partido(f"{out}/mini_partido_ejemplo2.jpg", titulo=("SE GUARDÓ", "EL ANCHO"), marcador=("CLAUDE", 15, 13, "GPT"),
                      izq=("gpt", "smug"), der=("claude", "surprise"), sello="PARTIDO COMPLETO", carta_n="1e", fondo=rf("wide.jpg"))
    miniatura_torneo(f"{out}/mini_torneo_ejemplo.jpg")
    miniatura_torneo(f"{out}/mini_torneo_final.jpg", ronda="LA GRAN FINAL", a=("gpt", "angry"), b=("grok", "smug"))
    miniatura_mano(f"{out}/mini_mano_ejemplo.jpg", fondo=rf("mesa.jpg"))
    if rf("cu_gpt.jpg"):
        miniatura_3d(f"{out}/mini_3d_gpt.jpg", rf("cu_gpt.jpg"), ("¿33 TENÉS?", "MENTIROSO"), "CLAUDE vs GPT", "izq", 92)
    if rf("cu_claude.jpg"):
        miniatura_3d(f"{out}/mini_3d_claude.jpg", rf("cu_claude.jpg"), ("FALTA", "ENVIDO"), "27 IGUALES", "der")
    portada_short(f"{out}/portada_short_ejemplo.jpg", fondo=rf("mesa.jpg"))
    portada_short(f"{out}/portada_short_ejemplo2.jpg", canto="¡QUIERO!", arriba="GPT MINTIÓ", abajo="Y LO CAZARON", a=("gpt", "sweat"), b=("claude", "smug"), fondo=rf("wide.jpg"))
    pantalla_final(f"{out}/pantalla_final.jpg", fondo=rf("wide.jpg"))
    for t in ("perfil", "logo", "discos", "suscribite"):
        marca_de_agua(f"{out}/marca_de_agua_{t}.png", 300, t)
