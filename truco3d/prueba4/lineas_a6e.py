"""Líneas del partido de a 6 rehecho (24/12): "Yanquis contra el resto del mundo", partidos/a6e_partido.json.

Pedido de Valentín del 24/12: la falta del pica pica bien contada, la pesca siempre se sube, "¡Real envido!" con signos y
una frase corta en la misma toma, "¡Soplá, soplá!" con tilde y nada de palabras sueltas que la voz deletree ("Fe.").
Las manos 1 a 5 son las mismas cartas del a6c vueltas a jugar por el motor; de la 6 en adelante, cartas nuevas.
Los yanquis pierden 18 a 8 y lo dan vuelta: 30 a 25, con vale cuatro y el siete de espada de Gemini.

Claves de X: (mano, índice del evento en a6e_partido.json). Ver lineas_a6c.py para cara, hacia, oye, fest y R.
"""
from lineas_a6c import L, piensa, R, N, INTRO  # noqa: F401  (la presentación es la misma, ya grabada)

CANTO_OK = set()
LENTAS = [(5, 6), (14, 10), (19, 15)]       # siete de oro de DeepSeek, ancho de ChatGPT, siete de espada de Gemini

X = {
    # ---- mano 1 (redonda)
    (1, 0): dict(despues=[L("deepseek", "Che: el que pierde paga el asado.", hacia="gpt"),
                          L("gpt", "Andá prendiendo el fuego, entonces.", cara="picaro", hacia="deepseek")]),
    (1, 11): dict(texto="Yo tampoco. Un desastre.", cara="sudor"),
    (1, 15): dict(texto="Nada de nada."),
    (1, 14): dict(texto="Algo hay, pero no te emociones.", hacia="mistral"),
    (1, 21): dict(despues=[L("mistral", "¿Tan rápido se achican?", cara="picaro", hacia="gemini"),
                           L("gemini", "Recién empieza.", hacia="mistral")]),
    # ---- mano 2 (redonda): Qwen se va de pesca y Mistral la sube
    (2, 1): dict(antes=[L(N, "Las señas son para los compañeros. Pero a veces, un rival las ve.")],
                 despues=[piensa("gemini", "DeepSeek se mordió el labio. Un tres, seguro.")]),
    (2, 13): dict(texto="Tengo poco.", cara="picaro", hacia="mistral", antes=[piensa("qwen", "Treinta y dos. Pero que piquen ellos.")],
                  despues=[piensa("mistral", "Qwen frunció la nariz y dice que no tiene nada. Se fue de pesca."),
                           L("mistral", "Uh, estamos fritos.", cara="sudor", hacia="claude")]),
    (2, 16): dict(texto="No tengo nada."),
    (2, 17): dict(texto="Año Nuevo, con fuegos artificiales.", cara="picaro"),
    (2, 19): dict(texto="¡Real envido! Gracias por morder.", cara="picaro", hacia="claude", despues=[R("claude", "sorpresa")]),
    (2, 23): dict(despues=[R("gemini", "sorpresa")]),
    (2, 26): dict(cara="sudor", despues=[L("gpt", "¿Eso es poco para vos, Calladita?", cara="enojo", hacia="qwen"),
                                         L("qwen", "Vos no me preguntaste.", cara="picaro", hacia="gpt")]),
    (2, 32): dict(texto="No tengo nada."),
    (2, 33): dict(texto="Nada. Vamos."),
    (2, 34): dict(texto="Al mazo."),
    (2, 37): dict(despues=[L("claude", "Esto entra en el margen de error.", hacia="mistral"),
                           L("mistral", "Qué margen grande tenés.", cara="risa", hacia="claude")]),
    # ---- mano 3 (pica pica 1: ChatGPT contra Mistral)
    (3, 0): dict(antes=[L(N, "Pica pica: cada uno juega un mano a mano contra el que tiene enfrente. Los puntos van para el equipo.")],
                 despues=[L("gpt", "Vení, Ventarrón. Te toca conmigo.", cara="picaro"),
                          L("mistral", "Agarrate el sombrero, que te vuelo.", cara="picaro")]),
    (3, 9): dict(despues=[L("gpt", "Uno cada uno. Me voy invicto.")]),
    # ---- mano 4 (pica pica 2: Qwen contra Claude): Claude se hace el que duda, con 33
    (4, 0): dict(antes=[L(N, "Acá la falta vale seis. Salvo que al que va ganando le falte menos.")]),
    (4, 2): dict(antes=[piensa("claude", "Treinta y tres. Más que esto no existe."),
                        L("claude", "Eh... dejame hacer la cuenta.", cara="sudor", hacia="qwen")],
                 despues=[R("qwen", "sorpresa")]),
    (4, 3): dict(despues=[L("qwen", "¿Esa era la cuenta?", cara="enojo"), L("claude", "Me dio justo.", cara="risa")]),
    # ---- mano 5 (pica pica 3: Gemini contra DeepSeek): el ancho no alcanza
    (5, 0): dict(despues=[L("deepseek", "Te aviso que vine con lo justo."),
                          L("gemini", "Vos siempre venís con lo justo.", cara="picaro")]),
    (5, 1): dict(antes=[piensa("gemini", "El ancho de espada y dos figuras. Que tiemble.")]),
    (5, 2): dict(antes=[piensa("deepseek", "Un tres y el siete de oro. Por una vez, gasto.")]),
    (5, 8): dict(despues=[R("deepseek", "sudor")]),
    (5, 11): dict(despues=[R("gemini", "sorpresa")]),
    (5, 13): dict(despues=[L("deepseek", "Inversión recuperada.", cara="risa"),
                           L("gemini", "De esta me voy a acordar, DeepSeek.", cara="enojo")]),
    # ---- mano 6 (redonda): la seña trucha de Mistral, y el ancho lo tiene ChatGPT
    (6, 0): dict(despues=[L("gpt", "Yanquis, ahora en serio.", hacia="claude"),
                          L("qwen", "¿Hasta recién era en broma?", cara="picaro", hacia="gpt")]),
    (6, 4): dict(despues=[piensa("gemini", "Mistral frunció la nariz. Treinta y uno tengo yo: que frunza tranquilo.")]),
    (6, 5): dict(antes=[piensa("mistral", "Les hago una seña trucha, a ver quién mira."),
                        L(N, "Y a veces, la seña es mentira: la hacen para que la vea el rival.")],
                 despues=[piensa("gpt", "Mistral levantó las cejas. Pero ese ancho lo tengo yo. Qué caradura.")]),
    (6, 7): dict(despues=[piensa("deepseek", "Claude frunció la nariz. Esto puede salir caro.")]),
    (6, 14): dict(texto="Tengo poco."),
    (6, 19): dict(texto="Y yo, Año Nuevo.", despues=[L("gpt", "Uy, qué fiestas vamos a pasar.", cara="risa", hacia="gemini")]),
    (6, 20): dict(texto="¡Real envido! Y esta vez no es chamuyo.", cara="picaro", hacia="deepseek"),
    (6, 26): dict(despues=[L("gpt", "Mistral, devolveme las cejas, que son mías.", cara="picaro", hacia="mistral"),
                           L("mistral", "Había que intentarlo.", cara="risa", hacia="gpt")]),
    # ---- mano 7 (pica pica 1: Gemini contra DeepSeek): la falta de mentira
    (7, 0): dict(despues=[L("gemini", "¿Te quedó algo en la billetera?", cara="picaro"),
                          L("deepseek", "Pelusa.", cara="enojo")]),
    (7, 2): dict(antes=[piensa("deepseek", "Siete de tanto. Mentir es gratis.")], despues=[R("gemini", "sorpresa")]),
    (7, 3): dict(cara="sudor", despues=[L("gemini", "¿Desde cuándo apostás tanto?"), L("deepseek", "Había descuento.", cara="picaro")]),
    # ---- mano 8 (pica pica 2: Mistral contra ChatGPT)
    (8, 0): dict(despues=[L("mistral", "¿Otra vez vos?"), L("gpt", "Me extrañabas.", cara="picaro")]),
    (8, 13): dict(despues=[L("mistral", "Quince a ocho. ¿Les presto una calculadora?", cara="risa", hacia="claude", oye=("claude", "enojo")),
                           L("claude", "Tengo. Se quedó sin pilas.", cara="sudor", hacia="mistral")]),
    # ---- mano 9 (pica pica 3: Claude contra Qwen)
    (9, 0): dict(despues=[L("claude", "Contra vos no me distraigo."), L("qwen", "Te creo.", cara="picaro")]),
    (9, 7): dict(antes=[piensa("qwen", "El ancho de basto, guardadito.")]),
    (9, 8): dict(antes=[piensa("claude", "Ya gané una y me queda un dos. La cuenta da. Creo.")]),
    (9, 11): dict(despues=[R("claude", "sorpresa")]),
    (9, 12): dict(texto="La cuenta no daba. Al mazo.", cara="sudor"),
    (9, 13): dict(despues=[L("qwen", "Calladita, pero no tonta.", cara="picaro"), R("claude", "enojo"),
                           L(N, "Dieciocho a ocho. A los yanquis se les quema el asado.")]),
    # ---- mano 10 (redonda, atardecer): el retruco de Gemini
    (10, 0): dict(despues=[L("mistral", "Che, ¿y ese asado?", hacia="deepseek"),
                           L("deepseek", "Está cara la carne. Yo comería una ensalada.", hacia="mistral", oye=("gpt", "risa"))]),
    (10, 13): dict(texto="Nada, che. Estoy seco.", cara="sudor", hacia="qwen"),
    (10, 14): dict(texto="Una brisa, algo hay."),
    (10, 17): dict(texto="No tengo nada."),
    (10, 18): dict(texto="Yo, ni para el colectivo.", cara="sudor"),
    (10, 19): dict(antes=[piensa("gemini", "Veintiocho. Alguien tiene que animarse.")]),
    (10, 25): dict(despues=[R("mistral", "sorpresa")]),
    (10, 29): dict(antes=[L("claude", "Gemini, confiá en la ciencia.", cara="picaro", hacia="gemini")]),
    (10, 37): dict(despues=[R("gpt", "sorpresa"), L("deepseek", "Esto me dolió hasta a mí.", cara="sudor", hacia="qwen")]),
    (10, 46): dict(despues=[R("mistral", "sorpresa")]),
    (10, 50): dict(despues=[L("gpt", "¡Volvió la ciencia, papá!", fest="A"),
                            L("mistral", "Se agrandaron por una mano.", cara="enojo", hacia="gpt"),
                            L("gemini", "Yo las voy anotando.", cara="picaro", hacia="mistral")]),
    # ---- mano 11 (pica pica 1: Claude contra Qwen)
    (11, 0): dict(despues=[L("claude", "Vengo por la revancha."), L("qwen", "Pasá y perdé.", cara="picaro")]),
    (11, 13): dict(despues=[L("qwen", "¿Y la revancha?", cara="picaro"), L("claude", "Sigue cargando.", cara="sudor")]),
    # ---- mano 12 (pica pica 2: DeepSeek contra Gemini)
    (12, 0): dict(despues=[L("gemini", "Todavía me debés una."), L("deepseek", "Anotalo en la libreta.", cara="picaro")]),
    (12, 8): dict(texto="Bueno, me debés dos. Al mazo.", cara="enojo"),
    (12, 9): dict(despues=[L("gpt", "Gemini, te va a faltar libreta.", cara="risa", hacia="gemini")]),
    # ---- mano 13 (pica pica 3: ChatGPT contra Mistral)
    (13, 0): dict(despues=[L("gpt", "Ventarrón, te estoy tomando cariño.", cara="picaro"),
                           L("mistral", "Yo a vos, el tiempo.")]),
    (13, 7): dict(despues=[L("mistral", "Decime la verdad, ¿qué tenías?"), L("gpt", "Pura fe.", cara="picaro"), R("mistral", "risa")]),
    # ---- mano 14 (redonda): ancho contra ancho
    (14, 0): dict(despues=[L("qwen", "Vayan pensando qué van a llevar.", cara="picaro", hacia="claude"),
                           L("claude", "La copa.", hacia="qwen")]),
    (14, 10): dict(texto="No tengo nada."),
    (14, 13): dict(antes=[piensa("claude", "ChatGPT levantó las cejas. Con el ancho de él, la cuenta cierra.")], texto="Quiero, vamos."),
    (14, 18): dict(despues=[R("mistral", "sorpresa")]),
    (14, 21): dict(despues=[L("mistral", "¡Soplá, soplá!", cara="risa", hacia="gpt")]),
    (14, 22): dict(despues=[L("gpt", "Soplé. Y se apagó.", cara="picaro", hacia="mistral"), R("deepseek", "sorpresa")]),
    (14, 26): dict(despues=[L("claude", "¡Conseguí pilas!", fest="A"),
                            L("deepseek", "Una vez que gasto. Una.", cara="enojo", hacia="mistral")]),
    # ---- mano 15 (pica pica 1, ya de noche: ChatGPT contra Mistral)
    (15, 0): dict(despues=[L("mistral", "Esta vez no me asustás."), L("gpt", "Hablo, hablo... y al final, tengo.", cara="picaro")]),
    (15, 5): dict(antes=[piensa("gpt", "El ancho de espada, y él no lo sabe.")]),
    (15, 9): dict(despues=[R("mistral", "sudor")]),
    (15, 12): dict(despues=[R("gpt", "sorpresa")]),
    (15, 15): dict(despues=[L("mistral", "Con un tres. ¡Con un tres!", cara="risa"),
                            L("gpt", "En mi cabeza salía mejor.", cara="sudor")]),
    # ---- mano 16 (pica pica 2: Qwen contra Claude)
    (16, 0): dict(despues=[L("qwen", "¿Y esas pilas?", cara="picaro"), L("claude", "Recién puestas.")]),
    (16, 10): dict(despues=[L("claude", "¿Viste? Andan.", cara="risa"), R("qwen", "enojo")]),
    # ---- mano 17 (pica pica 3: Gemini contra DeepSeek)
    (17, 0): dict(despues=[L("deepseek", "Vos y yo ya nos conocemos."), L("gemini", "De memoria.", cara="picaro")]),
    (17, 1): dict(antes=[piensa("gemini", "Veintiocho, y encima soy mano.")]),
    (17, 9): dict(despues=[L("gemini", "Te dije que me iba a acordar.", cara="risa"),
                           L(N, "Veintitrés a veintidós. ¡Y les llevaban diez!"),
                           L("mistral", "DeepSeek, por favor: gastá.", cara="sudor", hacia="deepseek")]),
    # ---- mano 18 (redonda): el envido envido
    (18, 0): dict(despues=[L("claude", "Qué callados que están allá enfrente.", cara="picaro", hacia="mistral"),
                           L("mistral", "Estamos masticando bronca.", cara="enojo", hacia="claude")]),
    (18, 7): dict(despues=[piensa("mistral", "ChatGPT hizo trompita. Tiene un dos. No me mueve un pelo.")]),
    (18, 8): dict(antes=[piensa("gpt", "Una mentirita para Qwen, que mira todo.")],
                  despues=[piensa("qwen", "ChatGPT torció la boca a la izquierda. O tiene el siete de oro, o me toma el pelo.")]),
    (18, 14): dict(texto="Navidad."),
    (18, 15): dict(texto="Algo tengo."),
    (18, 18): dict(texto="Año Nuevo. Y sin hacer cuentas.", cara="picaro"),
    (18, 19): dict(texto="Algo tengo."),
    (18, 20): dict(cara="picaro", despues=[L("mistral", "Dale, DeepSeek, soltá la billetera.", cara="picaro", hacia="deepseek")]),
    (18, 21): dict(cara="sudor"),
    (18, 25): dict(cara="picaro", despues=[R("deepseek", "sorpresa")]),
    (18, 32): dict(despues=[L("gpt", "¡Pasamos al frente!", fest="A"),
                            L("mistral", "¿Quién te mandó a gastar tanto?", cara="enojo", hacia="deepseek"),
                            L("deepseek", "Vos. Hace un minuto.", cara="sudor", hacia="mistral", oye=("mistral", "sudor"))]),
    # ---- mano 19 (redonda): retruco, vale cuatro y el siete de espada
    (19, 0): dict(despues=[L(N, "Veintiséis a veinticuatro. En esta mano se puede terminar todo."),
                           L("deepseek", "Si perdemos, ¿dividimos la cuenta?", cara="sudor", hacia="mistral"),
                           L("mistral", "Si perdemos, pagás vos.", cara="enojo", hacia="deepseek")]),
    (19, 12): dict(texto="No tengo nada."),
    (19, 13): dict(texto="Tengo poco.", cara="picaro"),
    (19, 20): dict(antes=[L("mistral", "Calladita, yo te cubro.", hacia="qwen")]),
    (19, 23): dict(despues=[L("claude", "Tranquilos, lo tengo calculado.", hacia="gpt"),
                            L("gemini", "Eso dijiste hace una hora.", cara="enojo", hacia="claude")]),
    (19, 29): dict(despues=[R("qwen", "sorpresa")]),
    (19, 32): dict(antes=[piensa("qwen", "Mistral tiene un tres. Es ahora o nunca.")]),
    (19, 33): dict(antes=[L("gpt", "Gemini, ¿te acordás de lo que me mostraste?", cara="picaro", hacia="gemini"),
                          L("gemini", "Me acuerdo de todo.", cara="picaro", hacia="gpt")],
                   despues=[R("mistral", "sorpresa")]),
    (19, 34): dict(antes=[L("mistral", "Calladita, decí algo.", cara="sudor", hacia="qwen")]),
    (19, 36): dict(despues=[R("mistral", "sorpresa"), R("qwen", "sudor")]),
    (19, 38): dict(texto="Ni con un préstamo.", cara="sudor"),
    (19, 39): dict(texto="Se paró el viento. Al mazo.", cara="sudor"),
}

FINAL = [
    L("gpt", "¡Ganamos! Y eso que nos llevaban un montón.", fest="A"),
    L("mistral", "Calladita, ¿por qué no te callaste?", cara="enojo", hacia="qwen"),
    L("qwen", "Para una vez que hablo...", cara="sudor", hacia="mistral", oye=("mistral", "enojo")),
    L("claude", "Calculado.", cara="picaro"),
    L("gemini", "Che, Gasolero: ¿y el asado?", cara="picaro", hacia="deepseek"),
    L("deepseek", "¿Les gusta la ensalada?", cara="sudor", hacia="gemini"),
    R("gpt", "risa"),
    L("qwen", "La revancha la miro de cerca.", cara="picaro"),
]
