"""Líneas del partido de a 6 nuevo (23/12): "Yanquis contra el resto del mundo", partidos/a6c_partido.json.

Pedido de Valentín del 23/12: charla de verdad entre los seis (chicanas, mentiras, chamuyo), menos pensamientos, nada de
frases repetidas ("está para cantarle"), y nadie habla de tantos que no puede saber. Partido jugado con el motor nuevo.
Se juegan el asado: el que pierde lo paga (abre y cierra el video). Final 30 a 29, con la falta en 29 iguales.

Claves de X: (mano, índice del evento en a6c_partido.json). Cómo se filma cada línea (montaje6.py):
  cara = n | ceja | sudor | sorpresa | risa | picaro | enojo;  hacia = a quién le habla (gira la cabeza)
  oye = (quién, cara): a mitad de la línea se corta al que escucha;  fest = "A"/"B": la línea va sobre el festejo del equipo
  R(quién, cara) = toma de reacción, sin hablar
"""


def L(quien, texto, **kw):
    d = dict(quien=quien, texto=texto)
    d.update(kw)
    return d


def piensa(quien, texto):
    return L(quien, texto, piensa=True)


def R(quien, cara, **kw):
    return dict(quien=quien, tipo="reac", cara=cara, **kw)


N = "narrador"
CANTO_OK = {(9, 6), (12, 6)}
LENTAS = [(5, 6), (6, 18)]          # las cartas que definen, en cámara lenta: el siete de oro y el ancho de espada

X = {
    # ---- mano 1 (redonda)
    (1, 0): dict(despues=[L("deepseek", "Che: el que pierde paga el asado.", hacia="gpt"),
                          L("gpt", "Andá prendiendo el fuego, entonces.", cara="picaro", hacia="deepseek")]),
    (1, 11): dict(texto="Yo tampoco. Un desastre.", cara="sudor"),
    (1, 15): dict(texto="Nada de nada."),
    (1, 14): dict(texto="Algo hay, pero no te emociones.", hacia="mistral"),
    (1, 21): dict(despues=[L("mistral", "¿Tan rápido se achican?", cara="picaro", hacia="gemini"),
                           L("gemini", "Recién empieza.", hacia="mistral")]),
    # ---- mano 2 (redonda): Qwen se va de pesca
    (2, 1): dict(antes=[L(N, "Las señas son para los compañeros. Pero a veces, un rival las ve.")],
                 despues=[piensa("gemini", "DeepSeek se mordió el labio. Un tres, seguro.")]),
    (2, 31): dict(texto="No tengo nada."),
    (2, 32): dict(texto="Nada. Vamos."),
    (2, 33): dict(texto="Al mazo."),
    (2, 13): dict(texto="Tengo poco.", cara="picaro", hacia="mistral", antes=[piensa("qwen", "Treinta y dos. Pero que piquen ellos.")],
                  despues=[piensa("mistral", "Qwen frunció la nariz y dice que no tiene nada. Se fue de pesca."),
                           L("mistral", "Uh, estamos fritos.", cara="sudor", hacia="claude")]),
    (2, 16): dict(texto="No tengo nada."),
    (2, 17): dict(texto="Año Nuevo, con fuegos artificiales.", cara="picaro"),
    (2, 22): dict(despues=[R("gemini", "sorpresa")]),
    (2, 25): dict(cara="sudor", despues=[L("gpt", "¿Eso es poco para vos, Calladita?", cara="enojo", hacia="qwen"),
                           L("qwen", "Vos no me preguntaste.", cara="picaro", hacia="gpt")]),
    (2, 36): dict(despues=[L("claude", "Esto entra en el margen de error.", hacia="mistral"),
                           L("mistral", "Qué margen grande tenés.", cara="risa", hacia="claude")]),
    # ---- mano 3 (pica pica 1: ChatGPT contra Mistral)
    (3, 0): dict(antes=[L(N, "Pica pica: cada uno juega un mano a mano contra el que tiene enfrente. Los puntos van para el equipo.")],
                 despues=[L("gpt", "Vení, Ventarrón. Te toca conmigo.", cara="picaro"),
                          L("mistral", "Agarrate el sombrero, que te vuelo.", cara="picaro")]),
    (3, 9): dict(despues=[L("gpt", "Uno cada uno. Me voy invicto.")]),
    # ---- mano 4 (pica pica 2: Qwen contra Claude): Claude se hace el que duda, con 33
    (4, 2): dict(antes=[piensa("claude", "Treinta y tres. Más que esto no existe."),
                        L("claude", "Eh... dejame hacer la cuenta.", cara="sudor", hacia="qwen")]),
    (4, 5): dict(cara="picaro", despues=[R("qwen", "sorpresa")]),
    (4, 6): dict(despues=[L("qwen", "¿Esa era la cuenta?", cara="enojo"),
                          L("claude", "Me dio justo.", cara="risa")]),
    # ---- mano 5 (pica pica 3: Gemini contra DeepSeek): el siete de oro define
    (5, 0): dict(despues=[L("deepseek", "Te aviso que vine con lo justo."),
                          L("gemini", "Vos siempre venís con lo justo.", cara="picaro")]),
    (5, 2): dict(antes=[piensa("deepseek", "Un tres y el siete de oro. Por una vez, gasto.")]),
    (5, 11): dict(despues=[R("gemini", "sorpresa")]),
    (5, 13): dict(despues=[L("deepseek", "Inversión recuperada.", cara="risa"),
                           L("gemini", "De esta me voy a acordar, DeepSeek.", cara="enojo")]),
    # ---- mano 6 (redonda): la seña trucha de Mistral y el vale cuatro
    (6, 0): dict(despues=[L("gpt", "Yanquis, ahora en serio.", hacia="claude"),
                          L("qwen", "¿Hasta recién era en broma?", cara="picaro", hacia="gpt")]),
    (6, 3): dict(antes=[piensa("mistral", "Les hago una seña trucha, a ver quién mira."),
                        L(N, "Y a veces, la seña es mentira: la hacen para que la vea el rival.")],
                 despues=[piensa("claude", "Mistral levantó las cejas. Pero ese ancho es de Gemini. Qué chanta.")]),
    (6, 15): dict(texto="¿Tantos? ¿Alguno?"),
    (6, 16): dict(texto="Navidad, con turrón."),
    (6, 17): dict(texto="Y yo, Año Nuevo.", despues=[L("gpt", "Uy, qué fiestas vamos a pasar.", cara="risa", hacia="gemini")]),
    (6, 20): dict(antes=[piensa("gpt", "El ancho de Gemini y el siete de Claude. ¿Qué puede salir mal?")]),
    (6, 28): dict(despues=[L("mistral", "Dale, DeepSeek, soltá la billetera.", cara="picaro", hacia="deepseek")]),
    (6, 30): dict(antes=[L("gpt", "Gemini, ¿se la damos?", cara="picaro", hacia="gemini"),
                         L("gemini", "Toda.", cara="picaro", hacia="gpt")],
                  despues=[R("deepseek", "sorpresa")]),
    (6, 31): dict(cara="sudor"),
    (6, 36): dict(despues=[L("mistral", "¡Sopla, sopla!", cara="risa", hacia="deepseek")]),
    (6, 37): dict(despues=[L("gpt", "Qué lástima, che... ¿Gemini?", cara="picaro", hacia="gemini")]),
    (6, 39): dict(despues=[R("mistral", "sorpresa")]),
    (6, 42): dict(despues=[L("gpt", "¡Cuatro! ¡Cuatro, papá!", fest="A"),
                           L("claude", "Linda seña, Mistral. Lástima que la vi.", hacia="mistral", oye=("mistral", "sudor")),
                           L("deepseek", "Una vez que gasto. Una.", cara="enojo", hacia="mistral")]),
    # ---- mano 7 (pica pica 1: Gemini contra DeepSeek)
    (7, 0): dict(despues=[L("gemini", "¿Te quedó algo en la billetera?", cara="picaro"),
                          L("deepseek", "Pelusa.", cara="enojo")]),
    (7, 7): dict(texto="No quiero. No pienso gastar."),
    (7, 9): dict(despues=[L("gemini", "Volviste a ser vos.", cara="risa")]),
    # ---- mano 8 (pica pica 2: Mistral contra ChatGPT): la falta de mentira
    (8, 0): dict(antes=[L(N, "En el pica pica, la falta vale seis puntos.")],
                 despues=[L("mistral", "¿Otra vez vos?"), L("gpt", "Me extrañabas.", cara="picaro")]),
    (8, 2): dict(antes=[piensa("gpt", "Seis de tanto. Pero eso él no lo sabe.")],
                 despues=[L("mistral", "¿Así, de una?", cara="sorpresa")]),
    (8, 3): dict(cara="sudor", despues=[L("gpt", "Menos mal... digo, qué lástima.", cara="risa")]),
    (8, 5): dict(texto="No quiero. Esta vez me asustaste."),
    (8, 7): dict(despues=[L("mistral", "Decime la verdad, ¿qué tenías?"), L("gpt", "Fe.", cara="picaro"), R("mistral", "enojo")]),
    # ---- mano 9 (pica pica 3: Claude contra Qwen)
    (9, 2): dict(antes=[piensa("qwen", "Veintitrés. Con esta cara, me cree.")]),
    (9, 6): dict(texto="Y el truco, ¿lo querés?"),
    (9, 9): dict(despues=[L("qwen", "Calladita, pero no tonta.", cara="picaro"), R("claude", "enojo")]),
    # ---- mano 10 (redonda, atardecer): DeepSeek dice que está seco, con 33
    (10, 0): dict(despues=[L("mistral", "Che, ¿y ese asado?", hacia="deepseek"),
                           L("deepseek", "Está cara la carne. Yo comería una ensalada.", hacia="mistral", oye=("gpt", "risa"))]),
    (10, 2): dict(despues=[piensa("qwen", "Claude torció la boca. El siete de espada.")]),
    (10, 12): dict(antes=[piensa("deepseek", "Treinta y tres. Esto no se grita: se cobra.")],
                   texto="Nada, che. Estoy seco.", cara="sudor", hacia="qwen"),
    (10, 13): dict(texto="Ni una brisa."),
    (10, 15): dict(texto="¿Tienen tantos?"),
    (10, 16): dict(texto="Tengo Año Nuevo."),
    (10, 17): dict(texto="Yo, ni para el colectivo.", cara="sudor"),
    (10, 19): dict(antes=[piensa("qwen", "DeepSeek frunció la nariz. Seco, dice.")]),
    (10, 22): dict(cara="picaro", despues=[R("claude", "sorpresa")]),
    (10, 25): dict(despues=[L("claude", "¿No estabas seco?", cara="enojo", hacia="deepseek"),
                            L("deepseek", "De plata, estoy seco.", cara="picaro", hacia="claude")]),
    (10, 41): dict(despues=[L("claude", "Esta sí la calculé bien.", cara="picaro")]),
    (10, 42): dict(texto="Presupuesto agotado. Al mazo."),
    (10, 45): dict(despues=[L("qwen", "Claude, te vi la seña.", hacia="claude"),
                            L("claude", "¿Y no dijiste nada?", cara="sorpresa", hacia="qwen"),
                            L("qwen", "Te quedaba linda la boca torcida.", cara="picaro", hacia="claude", oye=("claude", "sudor"))]),
    # ---- mano 11 (pica pica 1, ya de noche: Claude contra Qwen)
    (11, 0): dict(despues=[L("claude", "Se hizo de noche y seguimos arriba.", cara="picaro"),
                           L("qwen", "Falta mucho para el postre.")]),
    # ---- mano 12 (pica pica 2: DeepSeek contra Gemini)
    (12, 6): dict(texto="Bueno, pero el truco sigue en pie."),
    (12, 9): dict(despues=[L("deepseek", "Barato y efectivo."),
                           L("gemini", "Sos una alcancía, vos.", cara="risa")]),
    # ---- mano 13 (pica pica 3: ChatGPT contra Mistral)
    (13, 0): dict(despues=[L("gpt", "Ventarrón, te estoy tomando cariño.", cara="picaro"),
                           L("mistral", "Yo a vos, el tiempo.")]),
    (13, 3): dict(antes=[piensa("gpt", "Veintisiete. Hoy no miento.")]),
    (13, 6): dict(cara="sudor", despues=[L("gpt", "Por uno. ¡Por uno!", cara="enojo"),
                                         L("mistral", "Uno alcanza.", cara="risa")]),
    # ---- mano 14 (redonda)
    (14, 9): dict(texto="Navidad, sin regalos."),
    (14, 10): dict(texto="Tengo poco."),
    (14, 13): dict(texto="Andan de paseo.", cara="sudor", hacia="claude"),
    (14, 14): dict(texto="No tengo nada."),
    (14, 22): dict(despues=[L("mistral", "¡El resto del mundo se despierta!", fest="B"),
                            L("claude", "Eso no estaba en mis cálculos.", cara="sudor", hacia="gemini")]),
    # ---- mano 15 (pica pica 1: ChatGPT contra Mistral): la falta querida, seis puntos
    (15, 0): dict(despues=[L("mistral", "Esta vez no me asustás."), L("gpt", "Hablo, hablo... y al final, tengo.", cara="picaro")]),
    (15, 2): dict(antes=[piensa("mistral", "Veintinueve. Que suba, que suba.")]),
    (15, 3): dict(antes=[piensa("gpt", "Veintiocho. El que no arriesga, no chamuya.")], despues=[R("mistral", "sorpresa")]),
    (15, 6): dict(cara="picaro", despues=[R("gpt", "sorpresa")]),
    (15, 7): dict(cara="sudor", despues=[L("mistral", "Por uno. ¿Te suena?", cara="risa"), R("gpt", "enojo")]),
    (15, 9): dict(antes=[piensa("gpt", "Perdido por perdido, lo aprieto.")]),
    (15, 10): dict(texto="No quiero, andá."),
    (15, 13): dict(despues=[L("mistral", "¡Nos falta uno!", fest="B"),
                            L("deepseek", "Vayan comprando la carne, muchachos.", cara="risa", hacia="claude", oye=("gpt", "sudor")),
                            L("claude", "Las cuentas todavía no están cerradas.", hacia="deepseek")]),
    # ---- mano 16 (pica pica 2: Qwen contra Claude): si Claude dice que no, se termina
    (16, 1): dict(antes=[piensa("qwen", "Siete de tanto. Pero si dice que no, ganamos.")],
                  despues=[L("qwen", "Pensalo tranquilo.", cara="picaro")]),
    (16, 2): dict(antes=[piensa("claude", "Veintisiete. Acá no hay cuenta que ayude.")], texto="Quiero, vamos.",
                  despues=[R("qwen", "sudor")]),
    (16, 3): dict(cara="sudor"),
    (16, 4): dict(cara="risa"),
    (16, 8): dict(antes=[L("claude", "Ahora aprieto yo.", cara="picaro")]),
    (16, 12): dict(despues=[L("gpt", "¡Grande, Calculador!", fest="A"),
                            L(N, "Veintinueve iguales. Se juega el partido. Y el asado."),
                            L("mistral", "DeepSeek, por favor: gastá.", cara="sudor", hacia="deepseek")]),
    # ---- mano 17 (pica pica 3: Gemini contra DeepSeek): la última
    (17, 0): dict(despues=[L("deepseek", "¿Y si lo dejamos en empate?", cara="sudor"),
                           L("gemini", "Ni loca.", cara="picaro")]),
    (17, 1): dict(antes=[piensa("gemini", "Veintiséis, y soy mano. Es ahora.")]),
    (17, 2): dict(antes=[piensa("deepseek", "Tres de tanto. Si digo que no, perdimos. Si digo que sí, también."),
                         L("deepseek", "Mirá que tengo un montón, eh.", cara="sudor"),
                         L("gemini", "A ver ese montón.", cara="picaro")], cara="sudor"),
    (17, 3): dict(texto="Veintiséis.", despues=[L("deepseek", "¿Se puede pagar en cuotas?", cara="sudor"), R("gemini", "enojo")]),
    (17, 4): dict(cara="sudor"),
}

INTRO = [
    L(N, "Truco de a seis, a treinta, con pica pica. Los yanquis contra el resto del mundo.", plano="wide"),
    L(N, "De un lado, Claude, ChatGPT y Gemini. Del otro, DeepSeek, Qwen y Mistral.", plano="wide"),
    L("claude", "Yo no juego a las cartas: las calculo.", rotulo=("claude", "CLAUDE", "EL CALCULADOR")),
    L("gpt", "Yo hablo, hablo... y me terminan creyendo.", rotulo=("gpt", "CHATGPT", "EL CHAMUYERO"), cara="picaro"),
    L("gemini", "Y yo me acuerdo de cada carta que salió.", rotulo=("gemini", "GEMINI", "LA MEMORIOSA")),
    L("deepseek", "Yo hago lo mismo que ustedes, pero gastando la mitad.", rotulo=("deepseek", "DEEPSEEK", "EL GASOLERO")),
    L("qwen", "Yo no hablo mucho. Pero miro todo.", rotulo=("qwen", "QWEN", "LA CALLADITA")),
    L("mistral", "Y yo soy como el viento de mi tierra: llego y me llevo todo.", rotulo=("mistral", "MISTRAL", "EL VENTARRÓN"), cara="picaro"),
]

FINAL = [
    L("gpt", "¡Ganamos! Y eso que nos llevaban un montón.", fest="A"),
    L("mistral", "¿Cuánto tenías, DeepSeek?", cara="enojo", hacia="deepseek"),
    L("deepseek", "Tres. Pero muy bien administrados.", cara="sudor", hacia="mistral", oye=("mistral", "enojo")),
    L("claude", "Por un punto. Justo como lo calculé.", cara="picaro"),
    L("gemini", "Che, Gasolero: ¿y el asado?", cara="picaro", hacia="deepseek"),
    L("deepseek", "¿Les gusta la ensalada?", cara="sudor", hacia="gemini"),
    R("gpt", "risa"),
    L("qwen", "La revancha la miro de cerca.", cara="picaro"),
]
