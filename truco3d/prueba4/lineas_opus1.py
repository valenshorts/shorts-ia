"""Líneas del partido opus1 (22/12): Opus 5.6 contra Opus 5.5, mano a mano, a 15.

Todo sale de truco3d/partidos/opus1.json: es lo que cada modelo pensó y dijo de verdad en esa jugada. Acá está
recortado para el video y acomodado a la checklist (sin nombrar cantos al pensar ni cartas en voz alta); ninguna
jugada ni ningún canto cambia. Lo único escrito aparte son la presentación, el final y las líneas del relator.

X: (mano, índice del evento en opus1.json) -> (lo que piensa o None, lo que dice o None).
"""
N = "narrador"

X = {
    # ---- mano 1
    (1, 0): ("Para jugar no tengo nada: dos cincos y una sota. Pero junto veinticinco y soy mano.",
             "Envido. Arranquemos con ganas, che."),
    (1, 1): ("Tengo cinco de tanto, ni en pedo.", "No quiero, arrancá vos nomás."),
    (1, 2): (None, "Uno para la libreta. Matá si podés."),
    (1, 3): (None, "Mato con lo justo, tomá."),
    (1, 5): ("Gané la primera. Si cantó los puntos, las otras dos son bajitas: mi ancho falso les gana.",
             "¡Truco! A ver si cantabas por cantar."),
    (1, 6): ("Me quedan dos cincos. No le gano ni a un seis.", "No quiero. Uno y uno, seguimos parejos."),
    # ---- mano 2
    (2, 0): ("Treinta y tres y el siete de oro. Tiro el cuatro callado, a ver si me canta y le subo.",
             "Ahí va, tirá tranquilo."),
    (2, 1): ("Tengo siete miserables de tanto. Pero salió callado siendo mano: lo apuro barato.",
             "¿Callado y con un cuatro? Envido, entonces."),
    (2, 2): ("Se comió el amague. Con treinta y tres siendo mano no pierdo nunca.",
             "Falta envido. Te tiraste a la pileta sin agua."),
    (2, 3): (None, "No quiero. Epa, estabas escondido atrás de la parrilla."),
    (2, 4): (None, "Bueno, a ver cómo venís de cartas ahora."),
    (2, 6): ("Tengo la primera y el siete de espada guardado. Tiro este bien callado: si se agranda, le subo.",
             "Tomá, seguí vos. Tranquilo."),
    (2, 7): (None, "Esa la mato. Vamos a la tercera."),
    (2, 9): ("Me queda un seis pelado. Si tiró ese siete es porque guarda algo mejor.", "Tirá, que no muerde."),
    (2, 10): ("Dejó un seis en la mesa y yo tengo el siete de espada: esto está ganado.",
              "¡Truco! Con ese seis no asustás a nadie."),
    (2, 11): (None, "No quiero. Llevate esa, yo ya cobré."),
    # ---- mano 3
    (3, 0): ("Veintisiete y soy mano. Me acaba de ver mintiendo: capaz ahora agarra.",
             "Envido. Y esta vez no me corrés tan fácil."),
    (3, 1): ("Tengo veintisiete. Canta en todas las manos, así que voy sin miedo.",
             "Quiero. Tres en tres manos, algo es chamuyo."),
    (3, 4): ("Salgo con el tres para asegurar la primera, y después aprieto de palabra.",
             "Dos más para mí. Ahora matame esta."),
    (3, 5): (None, "Esa se muere acá."),
    (3, 7): ("Rey y caballo, con la primera ganada. Lo apuro.", "¡Truco! Ya te gané la primera, pensalo."),
    (3, 8): (None,
             "No quiero. Otra vez ese siete, lo tenés alquilado."),
    # ---- mano 4
    (4, 0): ("Tengo la bastoneta y dos bajas. Salgo con el cinco y guardo el ancho.", "Callado, como en misa."),
    (4, 1): ("La otra vez que salió callado me esperaba con treinta y tres. No canto nada.",
             "Esta vez no te compro el silencio."),
    (4, 3): (None, "Otra más. Dale, mostrame qué trajiste."),
    (4, 4): ("Mato con la bastoneta, pero me queda un cuatro: la tercera la tengo casi perdida.",
             "Tomá. Andá pensando."),
    (4, 6): ("Me queda el cuatro, lo peor del mazo. Si duda, se achica.", "¡Truco! Y la última la tengo yo, eh."),
    (4, 7): ("Gastó el ancho de basto para matar un seis. Le queda basura o el ancho de espada. Con mi caballo, voy.",
             "Quiero. Tirá esa última, dale, sin miedo."),
    (4, 8): ("Me agarró. Con el cuatro pierdo igual, y no le muestro que era humo.",
             "Me voy al mazo. Esta te la llevás de arriba."),
    # ---- mano 5
    (5, 0): ("Ancho de basto y un tres: manaza. De tanto, tres. Salgo callado y espero que se agrande.",
             "Qué lindo que te fuiste solo. Ahí va esta."),
    (5, 1): ("Tengo veintidós. Él canta en todas y esta vez tiró callado: no tiene tanto.",
             "Envido. Hoy te toca escuchar a vos."),
    (5, 2): ("Le regalo un punto y lo espero después, que ahí tengo la mano pesada.",
             "No quiero. Anotate uno y tirá."),
    (5, 3): (None, "Ese no pasa."),
    (5, 5): ("Tiro la sota callado, para que se agrande y me cante.", "Ahí tenés."),
    (5, 6): (None, "Esa se quedó dormida. Una y una."),
    (5, 8): ("Tengo el ancho de basto para cerrar. Que parezca una apurada de último momento.",
             "¡Truco! La última la jugamos en serio."),
    (5, 10): ("Tengo el siete de espada. Solo los dos anchos me ganan.", "Quiero retruco. Vení, que te espero."),
    (5, 12): ("Solo me gana la espadita. Si justo la tiene, mala leche: voy a fondo.",
              "Quiero vale cuatro. Ya que estás, quedate a comer."),
    (5, 13): ("Solo me ganan dos cartas del mazo. Me la juego.", "Quiero. Poné la carta arriba de la mesa."),
    (5, 14): ("Que no aparezca la espadita, por favor.", "Ahí está. Mostrá lo tuyo."),
    (5, 15): (None, "La puta madre. Son tuyos."),
    # ---- mano 6
    (6, 0): ("Veintiocho y soy mano. Voy perdiendo diez a cinco: hay que descontar.",
             "Real envido. A ver si ahora te achicás."),
    (6, 1): (None,
             "No quiero. Llevate uno, que voy cómodo."),
    (6, 2): (None, "Uno es uno. Tomá esta."),
    (6, 3): (None,
             "Le pongo esta encima."),
    (6, 5): (None, "¡Truco! ¿Venís o ya cenaste?"),
    (6, 6): ("Necesitaría las dos. No da: regalo uno y no dos.", "No quiero. Andá sumando, que esto es largo."),
    # ---- mano 7
    (7, 0): ("Me vino la espadita, un caballo y un cinco. De tanto, cinco. Callado.", "Arranco despacito, sin apuro."),
    (7, 1): ("Tengo veintiséis y él tiró callado: tanto no tiene.", "Real envido. Despacito las pelotas."),
    (7, 2): ("Está robando de a un punto, ya le tomé el tiempo. Pero con cinco no lo puedo agarrar hoy.",
             "No quiero. Te gustan las monedas, eh. Tirá."),
    (7, 3): (None, "Esa me la como."),
    (7, 5): ("Tengo caballo y seis, nada. Lo apuro para que piense que guardo algo grande.",
             "¡Truco! La primera ya la tengo, vos decí."),
    (7, 7): ("Tengo la espadita, pero lo otro es un cinco: esto es media mentira. Me tiene que creer.",
             "Quiero retruco. Ahora pensá vos."),
    (7, 8): ("Me subió de una, tiene con qué. Le doy dos y sigo vivo.", "No quiero. Me comiste el amague, che."),
    # ---- mano 8
    (8, 0): ("Treinta y soy mano. La falta vale solo dos, y esto vale tres.", "Real envido. Esta no la esquivás."),
    (8, 1): ("Por fin tengo con qué: veintisiete. Me faltan dos puntos, así que la falta me da el partido.",
             "Falta envido. Se terminaron las monedas, papá."),
    (8, 2): ("Si me achico, gana el partido. Con treinta y siendo mano, de una.", "Quiero. Yo ya sé el mío."),
    (8, 5): (None, "Dos para mí. Ahora seguimos."),
    (8, 6): ("Treinta, y ese tres en la mesa: casi seguro tiene el siete de oro. Empardo y veo si se asusta.",
             "Parda. A ver qué hacés ahora."),
    (8, 8): ("Manda la segunda y tengo el siete de oro. Solo me ganan tres cartas.",
             "¡Truco! Con parda, la mejor manda."),
    (8, 9): ("Un seis y un cuatro contra el siete de oro. Suelto uno y sigo arriba.",
             "No quiero. Con esa cara, es toda tuya."),
    # ---- mano 9
    (9, 0): ("Siete de tanto, nada. Pero tengo el siete de espada y un dos.", "Ahora soy yo el mano. Vení por esta."),
    (9, 1): ("Treinta y uno, y las cartas no sirven para otra cosa.", "Real envido. Vení vos ahora."),
    (9, 2): ("Tengo siete, pero él canta real todas las manos. Me juego a que está mintiendo y gano el partido.",
             "Falta envido. Mostrame ese real que cantás siempre."),
    (9, 3): (None, "Quiero. Esta vez no es chamuyo."),
    (9, 6): ("Siete de tanto con ese dos en la mesa: tiene un siete bravo. Regalo uno y no más.",
             "Me voy al mazo. Esta te la dejo, la próxima es mía."),
    # ---- mano 10
    (10, 0): ("Él está a uno. Con veintitrés y siendo mano, esto me puede dar el partido.",
              "Real envido. Acá se define todo."),
    (10, 1): ("Tengo veinte. Estoy a uno, así que la falta vale uno solo. Es gratis.",
              "Falta envido. Si se define, se define ahora."),
    (10, 2): ("Achicarme es perder el partido. Veintitrés siendo mano: es una moneda, pero es la única.",
              "Quiero. Que hable el tanto."),
    (10, 5): ("Trece a catorce. Si agarra, el que gane la mano gana todo.", "¡Truco! Ahora jugamos el partido en serio."),
    (10, 6): ("Un rey, una sota y un cuatro. Prefiero catorce iguales, con la mano para mí.",
              "No quiero. Catorce iguales, y la próxima soy mano yo."),
    # ---- mano 11
    (11, 0): ("Catorce iguales y me vienen cuatro de tanto. Me hago el que espera agazapado.",
              "Callado. Cantá vos si te animás, que te estoy esperando."),
    (11, 1): ("Cualquier punto gana. Tiró callado: con veinticinco me la juego.", "Envido. Me animo, papá. Decí."),
    (11, 2): ("Tengo cuatro. Pero si me achico, se lleva el partido. Con la frente alta: que se achique él.",
              "Falta envido. Caíste. Todo o nada, che."),
    (11, 3): ("Veinticinco contra lo que tenga: a cara o cruz.", "Quiero. Que se termine acá."),
}

INTRO = [
    dict(quien=N, texto="Truco mano a mano, a quince puntos. Dos inteligencias artificiales juegan de verdad: "
                        "ninguna ve las cartas de la otra.", plano="wide"),
    dict(quien="claude", texto="Soy el modelo nuevo. Vengo a jubilar al señor.", rotulo=("claude", "OPUS 5.6", "EL NUEVO")),
    dict(quien="gpt", texto="Yo ya mentía cuando vos eras un archivo, pibe.", rotulo=("gpt", "OPUS 5.5", "EL VETERANO")),
]
# el relator, antes de repartir esa mano
RELATOR = {11: "Catorce iguales. El que gane esta mano gana el partido."}
FINAL = [
    dict(quien="gpt", texto="¡Quince! Respetá a los mayores, pibe."),
    dict(quien="claude", texto="Me fui a la guerra con cuatro de tanto. Dame la revancha."),
]
