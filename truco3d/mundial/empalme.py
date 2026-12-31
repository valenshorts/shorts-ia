"""31/12 (Valentín: "Claude juega con mi voz"): el "¡Pará! Falta envido." de Claude del banco viejo (prueba7) es la voz clonada de Valentín, de cuando Claude hablaba
con esa voz. Se arma de nuevo con dos audios ya grabados de la voz actual de Claude, con la misma duración y los mismos golpes de boca: no hace falta volver a renderizar.
  python3 empalme.py   ->  demo/truco/mundial/voces_ep1/claude__eh_falta_envido.wav + indice.json"""
import json, os, subprocess as sp, wave
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(AQUI)); D = f"{REPO}/demo/truco/mundial/voces_ep1"; SR = 48000; RAMA = "origin/truco-a6-yanquis"
def leer(c):
    import io
    w = wave.open(io.BytesIO(sp.run(["git", "-C", REPO, "show", f"{RAMA}:demo/truco/{c}"], capture_output=True, check=True).stdout)); return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
eh, fe = leer("a6e_partido/voces/62.wav")[:int(0.72 * SR)].copy(), leer("a6e_partido/voces/63.wav")[:int(1.12 * SR)].copy()
n = int(0.12 * SR); eh[-n:] *= np.linspace(1, 0, n); eh *= 1.6; n = int(0.05 * SR); fe[-n:] *= np.linspace(1, 0, n)
y = np.zeros(int(1.92 * SR)); y[:len(eh)] += eh; i = int(0.80 * SR); y[i:i + len(fe)] += fe[:len(y) - i]
with wave.open(f"{D}/claude__eh_falta_envido.wav", "wb") as W: W.setnchannels(1); W.setsampwidth(2); W.setframerate(SR); W.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
IX = json.load(open(f"{D}/indice.json")); IX["claude"] = {"Eh... Falta envido.": ["claude__eh_falta_envido.wav", dict(quien="claude", dur=1.92, palabras=[[0.0, 0.7, "Eh..."], [0.82, 1.2, "Falta"], [1.32, 1.92, "envido."]])]}
json.dump(IX, open(f"{D}/indice.json", "w"), ensure_ascii=False, indent=0)
