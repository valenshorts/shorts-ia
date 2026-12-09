#!/usr/bin/env python3
"""Versión corta para YouTube (pedido de Valentín, 08/12).

En YouTube los Shorts de 25-32 s retienen 75-95% y rompen el piso de ~1.000 vistas; los de 40-50 s quedan en 40-55%.
TikTok e Instagram siguen con el video completo. Este script NO genera voz nueva (cero ElevenLabs): recorta el video
ya armado por escenas usando demo/manual/<base>/timeline.json.

Qué saca, en orden, hasta quedar en el máximo (32 s por defecto):
  (desde el 09/12, si stats/escenas.json tiene datos de retención real, el paso 2 usa ese modelo: ver retencion.py)
  1. El cierre si es un saludo/pedido ("me lo pidió", "pedido de", el nombre del seguidor): en YouTube nadie lo conoce.
  2. Las escenas del medio con menos puteadas (a igualdad, la más larga). El gancho (escena 0) no se toca nunca.
El storyboard puede forzarlo: "yt_saltear": ["clave", …] (escenas a sacar sí o sí) y "yt_max": 30.

Uso:
  python3 corto.py <carpeta_plugin> [salida.mp4] [--max 32]     (local o en el workflow plugin.yml)
Sale: la ruta de la salida, o "SIN CORTE: …" si no hace falta / no se puede (el diario usa entonces el completo).
"""
import json, os, re, subprocess, sys, tempfile

REPO = os.path.dirname(os.path.abspath(__file__))
PUTEADAS = ("puta", "puto", "forr", "boludo", "boluda", "pelotud", "concha", "sorete", "mierda", "carajo", "cag",
            "gil", "chanta", "termo", "salame", "mamerto", "pelandr", "zapallo", "papafrita", "garca", "pajer",
            "orto", "otario", "nabo", "tarad", "mogól", "bolud", "turr", "choto", "pija", "hdp", "laucha")
SALUDO = re.compile(r"\b(me (lo|la) pidi|pedido de|me pidi[oó]|ah[ií] ten[eé]s,|saludo|gracias por los regalos)", re.I)


def leer(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def duracion(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def puteadas(txt):
    t = txt.lower()
    return sum(t.count(p) for p in PUTEADAS)


def modelo():
    """09/12: lo que aprendió retencion.py de las curvas reales de YouTube: cuánto suma o resta cada rasgo a la fuga.
    Devuelve (media, {rasgo: delta}) o None si todavía hay pocos datos (menos de 40 escenas)."""
    p = os.path.join(REPO, 'stats', 'escenas.json')
    try:
        filas = leer(p)
    except Exception:
        return None
    if len(filas) < 40:
        return None
    media = sum(f['fuga'] for f in filas) / len(filas)
    deltas = {}
    for r in filas[0]['rasgos']:
        con = [f['fuga'] for f in filas if f['rasgos'].get(r)]
        sin = [f['fuga'] for f in filas if not f['rasgos'].get(r)]
        if len(con) >= 5 and sin:
            deltas[r] = sum(con) / len(con) - sum(sin) / len(sin)
    return media, deltas


def elegir(escenas, textos, maximo, forzar=()):
    """Devuelve los índices de las escenas que quedan."""
    quedan = [i for i in range(len(escenas)) if escenas[i]["key"] not in forzar or i == 0]
    largo = lambda idx: sum(escenas[i]["b"] - escenas[i]["a"] for i in idx)
    ult = len(escenas) - 1
    if ult in quedan and ult > 0 and SALUDO.search(textos[ult]):
        quedan.remove(ult)
    while largo(quedan) > maximo and len(quedan) > 3:
        medio = [i for i in quedan[1:-1]]
        if not medio:
            break
        m = modelo()
        if m:  # con datos reales: sale la que el modelo dice que más gente espanta
            import retencion
            pred = lambda i: m[0] + sum(d for r, d in m[1].items()
                                        if retencion.rasgos(textos[i], escenas[i]["b"] - escenas[i]["a"], i, len(escenas))[r])
            peor = max(medio, key=lambda i: (pred(i), -puteadas(textos[i])))
        else:   # sin datos todavía: la de menos puteadas (a igualdad, la más larga)
            peor = min(medio, key=lambda i: (puteadas(textos[i]), -(escenas[i]["b"] - escenas[i]["a"])))
        quedan.remove(peor)
    return quedan


def cortar(video, escenas, quedan, salida, cola=0.35):
    total = duracion(video)
    tramos = []
    for n, i in enumerate(quedan):
        a = escenas[i]["a"]
        b = escenas[i]["b"]
        if n == len(quedan) - 1:  # el último respira un poco (sin silencio largo)
            b = min(total, b + cola) if i < len(escenas) - 1 else total
        tramos.append((max(0.0, a), min(total, b)))
    partes, filtros = [], []
    for k, (a, b) in enumerate(tramos):
        d = b - a
        f = min(0.04, d / 4)
        filtros.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{k}];"
                       f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,"
                       f"afade=t=in:st=0:d={f:.3f},afade=t=out:st={max(0, d - f):.3f}:d={f:.3f}[a{k}]")
        partes.append(f"[v{k}][a{k}]")
    fc = ";".join(filtros) + ";" + "".join(partes) + f"concat=n={len(tramos)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-maxrate", "12000k",
                    "-bufsize", "24000k", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "256k",
                    "-ar", "48000", "-movflags", "+faststart", salida], check=True)
    return sum(b - a for a, b in tramos)


def main(argv):
    maximo = 32.0
    if "--max" in argv:
        k = argv.index("--max"); maximo = float(argv[k + 1]); del argv[k:k + 2]
    if not argv:
        print(__doc__); return 2
    c = argv[0].rstrip("/")
    D = c if os.path.isdir(c) else os.path.join(REPO, "demo", "plugin", c)
    video = os.path.join(D, "video.mp4")
    salida = argv[1] if len(argv) > 1 else os.path.join(D, "video_yt.mp4")
    try:
        pj = leer(os.path.join(D, "plugin.json"))
        base = os.path.join(REPO, "demo", "manual", pj["base"])
        tl, sb = leer(os.path.join(base, "timeline.json")), leer(os.path.join(base, "storyboard.json"))
    except Exception as e:
        print(f"SIN CORTE: no hay plugin/timeline/storyboard ({e})"); return 0
    if not os.path.exists(video):
        print("SIN CORTE: falta video.mp4 (armar primero)"); return 0
    maximo = float(sb.get("yt_max", maximo))
    escenas = tl["scenes"]
    textos = {s["key"]: s["text"] for s in sb.get("scenes", [])}
    textos = [textos.get(e["key"], "") for e in escenas]
    total = duracion(video)
    quedan = elegir(escenas, textos, maximo, set(sb.get("yt_saltear", [])))
    if len(quedan) == len(escenas):
        print(f"SIN CORTE: ya dura {total:.1f} s y no tiene saludo"); return 0
    dur = cortar(video, escenas, quedan, salida)
    fuera = [escenas[i]["key"] for i in range(len(escenas)) if i not in quedan]
    print(f"OK corto: {dur:.1f} s (de {total:.1f} s), sin {', '.join(fuera)} → {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
