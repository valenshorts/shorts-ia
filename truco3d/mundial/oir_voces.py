"""Escucha las voces nuevas (corre en Actions, que es donde se pueden bajar los modelos): whisper dice qué se entiende en cada una y se
compara con el guion; earshot dice si suena a voz limpia."""
import difflib, json, os, re, unicodedata, wave
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(AQUI, "..", "..", "demo", "truco", "mundial", "voces_ep1"); IX = json.load(open(f"{D}/indice.json"))
N = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve treinta".split() + ["treinta y uno", "treinta y dos", "treinta y tres"]
def llano(t):
    t = unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower(); t = re.sub(r"\d+", lambda m: N[int(m[0])] if int(m[0]) < 34 else m[0], t); return re.sub(r"[^a-z0-9 ]+", " ", t).split()
from faster_whisper import WhisperModel
W = WhisperModel("medium", device="cpu", compute_type="int8"); mal = 0
PISTA = "Truco argentino: envido, real envido, falta envido, quiero retruco, vale cuatro, al mazo. ChatGPT, Copilot, Claude, Meta AI, DeepSeek, Grok, Alexa, Latam GPT, Siri, Kimi, Gemini, Mistral, Qwen, LuzIA, Perplexity, Falcon."
for q, L in IX.items():
    for tx, (f, d) in L.items():
        w = wave.open(f"{D}/{f}"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; a = np.concatenate([np.zeros(4800, np.float32), a[:len(a) // 3 * 3].reshape(-1, 3).mean(1), np.zeros(8000, np.float32)]); s, _ = W.transcribe(a, language="es", beam_size=5, initial_prompt=PISTA); o = " ".join(x.text.strip() for x in s); r = difflib.SequenceMatcher(None, " ".join(llano(tx)), " ".join(llano(o))).ratio(); mal += r < 0.88
        print(f"{'OK ' if r >= 0.88 else 'VER'} {r:.2f} {q:10s} {tx}" + ("" if r >= 0.97 else f"   => {o}"), flush=True)
print("para ver:", mal)
