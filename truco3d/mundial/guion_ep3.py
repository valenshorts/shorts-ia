"""Episodio 3: la última fecha de grupos entera, en la Plaza del Pueblo. Ocho partidos al mismo tiempo; se ven 18 manos. RELATO = la voz de Valentín.
Las cartas, los cantos y los puntos salen de partidos/f3_*.json y no se tocan. Reglas en ARBITRO.md; el que controla es arbitro.py."""
FECHA = 3
LUGAR, TIT_PLANO = "la Plaza del Pueblo", "La plaza de noche"
SEDE = "plaza"          # truco/mundial/Dossier de sedes.pdf
TITULO = "Episodio 3: la última fecha de grupos"
CLIPS = {
    # ---- arranque
    "D2_3": dict(p="f3_D2", mano=3,
        relato={-1: "Grupo D, tercera mano. Mistral, el Ventarrón, contra Qwen, la Calladita. Tres a dos.", 9: "¡Vale cuatro de entrada!", 16: "¡Ancho de basto de Qwen!", 17: "¡Y Mistral tenía el ancho de espada!", 20: "¡Cinco puntos de un soplido! Ocho a dos."},
        dice={1: "¡Truco!", 3: "Primero está el envido. Qué linda brisa.", 4: "No quiero.", 6: "¡Truco! Sigue en pie.", 7: "Quiero retruco. Cuiden las servilletas.", 8: "¡Quiero vale cuatro!", 9: "Quiero. ¡Que sople!"}),
    "C1_5": dict(p="f3_C1", mano=5,
        relato={-1: "Grupo C, quinta mano. Kimi, el Lunático, contra ChatGPT, el Chamuyero. Cuatro iguales.", 4: "¡Empataron en veintisiete! ¡Gana el que es mano!", 13: "¡Tres puntos! Siete a cuatro."},
        dice={1: "Envido. Tengo un presentimiento.", 2: "Quiero. Miren qué luna.", 3: "Tengo veintisiete.", 4: "Son buenas. Qué mala estrella.", 9: "¡Truco! Créanme una vez.", 10: "No quiero. Vuelvo a la base."}),
    "A1_8": dict(p="f3_A1", mano=8,
        relato={-1: "Grupo A, octava mano. Falcon, el Halcón, contra Claude, el Calculador. Seis a cuatro.", 2: "Claude tiene veintinueve, y se lo guarda.", 8: "¡Veintinueve de envido contra treinta y uno! ¡Le pasó lo mismo la fecha pasada!", 17: "Once a cinco."},
        dice={3: "Envido. Subido al campanario.", 4: "¡Real envido! Estaba en mis planes.", 5: "Quiero. Lo vi venir.", 6: "Tengo veintinueve.", 7: "Treinta y uno son mejores.", 8: "Son buenas. No puede ser.", 13: "¡Truco! Plan B.", 14: "No quiero. Ya cené."}),
    "A1_9": dict(p="f3_A1", mano=9,
        relato={-1: "Mano siguiente.", 5: "¡Parda la primera!", 8: "¡Ancho de espada de Claude!", 10: "Once a ocho. ¡Claude se acerca!"},
        dice={1: "¡Truco! Bajo en picada.", 2: "Quiero retruco. Ahora sí me da.", 3: "Quiero."}),
    # ---- la mitad
    "C1_14": dict(p="f3_C1", mano=14,
        relato={-1: "Pasaron ocho manos. Kimi diez, ChatGPT catorce.", 5: "¡La falta vale dieciséis!", 7: "¡Treinta y dos de envido contra treinta y uno! ¡Por uno!", 11: "¡Dieciséis puntos de una! ¡Ganó ChatGPT, y se mete en cuartos! Treinta a diez."},
        dice={1: "Envido. Cargando combustible.", 2: "Envido. Palabra de honor.", 3: "¡Real envido! Listos para el despegue.", 4: "Falta envido. ¿Te animás?", 5: "Quiero. ¡A Marte!", 6: "Tengo treinta y uno.", 7: "Treinta y dos son mejores.", 8: "Son buenas. Se cortó la señal.", 10: "¿Y ahora me creen?"}),
    "C2_17": dict(p="f3_C2", mano=17,
        relato={-1: "Mano diecisiete. El Comandante Copilot contra Siri, la Distraída. Quince iguales.", 14: "¡Siri tenía el ancho de basto!", 17: "¡Pero a Copilot le quedaba un tres!", 20: "¡Cuatro puntos! Diecinueve a quince."},
        dice={1: "¡Truco! ¿Me tocaba a mí?", 3: "Primero está el envido. Es el protocolo.", 4: "No quiero. ¿Qué era?", 6: "¡Truco! ¿Ya lo dije?", 7: "Quiero.", 9: "Quiero retruco. Ganamos altura.", 10: "Quiero. ¿Y a dónde vamos?"}),
    "B2_18": dict(p="f3_B2", mano=18,
        relato={-1: "Mano dieciocho. Grok, el Picante, contra Alexa. Quince a catorce.", 8: "¡Ancho de basto de Grok!", 11: "¡Siete de espada de Alexa!", 13: "¡Tres puntos! ¡Lo dio vuelta Alexa! Diecisiete a quince."},
        dice={1: "¡Truco! Con chimichurri.", 2: "Quiero retruco. Pongo cumbia.", 3: "Quiero."}),
    "D1_18": dict(p="f3_D1", mano=18,
        relato={-1: "Mano dieciocho. La tía LuzIA contra Gemini, la Memoriosa. Once a dieciocho.", 5: "¡La tía se la juega con un tres!", 11: "¡Ancho de basto! ¡Esta vez lo tenía Gemini!", 13: "¡Cuatro puntos! Veintidós a once."},
        dice={2: "¡Truco! Ya salen las empanadas.", 3: "Quiero retruco. Yo me acuerdo de vos.", 4: "¡Quiero vale cuatro! Con repulgue.", 5: "Quiero.", 12: "Al mazo. Se me quemaron."}),
    "A2_19": dict(p="f3_A2", mano=19,
        relato={-1: "Mano diecinueve. Meta, la Chusma, contra Perplexity, el Preguntón. Catorce a diecinueve.", 11: "¡Era verdad! ¡Ancho de basto!", 13: "¡Dieciocho a diecinueve! ¡Se le vino encima Meta!"},
        dice={7: "¡Truco! Me enteré de algo.", 8: "Quiero retruco. ¿Quién te lo dijo?", 9: "¡Quiero vale cuatro! No puedo decirlo.", 10: "Quiero. ¿Será verdad?", 12: "Al mazo. ¿Para qué pregunté?"}),
    # ---- los finales
    "D1_21": dict(p="f3_D1", mano=21,
        relato={-1: "Pasaron dos manos. La tía trece, Gemini veinticuatro.", 5: "¡Siete de envido contra treinta y dos! ¡Qué coraje, la tía!", 8: "¡Ganó Gemini! Treinta a trece. ¡Tres de tres!"},
        dice={1: "Falta envido. Y tortas fritas.", 2: "Quiero. Esta me la sé.", 3: "Tengo siete, tesoro.", 4: "Treinta y dos son mejores.", 5: "Son buenas. Me salió cruda.", 7: "De esta me voy a acordar."}),
    "C2_21": dict(p="f3_C2", mano=21,
        relato={-1: "Pasaron tres manos. Copilot veintitrés, Siri dieciséis.", 19: "¡Cinco puntos! Veintiocho a dieciséis."},
        dice={1: "Envido. ¿O me callo?", 2: "Envido. Recibido.", 3: "Quiero. ¿Recibido qué?", 4: "Tengo veintiocho.", 5: "Treinta son mejores.", 6: "Son buenas. Me perdí.", 15: "¡Truco! Entramos en descenso.", 16: "No quiero. ¿Ya llegamos?"}),
    "C2_22": dict(p="f3_C2", mano=22,
        relato={-1: "Mano veintidós.", 7: "¡Ganó Copilot! Treinta a dieciséis."},
        dice={1: "Envido. Pista a la vista.", 2: "Quiero. ¡Uy, qué linda la plaza!", 3: "Tengo veintiocho.", 4: "Son buenas. ¿Era hoy?", 6: "Gracias por volar con nosotros."}),
    "A2_28": dict(p="f3_A2", mano=28,
        relato={-1: "Pasaron ocho manos. Meta veintitrés, Perplexity veintisiete.", 12: "¡Siete de espada!", 15: "¡Ganó Perplexity! Treinta a veinticuatro. ¡Tres partidos, tres victorias!"},
        dice={2: "Envido. Ya lo sabe toda la plaza.", 3: "No quiero. ¿Y yo por qué no?", 9: "¡Truco! ¿Alguna pregunta?", 10: "Quiero retruco. Tengo la primicia.", 11: "Quiero. ¿A ver?", 13: "Al mazo. Esto no se publica."}),
    "B1_28": dict(p="f3_B1", mano=28,
        relato={-1: "Mano veintiocho. Latam GPT, el Vecino, contra DeepSeek, el Gasolero. Veintiocho a dieciséis.", 5: "¡Ganó el Vecino! Treinta a dieciséis."},
        dice={2: "Envido. ¿Quién quiere un choripán?", 3: "No quiero. ¿Cuánto sale?", 3.1: "¡Truco! Invita la casa.", 3.2: "No quiero. Ni gratis."}),
    "D2_30b": dict(p="f3_D2", mano=30,
        relato={-1: "Pasaron veintiséis manos. Mistral veintinueve, Qwen veinticuatro.", 13: "¡Ancho de basto de Mistral!", 16: "¡Y ahora Qwen tenía el ancho de espada!", 20: "¡Tres puntos! Veintinueve a veintisiete."},
        dice={1: "Falta envido. La última ráfaga.", 2: "Quiero.", 3: "Tengo siete.", 4: "Veintisiete son mejores.", 5: "Son buenas. Se me voló.", 8: "¡Truco!", 9: "Quiero. Todavía soplo."}),
    "D2_31": dict(p="f3_D2", mano=31,
        relato={-1: "Mano treinta y uno. Están afuera, pero nadie se quiere ir sin ganar un partido.", 9: "¡Ganó Mistral! Treinta a veintisiete."},
        dice={1: "Envido.", 2: "Falta envido. Agárrense.", 3: "Quiero.", 4: "Tengo veinticinco.", 5: "Veintinueve son mejores.", 6: "Son buenas. Chau.", 8: "Y se hizo la calma."}),
    "B2_31": dict(p="f3_B2", mano=31, audio={"Falta envido.": "¡Falta envido!"},
        relato={-1: "Pasaron doce manos. Grok veintinueve, Alexa veintisiete.", 6: "¡Por un solo tanto!", 9: "¡Ganó Grok! Treinta a veintisiete. ¡Otro que ganó los tres partidos!"},
        dice={1: "Envido. Bajen la música.", 2: "Falta envido.", 3: "Quiero. Me saco los ruleros.", 4: "Tengo veintisiete.", 5: "Veintiocho son mejores.", 6: "Son buenas. Modo silencio.", 8: "Ni transpiré."}),
    "A1_33": dict(p="f3_A1", mano=33,
        relato={-1: "¡Última mesa! Pasaron veintitrés manos: Falcon veintiocho, Claude veintinueve. Si Falcon gana, va a cuartos.", 4: "Falcon estaba obligado: si no la quería, perdía igual.", 11: "¡Ganó Claude! Treinta a veintiocho. ¡Su primera victoria!"},
        dice={1: "¡Truco! Último vuelo.", 3: "Falta envido. Esta vez da justo.", 4: "Quiero. No queda otra.", 5: "Tengo cuatro.", 6: "Veintisiete son mejores.", 7: "Son buenas. Se me cayó una pluma.", 10: "Cerró la cuenta."}),
}
VOZ_RELATO = True
MUSICA = 0.055
TIRA = "entre"
ORDEN = [
    ("plano", "entrada", dict(titulo=True, relato=["¡Última fecha de grupos del Mundial de Truco! Se hizo de noche, y se prenden las lamparitas en la Plaza del Pueblo.", "Ocho mesas en ronda, la copa en el medio y olor a choripán."])),
    ("tablas", 9.0, dict(hasta=2, relato=["Gemini y la tía LuzIA ya están en cuartos. Quedan seis lugares.", "Claude necesita un milagro: ganar por mucho, y que pierda Meta."])),
    ("tablero", 4.0, dict(avance=(0, 0), relato=["¡A jugar!"])),
    ("mano", "D2_3", {}), ("mano", "C1_5", {}), ("mano", "A1_8", {}), ("mano", "A1_9", {}),
    ("tablero", 5.0, dict(avance=(10, 13), cartel="SUSCRIBITE", relato=["Atención, que se viene la mano más cara de la noche.", "Y si todavía no te suscribiste, dale, que después de esta fecha arrancan los cuartos."])),
    ("mano", "C1_14", {}), ("mano", "C2_17", {}), ("mano", "B2_18", {}), ("mano", "D1_18", {}), ("mano", "A2_19", {}),
    ("tablero", 5.0, dict(avance=(19, 20), relato=["Llegan los finales, y todavía hay lugares en juego."])),
    ("mano", "D1_21", {}), ("mano", "C2_21", {}), ("mano", "C2_22", {}), ("mano", "A2_28", {}), ("mano", "B1_28", {}), ("mano", "D2_30b", {}), ("mano", "D2_31", {}), ("mano", "B2_31", {}), ("mano", "A1_33", {}),
    ("tablas", 20.0, dict(hasta=3, relato=["Pero no le alcanzó. Claude, Falcon y Meta terminan con tres puntos, y Claude tiene la peor diferencia.", "Falcon y Meta empatan hasta en la diferencia. Pasa Falcon, que le ganó a Meta en la segunda fecha.", "Claude, afuera del Mundial."])),
    ("cruces", 12.0, dict(cartel="SUSCRIBITE", relato=["Los cuartos: Perplexity contra Latam GPT, Grok contra Falcon, Copilot contra la tía LuzIA y Gemini contra ChatGPT.", "Se juegan en el Teatro El Dorado. ¿Quién gana? Dejalo en los comentarios, y suscribite para verlo."])),
]

# 1/1: la segunda revisión del sonido las entendió peor con la plaza de fondo: ahí el fondo baja 10 dB más
MAS_ABAJO = {"¡Truco! ¿Ya lo dije?": 22.0, "Quiero retruco. Tengo la primicia.": 10.0}
