"""Líneas del partido de a 6 corregido (22/12): "Yanquis contra el resto del mundo", partidos/a6b_partido.json.

Mismo reparto que lineas_a6.py (Claude, ChatGPT y Gemini contra DeepSeek, Qwen y Mistral). Partido nuevo, jugado con
el motor corregido el 22/12 (señas solo cuando las ve un rival o son de mentira, preguntar siempre por los tantos,
irse al mazo, nada de truco sin cartas). El resto del mundo se escapa 14 a 5 y los yanquis lo dan vuelta: 30 a 29.

Las líneas iguales a las de lineas_a6.py (presentación, cierre) reusan el audio ya grabado.
Claves de X: (mano, índice del evento en partidos/a6b_partido.json).
"""


def L(quien, texto, **kw):
    d = dict(quien=quien, texto=texto)
    d.update(kw)
    return d


def piensa(quien, texto):
    return L(quien, texto, piensa=True)


N = "narrador"
CANTO_OK = set()

X = {
    # ---- mano 1 (redonda)
    (1, 2): dict(antes=[L(N, "Las señas son para los compañeros. Pero a veces, un rival las ve.")],
                 despues=[piensa("qwen", "ChatGPT movió la boca para la izquierda. Tiene el siete de oro.")]),
    (1, 10): dict(antes=[piensa("gemini", "ChatGPT frunció la nariz. Les pregunto por los tantos.")]),
    (1, 13): dict(antes=[piensa("gemini", "ChatGPT tiene Año Nuevo. Hay que subirle.")]),
    (1, 14): dict(antes=[piensa("mistral", "Veintiséis contra eso no alcanza.")]),
    (1, 15): dict(antes=[piensa("gemini", "Tengo un dos, y ChatGPT tiene el siete de oro. Está para cantarle.")]),
    (1, 16): dict(antes=[piensa("mistral", "DeepSeek se mordió el labio y Qwen levantó las cejas. Que sople.")]),
    (1, 23): dict(antes=[piensa("mistral", "Qwen guarda el ancho de espada. Hay que subirle.")]),
    (1, 34): dict(texto="Contra eso no hay nada, ¿no?"),
    (1, 35): dict(texto="Nada. Vamos."),
    (1, 38): dict(despues=[L("mistral", "Primera vuelta, y ya sopla para este lado."),
                           L("gpt", "Tranquilos, que el chamuyo recién arranca.")]),
    # ---- mano 2 (redonda)
    (2, 3): dict(despues=[piensa("gpt", "Mistral les guiñó a los suyos. Tiene el ancho de basto.")]),
    (2, 9): dict(antes=[piensa("mistral", "Qwen frunció la nariz. Les pregunto por los tantos.")]),
    (2, 13): dict(antes=[piensa("claude", "Veintidós, y ellos tienen Año Nuevo. Las cuentas no dan.")]),
    (2, 14): dict(antes=[piensa("mistral", "El ancho de basto y un tres. Está para cantarle.")]),
    (2, 15): dict(antes=[piensa("claude", "Tengo un dos, y ChatGPT se mordió el labio: tiene un tres. Se puede.")]),
    (2, 26): dict(antes=[piensa("gpt", "Mistral todavía guarda el ancho de basto. Tiro igual.")]),
    (2, 32): dict(antes=[piensa("claude", "Ancho de basto. Mi dos no le hace nada.")]),
    (2, 34): dict(despues=[L("deepseek", "Vamos ganando, y sin gastar nada."),
                           L("gemini", "Me acuerdo de cada carta, DeepSeek. Ya vas a ver.")]),
    # ---- mano 3 (pica pica 1: ChatGPT contra Mistral)
    (3, 0): dict(antes=[L(N, "Pica pica: cada uno juega un mano a mano contra el que tiene enfrente. Los puntos van para el equipo.")]),
    (3, 2): dict(antes=[piensa("mistral", "Veintinueve, el dos y el tres de espada. Viene la tormenta.")]),
    (3, 3): dict(texto="No quiero. Con esto no chamuyo a nadie."),
    (3, 5): dict(despues=[L("mistral", "Otra para el resto del mundo.")]),
    # ---- mano 4 (pica pica 2: Qwen contra Claude)
    (4, 2): dict(antes=[piensa("claude", "Seis de tanto, una figura y nada más. Mejor callado.")]),
    (4, 8): dict(antes=[piensa("claude", "As de oro. Con un seis no hay cuenta que me salve.")]),
    (4, 9): dict(despues=[L("qwen", "Callada y ganando."), L("claude", "Estadísticamente, era esperable.")]),
    # ---- mano 5 (pica pica 3: Gemini contra DeepSeek)
    (5, 2): dict(antes=[piensa("deepseek", "Ancho de basto, y me tiró un cuatro. Está para cantarle.")]),
    (5, 3): dict(antes=[piensa("gemini", "Un siete de copa y una figura. No me acuerdo de nada que me salve.")]),
    (5, 4): dict(despues=[L("deepseek", "Barato, barato."),
                          L(N, "Termina el pica pica, y el resto del mundo se escapa: diez a uno.")]),
    # ---- mano 6 (redonda): la seña de mentira de ChatGPT
    (6, 8): dict(antes=[piensa("gpt", "Ahora una seña de mentira, para que la vean ellos."),
                        L(N, "Y a veces, la seña es mentira: la hacen para que la vea el rival.")],
                 despues=[piensa("qwen", "ChatGPT movió la boca para la izquierda. Tiene el siete de oro."),
                          piensa("deepseek", "ChatGPT tiene el siete de oro. Anotado.")]),
    (6, 13): dict(antes=[piensa("deepseek", "Treinta y tres. Lo máximo. Pregunto igual.")]),
    (6, 17): dict(antes=[piensa("gpt", "Gemini y Claude fruncieron la nariz, pero son veinte puntos. No me la juego.")]),
    (6, 19): dict(antes=[piensa("gpt", "Claude tiene el ancho de espada y Gemini el siete de oro. Está para cantarle.")]),
    (6, 20): dict(antes=[piensa("deepseek", "Y encima ChatGPT tiene el siete de oro. No gasto.")]),
    (6, 22): dict(despues=[L("gpt", "¿Me creíste la seña, DeepSeek? Chamuyo puro."),
                           L("deepseek", "Igual pagué barato.")]),
    # ---- mano 7 (pica pica 1: Gemini contra DeepSeek)
    (7, 1): dict(antes=[piensa("gemini", "Ancho de basto. Está para cantarle.")]),
    (7, 2): dict(antes=[piensa("deepseek", "Treinta y uno. Primero los puntos.")]),
    (7, 7): dict(antes=[piensa("deepseek", "Para lo otro no tengo nada.")]),
    # ---- mano 8 (pica pica 2: Mistral contra ChatGPT): Mistral miente con los tantos
    (8, 1): dict(antes=[piensa("mistral", "Cuatro de tanto. Pero el viento no avisa.")]),
    (8, 2): dict(antes=[piensa("gpt", "Veintiséis contra eso... no da.")]),
    (8, 4): dict(antes=[piensa("gpt", "Un dos de espada. Está para cantarle.")]),
    (8, 7): dict(despues=[L("mistral", "Te soplé un punto, Chamuyero."),
                          L("gpt", "Y yo me llevé otro. Quedamos a mano.")]),
    # ---- mano 9 (pica pica 3: Claude contra Qwen)
    (9, 1): dict(antes=[piensa("claude", "Treinta y dos. La probabilidad de perder es casi cero.")]),
    (9, 2): dict(antes=[piensa("qwen", "Veintitrés. Mejor no.")]),
    (9, 4): dict(antes=[piensa("qwen", "Un tres contra un cinco. Está para cantarle.")]),
    (9, 5): dict(antes=[piensa("claude", "Un as de copa y un siete de basto. No alcanza.")]),
    (9, 7): dict(despues=[L(N, "Termina otro pica pica. Catorce a cinco: el resto del mundo se escapa.")]),
    # ---- mano 10 (redonda): la falta envido de Gemini
    (10, 12): dict(antes=[piensa("qwen", "Mistral frunció la nariz. Les pregunto.")]),
    (10, 16): dict(antes=[piensa("gemini", "Treinta y tres. Me acuerdo de todas las cartas, y esta la gano yo.")]),
    (10, 17): dict(antes=[piensa("qwen", "Veintiocho, y Mistral con Año Nuevo. Vamos.")]),
    (10, 25): dict(despues=[piensa("mistral", "Treinta y dos, y me ganan por uno. El viento cambió.")]),
    (10, 27): dict(antes=[piensa("gemini", "El siete de espada, y Claude se mordió el labio. Está para cantarle.")]),
    (10, 28): dict(antes=[piensa("qwen", "DeepSeek tiene el ancho de basto. Vamos.")]),
    (10, 36): dict(antes=[piensa("qwen", "DeepSeek todavía guarda el ancho de basto. Hay que subirle.")]),
    (10, 37): dict(antes=[piensa("gemini", "Claude se mordió el labio: le queda un tres.")]),
    (10, 47): dict(despues=[L("gpt", "¡Volvimos, muchachos!"),
                            L("mistral", "Ese viento lo trajimos nosotros, eh."),
                            L(N, "Con la falta envido, los yanquis pasan adelante: veintiuno a diecisiete.")]),
    # ---- mano 11 (pica pica 1: Claude contra Qwen)
    (11, 2): dict(antes=[piensa("qwen", "Treinta y uno. Calladita, pero subo.")]),
    (11, 3): dict(antes=[piensa("claude", "Veintiocho. Si tiene más, me cuesta nueve puntos. Me la juego.")]),
    (11, 8): dict(antes=[piensa("claude", "Siete de oro y un as. Está para cantarle.")]),
    (11, 9): dict(antes=[piensa("qwen", "Tengo un siete bravo, pero nada más. No arriesgo.")]),
    (11, 12): dict(despues=[L("qwen", "Calladita, pero con puntos."), L("claude", "Eso no estaba en mis cálculos.")]),
    # ---- mano 12 (pica pica 2: DeepSeek contra Gemini)
    (12, 2): dict(antes=[piensa("gemini", "Veintisiete. Si empatamos, gana él por mano. Igual voy.")]),
    (12, 5): dict(despues=[L("deepseek", "Empate, y gano yo por ser mano. Barato.")]),
    (12, 7): dict(antes=[piensa("gemini", "Un as de copa. No es gran cosa, pero está para cantarle.")]),
    (12, 8): dict(antes=[piensa("deepseek", "Un tres y un diez. No gasto.")]),
    # ---- mano 13 (pica pica 3: ChatGPT contra Mistral): ancho contra ancho
    (13, 1): dict(antes=[piensa("gpt", "El ancho de espada. Está para cantarle.")]),
    (13, 2): dict(antes=[piensa("mistral", "Ancho de basto y un tres. Que sople.")]),
    (13, 12): dict(despues=[L("gpt", "Hablo, hablo... y al final, tengo."),
                            L("mistral", "Lo mejor contra lo mejor, y ganó el yanqui."),
                            L(N, "Veinticinco a veintiocho. Al resto del mundo le faltan dos.")]),
    # ---- mano 14 (redonda)
    (14, 8): dict(antes=[piensa("mistral", "DeepSeek frunció la nariz. Les pregunto por los tantos.")]),
    (14, 11): dict(antes=[piensa("mistral", "Con lo de DeepSeek nos alcanza. Pido poco, que no se asusten.")]),
    (14, 12): dict(antes=[piensa("claude", "Veintitrés, y ChatGPT y Gemini no hicieron nada. Si perdemos, se termina.")]),
    (14, 14): dict(antes=[piensa("claude", "Siete de oro y un tres. Está para cantarle.")]),
    (14, 15): dict(antes=[piensa("mistral", "Dos cincos y un diez. Con esto no soplo.")]),
    (14, 17): dict(despues=[L(N, "Veintiséis a veintinueve. Al resto del mundo le falta un punto."),
                            L("claude", "Las cuentas todavía no están cerradas."),
                            L("mistral", "Un soplido y se terminó.")]),
    # ---- mano 15 (redonda): DeepSeek baja la apuesta a uno solo
    (15, 12): dict(antes=[piensa("claude", "Gemini frunció la nariz. Les pregunto por los tantos.")]),
    (15, 16): dict(antes=[piensa("deepseek", "Cuatro de tanto. Pero nos falta uno: con la falta, si pierdo, pago uno solo.")]),
    (15, 17): dict(antes=[piensa("claude", "Gemini tiene algo, y la falta vale un punto. Vamos.")]),
    (15, 25): dict(antes=[piensa("claude", "ChatGPT tiene el siete de oro, y yo un tres. Está para cantarle.")]),
    (15, 26): dict(antes=[piensa("deepseek", "Un tres solo. No les regalo dos.")]),
    (15, 29): dict(despues=[L(N, "Veintiocho a veintinueve. Al que gane la próxima, le alcanza."),
                            L("gpt", "Muchachos, esto se da vuelta.")]),
    # ---- mano 16 (redonda): la última
    (16, 3): dict(despues=[piensa("deepseek", "Claude movió la boca para la izquierda. Tiene el siete de oro.")]),
    (16, 5): dict(antes=[piensa("deepseek", "Ahora una seña de mentira, para que la vean.")],
                  despues=[piensa("gemini", "DeepSeek levantó las cejas. Tiene el ancho de espada."),
                           piensa("claude", "DeepSeek tiene el ancho de espada. Cuidado.")]),
    (16, 10): dict(antes=[piensa("deepseek", "Un punto de tanto. Pero si me dicen que no, ganamos.")]),
    (16, 11): dict(antes=[piensa("gpt", "Claude frunció la nariz. Y si decimos que no, perdemos el partido.")]),
    (16, 26): dict(antes=[piensa("mistral", "Ganaron la primera, y a ese tres de oro no lo mato nadie. Se terminó el viento.")]),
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
    L("gpt", "¡Ganamos! Y eso que nos llevaban un montón."),
    L("gemini", "Me acuerdo de todo. De esta vuelta, más que nada."),
    L("claude", "Por un punto. Justo como lo calculé."),
    L("mistral", "Por un punto... el viento nos dejó tirados."),
    L("deepseek", "Estábamos a nada... y se nos escapó."),
    L("qwen", "La revancha la miro de cerca."),
]
