"""Escuchar con earshot un ambiente o el fondo de un video ANTES de publicar (30/12: un fondo hecho a mano con código salió feo y nadie lo escuchó).
python3 -m venv /tmp/es && /tmp/es/bin/pip install -q "earshot[listen] @ git+https://github.com/Leonxlnx/earshot"
/tmp/es/bin/python truco3d/oir.py "a busy restaurant with people talking" archivo.wav|video.mp4      (de un mp4 toma solo los huecos sin voces)
Baja los modelos de huggingface.co (permitido en el entorno desde el 30/12). Bien: 'strong' y realness que no diga 'synthesized'."""
import subprocess, sys, wave
import numpy as np
from earshot import api
SR, W = 48000, 4800


def huecos(f, db=-34):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    q = np.sqrt((x[:len(x) // W * W].reshape(-1, W) ** 2).mean(1)) < 10 ** (db / 20); ini, p = None, []
    for i, v in enumerate([*q, False]):
        if v and ini is None: ini = i
        if not v and ini is not None:
            if i - ini >= 8: p.append(x[ini * W:i * W])
            ini = None
    if not p: sys.exit(f"{f}: no hay huecos por debajo de {db} dB")
    y = np.concatenate(p); y = y * (0.5 / (np.abs(y).max() + 1e-9)); s = "/tmp/huecos.wav"
    with wave.open(s, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
    print(f"{f}: {len(y) / SR:.0f} s sin voces"); return s


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    for f in sys.argv[2:]:
        g = huecos(f) if f.endswith(".mp4") else f
        for r in (api.match(g, sys.argv[1]), api.describe(g), api.realness(g)): print(str(r.get("summary", r) if isinstance(r, dict) else r)[:500])
