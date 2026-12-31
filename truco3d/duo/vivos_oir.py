"""Escucha un short terminado (en GitHub Actions, donde se baja el modelo): transcribe cada línea en el lugar donde suena y la compara con el guion.
python3 vivos_oir.py <video.mp4> <guion.json>. La última línea dice cuántas hay que mirar."""
import difflib, json, re, subprocess, sys, unicodedata
import numpy as np
from faster_whisper import WhisperModel
N = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve treinta".split() + ["treinta y uno", "treinta y dos", "treinta y tres"]
llano = lambda t: re.sub(r"[^a-z0-9 ]+", " ", re.sub(r"\d+", lambda m: N[int(m[0])] if int(m[0]) < 34 else m[0], unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower())).split()
a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); G = json.load(open(sys.argv[2])); W = WhisperModel("medium", device="cpu", compute_type="int8"); mal = 0
P = "Truco argentino: envido, real envido, falta envido, truco, quiero retruco, quiero vale cuatro, no quiero, son buenas, al mazo. ChatGPT, Copilot, Claude, Meta, Grok, Alexa, Gemini, Mistral, Qwen, LuzIA, Perplexity, Falcon, Haiku, Sonnet."
for v in G["voces"]:
    x = np.concatenate([np.zeros(4800, np.float32), a[int(max(0, v["t"] - 0.05) * 16000):int((v["t"] + v["d"] + 0.12) * 16000)], np.zeros(8000, np.float32)]); o = " ".join(s.text.strip() for s in W.transcribe(x, language="es", beam_size=5, initial_prompt=P)[0]); r = difflib.SequenceMatcher(None, " ".join(llano(v["texto"])), " ".join(llano(o))).ratio(); mal += r < 0.85
    print(f"{'OK ' if r >= 0.85 else 'VER'} {r:.2f} {v['t']:6.2f} {v['quien']:9} {v['texto']}" + ("" if r > 0.97 else f"   => {o}"), flush=True)
print(f"{G['id']}: {len(G['voces'])} voces, {mal} para mirar")
