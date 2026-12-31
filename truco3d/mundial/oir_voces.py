"""Escucha TODAS las voces de un episodio, nuevas y reusadas (corre en Actions, que es donde se bajan los modelos). No gasta créditos.
  1. whisper: lo que se entiende tiene que ser la línea del guion.
  2. huella de voz (ECAPA): cada línea tiene que parecerse a la voz de su personaje más que a la de cualquier otro, y nunca a la del relator
     (episodio 1: una línea de Claude salió con la voz de Valentín).
Los números pueden salir en cifras. Lo que marca VER se revisa a mano.   EPISODIO=guion_ep2 python3 oir_voces.py"""
import difflib, glob, importlib, json, os, re, sys, unicodedata, wave
import numpy as np
os.environ.setdefault("EPISODIO", "guion_ep2"); EP = os.environ["EPISODIO"]
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]; DD = os.path.join(AQUI, "..", "..", "demo", "truco", "mundial")
import clip
G = importlib.import_module(EP); V = json.load(open(f"{AQUI}/voz_de_cada_uno.json"))
N = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve treinta".split() + ["treinta y uno", "treinta y dos", "treinta y tres"]
def llano(t):
    t = unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower(); t = re.sub(r"\d+", lambda m: N[int(m[0])] if int(m[0]) < 34 else m[0], t); return re.sub(r"[^a-z0-9 ]+", " ", t).split()
def audio(f):          # a 16 kHz
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return a[:len(a) // 3 * 3].reshape(-1, 3).mean(1)
L = []          # (dónde, voz, texto, archivo)
for cl in G.CLIPS:
    _, P, _, _ = clip._mano(cl); q = {"claude": P["uno"], "gpt": P["dos"], "narrador": "relator"}
    for l in json.load(open(f"{DD}/{cl}/lineas.json")):
        if l["texto"]: L.append((cl, q[l["quien"]], l["texto"], f"{DD}/{cl}/voces/{l['i']:02d}.wav"))
IX = {}
for n in (1, 2, 3, 4, 5, 6):
    f = f"{DD}/voces_ep{n}/indice.json"
    if os.path.exists(f): [IX.setdefault(q, {}).setdefault(t, f"{DD}/voces_ep{n}/{x[0]}") for q, v in json.load(open(f)).items() for t, x in v.items()]
for t, _, e in G.ORDEN:
    if t != "mano": L += [("entre manos", "relator", r, IX["relator"][r]) for r in e.get("relato", [])]
if os.environ.get("SOLO"): L = [x for x in L if any(z in x[2] for z in os.environ["SOLO"].replace("_", " ").split("|"))]          # segunda escucha de las dudosas, con el modelo grande y sin pista
print(len(L), "líneas para escuchar", flush=True); mal = 0
import torch
from speechbrain.inference.speaker import EncoderClassifier
E = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb", savedir="/tmp/ecapa")
def huella(a): x = E.encode_batch(torch.tensor(a)[None])[0, 0].numpy(); return x / np.linalg.norm(x)
C = {}          # la referencia de cada voz: hasta 40 s de lo grabado con su id comprobado (bajar.py)
for q, v in IX.items():
    a = [audio(f) for f in list(v.values()) if not (q == "claude" and "voces_ep1" in f)]
    if a: C.setdefault(V[q], []).append(np.concatenate(a)[:16000 * 40])
C = {k: huella(np.concatenate(v)) for k, v in C.items()}; quien = {}; [quien.setdefault(x, []).append(q) for q, x in V.items()]
from faster_whisper import WhisperModel
W = WhisperModel(os.environ.get("MODELO", "medium"), device="cpu", compute_type="int8")
PISTA = None if os.environ.get("SOLO") else "Truco argentino: envido, real envido, falta envido, quiero retruco, vale cuatro, al mazo. ChatGPT, Copilot, Claude, Meta AI, DeepSeek, Grok, Alexa, Latam GPT, Siri, Kimi, Gemini, Mistral, Qwen, LuzIA, Perplexity, Falcon."
def oido(M, a, pista): return " ".join(x.text.strip() for x in M.transcribe(np.concatenate([np.zeros(4800, np.float32), a, np.zeros(8000, np.float32)]), language="es", beam_size=5, initial_prompt=pista)[0])
def igual(tx, o): return difflib.SequenceMatcher(None, " ".join(llano(tx)), " ".join(llano(o))).ratio()
dudas = []
for cl, q, tx, f in L:
    a = audio(f); o = oido(W, a, PISTA); r = igual(tx, o); h = huella(np.tile(a, max(1, int(48000 / len(a)) + 1))[:max(len(a), 48000)]); S = sorted(((float(h @ c), k) for k, c in C.items()), reverse=True); suya = float(h @ C[V[q]])
    otra = S[0][1] != V[q]; v = "" if not otra else f"  VOZ: se parece más a {'/'.join(quien[S[0][1]])} ({S[0][0]:.2f} contra {suya:.2f})"; m = r < 0.88 or otra; mal += m
    print(f"{'VER' if m else 'OK '} {r:.2f} {cl:11s} {q:10s} {tx}" + ("" if r >= 0.97 else f"   => {o}") + v, flush=True)
    if r < 0.985 and not os.environ.get("SOLO"): dudas.append((cl, q, tx, f))
print("para ver:", mal, " para la segunda escucha:", len(dudas), flush=True)
if dudas:          # doble control (Valentín, 31/12): lo que no salió exacto se escucha de nuevo con el modelo grande y sin pista
    del W; W = WhisperModel("large-v3", device="cpu", compute_type="int8")
    for cl, q, tx, f in dudas: o = oido(W, audio(f), None); r = igual(tx, o); print(f"2da {'OK ' if r >= 0.97 else 'VER'} {r:.2f} {cl:11s} {q:10s} {tx}   => {o}", flush=True)
