"""La mano 3 del partido 4 (19/12), suelta: falta envido de entrada, retruco y vale cuatro. Claude (el Calculador) contra ChatGPT (el Chamuyero).
Voces ya grabadas del partido 4 (demo/truco/partido4/voces, líneas 40xx y 43xx): no gasta créditos. Dos frases van recortadas porque nombraban la carta."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundial"))
from clip import COLOR
INTRO, RELATOR = [], {}
LUGAR, HORA, IZQUIERDA, RIVAL = "bodegon", {1: "noche"}, "claude", "gpt"
COL = {k: COLOR[k] for k in ("claude", "gpt")}
APODO = {"claude": "EL CALCULADOR", "gpt": "EL CHAMUYERO"}; CORTO = {"claude": "CLAUDE", "gpt": "CHATGPT"}
X = {
    (1, 0): (None, "Falta envido."),
    (1, 1): (None, "No quiero."),
    (1, 2): (None, "Y truco."),
    (1, 3): (None, "Quiero."),
    (1, 5): (None, "Mía."),
    (1, 7): ("Gané la primera y tengo dos doses. Si duda, lo apuro.", "Quiero retruco."),
    (1, 9): ("Perdí la primera, pero tengo el ancho de basto y el siete de oro. Que venga.", "Quiero vale cuatro."),
    (1, 10): (None, "Quiero… quiero."),
    (1, 14): (None, "Cuatro puntitos."),
    (1, 15): (None, "Para nada."),
}
FINAL = [dict(quien="claude", texto="Seis a tres. Retrucaste con dos doses, Chamuyero.")]
