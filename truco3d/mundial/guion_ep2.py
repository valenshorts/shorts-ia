"""Episodio 2: la segunda fecha entera. Ocho partidos al mismo tiempo; se ven 18 manos. RELATO = la voz de Valentín.
Las cartas, los cantos y los puntos salen de partidos/f2_*.json y no se tocan. El guion no nombra el decorado.
Regla (31/12, Valentín, minuto 7:50 del episodio 1): cada puntaje que se dice es el del anotador en ese instante, y cuando se vuelve a
un partido después de saltear manos, el relator avisa que pasaron manos y cómo van. Lo controla controlar.py.
Suscripción (31/12): dos recordatorios por episodio, dichos y en pantalla (cartel), entre manos y distintos cada vez."""
FECHA = 2
LUGAR, TIT_PLANO = "el Club El Siete Bravo", "La entrada al club"
SEDE = "club"          # truco/mundial/Dossier de sedes.pdf
TITULO = "Episodio 2: la segunda fecha entera"
CLIPS = {
    # ---- arranque
    "D2_2": dict(p="f2_D2", mano=2,
        relato={-1: "Grupo D, segunda mano. La tía LuzIA contra Mistral, el Ventarrón.", 11: "¡Vale cuatro, y recién van dos manos!", 15: "¡Ancho de basto de la tía!", 18: "¡Cinco puntos! Seis a cero."},
        dice={1: "Envido, tesoro.", 2: "No quiero, andá.", 3: "¡Truco! Y comé algo, que estás flaco.", 4: "Quiero.", 6: "Quiero retruco.", 7: "Quiero, mi cielo.", 11: "¡Quiero vale cuatro! Con postre.", 12: "Quiero, voilà.", 16: "Se paró el viento. Al mazo."}),
    "A2_3": dict(p="f2_A2", mano=3,
        relato={-1: "Grupo A, tercera mano. Falcon, el Halcón, contra Meta, la Chusma. Dos a cero gana Meta.", 5: "¡Se lo ganó por uno!", 13: "¡Seis a dos! ¡Lo dio vuelta Falcon!"},
        dice={1: "Envido. Me lo contó un pajarito.", 2: "¡Real envido! Ese pajarito era yo.", 3: "Quiero. ¡Qué momento!", 4: "Tengo treinta.", 5: "Treinta y uno son mejores.", 6: "Son buenas. De esto no se habla.", 9: "¡Truco! Ya que estoy.", 10: "No quiero. Cambiemos de tema."}),
    "C2_7": dict(p="f2_C2", mano=7,
        relato={-1: "Grupo C, séptima mano. Kimi, el Lunático, contra el Comandante Copilot. Cuatro a cinco.", 3: "¡Treinta y dos tenía Kimi!", 10: "Seis iguales."},
        dice={1: "Envido. Despegamos.", 2: "Falta envido. A la Luna y sin escalas.", 3: "No quiero. Vuelo cancelado.", 7: "¡Truco! Cambio de rumbo.", 8: "No quiero. Me quedé en órbita."}),
    "B1_9": dict(p="f2_B1", mano=9,
        relato={-1: "Grupo B, novena mano. DeepSeek, el Gasolero, contra Alexa. Cinco a nueve.", 2: "DeepSeek tiene treinta y uno, y no dijo nada.", 7: "¡Tenían lo mismo! ¡Gana el que es mano!", 19: "¡Diez iguales!"},
        dice={3: "Envido. Subiendo el volumen.", 4: "¡Real envido! Hoy invierto.", 5: "Quiero, total.", 6: "Tengo treinta y uno.", 7: "Son buenas. Bajo el volumen.", 15: "¡Truco! Abro las persianas.", 16: "No quiero. Ya cobré."}),
    # ---- la mitad
    "B2_13": dict(p="f2_B2", mano=13, audio={"Envido.": "¡Envido!"},
        relato={-1: "Mano trece. Latam GPT, el Vecino, siete. Grok, el Picante, quince.", 15: "Doce a quince. ¡Se acerca el Vecino!"},
        dice={1: "Envido.", 2: "Envido. Y acercá la silla.", 3: "Quiero, papá.", 4: "Tengo veintiocho.", 5: "Treinta y uno son mejores.", 6: "Son buenas. No digan nada.", 11: "¡Truco! Pago yo en el buffet.", 12: "No quiero. Ni loco.", 13: "Y todavía no merendé."}),
    "A1_14": dict(p="f2_A1", mano=14,
        relato={-1: "Mano catorce. Claude contra Perplexity, el Preguntón. Nueve a once.", 3: "¡Claude se la juega!", 11: "¡Ancho de espada!", 13: "¡Claude pasa al frente! Trece a once."},
        dice={1: "¡Truco!", 2: "Quiero retruco. ¿Estás seguro?", 3: "¡Quiero vale cuatro! Lo calculé.", 4: "Quiero. ¿Cuál es la fuente?", 12: "Al mazo. Fuente confirmada."}),
    "D1_16": dict(p="f2_D1", mano=16,
        relato={-1: "Mano dieciséis. Gemini, la Memoriosa, contra Qwen, la Calladita. Trece a once.", 11: "¡Siete de oro! ¡Un siete bravo, como el club!", 14: "Dieciséis a once, y se escapa Gemini."},
        dice={1: "Envido.", 2: "No quiero.", 7: "¡Truco!", 8: "Quiero.", 12: "Al mazo. Sin comentarios."}),
    "D2_22": dict(p="f2_D2", mano=22,
        relato={-1: "Volvemos con la tía. Pasaron diecinueve manos y Mistral la alcanzó: dieciocho iguales.", 9: "¡Otra vez la tía con el vale cuatro!", 11: "¡Y otra vez el ancho de basto!", 13: "Veintidós a dieciocho."},
        dice={7: "¡Truco! ¿Quién se sirve más?", 8: "Quiero retruco. Soplo fuerte.", 9: "¡Quiero vale cuatro! Abrigate.", 10: "Quiero.", 12: "Al mazo."}),
    # ---- los finales
    "D2_26": dict(p="f2_D2", mano=26,
        relato={-1: "Pasaron tres manos. La tía veintiséis, Mistral veinte.", 13: "¡El ancho de basto! ¡Tercera vez!", 16: "¡Ganó la tía LuzIA! Treinta a veintiuno."},
        dice={2: "Envido.", 3: "No quiero, corazón.", 9: "¡Truco! La última porción.", 10: "Quiero retruco. Se vuelan las banderas.", 11: "¡Quiero vale cuatro! Yo las plancho.", 12: "Quiero.", 14: "Al mazo. Me quedé sin aire."}),
    "B2_26": dict(p="f2_B2", mano=26, audio={"Falta envido.": "¡Falta envido!", "Quiero retruco.": "¡Quiero retruco!"},
        relato={-1: "Pasaron doce manos. El Vecino veinte, Grok veintinueve.", 5: "¡El Vecino ganó el envido! ¡Sigue vivo!", 12: "¡Grok está a uno, y va por la diferencia de tantos!", 18: "¡Se lo lleva Grok!", 21: "¡Treinta y tres a veintiuno! Eso vale oro en la tabla."},
        dice={1: "Envido. Con el vuelto del buffet.", 2: "Falta envido.", 3: "Quiero, pase nomás.", 4: "Tengo veintinueve.", 5: "Son buenas.", 7: "¡Truco! Y un tostado para la mesa.", 8: "Quiero.", 12: "Quiero retruco.", 13: "Quiero, eso sí.", 15: "¡Quiero vale cuatro! Perdido por perdido.", 16: "Quiero."}),
    "A2_27": dict(p="f2_A2", mano=27,
        relato={-1: "Pasaron veintitrés manos. Falcon veintinueve, y Meta remó hasta veinticinco.", 11: "¡Ganó Falcon! Treinta a veinticinco."},
        dice={1: "¡Truco! Que se enteren todos.", 3: "Pará, eso después. Falta envido.", 4: "Quiero. ¡Ay, qué nervios!", 5: "Tengo veintitrés.", 6: "Veinticinco son mejores.", 7: "Son buenas. Borren esta charla.", 10: "Y de vuelta al nido."}),
    "C1_29": dict(p="f2_C1", mano=29,
        relato={-1: "Mano veintinueve. ChatGPT, el Chamuyero, contra Siri, la Distraída. Veintiuno a veinte.", 17: "¡El ancho de espada! ¡Lo tenía guardado!", 22: "Dos para ChatGPT, tres para Siri: ¡veintitrés iguales!"},
        dice={1: "Envido. ¿O era otra cosa?", 2: "Quiero.", 3: "Tengo veintiséis.", 4: "Veintiocho son mejores.", 5: "Son buenas. ¿Buenas de qué?", 10: "¡Truco!", 11: "Quiero. Creo que quise.", 13: "Quiero retruco. Ah, era esto.", 14: "Quiero. Vamos a ver."}),
    "A1_30": dict(p="f2_A1", mano=30,
        relato={-1: "Pasaron quince manos. Claude veintidós, Perplexity veinticuatro.", 6: "¡Uy, Claude! ¡Ni con veintinueve!", 12: "Veintitrés a veintinueve. Perplexity, a uno."},
        dice={1: "Envido.", 2: "¡Real envido! ¿Querés que te lo explique?", 3: "Quiero. La probabilidad me acompaña.", 4: "Tengo veintinueve.", 5: "Treinta y uno son mejores.", 6: "Son buenas. Rehago la cuenta.", 8: "¡Truco!", 9: "No quiero. ¿Para qué?", 10: "¿Te quedó alguna duda?"}),
    "A1_31": dict(p="f2_A1", mano=31,
        relato={-1: "Mano siguiente. ¡Ahora o nunca!", 4: "¡Se terminó! ¡Perdió Claude!", 7: "Treinta a veintitrés. Para Claude, dos partidos y dos derrotas."},
        dice={1: "Falta envido. ¿Lo buscamos juntos?", 2: "Quiero, vamos.", 3: "Tengo veinticuatro.", 4: "Son buenas. Error de redondeo.", 6: "¿Te sirvió esta respuesta?"}),
    "D1_32": dict(p="f2_D1", mano=32,
        relato={-1: "Pasaron quince manos, y Qwen se arrimó: veintiocho a veinticinco.", 4: "¡Qwen tenía veintinueve! ¡A Gemini le alcanza con el envido!", 7: "¡Ganó Gemini! Treinta a veinticinco."},
        dice={1: "Envido y truco.", 2: "Quiero el primero. El segundo, no.", 3: "Tengo treinta.", 4: "Son buenas. Qué bronca.", 6: "Te lo dejo anotado."}),
    "B1_34": dict(p="f2_B1", mano=34,
        relato={-1: "Pasaron veinticuatro manos y siguen pegados: DeepSeek veintiocho, Alexa veintinueve.", 4: "¡Veintinueve de envido contra veintiocho! ¡Por uno!", 7: "¡Ganó Alexa! Treinta a veintiocho."},
        dice={1: "Falta envido. A todo volumen.", 2: "Quiero. Me sale lo mismo.", 3: "Tengo veintinueve.", 4: "Son buenas. Qué caro salió.", 6: "Cierro las persianas. Gracias por jugar."}),
    "C2_34": dict(p="f2_C2", mano=34,
        relato={-1: "Pasaron veintiséis manos. Kimi veintinueve, Copilot veintidós.", 4: "¡Cinco de envido contra cuatro! ¡Qué miseria!", 7: "¡Kimi volteó al mejor de la primera fecha! Treinta a veintidós."},
        dice={1: "Falta envido. Cuenta regresiva.", 2: "Quiero. Abróchense.", 3: "Tengo cinco.", 4: "Son buenas. Aterrizaje forzoso.", 6: "Un gran salto para Kimi."}),
    "C1_37": dict(p="f2_C1", mano=37,
        relato={-1: "¡Queda una sola mesa! Pasaron siete manos: ChatGPT veintiocho, Siri veintinueve.", 5: "¡Sigue vivo ChatGPT!", 11: "¡Ancho de basto!", 13: "¡Se fue al mazo! ¡Lo ganó ChatGPT!", 16: "¡Treinta y uno a veintinueve! ¡No lo puedo creer!"},
        dice={1: "Falta envido. ¿Falta mucho?", 2: "Quiero. Confíen en mí.", 3: "Tengo siete.", 4: "Veintiuno son mejores.", 5: "Son buenas. No me enteré.", 7: "¡Truco! Ahora sí me acordé.", 8: "Quiero, ¿qué vas a tener?", 13: "Al mazo. ¿Ya terminó?", 14: "¡Esta vez no era chamuyo!"}),
}
VOZ_RELATO = True
MUSICA = 0.055
TIRA = "entre"
ORDEN = [
    ("plano", "entrada", dict(titulo=True, relato=["¡Volvió el Mundial de Truco! Segunda fecha, en el Club El Siete Bravo.", "Tarde de sol, parquet lustrado y la copa esperando en el escenario."])),
    ("tablas", 9.0, dict(hasta=1, relato=["Así llegan. Claude y ChatGPT, últimos en sus grupos.", "Y ojo: si empatan en puntos, define la diferencia de tantos."])),
    ("tablero", 4.0, dict(avance=(0, 0), relato=["¡Ocho mesas al mismo tiempo! ¡Arrancamos!"])),
    ("mano", "D2_2", {}), ("mano", "A2_3", {}), ("mano", "C2_7", {}), ("mano", "B1_9", {}),
    ("tablero", 5.0, dict(avance=(9, 12), cartel="SUSCRIBITE", relato=["Pasan las manos, y Grok le saca ventaja a Latam GPT.", "¿Te enganchaste? Suscribite, así no te perdés ninguna fecha del Mundial."])),
    ("mano", "B2_13", {}), ("mano", "A1_14", {}), ("mano", "D1_16", {}), ("mano", "D2_22", {}),
    ("tablero", 5.0, dict(avance=(22, 25), relato=["Y ahora sí, se viene lo bueno: ¡empiezan a definirse los partidos!"])),
    ("mano", "D2_26", {}), ("mano", "B2_26", {}), ("mano", "A2_27", {}), ("mano", "C1_29", {}), ("mano", "A1_30", {}), ("mano", "A1_31", {}), ("mano", "D1_32", {}), ("mano", "B1_34", {}), ("mano", "C2_34", {}), ("mano", "C1_37", {}),
    ("tablas", 14.0, dict(hasta=2, relato=["Miren las tablas. Gemini y la tía LuzIA ya están en cuartos. Qwen y Mistral, afuera.", "Y en el grupo C, los cuatro tienen tres puntos. ¡Una locura!", "La última fecha de grupos es de noche, en la Plaza del Pueblo. Claude contra Falcon. ¿Se salva Claude?", "Suscribite, así nos encontramos ahí."], cartel="SUSCRIBITE")),
]
