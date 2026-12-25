"""Voces más ágiles sin volver a generarlas (22/12, pedido de Valentín: "hay mucho silencio, tiene que ser más dinámico").

  python3 agilizar_voces.py <voces> <voces_agiles>

Saca el aire del principio y del final de cada línea, acorta las pausas largas de adentro y acelera un poco
lo que se piensa (sin cambiar el tono). Corrige tiempos.json para que el texto y la boca sigan en su lugar.
"""
import json, os, subprocess, sys, wave
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from guion_duelo import EV

# Mismo RITMO que en montaje_duelo.py. "vivo" (por defecto) saca casi todo el silencio pero nadie habla acelerado
PAUSA, BORDE, PIENSA, HABLA = {"vivo": (0.20, 0.04, 1.04, 1.0), "medio": (0.32, 0.08, 1.04, 1.0),
                               "agil": (0.16, 0.03, 1.10, 1.04)}[os.environ.get("RITMO", "vivo")]
TEMPO = {"piensa": PIENSA, "habla": HABLA}
PASO = 0.01


def leer(ruta):
    with wave.open(ruta) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        return a.reshape(-1, w.getnchannels())[:, 0].copy(), w.getframerate()


def tramos_que_quedan(a, sr):
    """[(desde, hasta)] en muestras: lo hablado, con cada pausa recortada por el medio."""
    n = int(sr * PASO)
    m = len(a) // n
    r = np.sqrt(np.mean((a[:m * n].astype(np.float32) / 32768).reshape(m, n) ** 2, axis=1))
    voz = np.flatnonzero(r >= max(0.006, 0.04 * r.max()))
    b = int(round(BORDE / PASO))
    out = [[max(0, voz[0] - b), voz[0] + 1]]
    for v in voz[1:]:
        if (v - out[-1][1]) * PASO > PAUSA:
            med = int(round(PAUSA / PASO / 2))
            out[-1][1] += med
            out.append([v - med, v + 1])
        else:
            out[-1][1] = v + 1
    out[-1][1] = min(m, out[-1][1] + b)
    return [(x * n, y * n) for x, y in out]


def pegar(a, tr, sr):
    """Une los tramos con un fundido de 5 ms para que no haga clic."""
    f = int(0.005 * sr)
    out = []
    for x, y in tr:
        p = a[x:y].astype(np.float32)
        r = np.linspace(0, 1, f, dtype=np.float32)
        p[:f] *= r
        p[-f:] *= r[::-1]
        out.append(p)
    return np.concatenate(out).astype(np.int16)


def main(ent, sal):
    os.makedirs(sal, exist_ok=True)
    T = json.load(open(f"{ent}/tiempos.json"))
    piensa = {str(e["i"]): bool(e.get("piensa")) for e in EV if "i" in e}
    antes = despues = 0.0
    for i, d in T.items():
        a, sr = leer(f"{ent}/{int(i):02d}.wav")
        tr = tramos_que_quedan(a, sr)
        tempo = TEMPO["piensa" if piensa[i] else "habla"]
        crudo = pegar(a, tr, sr)
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af",
                            f"atempo={tempo}", "-f", "s16le", "-"], input=crudo.tobytes(), capture_output=True, check=True)
        b = np.frombuffer(r.stdout, np.int16)
        with wave.open(f"{sal}/{int(i):02d}.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes(b.tobytes())

        def nuevo(t):
            x, ac = t * sr, 0
            for p, q in tr:
                if x < p:
                    break
                ac += min(x, q) - p
            return round(ac / sr / tempo, 3)
        antes += d["dur"]
        d["dur"] = round(len(b) / sr, 3)
        d["palabras"] = [[nuevo(p), nuevo(q), t] for p, q, t in d["palabras"]]
        despues += d["dur"]
    json.dump(T, open(f"{sal}/tiempos.json", "w"), ensure_ascii=False)
    print(f"voces: {antes:.1f} s -> {despues:.1f} s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
