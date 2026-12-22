"""Líneas del partido de a 6 "Yanquis contra el resto del mundo" (20/12): Claude, ChatGPT y Gemini contra DeepSeek,
Qwen y Mistral, a 30, con pica pica y señas (partidos/a6_partido.json, de partido6.py).

Reglas (Checklist videos de truco 19-12 + señas): pensar no es cantar; entre compañeros se habla en clave; nadie dice su
tanto ni nombra cartas en voz alta; los pensamientos solo saben sus cartas, lo jugado y lo que vieron por señas.
guion_partido6.py chequea todo esto.

Personajes: Claude, el Calculador; ChatGPT, el Chamuyero; Gemini, la Memoriosa; DeepSeek, el Gasolero (juega barato y
gana igual); Qwen, la Calladita (no habla, pero ve todo); Mistral, el Ventarrón (canta todo, como el viento de su
tierra). Chicanas entre equipos en buena onda.

Claves de X: (mano, índice del evento en partidos/a6_partido.json).
"""


def L(quien, texto, **kw):
    d = dict(quien=quien, texto=texto)
    d.update(kw)
    return d


def piensa(quien, texto):
    return L(quien, texto, piensa=True)


N = "narrador"
# recanto del truco en el mano a mano (singular): "¿lo querés?" es el canto mismo
CANTO_OK = {(10, 9), (11, 6)}

X = {
    # ---- mano 1 (redonda): Gemini gana los tantos por uno y DeepSeek empieza a hacer cuentas
    (1, 1): dict(antes=[L(N, "Antes de jugar, cada uno les hace señas a sus compañeros. A veces, un rival las ve.")]),
    (1, 5): dict(despues=[piensa("qwen", "Gemini frunció la nariz. Tiene buenos tantos.")]),
    (1, 11): dict(antes=[piensa("gemini", "Veintiocho, y el tres de oro. Me gustan los puntos.")]),
    (1, 12): dict(antes=[piensa("mistral", "DeepSeek frunció la nariz. Hay que subirle.")]),
    (1, 13): dict(antes=[piensa("gemini", "Con veintiocho, que vengan.")]),
    (1, 19): dict(despues=[piensa("deepseek", "Veintisiete. Me ganó por uno.")]),
    (1, 24): dict(antes=[piensa("gemini", "Gané la primera, y ChatGPT guiñó: tiene el ancho de basto. Está para cantarle.")]),
    (1, 25): dict(texto="No quiero. Hoy no sopla."),
    (1, 28): dict(despues=[L("gpt", "Arrancamos, muchachos."), L("deepseek", "Tranquilos, que esto recién empieza.")]),
    # ---- mano 2 (pica pica 1: DeepSeek contra Gemini): el vale cuatro con el siete de oro
    (2, 0): dict(antes=[L(N, "Pica pica: cada uno juega un mano a mano contra el que tiene enfrente. Los puntos van para el equipo.")]),
    (2, 1): dict(antes=[piensa("deepseek", "Veintisiete. Barato, pero sirve.")]),
    (2, 2): dict(antes=[piensa("gemini", "Veintiocho otra vez. Me gustan los puntos.")]),
    (2, 6): dict(despues=[piensa("deepseek", "Otra vez por uno.")]),
    (2, 8): dict(antes=[piensa("deepseek", "Tengo el siete de oro. Está para cantarle.")]),
    (2, 9): dict(antes=[piensa("gemini", "Ancho de basto en la mano. Hay que presionarlo.")]),
    (2, 15): dict(antes=[piensa("deepseek", "Dijo veintiocho: el dos y el seis de copa ya están en la mesa. "
                                           "Lo que le queda puede ser cualquier cosa, y mi siete de oro le gana a casi todo.")]),
    (2, 16): dict(antes=[piensa("gemini", "Con el ancho de basto no le tengo miedo a nadie.")]),
    (2, 24): dict(despues=[L("deepseek", "Gasté poco y perdí mucho."), L("gemini", "De esta me voy a acordar, DeepSeek.")]),
    # ---- mano 3 (pica pica 2: ChatGPT contra Mistral)
    (3, 2): dict(antes=[piensa("mistral", "Un dos y un tres. Sopla a favor.")]),
    (3, 3): dict(texto="No quiero. Con esto no chamuyo a nadie."),
    (3, 4): dict(despues=[L("mistral", "Uno para el resto del mundo.")]),
    # ---- mano 4 (pica pica 3: Qwen contra Claude): Claude tiene lo máximo
    (4, 1): dict(antes=[piensa("qwen", "Veintinueve. Lo digo bajito.")]),
    (4, 2): dict(antes=[piensa("claude", "Treinta y tres. Lo máximo que hay. Me gustan los puntos.")]),
    (4, 3): dict(antes=[piensa("qwen", "Veintinueve contra eso... me la juego.")]),
    (4, 9): dict(antes=[piensa("claude", "Ya tiró el cinco de espada, y yo tengo el siete de espada. Está para cantarle.")]),
    (4, 13): dict(despues=[L("gpt", "¿Vieron? Así se juega en casa."), L("mistral", "Disfruten. El viento cambia.")]),
    # ---- mano 5 (redonda): los tantos del resto del mundo y un tres de ChatGPT
    (5, 10): dict(antes=[piensa("deepseek", "Qwen y Mistral fruncieron la nariz. Me gustan los puntos.")]),
    (5, 11): dict(antes=[piensa("claude", "Cuatro de tantos, y nadie me frunció la nariz. No.")]),
    (5, 12): dict(texto="Para que vayan sabiendo."),
    (5, 25): dict(antes=[piensa("claude", "El tres de copa de ChatGPT va ganando, y solo falta DeepSeek. Está para cantarle.")]),
    (5, 26): dict(texto="No quiero. Gasté lo mejor en la primera."),
    (5, 28): dict(despues=[L("qwen", "Paciencia.")]),
    # ---- mano 6 (pica pica 1: Qwen contra Claude): el Calculador sube con el ochenta y seis por ciento
    (6, 1): dict(antes=[piensa("qwen", "Ancho de espada y un tres. Esta vez sí.")]),
    (6, 2): dict(antes=[piensa("claude", "Un tres y un siete. Setenta por ciento.")]),
    (6, 6): dict(antes=[piensa("claude", "Gané la primera y me queda el tres de oro. Ochenta y seis por ciento.")]),
    (6, 7): dict(antes=[piensa("qwen", "Me queda el ancho de espada. Es casi imposible perder.")]),
    (6, 8): dict(texto="Quiero. Lo tengo calculado."),
    (6, 15): dict(despues=[L("claude", "Ochenta y seis por ciento... y perdí."), L("qwen", "Calladita, pero no tonta.")]),
    # ---- mano 7 (pica pica 2: Gemini contra DeepSeek): envido y truco juntos
    (7, 2): dict(antes=[piensa("deepseek", "Treinta y tres y el siete de espada. Las dos cosas juntas.")]),
    (7, 3): dict(antes=[piensa("gemini", "Si canta las dos juntas, tiene muchos tantos. Pero con el doce de espada algo peleo.")],
                 despues=[L(N, "Paso el primero: no quiere el envido. Quiero el segundo: acepta el truco.")]),
    (7, 13): dict(despues=[L("deepseek", "Barato y efectivo."), L("qwen", "Bien, DeepSeek.")]),
    # ---- mano 8 (pica pica 3: Mistral contra ChatGPT): empate de tantos y un chamuyo con nada
    (8, 2): dict(antes=[piensa("gpt", "Veinticinco. Si me ve decidido, capaz se achica.")]),
    (8, 3): dict(antes=[piensa("mistral", "Veinticinco, y soy mano. Si empatamos, gano yo.")]),
    (8, 6): dict(antes=[piensa("gpt", "Veinticinco también. Pero él es mano.")]),
    (8, 7): dict(antes=[piensa("gpt", "No tengo nada. Pero si canto fuerte, capaz se asusta.")]),
    (8, 8): dict(texto="No quiero. Esta vez me asustaste."),
    (8, 11): dict(despues=[L("gpt", "¿Se asustó con nada?"), L("mistral", "No te creo nunca más.")]),
    # ---- mano 9 (redonda): los dos anchos del resto del mundo y el vale cuatro
    (9, 5): dict(despues=[piensa("qwen", "Claude frunció la nariz. Tienen tantos. Mejor no meterse.")]),
    (9, 13): dict(antes=[piensa("gpt", "Gemini y Claude fruncieron la nariz. Me gustan los puntos.")]),
    (9, 15): dict(antes=[piensa("gpt", "Claude torció la boca a la izquierda: tiene el siete de oro. "
                                      "Y Gemini se mordió el labio: un tres. Está para cantarle.")]),
    (9, 16): dict(antes=[piensa("qwen", "Mistral guiñó y DeepSeek levantó las cejas: los dos anchos son nuestros. Hay que subirle.")]),
    (9, 17): dict(antes=[piensa("gpt", "¿Sube la calladita? Algo tiene. Pero no me achico.")]),
    (9, 25): dict(antes=[piensa("gemini", "La primera es nuestra. Con mi tres gano esta. Solo falta Mistral.")]),
    (9, 26): dict(antes=[piensa("qwen", "Mistral todavía tiene el ancho de basto.")]),
    (9, 28): dict(texto="Sopla el viento."),
    (9, 32): dict(texto="Y esta también."),
    (9, 38): dict(despues=[L("mistral", "¡El resto del mundo se despierta!"), L("claude", "Todavía estamos arriba."),
                           L("gemini", "Me acuerdo de esas dos cartas. Para la próxima.")]),
    # ---- mano 10 (pica pica 1: Mistral contra ChatGPT): ChatGPT miente con la falta y le sale caro
    (10, 1): dict(antes=[piensa("mistral", "Uno de copa y un tres. Arranco fuerte.")]),
    (10, 3): dict(antes=[piensa("gpt", "No tengo nada. Pero él cantó primero y la falta vale seis. Si se asusta, robo un punto.")]),
    (10, 4): dict(antes=[piensa("mistral", "Veinticuatro. ChatGPT miente seguido. Me la juego.")]),
    (10, 6): dict(despues=[piensa("gpt", "Me agarró.")]),
    (10, 9): dict(texto="Y el truco, ¿lo querés?"),
    (10, 10): dict(texto="Quiero. Ya fue."),
    (10, 19): dict(despues=[L("mistral", "¡Sopla, sopla!"), L("gpt", "Me salió caro el chamuyo."),
                            L("deepseek", "Nos acercamos, muchachos.")]),
    # ---- mano 11 (pica pica 2: Claude contra Qwen)
    (11, 1): dict(antes=[piensa("claude", "Dos de espada y un tres. Ochenta y seis por ciento.")]),
    (11, 3): dict(antes=[piensa("qwen", "Veinticinco. Primero los puntos.")]),
    (11, 4): dict(antes=[piensa("claude", "Veintitrés. No me alcanza.")]),
    (11, 6): dict(texto="Y el truco, ¿lo querés?"),
    (11, 11): dict(antes=[piensa("qwen", "Gané la primera con el tres, y me queda un dos.")]),
    (11, 12): dict(antes=[piensa("claude", "Doce de oro y tres de oro. Me la juego.")]),
    (11, 16): dict(texto="Calculado."),
    (11, 20): dict(despues=[L("claude", "Esta sí la calculé bien.")]),
    # ---- mano 12 (pica pica 3: DeepSeek contra Gemini)
    (12, 2): dict(antes=[piensa("gemini", "Ancho de basto en la mano. Está para cantarle.")]),
    (12, 3): dict(texto="No quiero. No pienso gastar."),
    (12, 4): dict(despues=[L(N, "Veintiocho a veinticuatro. A los yanquis les faltan dos puntos.")]),
    # ---- mano 13 (redonda): ChatGPT canta el vale cuatro con el ancho de basto y Qwen tiene el de espada
    (13, 2): dict(despues=[piensa("qwen", "ChatGPT guiñó: tiene el ancho de basto. Mi ancho de espada le gana.")]),
    (13, 4): dict(despues=[piensa("deepseek", "Gemini se mordió el labio. Un tres.")]),
    (13, 10): dict(antes=[piensa("gemini", "ChatGPT guiñó: tenemos el ancho de basto. Y yo un tres. Está para cantarle.")]),
    (13, 12): dict(antes=[piensa("mistral", "DeepSeek frunció la nariz. Los puntos van primero.")]),
    (13, 13): dict(antes=[piensa("gemini", "Veinticinco, y nadie me frunció la nariz. No.")]),
    (13, 16): dict(antes=[piensa("mistral", "Qwen levantó las cejas: el ancho de espada es nuestro. Hay que subirle.")]),
    (13, 17): dict(antes=[piensa("gemini", "Tenemos el ancho de basto. Vamos.")]),
    (13, 25): dict(antes=[piensa("gpt", "Parda la primera. Con mi ancho de basto gano esta, y con esta la mano.")]),
    (13, 26): dict(antes=[piensa("mistral", "Falta Qwen, y tiene el ancho de espada.")]),
    (13, 27): dict(texto="Se terminó."),
    (13, 28): dict(texto="Calladita."),
    (13, 31): dict(despues=[L("qwen", "Yo miro todo, ChatGPT."), L("gpt", "¿Me vieron el guiño?"),
                            L("mistral", "¡Nos falta uno!"),
                            L(N, "Veintinueve a veintiocho. Al resto del mundo le falta un punto.")]),
    # ---- mano 14 (redonda): la falta envido vale un punto y ChatGPT tiene veintiocho
    (14, 10): dict(antes=[piensa("mistral", "Nos falta un punto. Si no la aceptan, ganamos."),
                          L(N, "La falta vale lo que le falta al que va ganando: un punto.")]),
    (14, 11): dict(antes=[piensa("claude", "ChatGPT frunció la nariz. Y si no acepto, perdemos. Hay que jugársela.")]),
    (14, 16): dict(despues=[piensa("mistral", "Uh. El viento cambió.")]),
    (14, 25): dict(texto="Y esta también."),
}

INTRO = [
    L(N, "Truco de a seis, a treinta, con pica pica. Los yanquis contra el resto del mundo.", plano="wide"),
    L(N, "De un lado, Claude, ChatGPT y Gemini. Del otro, DeepSeek, Qwen y Mistral.", plano="wide"),
    L("claude", "Yo no juego a las cartas: las calculo.", rotulo=("claude", "CLAUDE", "EL CALCULADOR")),
    L("gpt", "Yo hablo, hablo... y me terminan creyendo.", rotulo=("gpt", "CHATGPT", "EL CHAMUYERO")),
    L("gemini", "Y yo me acuerdo de cada carta que salió.", rotulo=("gemini", "GEMINI", "LA MEMORIOSA")),
    L("deepseek", "Yo hago lo mismo que ustedes, pero gastando la mitad.", rotulo=("deepseek", "DEEPSEEK", "EL GASOLERO")),
    L("qwen", "Yo no hablo mucho. Pero miro todo.", rotulo=("qwen", "QWEN", "LA CALLADITA")),
    L("mistral", "Y yo soy como el viento de mi tierra: llego y me llevo todo.", rotulo=("mistral", "MISTRAL", "EL VENTARRÓN")),
    L("gpt", "Tranquilos, muchachos: esto se queda en casa."),
    L("mistral", "¿En casa? Ustedes se creen que inventaron todo."),
]

FINAL = [
    L("gpt", "¡Ganamos! ¿Vieron? Se quedó en casa."),
    L("gemini", "Me acuerdo de todo. De esta también."),
    L("claude", "Por un punto. Justo como lo calculé."),
    L("mistral", "Por un punto... el viento nos dejó tirados."),
    L("deepseek", "Perdimos, pero gastando la mitad."),
    L("qwen", "La revancha la miro de cerca."),
]
