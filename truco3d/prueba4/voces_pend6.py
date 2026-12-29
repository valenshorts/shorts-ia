"""24/12: voces nuevas por el conector de ElevenLabs (promo 50%), grabadas afuera del workflow.
  python3 voces_pend6.py lista   -> escribe voces_pendientes.json (solo lo que no está grabado con la misma voz y texto)
  python3 voces_pend6.py armar   -> toma los audios de CARPETA_AUD y las ya grabadas y arma demo/truco/$CARPETA_VOCES/voces"""
import json, os, re, subprocess, sys, unicodedata
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "demo", "truco")
CAR = os.environ.get("CARPETA_VOCES", "a6e_partido")
VIEJAS = tuple(x for x in os.environ.get("VIEJAS", "a6c_partido,a6b_partido").split(",") if x)
SAL = os.environ.get("PENDIENTES", "/mnt/project-files/truco/a6/voces_pendientes.json")
AUD = os.environ.get("AUDIOS", "/mnt/project-files/truco/a6/voces_a6e")
VOZ = {"gpt": ("QK4xDwo9ESPHA4JNUpX3", "Tomas - Argentina & Uruguaya"), "gemini": ("p7AwDmKvTdoHTBuueGvP", "Malena - Warm, Dynamic and Confident"),
       "deepseek": ("kulszILr6ees0ArU8miO", None), "qwen": ("9rvdnhrYoXoUt4igKpBw", "Mariana - Intimate and Assertive"),
       "mistral": ("KqSsYz0buWgkvSbaGn1n", None), "narrador": (None, "Agustín - Relaxed, Warm and Approachable"),
       "claude": (None, "Javier - Deep, Confident and Measured")}
if CAR.startswith("sonnet"):       # mano a mano Opus 5.6 (la voz de Claude de siempre) contra Sonnet 5.6 (voz nueva)
    VOZ = {"claude": ("FrrTxu4nrplZwLlMy2kD", "Javier - Deep, Confident and Measured"), "gpt": ("6NviSCQ9jcQTnryEFRc1", "Leandro - Versatile & Charismatic Argentinean Voice"),
           "narrador": ("ByVRQtaK1WDOvTmP1PKO", "Agustín - Relaxed, Warm and Approachable")}
lineas = json.load(open(f"{R}/{CAR}/lineas.json"))
hechas = {}
for d in VIEJAS:
    for l in json.load(open(f"{R}/{d}/lineas.json")):
        hechas.setdefault((l["quien"], l["texto"]), (d, l["i"]))
# 24/12 (Valentín): ningún "real envido" viejo se reusa
hechas = {k: v for k, v in hechas.items() if "real envido" not in k[1].lower()}

def slug(t):
    t = unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")[:40]

if __name__ == "__main__" and sys.argv[1] == "lista":
    out, ya = [], set()
    for l in lineas:
        k = (l["quien"], l["texto"])
        if k in hechas or k in ya:
            continue
        ya.add(k)
        vid, nom = VOZ[l["quien"]]
        out.append(dict(archivo=f"{l['quien']}__{slug(l['texto'])}.mp3", quien=l["quien"], texto=l["texto"], voice_id=vid, voz=nom,
                        modelo="eleven_v3" if "eal envido!" in l["texto"] or "Soplá" in l["texto"] else "eleven_v4",
                        ajustes=dict(stability=0.5, similarity_boost=0.75), formato="mp3_44100_128", letras=len(l["texto"])))
    assert len({x["archivo"] for x in out}) == len(out)
    json.dump(dict(total_letras=sum(x["letras"] for x in out), lineas_nuevas=len(out), dejar_audios_en=AUD,
                   tiempos="al lado de cada mp3, mismo nombre con .json: la alineación por letra (characters, character_start_times_seconds, character_end_times_seconds) tal cual la devuelve ElevenLabs",
                   notas=["una línea por pedido, sin juntar textos", "Claude y el narrador: buscar la voz de la librería por ese nombre exacto (la clave no dejó sumarlas, se usaron directo). Nunca la voz Valentin."],
                   lineas=out), open(SAL, "w"), ensure_ascii=False, indent=1)
    print(len(out), "líneas nuevas,", sum(x["letras"] for x in out), "letras")

def corre(*c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"falló {c}: {r.stderr[-400:]}")
    return r.stdout

def suena(p):
    """Desde cuándo y hasta cuándo hay voz de verdad en el audio."""
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ar", "16000", "-ac", "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).astype(float)
    n = len(x) // 160; e = np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1)); k = np.nonzero(e > max(e.max() * 0.04, 1))[0]
    return k[0] * 0.01, (k[-1] + 1) * 0.01

def al_silencio(p, pal):
    """Tiempos medidos con reconocedor: después de cada pausa del audio, la palabra más cercana arranca justo ahí."""
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ar", "16000", "-ac", "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).astype(float)
    n = len(x) // 160; e = np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1)); q = e < e.max() * 0.05; pal = [list(w) for w in pal]; j = 0; mov = []
    while j < n:
        k = j
        while k < n and q[k]: k += 1
        if k - j >= 12 and k < n:
            g = k * 0.01; i = min(range(len(pal)), key=lambda i: abs(pal[i][0] - g))
            if abs(pal[i][0] - g) < 0.32 and (i == 0 or g > pal[i - 1][0] + 0.08) and (i + 1 == len(pal) or g < pal[i + 1][0] - 0.05): mov.append(round(g - pal[i][0], 2)); pal[i][0] = g; pal[i][1] = max(pal[i][1], g + 0.05)
            if i and pal[i - 1][1] > j * 0.01 > pal[i - 1][0]: pal[i - 1][1] = j * 0.01
        j = max(k, j + 1)
    return pal, mov

def largo(p):
    return float(corre("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p))

if __name__ == "__main__" and sys.argv[1] == "armar":
    sys.path.insert(0, os.path.join(R, "..", ".."))
    import eleven
    sal = f"{R}/{CAR}/voces"; os.makedirs(sal, exist_ok=True)
    T, tv = {}, {d: json.load(open(f"{R}/{d}/voces/tiempos.json")) for d in VIEJAS}
    for l in lineas:
        k, w = (l["quien"], l["texto"]), f"{sal}/{l['i']:02d}.wav"
        if k in hechas:
            d, i = hechas[k]
            corre("ffmpeg", "-v", "error", "-y", "-i", f"{R}/{d}/voces/{i:02d}.wav", "-ar", 48000, "-ac", 1, w)
            T[l["i"]] = tv[d][str(i)]
            continue
        base = f"{AUD}/{l['quien']}__{slug(l['texto'])}"
        ws = [(x["start"], x["end"], x.get("word") or x.get("text")) for x in json.load(open(base + ".json"))["words"]]
        ws = [x for x in ws if x[2].strip()]
        pal, ok = eleven._align(l["texto"].split(), ws)
        assert ok > 0.6, (l, ws)
        if "medidos" in json.load(open(base + ".json")).get("nota", ""):
            pal, mov = al_silencio(base + ".mp3", pal)
            if mov and max(map(abs, mov)) > 0.12: print(l["i"], "corridos", mov, l["texto"][:50])
        # volumen: cada línea nueva al nivel de las ya grabadas de ese personaje (-20 dB de voz más o menos lo ajusta el montaje)
        a, b = max(0.0, pal[0][0] - 0.04), min(largo(base + ".mp3"), pal[-1][1] + 0.3)
        o0, o1 = suena(base + ".mp3")            # 26/12: el recorte nunca come el principio ni la cola de la voz, aunque el tiempo de la palabra esté corrido
        a, b = max(0.0, min(a, o0 - 0.04)), min(largo(base + ".mp3"), max(b, o1 + 0.12))
        corre("ffmpeg", "-v", "error", "-y", "-i", base + ".mp3", "-af", f"atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS", "-ar", 48000, "-ac", 1, w)
        T[l["i"]] = dict(quien=l["quien"], dur=largo(w), palabras=[[max(0.0, x - a), max(0.0, y - a), p] for x, y, p in pal])
    json.dump(T, open(f"{sal}/tiempos.json", "w"), ensure_ascii=False, indent=1)
    print("ok", len(T), "líneas,", sum(k in hechas for k in ((l["quien"], l["texto"]) for l in lineas)), "reusadas")
