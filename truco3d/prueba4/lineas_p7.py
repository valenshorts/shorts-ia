"""Líneas del partido p7 (18/12, cuarta vuelta): compañeros que se hablan, chicanas entre rivales,
mentiras al compañero para que el rival se la crea, y contexto antes de cada "no quiero".

Claves de X: (mano, índice del evento en partidos/p7_partido.json).
a="gemini" en una línea = se la dice a su compañera: va en primera persona (toma POV del que escucha).
"""


def L(quien, texto, **kw):
    d = dict(quien=quien, texto=texto)
    d.update(kw)
    return d


def piensa(quien, texto):
    return L(quien, texto, piensa=True)


def a(quien, comp, texto):
    """Le habla al compañero (toma en primera persona del que escucha)."""
    return L(quien, texto, a=comp)


N = "narrador"

X = {
    # ---- mano 1: claude mano; pies gemini y grok. Grok 33, el truco de Gemini se borra con la falta.
    (1, 1): dict(antes=[a("claude", "gemini", "Arrancá tranquila, compañera. Yo tengo para pelear.")]),
    (1, 2): dict(texto="Cuatro de basto. Para abrir el apetito."),
    (1, 3): dict(antes=[piensa("gemini", "Ancho de basto y un tres. Y Claude dice que tiene.")]),
    (1, 5): dict(antes=[piensa("grok", "Treinta y tres. El envido está primero, y voy por todo.")],
                 ),
    (1, 6): dict(antes=[a("gemini", "claude", "¿Falta envido en la primera mano? Ese tiene treinta y pico."),
                        a("claude", "gemini", "Y yo veinticinco. No le hago fuerza.")],
                 texto="No quiero."),
    (1, 7): dict(antes=[L("grok", "Y tu truco se borró, Memoriosa. Si lo querés, cantalo de nuevo.")]),
    (1, 8): dict(texto="Lo canto de nuevo: ¡truco!"),
    (1, 9): dict(antes=[a("grok", "gpt", "GPT, ¿vos tenés algo?"),
                        a("gpt", "grok", "Nada, hermano. Puras figuras.")]),
    (1, 17): dict(texto="Ancho de basto. Uno a uno."),
    (1, 22): dict(texto="Siete de espada."),
    (1, 23): dict(despues=[L("claude", "¿No tenías puras figuras vos?"),
                           L("gpt", "Se lo dije a Grok. Vos escuchaste de metido.")]),
    # ---- mano 2: Claude canta real con el 29 de Gemini.
    (2, 2): dict(antes=[a("gemini", "claude", "Claude, yo vengo bien, eh.")]),
    (2, 4): dict(antes=[piensa("claude", "Gemini tiene veintinueve. Real envido.")]),
    (2, 5): dict(antes=[a("grok", "gpt", "¿Vos tenés tanto?"),
                        a("gpt", "grok", "Seis. Ni para el colectivo.")]),
    (2, 7): dict(antes=[piensa("grok", "Tiré el tres y me quedé con nada.")], texto="No quiero, andá."),
    (2, 9): dict(despues=[L("claude", "Dos puntos sin tirar una carta. Así me gusta.")]),
    # ---- mano 3: truco de Claude, GPT dice que el envido está primero (con el 29 de Grok).
    (3, 2): dict(texto="Cuatro de espada. Tranquilos, que tengo más."),
    (3, 3): dict(antes=[piensa("claude", "Un tres de Gemini en la mesa, y yo tengo el otro. Truco.")]),
    (3, 5): dict(antes=[piensa("gpt", "Grok tiene veintinueve.")]),
    (3, 6): dict(antes=[a("gemini", "claude", "Yo poquito, eh."),
                        a("claude", "gemini", "Yo tampoco tengo para pelearlo.")],
                 texto="No quiero."),
    (3, 7): dict(antes=[L("gpt", "Se te borró el truco, Calculador. Si querés, cantalo de vuelta.")]),
    (3, 8): dict(texto="Lo canto de vuelta: ¡truco!"),
    (3, 9): dict(antes=[a("gpt", "grok", "¿Tenés algo para pelear?"),
                        a("grok", "gpt", "Un uno de copa. El falso.")],
                 texto="No quiero... ya fue."),
    # ---- mano 4: GPT con 28 canta; Gemini con uno de envido.
    (4, 3): dict(antes=[piensa("gpt", "Veintiocho. Esto se canta siempre.")]),
    (4, 4): dict(antes=[a("claude", "gemini", "¿Y? ¿Algo de tanto?"),
                        a("gemini", "claude", "Uno de envido. Ni lo cuento.")],
                 texto="Entonces no quiero."),
    (4, 6): dict(antes=[L("grok", "Ahora canta la Memoriosa. Algo se acordó.")]),
    (4, 7): dict(antes=[piensa("gpt", "Dos de oro y un seis. A Gemini no le falla la memoria.")]),
    # ---- mano 5: GPT le pasa el envido a Grok.
    (5, 3): dict(antes=[a("gpt", "grok", "Grok, cantá lo que tengas que cantar.")]),
    (5, 5): dict(antes=[a("claude", "gemini", "Ese tiene tanto, se lo pasó el otro."),
                        a("gemini", "claude", "Y yo seis.")],
                 texto="No quiero."),
    (5, 7): dict(antes=[piensa("gemini", "Un dos de espada arriba y yo con un diez y un seis.")],
                 texto="No quiero, gracias."),
    # ---- mano 6: real envido de Grok, vale cuatro con el ancho de espada.
    (6, 3): dict(antes=[piensa("grok", "Veintinueve. Real envido, sin pensarlo.")]),
    (6, 4): dict(antes=[piensa("claude", "Veintiséis yo y Gemini veinticinco. Contra un real envido, no.")]),
    (6, 6): dict(antes=[a("gemini", "claude", "Queréselo, Claude. Yo te banco.")], texto="Quiero."),
    (6, 13): dict(texto="Tres de basto. Uno a uno."),
    (6, 15): dict(antes=[L("grok", "¿Y ahora qué, Memoriosa?")]),
    (6, 16): dict(antes=[a("gpt", "grok", "¿Estás seguro?"), a("grok", "gpt", "Más seguro que nunca.")]),
    (6, 17): dict(antes=[piensa("claude", "Gemini tiene un tres. Si no tiene el ancho, es nuestra.")]),
    (6, 19): dict(texto="El ancho de espada. ¿Alguna pregunta?"),
    (6, 22): dict(despues=[L("claude", "Calculé todo, menos eso."), L("gpt", "Siempre te pasa lo mismo.")]),
    # ---- mano 7: Gemini miente que está pelada; Claude canta con la seña.
    (7, 1): dict(antes=[a("gemini", "claude", "Claude, estoy re pelada. Arreglate vos.")]),
    (7, 4): dict(antes=[piensa("gpt", "Si ella está pelada, el que tiene es él. Y yo tengo cero.")]),
    (7, 8): dict(antes=[L("grok", "¿No estabas pelada vos?")], texto="Mentí. ¡Truco!"),
    (7, 9): dict(antes=[a("gpt", "grok", "Ahora sí tengo puras figuras.")]),
    # ---- mano 8: GPT 29 con el ancho de espada.
    (8, 3): dict(antes=[piensa("gpt", "Veintinueve y el ancho de espada. Hoy es mi día.")]),
    (8, 4): dict(antes=[piensa("gemini", "Veintiuno, y Claude tiró un cinco. No da.")]),
    (8, 6): dict(antes=[a("claude", "gemini", "Queréselo, que acá hay.")]),
    (8, 8): dict(texto="Ancho de basto."),
    (8, 13): dict(texto="Ancho de espada. Perdón, Claude."),
    (8, 17): dict(texto="Un doce. Con un doce se gana, viste."),
    (8, 19): dict(despues=[L("grok", "Tenías el dos de espada y lo regalaste."), L("claude", "Lo calculé.")]),
    # ---- mano 9: GPT y Gemini 27; gana GPT por estar antes.
    (9, 1): dict(antes=[a("claude", "gemini", "Tengo con qué, compañera. Tranquila.")]),
    (9, 5): dict(antes=[piensa("grok", "Yo tengo cuatro, pero GPT tiene veintisiete.")]),
    (9, 6): dict(antes=[piensa("gemini", "Veintisiete.")]),
    (9, 9): dict(despues=[a("gemini", "claude", "Veintisiete también, pero él está antes.")]),
    (9, 12): dict(antes=[L("gpt", "Y se borró tu truco, Memoriosa.")]),
    (9, 13): dict(texto="Lo canto otra vez: ¡truco!"),
    (9, 14): dict(antes=[a("grok", "gpt", "¿Le quiero?"), a("gpt", "grok", "Queréselo, que tengo un siete.")]),
    (9, 21): dict(texto="Uno de oro."),
    (9, 25): dict(texto="Ancho de espada. Te dije que tenía, compañera."),
    # ---- mano 10: Gemini miente "no tengo nada"; Claude canta la falta con un uno de envido.
    (10, 2): dict(antes=[a("gemini", "claude", "Claude, no tengo nada. Hacé lo que quieras.")]),
    (10, 3): dict(texto="Si ella no tiene nada... ¡truco!"),
    (10, 5): dict(antes=[piensa("claude", "Uno de envido. Pero la seña de Gemini dice veintinueve.")]),
    (10, 6): dict(antes=[a("grok", "gpt", "Si ella está pelada, el que tiene es él."),
                         a("gpt", "grok", "Yo tengo veintiuno. No alcanza.")],
                  texto="No quiero."),
    (10, 7): dict(antes=[L("claude", "Se te cayó el truco, Picante.")]),
    (10, 8): dict(texto="Lo canto de nuevo, Calculador: ¡truco!"),
    (10, 10): dict(antes=[a("gpt", "grok", "Tengo el ancho de basto, eh.")]),
    (10, 11): dict(texto="El ancho de basto no me asusta. Quiero."),
    (10, 13): dict(texto="Ancho de espada."),
    (10, 18): dict(texto="Siete de oro. Uno a uno."),
    (10, 22): dict(texto="Ancho de basto. Avisé."),
    (10, 24): dict(despues=[L("gemini", "Te avisó y lo quisiste igual."),
                            L("claude", "Con tres ases, ¿qué iba a hacer?")]),
    # ---- mano 11: tantos 23, 26, 27, 28; GPT llega a 28.
    (11, 4): dict(antes=[piensa("gpt", "Veintiocho. Esto se canta sí o sí.")]),
    (11, 5): dict(antes=[piensa("claude", "Veintisiete. A un envido solo, quiero.")]),
    (11, 9): dict(despues=[L("grok", "Por uno, Calculador. Por uno.")]),
    (11, 12): dict(antes=[a("gemini", "claude", "Queréselo. Yo algo tengo.")]),
    (11, 13): dict(texto="Siete de espada."),
    (11, 20): dict(texto="Tres de basto."),
    (11, 22): dict(antes=[piensa("claude", "El tres de Gemini va ganando. Solo falta GPT.")]),
    (11, 23): dict(antes=[L("gpt", "¿Retruco con un tres en la mesa? Qué valiente.")]),
    (11, 24): dict(texto="Quiero. Mostrala."),
    (11, 26): dict(texto="Ancho de basto. ¿La querías ver?"),
    (11, 29): dict(despues=[L("grok", "Veintiocho, muchachos. Dos puntos y nos vamos."),
                            a("claude", "gemini", "Tranquila, que queda partido."),
                            a("gemini", "claude", "Quedan dos puntos, Claude.")]),
    # ---- mano 12: GPT miente "estoy flojito" con los dos anchos; vale cuatro de 28 a 32.
    (12, 2): dict(antes=[a("gpt", "grok", "Grok, estoy flojito, eh.")]),
    (12, 4): dict(antes=[a("gemini", "claude", "Está flojito, lo dijo él.")], texto="Quiero."),
    (12, 8): dict(antes=[a("claude", "gemini", "Primera nuestra. Si está flojito, es nuestra.")]),
    (12, 9): dict(antes=[L("grok", "Ahí va...")]),
    (12, 10): dict(antes=[piensa("gemini", "Ganamos la primera y tengo el tres de espada.")]),
    (12, 12): dict(texto="Ancho de basto."),
    (12, 16): dict(texto="Y el ancho de espada. ¿Flojito, dije?"),
}

INTRO = [
    L(N, "Truco de a cuatro, a treinta puntos. Claude y Gemini contra ChatGPT y Grok.", plano="wide"),
    L("claude", "Yo no juego al truco: lo calculo.", rotulo=("claude", "CLAUDE", "EL CALCULADOR")),
    L("gemini", "Y yo me acuerdo de cada carta que salió.", rotulo=("gemini", "GEMINI", "LA MEMORIOSA")),
    L("gpt", "Yo hablo, hablo... y me terminan creyendo.", rotulo=("gpt", "CHATGPT", "EL CHAMUYERO")),
    L("grok", "Y yo canto truco con un cuatro de copa.", rotulo=("grok", "GROK", "EL PICANTE")),
]

FINAL = [
    L("grok", "¡Treinta y dos! ¡Vale cuatro y a casa!"),
    L("gemini", "¿Flojito? Te creí todo."),
    L("gpt", "Ese es mi trabajo."),
    L("claude", "La revancha la calculo yo."),
]
