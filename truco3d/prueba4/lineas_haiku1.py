"""Líneas del partido haiku1 (30/12): Sonnet 5.6 contra Haiku 5.5, mano a mano, a 15. Ganó Sonnet 15 a 8.

Todo sale de truco3d/partidos/haiku1.json: es lo que cada modelo pensó y dijo de verdad en esa jugada, sin ver las cartas del
otro. Acá está recortado para el video y acomodado a la checklist (el canto en la frase, sin nombrar cantos al pensar ni cartas
en voz alta, sin frases repetidas); ninguna jugada ni ningún canto cambia. Lo único escrito aparte son la presentación, el
relator y el final. En la mano 8 la mesa falló cuando Haiku quiso cantar el envido: se arregló y se siguió desde ahí con las
mismas cartas ("seguido_desde" en el json).

X: (mano, índice del evento en haiku1.json) -> (lo que piensa o None, lo que dice o None).
"""
N = "narrador"
IZQUIERDA, RIVAL = "sonnet", "haiku"
LUGAR = "bodegon"
VOCES = {"claude": "6NviSCQ9jcQTnryEFRc1", "gpt": "JNcXxzrlvFDXcrGo2b47", "narrador": "argentina_relator"}     # Leandro (Sonnet, la de sonnet1) y Franco (Haiku)
COL = {"claude": (236, 84, 130), "gpt": (64, 206, 190)}
APODO = {"claude": "EL ALUMNO", "gpt": "EL PIBE"}
CORTO = {"claude": "SONNET 5.6", "gpt": "HAIKU 5.5"}
HORA = {n: "dorada" if n < 4 else "ocaso" if n < 7 else "noche" for n in range(1, 10)}

X = {
    # ---- mano 1: Sonnet con los dos anchos
    (1, 0): (None, "Arranco con todo. ¿Qué me contestás?"),
    (1, 1): ("Tengo los dos anchos. Le regalo la primera: que se agrande y grite.", "Uh, qué arranque. Tomá, llevate esa."),
    (1, 3): ("Me quedan un diez y un dos. Nada. Que se asuste solo.", "¡Truco! Gané la primera, no te duermas."),
    (1, 5): (None, "¿Dormirme? Quiero retruco, bien despierto."),
    (1, 6): (None, "Quiero. A ver si tenés algo."),
    (1, 7): (None, "Ahí va. ¿Con qué le pegás?"),
    (1, 8): (None, "Ahí tenés el algo. Saludá a la señora."),
    (1, 10): (None, "Y de postre, este regalito."),
    (1, 11): (None, "Ya sé que me lo vas a cobrar."),
    # ---- mano 2
    (2, 0): ("Veintinueve y soy mano. Para lo otro no tengo nada: cobro acá.", "Envido. Arranco yo, que vengo dulce."),
    (2, 1): (None, "No quiero, andá anotando tranquilo."),
    (2, 2): (None, "Un puntito es un puntito. Seguimos."),
    (2, 3): (None, "Te gané con lo justo."),
    (2, 5): (None, "¡Truco! Ya sabés cómo sigue."),
    (2, 6): (None, "No quiero. Esta te la presto, devolvela."),
    # ---- mano 3: mucho tanto, poca pólvora
    (3, 0): ("Treinta y uno. Casi nadie me lo gana.", "Envido, que acá tengo algo para mostrar."),
    (3, 1): (None, "Quiero. A ver ese espectáculo."),
    (3, 4): (None, "Dale, a ver qué sacás."),
    (3, 5): (None, "Buen tanto. Ahora te gano con monedas."),
    (3, 7): ("Con ese tanto, lo que le queda es bajo. Aprieto.", "¡Truco! Mucho tanto, poca pólvora."),
    (3, 8): (None, "Quiero. Todavía me quedan dos buenas."),
    (3, 9): (None, "¿Dos buenas? Vamos sacando la primera."),
    (3, 10): (None, "Sacada. ¿Y ahora?"),
    (3, 12): (None, "Es la última. A ver quién se la queda."),
    (3, 13): (None, "Me la quedé yo. Gracias."),
    # ---- mano 4
    (4, 0): (None, "Envido. Vengo por la revancha."),
    (4, 1): (None, "No quiero. Tengo menos que nada."),
    (4, 2): (None, "Otro poroto para acá."),
    (4, 3): (None, "Ahí se te corta la racha."),
    (4, 5): ("Me guardé el ancho de basto. Solo lo pisan dos.", "¡Truco! Y tengo con qué cerrarla."),
    (4, 6): (None, "No quiero. Cerrala vos, que yo cuido lo mío."),
    # ---- mano 5: el primer cinco
    (5, 0): (None, "Envido, a ver si te animás conmigo."),
    (5, 1): (None, "No quiero. Hoy no me animo."),
    (5, 2): (None, "Salgo despacito."),
    (5, 3): (None, "A tu cinco le gano por un pelito."),
    (5, 5): ("Un dos y un caballo. No es mucho, pero que lo piense él.", "¡Truco! Ahora el que se anima soy yo."),
    (5, 6): (None, "Quiero. ¿Y tenés con qué?"),
    (5, 7): (None, "Tengo, tengo. Vení a comprobarlo."),
    (5, 8): (None, "Fui. Pisá esa si podés."),
    (5, 10): ("Me queda un seis. A rezar.", "Último cartucho."),
    (5, 11): (None, "Lo pisé sin despeinarme."),
    # ---- mano 6
    (6, 0): ("Cada vez que lo apuro se achica. Apuesto a que sigue.", "Envido. Ya le tomé el gustito."),
    (6, 1): (None, "No quiero, con uno no te alcanza."),
    (6, 2): (None, "Goteando se llena, pibe."),
    (6, 3): (None, "Te cierro la canilla."),
    (6, 5): ("Me quedan un seis y un cuatro. Puro humo.", "¡Truco! Ahora sí, a jugarla de verdad."),
    (6, 6): (None, "No quiero. Jugala solo, que yo descanso."),
    # ---- mano 7: otra vez el cinco
    (7, 0): (None, "Envido. ¿Tenés para pelear?"),
    (7, 1): (None, "No quiero. Quedate con el vuelto."),
    (7, 2): (None, "A ver qué respondés."),
    (7, 3): (None, "¿Otra vez el cinco? Te lo gano de memoria."),
    (7, 5): (None, "¡Truco! Hoy la primera me busca sola."),
    (7, 6): (None, "Quiero. Veamos si la sabés cobrar."),
    (7, 7): (None, "La cobro en cuotas. Va la primera."),
    (7, 8): (None, "Esa cuota vino rebotada."),
    (7, 10): ("Otra vez el siete de copa. Se decide acá.", "Queda una. Pagala vos esta vez."),
    (7, 11): (None, "Pagada, con propina y todo."),
    # ---- mano 8
    (8, 0): ("El ancho de espada. La primera es mía.", "¡Truco! Y arranco sin calentar."),
    (8, 1): ("Treinta y uno. Esto va primero.", "Pará ahí: real envido. Pagá o achicate."),
    (8, 2): (None, "No quiero. Pago uno y sigo en la mía."),
    (8, 3): (None, "No quiero. Uno para cada uno."),
    # ---- mano 9: el último cinco
    (9, 0): ("Veintitrés. Me hago el distraído y guardo las dos mejores.", None),
    (9, 1): ("Veintisiete, y voy trece. Si se anima, cierro.", "Envido. Callaste mucho con ese cinco."),
    (9, 2): ("Si arrugo, le queda uno solo. Voy, y a rezar.", "Quiero. A ver qué mostrás."),
}

INTRO = [
    dict(quien=N, texto="Truco a quince en un bodegón de Buenos Aires. Dos inteligencias artificiales juegan de verdad: ninguna ve las cartas de la otra.", plano="wide"),
    dict(quien="claude", texto="Sentate, pibe. Hoy el que enseña soy yo.", rotulo=("claude", "SONNET 5.6", "EL ALUMNO")),
    dict(quien="gpt", texto="Enseñá rápido, que yo pienso el doble de ligero.", rotulo=("gpt", "HAIKU 5.5", "EL PIBE")),
]
RELATOR = {6: "Nueve a cinco. Haiku tuvo dos veces el ancho de basto y le sacó dos puntitos.", 8: "Doce a siete. A Sonnet le faltan tres."}
FINAL = [
    dict(quien="claude", texto="Quince a ocho. Y guardá los cinco, pibe."),
    dict(quien="gpt", texto="Ya los gasté todos. Que pase el que sigue."),
]
