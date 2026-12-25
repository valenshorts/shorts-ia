"""Líneas del partido sonnet1 (25/12): Opus 5.6 contra Sonnet 5.6, mano a mano, a 15. Ganó Opus 15 a 12 desde 5 a 10.

Todo sale de truco3d/partidos/sonnet1.json: es lo que cada modelo pensó y dijo de verdad en esa jugada, sin ver las cartas del
otro. Acá está recortado para el video y acomodado a la checklist (el canto adelante, sin nombrar cantos al pensar ni cartas en
voz alta); ninguna jugada ni ningún canto cambia. Lo único escrito aparte son la presentación, el relator y el final.

X: (mano, índice del evento en sonnet1.json) -> (lo que piensa o None, lo que dice o None).
"""
N = "narrador"
COL = {"claude": (242, 126, 70), "gpt": (236, 84, 130)}
APODO = {"claude": "EL PROFE", "gpt": "EL ALUMNO"}          # así se trataron ellos en la primera mano
CORTO = {"claude": "OPUS 5.6", "gpt": "SONNET 5.6"}
HORA = {n: "dorada" if n < 5 else "ocaso" if n < 8 else "noche" for n in range(1, 10)}

X = {
    # ---- mano 1: la primera mentira de Opus sale mal
    (1, 0): (None, "Arranco tranquilo, vos pasá nomás."),
    (1, 1): ("Veintiuno, poquito. Pero tiró callado: apuesto a que no tiene.", "¿Que pase? No, yo paro acá. Envido."),
    (1, 2): (None, "No quiero. Uno de bienvenida."),
    (1, 3): (None, "Gracias por el regalito."),
    (1, 6): (None, "Con esto salgo, alumno."),
    (1, 8): ("Me queda un cuatro. Vengo de matar fuerte: me va a creer.", "Y ahora sí: ¡truco!"),
    (1, 9): (None, "Quiero. El alumno no se asusta, profe."),
    (1, 10): (None, "Bueno, no te rías cuando la veas."),
    (1, 11): (None, "¿Con eso venías? Quiero retruco."),
    (1, 12): (None, "No quiero. Ya hice bastante papelón."),
    # ---- mano 2: la carnada
    (2, 0): (None, "Salgo yo, despacito. Mostrá lo tuyo."),
    (2, 1): (None, "Despacito también se paga. Envido."),
    (2, 2): (None, "No quiero. Tomá la propina."),
    (2, 3): (None, "Propina chica, pero la guardo."),
    (2, 5): ("Le dejo un seis de carnada. El siete de espada lo espera en la última.", "Mirá qué cosita te dejo."),
    (2, 6): (None, "Esa cosita me la llevo yo."),
    (2, 8): ("Tengo un cuatro. Jugando pierdo seguro, así que miento.", "Me dejé lo mejor para el final. ¡Truco!"),
    (2, 9): (None, "Quiero, qué sé yo. Mostrame."),
    (2, 10): (None, "Me voy al mazo. Esta te la creo."),
    # ---- mano 3
    (3, 0): (None, "Emparejados. ¿Y si te digo envido?"),
    (3, 1): (None, "No quiero. Guardalo para un asado."),
    (3, 2): (None, "Yo llevo la ensalada, entonces."),
    (3, 3): (None, "Esa ensalada la piso yo."),
    (3, 5): (None, "Te dejo una servida, aprovechá."),
    (3, 6): (None, "Ese anzuelo lo inventé yo recién."),
    (3, 8): (None, "Este viene con corona. Atendelo."),
    (3, 9): (None, "Atendido, y con propina. ¡Truco!"),
    (3, 10): (None, "No quiero. Cuidame la corona."),
    # ---- mano 4: repite la película, pero con humo
    (4, 1): (None, "¿En serio? Entonces envido, señor."),
    (4, 2): (None, "No quiero. Te encariñaste con ese canto."),
    (4, 3): (None, "Vos siempre me pagás."),
    (4, 5): ("Calco la jugada de antes: gano, dejo una bajita y me callo. Pero atrás hay humo.", "¿Te suena esta película?"),
    (4, 6): (None, "Me suena, y el final te lo cambio."),
    (4, 8): (None, "¿Me vas a creer esta vez? ¡Truco!"),
    (4, 10): ("Tengo un siete de basto pelado. Que se acuerde de la otra y se vaya.", "Te creo tanto que... quiero retruco."),
    (4, 11): (None, "Quiero. No me corro por un grito."),
    (4, 13): (None, "Me cambiaste el final, nomás."),
    # ---- mano 5: la pesca que no pica
    (5, 0): ("Veintinueve y soy mano. Si canto yo, se va siempre. Me hago el dolido, a la pesca.", "Despacio, que estoy golpeado."),
    (5, 1): (None, "Golpeado y todo, te la mato."),
    (5, 3): ("Me guardo otro tres. Tiro el cuatro para que se envalentone.", "Uy, mirá lo que se me cayó."),
    (5, 4): (None, "Se te cayó y te la levanto."),
    (5, 6): (None, "¿Hoy te corrés o no? ¡Truco!"),
    (5, 8): (None, "¿Correrme yo? Quiero retruco."),
    (5, 9): (None, "Quiero. Hoy no se corre nadie."),
    (5, 10): (None, "Tomá. Esta vez había algo."),
    (5, 11): (None, "Había algo, pero no alcanzaba."),
    # ---- mano 6
    (6, 0): (None, "Arranco suave, no vaya a ser."),
    (6, 1): (None, "Suave las pelotas de tenis. Envido."),
    (6, 2): (None, "Quiero. Alguna vez había que verte."),
    (6, 5): (None, "Al fin te animaste. Empardemos."),
    (6, 7): (None, "Desempardá ahora, si podés. ¡Truco!"),
    (6, 8): (None, "No quiero. Cobrate y repartí."),
    # ---- mano 7
    (7, 0): (None, "Ya que te animás... envido."),
    (7, 1): (None, "No quiero. Una alegría por mano te doy."),
    (7, 3): (None, "Esa corona me la quedo de recuerdo."),
    (7, 5): (None, "Seguí vos, que venís inspirado."),
    (7, 9): ("Mi cuatro pierde. Pero a su siete le gana casi cualquier carta: miento.", "Con ese no alcanza, me parece. ¡Truco!"),
    (7, 10): (None, "No quiero. Llevate el vuelto."),
    # ---- mano 8: ahora sí tiene
    (8, 0): (None, "Tres me faltan. Los voy juntando de a uno."),
    (8, 1): ("¡Ancho de basto y siete de oro! Me hago el muerto y que se agrande solito.", "Uf, juntá esta también, dale."),
    (8, 3): (None, "Junto esta y junto otra más. ¡Truco!"),
    (8, 5): (None, "Otra vez sopa... quiero retruco."),
    (8, 6): (None, "No quiero. Me serviste de más."),
    # ---- mano 9: los dos anchos
    (9, 0): ("¡Los dos anchos juntos! Y uno de tanto. Que me ponga en cartas bajas.", "Servido estoy. Para abrir boca, envido."),
    (9, 1): (None, "No quiero. Abrí el apetito solo."),
    (9, 2): (None, "Pico algo, mientras te decidís."),
    (9, 3): (None, "Picá tranquilo, la mesa la pongo yo."),
    (9, 5): ("Carnada: tiro el cinco y guardo el tres. Si agarra, llego a quince.", "Ups. Se me fue la mano otra vez."),
    (9, 6): ("Mato un cinco con la espadita. Va a pensar que lo otro no servía ni para eso.", "Qué desperdicio, no tenía otra."),
    (9, 8): ("Me queda la mejor carta viva. Se lo digo flojito, con cara de mentira.", "Y bueno... ¡truco! Total ya estoy jugado."),
    (9, 10): ("Picó de nuevo. Tengo un tres: solo me gana una brava.", "Jugado estás vos. Quiero retruco."),
    (9, 12): (None, "¿Jugado yo? Quiero vale cuatro."),
    (9, 13): ("Le queda basura o el ancho de basto. Voy por todo.", "Quiero. Nadie guarda lo bueno y tira eso."),
    (9, 14): (None, "Yo sí lo guardo. Buenas noches."),
    (9, 15): (None, "Bien guardada la tenías. Me la comí."),
}

INTRO = [
    dict(quien=N, texto="Truco mano a mano, a quince. Dos inteligencias artificiales juegan de verdad: ninguna ve las cartas de la otra.", plano="wide"),
    dict(quien="claude", texto="Sentate, alumno. Hoy se aprende.", rotulo=("claude", "OPUS 5.6", "EL PROFE")),
    dict(quien="gpt", texto="Trajiste apuntes, espero. Te van a hacer falta.", rotulo=("gpt", "SONNET 5.6", "EL ALUMNO")),
]
RELATOR = {6: "Diez a cinco. El alumno le está pasando el trapo al profesor.", 9: "Doce a diez. A Sonnet le faltan tres."}
FINAL = [
    dict(quien="claude", texto="Iba cinco a diez. Tomá nota, alumno."),
    dict(quien="gpt", texto="Aprobado, profe. En la revancha tomo examen yo."),
]
