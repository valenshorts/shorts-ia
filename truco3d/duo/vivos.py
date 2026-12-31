"""Shorts "vivos" (31/12). Valentín: "hacer los shorts más piola... analizá los que más visitas tuvieron y generá todos así".
Lo que mostraron los números (stats/truco_numeros.json): ganan los que abren con alguien hablando de cerca y sin vueltas. Entonces:
  1. arranque en frío: la cara del que hace el canto más fuerte de ESA mano, gritándolo desde el cuadro 0. Sin negro, sin cartel, sin "30 segundos antes";
  2. un golpe de corte y derecho a la jugada: sin reparto ni presentación;
  3. cierre corto con la pregunta.
Sirve para el mano a mano y para las manos del Mundial (LUGAR=salon). Vertical de verdad, con la interfaz del pica pica de siempre.

  vivos.sh <id> probar | fondos i/n | actores i/n | cuadros 0.3,5,12 | montar | portada
Los tramos están en vivos.json, en segundos de la mano (vivos.sh <id> ver los lista). Tienen que empezar y terminar en una toma."""
import json, math, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); os.environ["VERT"] = "1"
VOCES, SAL, MODO, ID = sys.argv[1:5]; ARG = sys.argv[5] if len(sys.argv) > 5 else "0/1"
sys.argv = ["vivos.py", VOCES, SAL, "nada"]
import numpy as np
import partido as X
from PIL import Image, ImageDraw, ImageFilter
M, FPS, SR = X.M, X.FPS, X.M.SR
C = next(c for c in json.load(open(f"{AQUI}/vivos.json", encoding="utf-8")) if c["id"] == ID)
X.interfaz.una_letra(M); SALON = os.environ["LUGAR"] == "salon"; X.LAZO = 12; M.P["clip"] = True          # sin fundidos y con la pista de voces sola: el fondo se mezcla acá
D_FIN, D_GANCHO, D_SUSC = 1.9, 2.6, 2.8
_b = sorted({s["t0"] for s in M.SEGS} | {s["t1"] for s in M.SEGS})


def toma_exacta(x):
    y = min(_b, key=lambda v: abs(v - x)); assert abs(y - x) < 0.03, f"{ID}: {x} no empieza ni termina una toma (la más cerca: {y:.2f})"; return y


FRIO = next(s for s in M.SEGS if abs(s["t0"] - toma_exacta(C["frio"])) < 1e-6); QUIEN = FRIO["quien"]
F0, F1 = FRIO["t0"], min(FRIO["t1"], C.get("frio_a", 1e9))
X.ACT[QUIEN].grito = (FRIO["voz0"], FRIO["voz0"] + FRIO["dv"]) if "voz0" in FRIO else None          # el canto del arranque, con la cara más jugada
TRAMOS = [(toma_exacta(a), toma_exacta(b)) for a, b in C["tramos"]]
PIEZAS = [(F0, F1, "frio")] + [(a, b, "mano") for a, b in TRAMOS]
nf = lambda t: int(round(t * M.FPS))
LINEA = [(k, f) for a, b, k in PIEZAS for f in range(nf(a), nf(b))]          # qué cuadro de la mano se ve en cada cuadro del short
DUR = len(LINEA) / M.FPS
_i0 = nf(F1) - nf(F0)
entero = lambda s: any(a - 0.02 <= s["voz0"] and s["voz0"] + s["dv"] <= b + 0.05 for a, b in TRAMOS)
RELATO = [s for s in M.SEGS if s["tipo"] == "narra" and entero(s)]
MUDOS = [s for s in M.SEGS if s["tipo"] == "narra" and not entero(s)]          # lo que quedaría cortado no se escucha ni se lee


SERIE = C["partido"].startswith("m_"); SUSC = "Y SEGUÍ EL MUNDIAL" if SERIE else "Y NO TE PIERDAS UNA MANO"


def _cuando_susc():
    """El recordatorio de suscribirse va una vez, a un poco más de la mitad de la mano, y nunca arriba de un puntaje (ahí la pantalla se oscurece)."""
    S = [M.seg_en(f / M.FPS) for _, f in LINEA]; n = int(D_SUSC * M.FPS); ini = _i0 + int((D_GANCHO + 0.4) * M.FPS); meta = _i0 + int(0.52 * (len(LINEA) - _i0))
    pesa = [9 if s["tipo"] == "puntos" else 1 if s.get("canto") and not s.get("respuesta") else 0 for s in S]          # tampoco arriba de un canto, si se puede
    c = [(sum(pesa[j:j + n:6]), abs(j - meta), j) for j in range(ini, len(LINEA) - n, 3)]; c = [x for x in c if 9 not in pesa[x[2]:x[2] + n]]; return min(c, key=lambda x: (x[0], x[1]))[2] / M.FPS if c else None


T_SUSC = _cuando_susc()


def suscribite(im, r):
    """Abajo de las cartas, en la franja libre: no toca ni el gancho, ni los subtítulos, ni la jugada."""
    a = M.ease(r / 0.18) * (1 - M.ease((r - D_SUSC + 0.2) / 0.2)); capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa); f = M.fuente("silkb", 32); w1, w2 = d.textlength("SUSCRIBITE", font=f), d.textlength(SUSC, font=f)
    x = M.CX - (w1 + w2 + 46) / 2; y = 1582 + int(14 * (1 - M.ease(r / 0.18))); d.rectangle((x, y, x + w1 + 28, y + 50), fill=(226, 38, 38, 255), outline=(0, 0, 0, 255), width=3)
    M.texto_borde(d, (x + 14, y + 5), "SUSCRIBITE", f, (255, 255, 255, 255), borde=2); M.texto_borde(d, (x + w1 + 46, y + 5), SUSC, f, (255, 236, 140, 255), borde=4); im.alpha_composite(M.con_alfa(capa, a))


def cuadros_3d(): return sorted({min(int(f / M.FPS * FPS + 1e-6), int(X.TOTAL * FPS) - 1) for _, f in LINEA})


def centrado(d, cx, y, txt, tam, col, borde, ancho, letra="silkb"):
    f = M.fuente(letra, tam)
    while d.textlength(txt, font=f) > ancho: tam -= 2; f = M.fuente(letra, tam)
    M.texto_borde(d, (cx - d.textlength(txt, font=f) / 2, y), txt, f, col, borde=borde); return tam


def nombres(d, y, tam=40):
    """CHATGPT vs COPILOT, cada uno con su color."""
    f, g = M.fuente("silkb", tam), M.fuente("silk", tam - 10); P = [(M.CORTO["claude"].upper(), f, M.COL["claude"]), (" vs ", g, (255, 255, 255)), (M.CORTO["gpt"].upper(), f, M.COL["gpt"])]; w = sum(d.textlength(t, font=q) for t, q, _ in P)
    if w > 800: return nombres(d, y, tam - 2)
    x = 540 - w / 2
    for t, q, c in P: M.texto_borde(d, (x, y + (tam - q.size) * 0.7), t, q, c + (255,), borde=4); x += d.textlength(t, font=q)


def cuadro_frio(f):
    """La cara gritando y el canto enorme. Nada más en pantalla."""
    u = (f - nf(F0)) / M.FPS; im = X.base(f).convert("RGB"); z = 1.05 + 0.09 * math.exp(-u / 0.13) + 0.025 * u
    q = u * 38; im = M.zoom(im, z, 0.5, 0.42, dx=7 * math.sin(q) * math.exp(-u / 0.16), dy=5 * math.cos(q * 1.3) * math.exp(-u / 0.16)).convert("RGBA")
    d = ImageDraw.Draw(im); nombres(d, 262)
    y = 1100; tam = 150
    for l in C["canto"]:
        f_ = M.fuente("silkb", tam)
        while ImageDraw.Draw(im).textlength(l, font=f_) > 770: tam -= 2; f_ = M.fuente("silkb", tam)
    e = 1 + 0.22 * math.exp(-u / 0.07) * (1 if u > 0 else 0)
    for l in C["canto"]: centrado(d, M.CX, y, l, int(tam * min(e, 780 / max(1, d.textlength(l, font=M.fuente("silkb", tam))))), M.COL[QUIEN] + (255,), 10, 790); y += int(tam * 1.02)
    if len(FRIO["texto"].split()) > len(" ".join(C["canto"]).split()): M.subt(im, FRIO, f / M.FPS, etiqueta=False, y1=1590)          # dice algo más que el canto: se lee abajo
    return im


def relato(im, t):
    """El relato de Valentín, como en el episodio: su etiqueta y palabra por palabra (los subtítulos no se cambian)."""
    for s in RELATO:
        if not s["voz0"] <= t < s["voz0"] + s["dv"] + 0.25: continue
        d = ImageDraw.Draw(im); P = s["texto"].split(); f = M.fuente("vt", 58); ls = M.lineas_texto(d, P, f, M.ANCHO_SUBT); n = M.palabras_vistas(s, t, len(P)); y = 1326 - 54 * len(ls); g = M.fuente("silk", 20); et = "RELATO DE VALENTÍN"; w = d.textlength(et, font=g); x = M.CX_SUBT - w / 2
        d.rounded_rectangle((x - 24, y - 27, x - 10, y - 7), 7, fill=(255, 70, 70), outline=(0, 0, 0), width=2); M.texto_borde(d, (x, y - 30), et, g, (255, 224, 110, 255), borde=3)
        for l in ls:
            v = " ".join(l[:max(0, n)]); n -= len(l)
            if v: M.texto_borde(d, (M.CX_SUBT - d.textlength(" ".join(l), font=f) / 2, y), v, f, (255, 255, 255, 255), borde=4)
            y += 54


def cuadro(j):
    k, f = LINEA[j]; M.FUERA_ZONA.clear()
    if k == "frio": im = cuadro_frio(f)
    else:
        im = X.cuadro(f).convert("RGBA"); relato(im, f / M.FPS); r = (j - _i0) / M.FPS
        if r < D_GANCHO and C.get("gancho"):          # el gancho, arriba, entre la libreta y las cartas jugadas
            a = M.ease((r + 0.10) / 0.2) * (1 - M.ease((r - D_GANCHO + 0.25) / 0.25)); capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa); y = 262
            for l in C["gancho"]: y += int(centrado(d, 536, y, l, 58, (255, 236, 140, 255), 6, 520) * 1.12)
            im.alpha_composite(M.con_alfa(capa, a))
        if T_SUSC is not None and 0 <= j / M.FPS - T_SUSC < D_SUSC: suscribite(im, j / M.FPS - T_SUSC)
        if r < 0.16: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(170 * (1 - r / 0.16)))))          # golpe de corte
    assert not M.FUERA_ZONA, f"{ID}, {j / M.FPS:.2f} s: texto fuera de la zona segura: {M.FUERA_ZONA[:3]}"
    return im.convert("RGB")


def fondo_final():
    u = X.cuadro(LINEA[-1][1]).convert("RGB"); return Image.blend(u.filter(ImageFilter.GaussianBlur(14)), Image.new("RGB", u.size, (8, 8, 12)), 0.55).convert("RGBA")


def final(u, base):
    M.FUERA_ZONA.clear(); im = base.copy(); d = ImageDraw.Draw(im); y = 640; e = 1 + 0.12 * math.exp(-u / 0.07)
    ls = [" ".join(l) for l in M.lineas_texto(d, C["cierre"].split(), M.fuente("silkb", 84), 790)]
    for l in ls: centrado(d, M.CX, y, l, int(84 * e), (255, 236, 140, 255), 8, 790); y += 98
    y = max(y + 60, 880)
    f = M.fuente("silkb", 60); w = d.textlength("SUSCRIBITE", font=f); d.rectangle((M.CX - w / 2 - 26, y, M.CX + w / 2 + 26, y + 92), fill=(226, 38, 38, 255), outline=(0, 0, 0, 255), width=4); M.texto_borde(d, (M.CX - w / 2, y + 10), "SUSCRIBITE", f, (255, 255, 255, 255), borde=3); y += 118
    for l, t, c in ((SUSC, 46, (255, 255, 255)), ("PROYECTO TRUCO EN YOUTUBE", 40, M.COL["gpt"])): centrado(d, M.CX, y, l, t, c + (255,), 5, 790); y += 66
    assert not M.FUERA_ZONA, M.FUERA_ZONA[:3]
    return im.convert("RGB")


# ---------------------------------------------------------------- sonido
def _wav(r):
    return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", r, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()


def soplido(d=0.34):
    """Pasada de aire para el golpe de corte: ruido que sube y baja de tono, hecho acá."""
    n = int(d * SR); r = np.random.default_rng(31).normal(size=n); t = np.arange(n) / n; out = np.zeros(n)
    for a, fc in ((0.0, 700), (0.33, 1900), (0.66, 1100)):
        F = np.fft.rfft(r); fr = np.fft.rfftfreq(n, 1 / SR); out += np.fft.irfft(F * np.exp(-((np.log10(fr + 1) - math.log10(fc)) / 0.22) ** 2), n) * np.exp(-((t - a - 0.17) / 0.2) ** 2)
    return (out / np.abs(out).max() * np.sin(np.pi * t) ** 1.4).astype(np.float32)


def sonido(sal):
    import wave
    for s in MUDOS: s.pop("i", None)
    p = np.asarray(M.audio(), np.float32); L = []
    for a, b, _ in PIEZAS:
        x = p[int(nf(a) / M.FPS * SR):int(nf(b) / M.FPS * SR)].copy(); k = int(0.010 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); L.append(x)
    voz = np.concatenate(L); TOT = DUR + D_FIN; N = int(TOT * SR); voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
    fx = np.zeros(N, np.float32); g = _wav(f"{M.K}/sonidos/golpe.wav"); g = g / np.abs(g).max(); poner = lambda x, t, v: fx.__setitem__(slice(int(t * SR), min(N, int(t * SR) + len(x))), fx[int(t * SR):min(N, int(t * SR) + len(x))] + x[:max(0, min(N, int(t * SR) + len(x)) - int(t * SR))] * v)
    poner(g, 0.0, 0.42); s = soplido(); t_c = _i0 / M.FPS; poner(s, max(0, t_c - 0.20), 0.13); poner(g, DUR, 0.30)
    r = f"{M.K}/sonidos/" + ("bodegon.wav" if os.environ["LUGAR"] in ("salon", "bodegon") else "chicharras.wav"); a = _wav(r); a = a / (np.sqrt((a ** 2).mean()) + 1e-9)
    e = np.abs(voz); q = int(0.12 * SR); c = np.cumsum(np.insert(e.astype(np.float64), 0, 0)); e = np.concatenate([(c[q:] - c[:-q]) / q, np.zeros(q - 1)]); duck = 1 - 0.45 * np.clip(e / (np.percentile(e[e > 1e-4], 90) + 1e-9), 0, 1)
    est = np.stack([voz + fx + np.resize(np.roll(a, -int(d * SR)), N) * 0.030 * duck for d in (3.0, 10.3)], 1).astype(np.float32); est *= np.clip((TOT - np.arange(N) / SR) / 0.25, 0, 1)[:, None]; est *= 0.89 / (np.abs(est).max() + 1e-9)
    with wave.open(sal, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((est * 32767).astype(np.int16).tobytes())


def main():
    i, n = (int(x) for x in ARG.split("/")) if "/" in ARG else (0, 1); fr = cuadros_3d(); usados = sorted({(X.toma(f / FPS)[1][2], X.toma(f / FPS)[1][1]) for f in fr}); K_PORT = f"portada_{C.get('portada_quien', QUIEN)}"; t_port = C.get("portada_t", FRIO["voz0"] + 0.32)
    if MODO == "ver":
        for s in M.SEGS: print(f"{s['t0']:7.2f} {s['t1'] - s['t0']:5.2f} {s['tipo']:8} {s.get('quien') or '':8} {X.toma(s['t0'] + 0.01)[1][1]:13} {'(P) ' if s.get('piensa') else ''}{s.get('texto', '')} {s.get('tira', '')} {s.get('canto') or ''}")
    elif MODO == "probar":
        M.validar_vertical(0, X.TOTAL); assert not FRIO.get("piensa") and X.toma(F0 + 0.02)[1][1] in ("claude", "gpt", "hombro_claude", "hombro_gpt"), "el arranque en frío tiene que ser un canto en voz alta y de cerca"
        assert any(a - 1e-6 <= F0 and FRIO["t1"] <= b + 1e-6 for a, b in TRAMOS), "el canto del arranque tiene que estar después en la mano"
        print(f"{ID}: {DUR + D_FIN:.1f} s; frío {FRIO['texto']!r} ({F1 - F0:.1f} s); {len(fr)} cuadros; {usados}; sin relato: {[s['texto'] for s in MUDOS]}")
    elif MODO == "fondos":
        import bpy, mesa
        os.makedirs(f"{SAL}/f", exist_ok=True); E = None
        if SALON:
            import salon
            os.environ.update(ANCHO=os.environ.get("ANCHO_F", "608"), MUESTRAS=os.environ.get("MUESTRAS_F", "18")); L = [(h, c, j) for h, c in usados for j in range(X.LAZO)][i::n]
            for h, c, j in L:
                r = f"{SAL}/f/fondo_{h}_{c}_{j:02d}.jpg"
                if os.path.exists(r): continue
                if E is None: E = X.crear_escena(0, h, True); E.poner(0.5); bpy.context.scene.render.image_settings.file_format = "JPEG"; bpy.context.scene.render.image_settings.quality = 93
                salon.posar_gente(j / X.FPS_LAZO, 38 if c in ("general", "muestra") or c.startswith("alta") else 24); mesa.camara(c); E.render(r)
        else:
            for h, c in usados[i::n]: E = X.crear_escena(0, h, True, float(os.environ.get("DETALLE", 1))); X.CAM_FIJA = c; E.poner(0.5); mesa.camara(c); E.render(f"{SAL}/f/fondo_{h}_{c}.png")
        print("fondos listos", flush=True)
    elif MODO in ("actores", "algunos"):
        import mesa
        os.makedirs(f"{SAL}/a", exist_ok=True); E = None; t0 = time.time(); X.CAM_FIJA = None
        fr = sorted({LINEA[int(float(x) * M.FPS)][1] // (M.FPS // FPS) for x in ARG.split(",")}) if MODO == "algunos" else [f for j, f in enumerate(fr) if (j // 20) % n == i]
        for f in fr:
            r = f"{SAL}/a/a{f:05d}.png"; t = f / FPS; _, (_, cam, hora) = X.toma(t); q = X.mano_en(t)
            if os.path.exists(r): continue
            if E is None or (E.n, E.hora) != (q, hora): E = X.crear_escena(q, hora, False)
            E.poner(t); mesa.camara(cam); E.render(r)
        print(f"{len(fr)} cuadros en {time.time() - t0:.0f} s", flush=True)
        if i == 0:          # la cara de la portada, con la lente de las portadas de siempre
            for s, k in ((1, "claude"), (-1, "gpt")): mesa.CAMS[f"portada_{k}"] = ((0.66 * s, -1.10, 1.46), (-0.74 * s, 0.0, 1.174), 42.9); mesa.ABRE[f"portada_{k}"] = 30
            X.CAM_FIJA = K_PORT; os.makedirs(f"{SAL}/p", exist_ok=True); os.environ.update(ANCHO="1080", MUESTRAS="16"); E = X.crear_escena(X.mano_en(t_port), X.toma(t_port)[1][2], False); E.poner(t_port); mesa.camara(K_PORT); E.render(f"{SAL}/p/{ID}.png")
    elif MODO == "cuadros":
        os.makedirs(f"{SAL}/control", exist_ok=True)
        for x in ARG.split(","):
            j = int(float(x) * M.FPS); (cuadro(j) if j < len(LINEA) else final(j / M.FPS - DUR, fondo_final())).save(f"{SAL}/control/v{float(x):06.2f}.jpg", quality=90)
    elif MODO == "montar":
        sale = f"{SAL}/{ID}.mp4"; sonido(sale + ".wav"); e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", sale + ".wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; ga = -15 - float(e.rsplit("I:", 1)[1].split()[0])
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M.W}x{M.H}", "-r", str(M.FPS), "-i", "-", "-i", sale + ".wav", "-map", "0:v", "-map", "1:a", "-af", f"volume={ga:.2f}dB,alimiter=limit=0.80:level=false", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sale], stdin=subprocess.PIPE)
        for j in range(len(LINEA)): ff.stdin.write(cuadro(j).tobytes())
        b = fondo_final()
        for j in range(int(D_FIN * M.FPS)): ff.stdin.write(final(j / M.FPS, b).tobytes())
        ff.stdin.close(); assert ff.wait() == 0; os.remove(sale + ".wav"); print("OK", sale, f"{DUR + D_FIN:.1f} s")
    elif MODO == "portada":
        from PIL import ImageFont
        h, k = X.toma(t_port)[1][2], C.get("portada_quien", QUIEN); r = f"{SAL}/f/fondo_{h}_{k}" + ("_00.jpg" if SALON else ".png"); f0 = Image.open(r).convert("RGB"); W, H = f0.size; w, a_ = W / 1.435, H / 1.435
        im = f0.resize((1080, 1920), Image.LANCZOS, box=((W - w) / 2, (H - a_) * 0.47, (W + w) / 2, (H - a_) * 0.47 + a_)); c = Image.open(f"{SAL}/p/{ID}.png").convert("RGBA"); im.paste(c, (0, 0), c)
        m = Image.new("L", (1, 1920), 0); [m.putpixel((0, y), int(255 * min(1, max(0, (y - 1090) / 190)))) for y in range(1920)]; im.paste(Image.new("RGB", im.size, (22, 18, 34)), (0, 0), m.resize(im.size)); d = ImageDraw.Draw(im); y = 1310
        for tx, col in zip(C["portada"], ((255, 255, 255), (255, 212, 48))):
            for z in range(250, 40, -2):
                f = M.fuente("vt", z)          # la misma letra que en el video
                if f.getlength(tx) <= 900: break
            d.text((540, y), tx, font=f, fill=col, anchor="ma", stroke_width=12, stroke_fill=(14, 11, 22)); y += int(f.size * 0.86)
        im.save(f"{SAL}/{ID}.jpg", quality=93)


if __name__ == "__main__": main()
