"""Líneas del partido de a 6 con la pesca corregida (24/12): partidos/a6d_partido.json.

Valentín, 24/12: "cuando vos vas a la pesca en el truco es para subirle el envido". Mismas cartas que el a6c; cambian:
  mano 2: Mistral sube a real envido (Qwen había ido a la pesca con 32) y Claude lo quiere: 5 puntos en vez de 2.
  mano 10: DeepSeek ya no va a la pesca: avisa que tiene, Qwen canta el envido y Gemini lo quiere (los mismos 2 puntos).
  mano 13: Mistral quiere el envido con 28 en vez de subirlo: 2 puntos en vez de 5. Desde ahí el marcador es el mismo.
Las demás líneas son las de lineas_a6c.py.
"""
import json, os
from lineas_a6c import *
from lineas_a6c import X as _X

_d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "partidos")
_ev = lambda f: {m["n"]: m["eventos"] for m in json.load(open(os.path.join(_d, f)))["manos"]}
_viejo, _nuevo = _ev("a6c_partido.json"), _ev("a6d_partido.json")

def _claves(evs):
    vistos, out = {}, []
    for e in evs:
        k = (e["tipo"], e["quien"], e.get("carta"), e.get("canto"), e.get("por"))
        vistos[k] = vistos.get(k, 0) + 1
        out.append(k + (vistos[k],))
    return out

def _i(n, tipo, quien, canto=None):
    return next(j for j, e in enumerate(_nuevo[n]) if e["tipo"] == tipo and e["quien"] == quien and (canto is None or e.get("canto") == canto))

X, PERDIDAS = {}, []
for (n, i), v in _X.items():
    k = _claves(_viejo[n])[i]
    cn = _claves(_nuevo[n])
    if k in cn:
        X[(n, cn.index(k))] = v
    else:
        PERDIDAS.append((n, i))
CANTO_OK = {(9, 6), (12, 6)}

# mano 2: el que pescó, cobra
X[(2, _i(2, "canto", "mistral"))] = dict(cara="picaro", despues=[R("claude", "sorpresa")])
# mano 10
X[(10, _i(10, "responde_tantos", "deepseek"))] = dict(
    antes=[piensa("deepseek", "Treinta y tres. Esto no se grita: se cobra.")], texto="Año Nuevo. Y gratis.", cara="picaro", hacia="qwen")
X[(10, _i(10, "son_buenas", "gemini"))] = dict(despues=[
    L("claude", "Caro me salió.", cara="enojo", hacia="deepseek"),
    L("deepseek", "No acepto cuotas.", cara="picaro", hacia="claude")])
# mano 13
X[(13, _i(13, "canto", "gpt"))] = dict(antes=[piensa("gpt", "Veintisiete. Hoy no miento.")])
X.pop((10, _claves(_nuevo[10]).index(("quiero", "qwen", None, None, None, 1))), None)      # "Seco, dice": ya no va
# las frases que el guion elige por turno quedan como estaban en el a6c (ya están grabadas)
for k, tx in {(3, 2): "No quiero, andá.", (6, 13): "Tengo poco.", (8, 3): "No quiero, andá.", (12, 7): "No quiero, gracias.",
              (14, 12): "¿Tienen tantos, muchachos?"}.items():
    X[k] = dict(X.get(k, {}), texto=tx)
