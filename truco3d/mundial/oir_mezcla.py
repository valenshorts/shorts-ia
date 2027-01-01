"""Segunda revisión del sonido, aparte de mezcla.py: no usa sus cuentas. Trabaja con la mezcla ya comprimida, como la va a oír la gente.
  python3 oir_mezcla.py <salida.wav de armar.py sonido>
1 whisper escucha cada frase CON el fondo; si algo no se entiende, la escucha sin fondo: si ahí sí se entiende, la culpa es del fondo.
2 ffmpeg (ebur128) mide cada frase contra el silencio más cercano.
3 earshot dice qué se escucha en el ambiente de la sede: tiene que ser ese lugar, y no música, lluvia o tránsito."""
import difflib, json, os, re, subprocess as sp, sys, unicodedata
import numpy as np
W = sys.argv[1]; F = json.load(open(W + ".json")); fr = F["frases"]; MAL = []
sp.run(["ffmpeg", "-y", "-loglevel", "error", "-i", W, "-c:a", "aac", "-b:a", "160k", "/tmp/m.m4a"], check=True)
def leer(r): return np.frombuffer(sp.run(["ffmpeg", "-loglevel", "error", "-i", r, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
NUM = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve treinta treintayuno treintaydos treintaytres".split()
def llano(t):
    t = unicodedata.normalize("NFD", t.lower().replace("luzía", "luzia")); t = "".join(c for c in t if unicodedata.category(c) != "Mn"); t = re.sub(r"\d+", lambda m: NUM[int(m[0])] if int(m[0]) < len(NUM) else m[0], t); return re.sub(r"[^a-z0-9ñ]", "", t)
igual = lambda a, b: difflib.SequenceMatcher(None, llano(a), llano(b)).ratio()
# 2 ------------------------------------------------ niveles con ffmpeg
e = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", "/tmp/m.m4a", "-af", "ebur128=framelog=verbose", "-f", "null", "-loglevel", "verbose", "-"], capture_output=True, text=True).stderr
Q = np.array([(float(a), float(b)) for a, b in re.findall(r"t:\s*([\d.]+).*?M:\s*(-?[\d.]+|-inf)", e) if b != "-inf"]); habla = np.zeros(len(Q), bool)          # M: promedio de los últimos 0,4 s
for a, b, *_ in fr: habla |= (Q[:, 0] > a) & (Q[:, 0] < b + 0.45)
libre = Q[~habla]; print(f"NIVEL  {len(libre)} instantes sin nadie hablando: el fondo queda a {np.median(libre[:, 1]):.1f} LUFS")
peor = []
for a, b, q, tx in fr:
    v = Q[(Q[:, 0] > a + 0.3) & (Q[:, 0] < b + 0.2), 1]
    if not len(v): v = Q[(Q[:, 0] > a) & (Q[:, 0] < b + 0.4), 1]
    c = libre[np.argsort(np.abs(libre[:, 0] - a))[:12], 1]; d = np.percentile(v, 80) - np.median(c); peor.append((d, a, q, tx))
    if d < 9: MAL.append(f"{a:7.1f} s  {q} le lleva solo {d:.1f} dB al silencio más cercano: {tx}")
print("NIVEL  las que menos se despegan:", [(round(d, 1), q, tx) for d, a, q, tx in sorted(peor)[:4]], flush=True)
# 3 ------------------------------------------------ qué se escucha en el lugar
s = F.get("sede"); K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def sp_ear(*a): r = sp.run(["earshot", *a], capture_output=True, text=True); return (r.stdout + r.stderr[-300:]).strip()
for f in [f"{K}/sonidos/sedes/{s}.ogg"] + sorted(f"{K}/sonidos/sedes/{x}" for x in os.listdir(f"{K}/sonidos/sedes") if x.startswith(s + "_")) + [f"{K}/sonidos/mesa/{x}_1.wav" for x in ("carta", "roce", "golpe")]: print("LUGAR ", os.path.basename(f), "\n   ", sp_ear("describe", f)[:900].replace("\n", "\n    "), flush=True)
# 1 ------------------------------------------------ que se entienda cada palabra
from faster_whisper import WhisperModel
M = WhisperModel(os.environ.get("MODELO", "medium"), device="cpu", compute_type="int8"); X, V = leer("/tmp/m.m4a"), leer(W[:-4] + ".voz.wav"); PISTA = "Truco argentino: envido, real envido, falta envido, quiero retruco, vale cuatro, al mazo. ChatGPT, Copilot, Claude, Meta, DeepSeek, Grok, Alexa, Latam GPT, Siri, Kimi, Gemini, Mistral, Qwen, LuzIA, Perplexity, Falcon."
V2 = W[:-4] + ".voz.wav"; sp.run(["ffmpeg", "-y", "-loglevel", "error", "-i", V2, "-c:a", "aac", "-b:a", "160k", "/tmp/v.m4a"], check=True); VC = leer("/tmp/v.m4a")          # la voz sola, comprimida igual que la mezcla: si no, se culpa al fondo de lo que hace la compresión
def oye(x, a, b): return " ".join(z.text.strip() for z in M.transcribe(np.concatenate([np.zeros(3200, np.float32), x[int(max(0, a - 0.06) * 16000):int((b + 0.12) * 16000)], np.zeros(6400, np.float32)]), language="es", beam_size=5, initial_prompt=PISTA)[0])
n = 0
for a, b, q, tx in fr:
    o = oye(X, a, b); r = igual(tx, o)
    if r >= 0.95: n += 1; continue
    o2 = oye(V, a, b); r2 = igual(tx, o2); malo = r < r2 - 0.06
    if malo:          # una sola escucha de una frase de dos segundos baila: se repite con cinco cortes distintos, con y sin fondo, y deciden las medianas
        C = [(0.0, 0.0), (0.06, 0.10), (0.12, 0.0), (0.0, 0.15), (0.14, 0.18)]; c, d = ([igual(tx, oye(x, a - i, b + j)) for i, j in C] for x in (X, VC)); print(f"REPITE  {a:7.1f}  con fondo {[round(v, 2) for v in c]}  sin fondo {[round(v, 2) for v in d]}"); r, r2 = float(np.median(c)), float(np.median(d)); malo = r < r2 - 0.06
    print(f"{'TAPA' if malo else 'igual'}  {a:7.1f}  con fondo {r:.2f}  sin fondo {r2:.2f}  {q}: {tx}  =>  {o}  |  {o2}", flush=True)
    if malo: MAL.append(f"{a:7.1f} s  con el fondo se entiende peor ({r:.2f} contra {r2:.2f}): {tx} => {o}")
print(f"PALABRAS  {n} de {len(fr)} frases salen exactas con el fondo puesto"); print("SEGUNDA REVISIÓN:", len(MAL), "para corregir"); [print("  ", x) for x in MAL]; sys.exit(bool(MAL))
