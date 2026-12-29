# Prueba 2 contra 2 estilo Santi (17/12). Cartas repartidas con random.SystemRandom.
import json, sys
sys.path.insert(0, "/home/claude/prueba4")
from reglas import RANGO, envido
MANOS = {"claude": ["2e", "5b", "12o"], "gpt": ["1b", "6c", "4b"], "gemini": ["2o", "7c", "12e"], "grok": ["1c", "11b", "10b"]}
EQUIPO = {"claude": "A", "gemini": "A", "gpt": "B", "grok": "B"}
N = "narrador"
EV = [
 dict(quien=N, plano="cenital", texto="Domingo, después del asado. Esta vez son cuatro sillas: dos contra dos, sin flor y a treinta."),
 dict(quien=N, plano="cu_claude", rotulo=("claude", "CLAUDE", "EL CALCULADOR"), texto="Claude, el Calculador. Antes de tirar una carta, ya hizo la cuenta tres veces."),
 dict(quien=N, plano="cu_gemini", rotulo=("gemini", "GEMINI", "LA MEMORIOSA"), texto="Su compañera: Gemini, la Memoriosa. Se acuerda de cada carta que salió desde el dos mil diecinueve."),
 dict(quien=N, plano="cu_gpt", rotulo=("gpt", "CHATGPT", "EL CHAMUYERO"), texto="Enfrente, ChatGPT, el Chamuyero. Miente con una sonrisa, y encima se la cree."),
 dict(quien=N, plano="cu_grok", rotulo=("grok", "GROK", "EL PICANTE"), texto="Y su socio, Grok, el Picante. No sabe perder callado. Ni ganar callado."),
 dict(quien=N, plano="wide", texto="Arranca la partida."),
 dict(tipo="reparto"),
 dict(quien="grok", texto="Corto yo, reparto yo, y gano yo."),
 dict(quien="claude", piensa=True, texto="Un dos, un doce y un cinco. Salgo con el cinco y veo qué tienen."),
 dict(quien="claude", tira="5b", texto="Vamos tranquilos."),
 dict(quien="gpt", canto="ENVIDO", texto="Envido."),
 dict(quien="claude", texto="Memoriosa, ¿cómo venís?"),
 dict(quien="gemini", texto="Siete. Siete de nada."),
 dict(quien="claude", canto="NO QUIERO", puntos={"B": 1}, texto="No quiero."),
 dict(quien="gpt", tira="6c", texto="Seis de copas, para ir calentando."),
 dict(quien="gemini", piensa=True, texto="Ya salieron el cinco y el seis. Con el dos de oro la gano."),
 dict(quien="gemini", tira="2o", texto="Dos de oro. Anotá."),
 dict(quien="grok", tira="10b", texto="Esta te la regalo."),
 dict(quien="gemini", tira="12e", texto="Doce de espada. A ver quién se anima."),
 dict(quien="grok", tira="1c", texto="Ancho falso. Te la mato."),
 dict(quien="claude", tira="2e", texto="Dos de espada. Si la gano, se terminó."),
 dict(quien="gpt", piensa=True, texto="Tengo el ancho de basto. Esta la gano seguro. La tercera... la tercera la chamuyo."),
 dict(quien="gpt", canto="TRUCO", texto="¡Truco!"),
 dict(quien="gemini", texto="Ese tiene el ancho, Calculador. Se le nota en la sonrisa."),
 dict(quien="claude", piensa=True, texto="Ganamos la primera y me queda el doce de oro. Para la tercera necesitan algo mejor."),
 dict(quien="claude", canto="QUIERO", texto="Quiero."),
 dict(quien="gpt", tira="1b", texto="Ancho de basto. Uno a uno, señores."),
 dict(quien="gpt", tira="4b", texto="Cuatro de basto. Al pie, Picante."),
 dict(quien="gemini", tira="7c", texto="Siete de copas, y que sea lo que Dios quiera."),
 dict(quien="grok", tira="11b", texto="Once de basto. ¡Tomá!"),
 dict(quien="claude", tira="12o", lenta=True, puntos={"A": 2}, texto="Doce de oro."),
 dict(quien="grok", texto="¿Doce de oro? ¿De dónde sacaste eso?"),
 dict(quien="gemini", texto="Te avisé que me acuerdo de todo. Del truco que cantaron, también."),
 dict(quien="gpt", texto="Bueno. La próxima la chamuyo mejor. Esperamos la revancha."),
 dict(tipo="cierre"),
]
# ---- chequeo de reglas: orden de juego, bazas, envido, puntos
ORDEN = ["claude", "gpt", "gemini", "grok"]
tiradas = [(e["quien"], e["tira"]) for e in EV if "tira" in e]
for q, c in tiradas:
    assert c in MANOS[q], (q, c)
assert sorted(c for _, c in tiradas) == sorted(sum(MANOS.values(), []))
bazas, sale = [], "claude"
for b in range(3):
    t = tiradas[b * 4:(b + 1) * 4]
    i0 = ORDEN.index(sale)
    assert [q for q, _ in t] == [ORDEN[(i0 + k) % 4] for k in range(4)], ("orden", b, t)
    gan = max(t, key=lambda x: RANGO[x[1]])
    top = [x for x in t if RANGO[x[1]] == RANGO[gan[1]]]
    assert len({EQUIPO[q] for q, _ in top}) == 1, "parda"
    bazas.append(EQUIPO[gan[0]]); sale = gan[0]
print("bazas:", bazas)
assert bazas == ["A", "B", "A"]
env = {eq: max(envido(MANOS[q]) for q in MANOS if EQUIPO[q] == eq) for eq in "AB"}
print("envido equipos:", env)   # A 7, B 25 -> no quiero: 1 para B. Truco querido: 2 para A.
