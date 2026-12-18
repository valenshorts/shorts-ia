"""Líneas del partido p8 (18/12, quinta vuelta): mismas cartas que p7 en las 12 primeras manos, con el motor nuevo
(son buenas, tantos en mesa, envido y truco juntos, lo dicho en voz alta lo saben todos).

Reglas de Valentín (ver /mnt/project-files/truco/reglas/): pensar no es cantar; entre compañeros se habla en clave
(tantos = envido, el turco / rabón = truco, Navidad = 24-25, Año Nuevo = 30-31); nadie dice su tanto en voz alta;
"son buenas" sin decir el tanto; la seña de buenos tantos es fruncir la nariz (no dice un número).
guion_partido.py chequea todo esto.

Claves de X: (mano, índice del evento en partidos/p8_partido.json).
a="gemini" en una línea = se la dice a su compañera (toma en primera persona del que escucha).
"""


def L(quien, texto, **kw):
    d = dict(quien=quien, texto=texto)
    d.update(kw)
    return d


def piensa(quien, texto):
    return L(quien, texto, piensa=True)


def a(quien, comp, texto):
    return L(quien, texto, a=comp)


N = "narrador"
CANTO_OK = set()

X = {
    # ---- mano 1: Grok 33 corta con la falta el canto de Gemini; Gemini lo vuelve a cantar.
    (1, 1): dict(antes=[a("claude", "gemini", "Arrancá tranquila, compañera. Algo tengo.")]),
    (1, 3): dict(antes=[piensa("gemini", "Ancho de basto y un tres, y Claude tiene el dos de espada. Está para cantarle.")]),
    (1, 4): dict(antes=[piensa("grok", "Treinta y tres. Los puntos van primero.")]),
    (1, 6): dict(antes=[piensa("gemini", "¿La falta con veinticuatro? Ni loca.")]),
    (1, 8): dict(antes=[L("gemini", "Ya están los puntos. Vamos con la otra.")]),
    (1, 9): dict(antes=[piensa("grok", "Siete de oro, y GPT tiene el siete de espada. Hay que presionarlos.")]),
    (1, 10): dict(antes=[a("claude", "gemini", "Dale, que acá hay con qué.")]),
    (1, 12): dict(texto="Siete de oro."),
    (1, 17): dict(texto="Ancho de basto."),
    (1, 22): dict(texto="Siete de espada. Esta es nuestra."),
    (1, 23): dict(despues=[L("grok", "Arrancamos bien, muchachos.")]),
    # ---- mano 2
    (2, 2): dict(antes=[piensa("gemini", "Veintinueve y el ancho de espada. Le frunzo la nariz a Claude.")]),
    (2, 4): dict(antes=[piensa("claude", "Gemini frunció la nariz: tiene buenos tantos. Me gustan los puntos.")]),
    (2, 5): dict(antes=[a("grok", "gpt", "¿Cómo venís de tantos?"), a("gpt", "grok", "No tengo nada.")]),
    (2, 6): dict(antes=[piensa("claude", "Dos de oro, dos de basto, y Gemini levantó las cejas: tiene el ancho de espada. Está para cantarle.")]),
    (2, 7): dict(texto="No quiero. Andá."),
    (2, 9): dict(despues=[L("gemini", "Dos puntitos. Algo es algo.")]),
    # ---- mano 3
    (3, 3): dict(antes=[piensa("claude", "Gemini abrió con un tres y yo tengo otro. Hay que presionarlos.")]),
    (3, 4): dict(antes=[piensa("gpt", "Grok frunció la nariz. Los puntos van primero.")]),
    (3, 6): dict(antes=[a("claude", "gemini", "¿Cómo andás de tantos?"), a("gemini", "claude", "Tengo poco.")]),
    (3, 8): dict(antes=[L("claude", "Listo lo de los puntos. Sigamos con lo otro.")]),
    (3, 9): dict(antes=[piensa("gpt", "Diez de espada, siete de basto y un cuatro. Y Grok no tiene nada grande. No me conviene aceptar.")]),
    # ---- mano 4: Grok le avisa a GPT en clave: Navidad (24).
    (4, 1): dict(antes=[a("grok", "gpt", "Tengo Navidad, eh.")]),
    (4, 3): dict(antes=[piensa("gpt", "Veintiocho, y Grok tiene Navidad. Me gustan los puntos.")]),
    (4, 4): dict(antes=[a("gemini", "claude", "¿Tenés algo de tantos?"), a("claude", "gemini", "Nada.")]),
    (4, 6): dict(antes=[piensa("gemini", "Ancho de basto, y Claude tiene un tres. Está para cantarle.")]),
    (4, 7): dict(antes=[piensa("gpt", "Dos de oro y un seis, y ya tiré el otro seis. No me conviene aceptar.")]),
    # ---- mano 5
    (5, 2): dict(texto="Dos de espada. Para que vayan sabiendo."),
    (5, 4): dict(antes=[piensa("grok", "GPT frunció la nariz. Me gustan los puntos.")]),
    (5, 5): dict(antes=[piensa("gemini", "Seis de tantos, y Claude tampoco tiene. No.")]),
    (5, 6): dict(antes=[piensa("grok", "GPT tiene un tres y el siete de espada. Hay que presionarlos.")]),
    (5, 7): dict(texto="No quiero. Con esto no voy a ningún lado."),
    (5, 9): dict(despues=[L("grok", "¿Vieron? Ni pelearon.")]),
    # ---- mano 6: Grok canta las dos cosas juntas; Claude pasa el envido y acepta lo otro.
    (6, 3): dict(antes=[piensa("grok", "Veintinueve, el ancho de espada y un tres. Las dos cosas juntas.")]),
    (6, 4): dict(antes=[piensa("claude", "Contra el que canta las dos juntas, mis puntos pierden. Pero Gemini tiene dos treses.")],
                 despues=[L(N, "Paso el primero: no quiere el envido. Quiero el segundo: acepta el truco.")]),
    (6, 14): dict(texto="Ancho de espada."),
    (6, 17): dict(despues=[L("gemini", "Dos treses y no alcanzó.")]),
    # ---- mano 7: GPT farolea sin nada y Gemini lo agarra.
    (7, 3): dict(antes=[piensa("claude", "Gemini frunció la nariz. Me gustan los puntos.")]),
    (7, 4): dict(antes=[a("gpt", "grok", "¿Tenés tantos?"), a("grok", "gpt", "Tengo poco.")]),
    (7, 6): dict(antes=[piensa("gpt", "No tengo nada. Pero si me ven decidido, capaz se asustan.")]),
    (7, 7): dict(antes=[piensa("claude", "Tres de oro, y Gemini tiene el dos de oro. Que venga.")]),
    (7, 10): dict(antes=[piensa("gemini", "La primera es nuestra, tengo el dos de oro y Claude un tres. Hay que presionarlo.")]),
    (7, 11): dict(texto="No quiero. Me agarraron."),
    (7, 13): dict(despues=[L("grok", "¿Con qué cantaste?"), L("gpt", "Con nada. Casi sale.")]),
    # ---- mano 8: GPT con veintinueve, el ancho de espada y un tres canta las dos juntas.
    (8, 3): dict(antes=[piensa("gpt", "Veintinueve, el ancho de espada y un tres. Voy con todo de una.")]),
    (8, 4): dict(antes=[piensa("gemini", "Mis puntos no alcanzan. Pero tengo el ancho de basto y Claude el dos de espada.")]),
    (8, 6): dict(antes=[piensa("gemini", "Con el caballo gano la primera. Hay que presionarlo.")]),
    (8, 7): dict(texto="Quiero. Vamos a ver."),
    (8, 11): dict(antes=[piensa("grok", "GPT tiene el ancho de espada y un tres. Las dos que quedan son nuestras.")]),
    (8, 12): dict(antes=[piensa("gemini", "Ancho de basto y el dos de espada de Claude. No me echo atrás.")]),
    (8, 15): dict(texto="Tres de oro."),
    (8, 17): dict(texto="Ancho de espada. Se terminó."),
    (8, 23): dict(despues=[L("grok", "Cuatro puntos, compañero."), a("claude", "gemini", "Lo intentaste.")]),
    # ---- mano 9: GPT y Gemini con veintisiete; Gemini solo dice "son buenas".
    (9, 3): dict(antes=[piensa("gemini", "Un tres, y Claude levantó las cejas: tiene el ancho de espada. Está para cantarle.")]),
    (9, 4): dict(antes=[piensa("grok", "GPT frunció la nariz. Los puntos van primero.")]),
    (9, 6): dict(antes=[a("gemini", "claude", "¿Tantos?"), a("claude", "gemini", "No tengo nada."),
                        piensa("gemini", "Yo tengo veintisiete. Me la juego.")]),
    (9, 9): dict(despues=[piensa("gemini", "Yo también tenía veintisiete. Él habló antes.")]),
    (9, 13): dict(antes=[L("gemini", "Ya está lo de los puntos. Ahora lo otro.")]),
    (9, 14): dict(antes=[piensa("grok", "Tres de espada y dos de oro. Que venga.")]),
    (9, 25): dict(texto="Ancho de espada. La tercera es nuestra."),
    (9, 30): dict(despues=[L("claude", "Ellos los puntos, nosotros la mano.")]),
    # ---- mano 10: Claude con tres ases.
    (10, 3): dict(antes=[piensa("grok", "Siete de oro y un tres, y GPT tiene el ancho de basto. Está para cantarle.")]),
    (10, 4): dict(antes=[piensa("claude", "Gemini frunció la nariz. Los puntos van primero, y fuerte.")]),
    (10, 6): dict(antes=[a("grok", "gpt", "¿Cómo andás de tantos?"), a("gpt", "grok", "No me alcanza.")]),
    (10, 8): dict(antes=[L("grok", "Bueno, pasaron los puntos. Vamos con la otra.")]),
    (10, 9): dict(antes=[piensa("claude", "Tres ases, y uno es el ancho de espada. Hay que presionarlo.")]),
    (10, 10): dict(antes=[piensa("grok", "GPT tiene el ancho de basto, y mi siete de oro le gana a los ases falsos. A todo o nada.")]),
    (10, 11): dict(antes=[piensa("claude", "Ancho de espada y dos ases, y Gemini tiene el siete de espada.")]),
    (10, 13): dict(texto="Ancho de espada."),
    (10, 18): dict(texto="Siete de oro."),
    (10, 22): dict(texto="Ancho de basto. Cuatro puntos."),
    (10, 26): dict(despues=[L("claude", "Tres ases y perdí. Eso no lo calculé.")]),
    # ---- mano 11: GPT gana los tantos con veintiocho; Claude, que ya tiró su as, no acepta lo otro.
    (11, 4): dict(antes=[piensa("gpt", "Veintiocho, y el ancho de basto. Me gustan los puntos.")]),
    (11, 5): dict(antes=[piensa("claude", "Veintisiete. Contra los puntos solos, me la juego.")]),
    (11, 12): dict(antes=[piensa("gpt", "Gané los puntos y no tiré ninguna. Hay que presionarlos.")]),
    (11, 13): dict(antes=[piensa("claude", "Con veintiocho guarda dos cartas buenas del mismo palo, y yo ya tiré mi as. No me conviene aceptar.")]),
    (11, 16): dict(despues=[L("grok", "Ya estamos cerca, muchachos.")]),
    # ---- mano 12: GPT miente "estoy flojito" con los dos anchos.
    (12, 1): dict(antes=[a("gpt", "grok", "Estoy flojito, eh.")]),
    (12, 3): dict(antes=[piensa("gpt", "Los dos anchos. Está para cantarle.")]),
    (12, 4): dict(antes=[a("gemini", "claude", "Dijo que está flojito.")]),
    (12, 8): dict(antes=[piensa("claude", "Primera nuestra. Para ganarnos, GPT necesita dos cartas que le ganen al dos y al tres de espada. Difícil.")]),
    (12, 9): dict(antes=[piensa("gpt", "Ancho de espada y ancho de basto. Esto no lo pierdo.")]),
    (12, 10): dict(antes=[piensa("gemini", "Tengo el tres de espada y Claude el dos. Vamos.")]),
    (12, 12): dict(texto="Ancho de basto."),
    (12, 16): dict(texto="Y el ancho de espada. ¿Flojito, dije?"),
    (12, 21): dict(despues=[L("grok", "Nos falta uno, muchachos.")]),
    # ---- mano 13: Gemini va a la pesca con la falta (vale un punto) y Claude tiene treinta y tres.
    (13, 4): dict(antes=[piensa("grok", "GPT frunció la nariz. Con los puntos ganamos el partido.")]),
    (13, 5): dict(antes=[piensa("gemini", "Claude frunció la nariz, y fuerte. Total, la falta vale uno.")]),
    (13, 6): dict(antes=[L(N, "La falta vale lo que le falta al que va ganando: un punto."),
                         a("grok", "gpt", "¿Tantos?"), a("gpt", "grok", "Tengo bastante.")]),
    (13, 12): dict(antes=[piensa("grok", "Perdimos los puntos. Caballo y diez de espada, y GPT tiene un tres. Hay que presionarlos.")]),
    (13, 13): dict(antes=[piensa("gemini", "Siete de oro y un as, y Claude el siete de copa.")]),
    (13, 19): dict(texto="Siete de oro."),
    (13, 28): dict(despues=[L("claude", "Seguimos vivos.")]),
    # ---- mano 14: Claude con treinta y uno y el siete de oro canta las dos juntas; Grok no quiere ninguna.
    (14, 4): dict(antes=[piensa("claude", "Treinta y uno, el siete de oro, y Gemini levantó las cejas: tiene el ancho de espada. Las dos cosas juntas.")]),
    (14, 5): dict(antes=[a("grok", "gpt", "¿Algo?"), a("gpt", "grok", "Nada de nada.")],
                  despues=[L(N, "No quiero a las dos: un punto por cada una.")]),
    # ---- mano 15: los puntos van primero y Grok tiene veintinueve: se termina con los tantos en la mesa.
    (15, 3): dict(antes=[piensa("claude", "Dos treses. Está para cantarle.")]),
    (15, 4): dict(antes=[piensa("gpt", "Grok frunció la nariz. Primero los puntos.")]),
    (15, 6): dict(antes=[piensa("claude", "Si no acepto, les doy el punto que les falta. No hay otra.")]),
}

INTRO = [
    L(N, "Truco de a cuatro, a treinta puntos. Claude y Gemini contra ChatGPT y Grok.", plano="wide"),
    L("claude", "Yo no juego a las cartas: las calculo.", rotulo=("claude", "CLAUDE", "EL CALCULADOR")),
    L("gemini", "Y yo me acuerdo de cada carta que salió.", rotulo=("gemini", "GEMINI", "LA MEMORIOSA")),
    L("gpt", "Yo hablo, hablo... y me terminan creyendo.", rotulo=("gpt", "CHATGPT", "EL CHAMUYERO")),
    L("grok", "Y yo me la juego con un cuatro de copa.", rotulo=("grok", "GROK", "EL PICANTE")),
]

FINAL = [
    L("grok", "¡Ganamos! ¡A casa!"),
    L("gpt", "Flojito, ¿se acuerdan?"),
    L("gemini", "Me acuerdo de todo. De esa también."),
    L("claude", "La revancha la calculo yo."),
]
