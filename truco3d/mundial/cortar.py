"""Corta las tandas grabadas (tandas.py) en una voz por línea, con los tiempos de cada palabra.
  python3 cortar.py <carpeta con <tanda>.mp3 y <tanda>.json {words}> <guion_epN>  ->  demo/truco/mundial/voces_epN/*.wav + indice.json"""
import json, os, re, subprocess as sp, sys, unicodedata, wave
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(AQUI)); EP = sys.argv[2] if len(sys.argv) > 2 else "guion_ep1"; SAL = f"{REPO}/demo/truco/mundial/{EP.replace('guion', 'voces')}"; SR = 48000
T = json.load(open(f"{AQUI}/{"voces_nuevas" if EP == "guion_ep1" else "voces_" + EP}.json")); E = sys.argv[1]; os.makedirs(SAL, exist_ok=True); IX = {}
sys.path[:0] = [AQUI]; os.environ["EPISODIO"] = EP; import arbitro; os.environ["EPISODIO"] = EP; arbitro.exigir(EP)          # si el guion cambió y tiene una falla, no se corta
slug = lambda t: re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()).strip("_")[:44]
for k, v in T.items():
    x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", f"{E}/{k}.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); h = SR // 200; n = len(x) // h; e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); um = e.max() * 0.03
    ws, w = [], json.load(open(f"{E}/{k}.json"))["words"]; dentro = False
    for q in w:          # afuera las indicaciones entre corchetes
        if q["text"].startswith("["): dentro = True
        if not dentro: ws.append((q["start"], q["end"], q["text"]))
        if q["text"].endswith("]"): dentro = False
    j = 0; seg = []
    for l in v["lineas"]: m = len(l.split()); seg.append((l, ws[j:j + m])); j += m
    assert j == len(ws), (k, j, len(ws))
    for i, (l, p) in enumerate(seg):
        lo = (seg[i - 1][1][-1][1] + 0.02) if i else 0; hi = seg[i + 1][1][0][0] - 0.02 if i + 1 < len(seg) else len(x) / SR          # hasta dónde puede estar esta frase
        a, b = p[0][0], p[-1][1]; s = e > um; ia, ib = int(max(lo, a - 0.35) * 200), int(min(hi, b + 0.6) * 200)
        # el silencio más largo entre una frase y la otra es el límite
        def hueco(d, g):
            d, g = max(0, int(d * 200)), min(n, int(g * 200)); r = s[d:g]; mejor, c, u = (0, (d + g) // 2, (d + g) // 2), 0, d
            for q in range(len(r) + 1):
                if q < len(r) and not r[q]: c += 1; continue
                if c > mejor[0]: mejor = (c, d + q - c, d + q)
                c = 0
            return mejor
        ini = hueco(seg[i - 1][1][-1][0] + 0.1, p[0][1])[2] if i else 0; fin = hueco(p[-1][0] + 0.1, seg[i + 1][1][0][1])[1] if i + 1 < len(seg) else n
        on = np.nonzero(s[ini:fin])[0]; ini, fin = ini + on[0], ini + on[-1] + 1; t0, t1 = max(0, ini / 200 - 0.03), min(len(x) / SR, fin / 200 + 0.09); y = x[int(t0 * SR):int(t1 * SR)].copy(); f = int(0.012 * SR); y[:f] *= np.linspace(0, 1, f); y[-3 * f:] *= np.linspace(1, 0, 3 * f)
        pal = [[round(min(max(0, q0 - t0), t1 - t0), 3), round(min(max(0.02, q1 - t0), t1 - t0), 3), tx] for (q0, q1, _), tx in zip(p, l.split())]; pal[0][0] = min(pal[0][0], 0.03)
        nom = f"{v['voz']}__{slug(l)}.wav"
        with wave.open(f"{SAL}/{nom}", "wb") as W: W.setnchannels(1); W.setsampwidth(2); W.setframerate(SR); W.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        IX.setdefault(v["voz"], {})[l] = [nom, dict(quien=v["voz"], dur=round(len(y) / SR, 3), palabras=pal)]; r = np.sqrt((y ** 2).mean()); print(f"{k:11s}{len(y) / SR:5.2f}s {len(l) / (len(y) / SR):5.1f} l/s  {20 * np.log10(r):6.1f} dB  {l}")
json.dump(IX, open(f"{SAL}/indice.json", "w"), ensure_ascii=False, indent=0)
