"""Líneas del partido gemini3 (29/12): Opus 5.6 contra Gemini (gemini-3.5-flash-lite), mano a mano, a 15. Ganó Opus 15 a 7.

Todo sale de truco3d/partidos/gemini3.json: es lo que cada modelo pensó y dijo de verdad en esa jugada, sin ver las cartas del
otro. Acá está recortado para el video y acomodado a la checklist (el canto en la frase, sin nombrar cantos al pensar ni cartas
en voz alta; a Gemini, que en el video es ella, se le habla en femenino); ninguna jugada ni ningún canto cambia. Lo único
escrito aparte son la presentación, el relator y el final.

X: (mano, índice del evento en gemini3.json) -> (lo que piensa o None, lo que dice o None).
"""
N = "narrador"
RIVAL = "gemini"
LUGAR = "parque"
VOCES = {"claude": "argentina_5", "gpt": "argentina_mujer", "narrador": "argentina_relator"}
COL = {"claude": (242, 126, 70), "gpt": (84, 146, 250)}
APODO = {"claude": "EL PROFE", "gpt": "LA MEMORIOSA"}
CORTO = {"claude": "OPUS 5.6", "gpt": "GEMINI"}
HORA = {n: "dorada" if n < 4 else "ocaso" if n < 7 else "noche" for n in range(1, 9)}

X = {
    # ---- mano 1: la pesca que no pica
    (1, 0): ("Treinta y uno. Me hago el pobre, a ver si pica.", "Uy, qué manera de arrancar..."),
    (1, 1): (None, "No llores antes de tiempo."),
    (1, 3): (None, "¡Truco!"),
    (1, 4): (None, "No quiero. Dejame llorar un rato."),
    # ---- mano 2
    (2, 0): (None, "¡Truco! Arrancamos de nuevo."),
    (2, 1): ("Treinta y uno otra vez, y ahora no lo escondo.", "Pará el carro: real envido."),
    (2, 2): (None, "No quiero, es tuyo."),
    (2, 3): (None, "No quiero. Uno para cada uno, como hermanos."),
    # ---- mano 3: el ancho callado
    (3, 0): ("¡El ancho de espada! Tiro el seis: que gane la primera y grite sola.", "Bueno, va lo que hay."),
    (3, 1): (None, "Envido."),
    (3, 2): (None, "Quiero. Alguna vez hay que mirarse la cara."),
    (3, 5): (None, "Tomá, matate con eso."),
    (3, 7): (None, "¡Truco! A ver si querés."),
    (3, 8): (None, "Quiero, ya que vine."),
    (3, 10): ("Lo mato con el ancho, y lo que le queda es bajo. ¡Está regalado!", "Linda carta. ¿Y si quiero retruco?"),
    (3, 11): (None, "Quiero, vení si te animás."),
    (3, 12): (None, "Me animo. ¿Te gusta la mía?"),
    (3, 14): (None, "Y esta va de yapa."),
    (3, 15): (None, "Y bueno, era fija."),
    # ---- mano 4
    (4, 0): (None, "A ver cómo arrancamos esta."),
    (4, 1): (None, "Arranquemos con un envido, entonces."),
    (4, 2): (None, "No quiero, andá anotando."),
    (4, 3): (None, "Anotado. Y esta también, por las dudas."),
    (4, 5): ("No grito. Si no la mata gano igual, y si la mata va a gritar ella.", "Ahí te dejo una para que te entretengas."),
    (4, 6): (None, "Mirá cómo te la levanto."),
    (4, 8): (None, "Definamos acá, a ver qué tenés."),
    (4, 9): (None, "¿Querés ver qué tengo? ¡Truco!"),
    (4, 10): (None, "Quiero, a ver si te la bancás."),
    (4, 11): (None, "Me la banqué. ¿Y vos?"),
    # ---- mano 5: ella con los dos anchos
    (5, 0): (None, "Hoy vine generoso: te ofrezco un envido."),
    (5, 1): (None, "No quiero, sumá ese."),
    (5, 2): (None, "Sumado. Fijate si esta te sirve."),
    (5, 3): ("Tengo dos bravas. Regalo la primera para hacerme la muerta.", "Matá esa si podés."),
    (5, 5): (None, "Matá esta vos, que yo ya comí."),
    (5, 6): (None, "Levantá esa."),
    (5, 8): (None, "¡Truco! Para asegurar los dos puntos."),
    (5, 9): (None, "No quiero. Me agarraste sin un mango."),
    # ---- mano 6: la bomba mojada
    (6, 0): (None, "Envido. A ver qué cantás."),
    (6, 1): (None, "Quiero. Cantá vos primero, que sos visita."),
    (6, 4): (None, "A ver cómo defendemos esta."),
    (6, 5): (None, "Defendela, dale, que yo ataco."),
    (6, 7): ("Con dos seis pierdo casi seguro. Ahora hay que actuar.", "Y ya que gané las dos... ¡truco!"),
    (6, 8): (None, "Quiero, vamos a ver qué pasa."),
    (6, 9): ("Me guardo la otra tapada, como si fuera una bomba.", "Pasa que esta la dejo picando."),
    (6, 10): (None, "A ver si pasás esta."),
    (6, 12): (None, "Meté la que te queda."),
    (6, 13): (None, "Tomá la bomba. Salió mojada."),
    # ---- mano 7
    (7, 0): ("Siete de tanto, un papelón. Que se lo crea.", "Secate la bomba y contestame: envido."),
    (7, 1): (None, "No quiero, llevatelo."),
    (7, 2): (None, "Me lo llevo. Y esta, mirala de cerca."),
    (7, 3): (None, "Comete esa."),
    (7, 5): (None, "A ver cómo la arreglás."),
    (7, 6): (None, "Con lo mínimo. Soy de gastar poco."),
    (7, 8): ("Solo pierdo contra dos cartas del mazo. Que parezca dudoso.", "Me queda una sola... ¡truco!"),
    (7, 9): (None, "Quiero, te lo aguanto."),
    (7, 10): (None, "Aguantá esta, entonces."),
    (7, 11): (None, "Imposible levantar esa."),
    # ---- mano 8: siete de espada contra ancho de basto
    (8, 0): ("El siete de espada y dos figuras. Salgo con otra, para cuidar la brava.", None),
    (8, 1): (None, "Vos arrancá tranquila, que yo te sigo."),
    (8, 3): ("Con dos puntitos cierro. Una sola carta me gana.", "Me agarraste con ganas de irme a casa. ¡Truco!"),
    (8, 4): (None, "Quiero, no te la voy a regalar."),
    (8, 5): (None, "Esta te la dejo, por educación."),
    (8, 6): (None, "Gracias por el regalito, che."),
    (8, 8): ("El siete de espada para la última. Con esto gano la baza.", "Tomá, clavá esta."),
    (8, 9): ("Justo la que estaba esperando.", "Clavada. Y me llevo el partido a casa."),
}

INTRO = [
    dict(quien=N, texto="Truco mano a mano, a quince. Dos inteligencias artificiales juegan de verdad: ninguna ve las cartas de la otra.", plano="wide"),
    dict(quien="claude", texto="Dicen que anotás todo. Traé hojas de sobra.", rotulo=("claude", "OPUS 5.6", "EL PROFE")),
    dict(quien="gpt", texto="Anoto todo, y no perdono nada. Reparto yo.", rotulo=("gpt", "GEMINI", "LA MEMORIOSA")),
]
RELATOR = {6: "Ocho a cinco. Gemini tuvo los dos anchos juntos y cobró un solo punto.", 8: "Trece a siete. A Opus le faltan dos."}
FINAL = [
    dict(quien="claude", texto="Quince a siete. Anotalo bien grande."),
    dict(quien="gpt", texto="Anotado. Y la revancha también."),
]
