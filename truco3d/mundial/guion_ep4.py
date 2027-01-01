"""Episodio 4: los cuartos de final enteros, en el Teatro El Dorado. Cuatro partidos al mismo tiempo; se ven 16 manos. RELATO = la voz de Valentín.
Las cartas, los cantos y los puntos salen de partidos/f4_*.json y no se tocan. Reglas en ARBITRO.md; quién juega sale de clasificados.py."""
FECHA = 4
LUGAR, TIT_PLANO = "el Teatro El Dorado", "El teatro"
SEDE = "teatro"          # truco/mundial/Dossier de sedes.pdf
TITULO = "Episodio 4: los cuartos de final"
CLIPS = {
    # ---- arranque
    "Q3_5": dict(p="f4_Q3", mano=5,
        relato={-1: "Quinta mano. El Comandante Copilot contra la tía LuzIA. Cuatro a dos.", 13: "¡Seis puntos! Diez a dos."},
        dice={1: "Envido. Me puse los aros buenos.", 2: "¡Real envido! Primera clase.", 3: "Quiero, mi cielo.", 4: "Tengo veintiocho.", 5: "Treinta y dos son mejores.", 6: "Son buenas. Qué papelón.", 9: "¡Truco! Tripulación, a sus puestos.", 10: "No quiero. Se me corrió el rímel."}),
    "Q4_5": dict(p="f4_Q4", mano=5,
        relato={-1: "Quinta mano. Gemini, la Memoriosa, contra ChatGPT, el Chamuyero. Uno a cuatro.", 16: "¡Ancho de espada de Gemini!", 19: "¡Cuatro para Gemini! Cinco iguales."},
        dice={1: "¡Truco!", 3: "Primero el envido. Buenas noches, público.", 4: "No quiero.", 6: "¡Truco! No me olvidé.", 7: "Quiero retruco. Nací para esto.", 8: "¡Quiero vale cuatro! Te conozco el libreto.", 9: "Quiero. El show debe seguir.", 17: "Al mazo. Bajen el telón."}),
    "Q1_6": dict(p="f4_Q1", mano=6,
        relato={-1: "Sexta mano. Perplexity, el Preguntón, contra Latam GPT, el Vecino. Cinco a tres.", 9: "¡Parda la primera!", 12: "¡Parda la segunda!", 15: "¡Las tres pardas! Gana el que es mano: Perplexity.", 17: "¡Cinco puntos! Diez a tres."},
        dice={1: "Envido. ¿Acá se puede aplaudir?", 2: "No quiero.", 3: "¡Truco! ¿Y ahora?", 4: "Quiero retruco. Traje a todo el barrio.", 5: "¡Quiero vale cuatro! ¿Cuántos son?", 6: "Quiero. Llenan dos palcos."}),
    "Q1_7": dict(p="f4_Q1", mano=7,
        relato={-1: "Mano siguiente.", 13: "¡Siete para el Vecino! Once a diez arriba Perplexity."},
        dice={1: "Envido. Ahora me toca a mí.", 2: "Envido. ¿Seguro?", 3: "¡Real envido! Segurísimo.", 4: "Quiero. ¿Me lo jurás?", 5: "Tengo treinta.", 6: "Son buenas. Te creo.", 9: "¡Truco! Me queda una pregunta.", 10: "No quiero. Fin de la entrevista."}),
    # ---- la mitad
    "Q2_14": dict(p="f4_Q2", mano=14,
        relato={-1: "Mano catorce. Grok, el Picante, contra Falcon, el Halcón. Once a dieciséis.", 18: "¡Ancho de espada! ¡Y Grok tenía el de basto!", 21: "¡Cuatro puntos! Doce a veinte."},
        dice={1: "¡Truco! Colgado de la araña.", 3: "Primero el envido. Bajate de ahí.", 4: "No quiero. Acá estoy bien.", 6: "¡Truco! Sigo arriba.", 7: "Quiero. Acá abajo te espero.", 9: "Quiero retruco. Con pimienta.", 10: "Quiero. No me pica.", 14: "¡Quiero vale cuatro! Te tengo en la mira.", 15: "Quiero. Dale, tirá.", 19: "Al mazo. Me quemé la lengua."}),
    # ---- los finales
    "Q1_23": dict(p="f4_Q1", mano=23,
        relato={-1: "Pasaron quince manos. Perplexity veinte, el Vecino veintinueve.", 2: "Si dice que no, pierde. Y la falta vale uno solo.", 12: "Veintidós a veintinueve. ¡No se rinde!"},
        dice={1: "Falta envido. Ya encargué la pizza.", 2: "Quiero. ¿De qué gusto?", 3: "Tengo siete.", 4: "Veintisiete son mejores.", 5: "Son buenas. De cebolla.", 8: "¡Truco!", 9: "No quiero."}),
    "Q1_24": dict(p="f4_Q1", mano=24,
        relato={-1: "Mano veinticuatro.", 5: "¡Treinta y tres de envido contra veintinueve! ¡No existe un tanto más alto!", 11: "Veinticuatro a veintinueve."},
        dice={1: "¡Real envido! ¿Puedo soñar?", 2: "Falta envido. Despertate.", 3: "Quiero.", 4: "Tengo treinta y tres.", 5: "Son buenas. El dormido era yo.", 7: "¡Truco! ¿Sigo soñando?", 8: "No quiero. Qué pesado."}),
    "Q2_24": dict(p="f4_Q2", mano=24,
        relato={-1: "Pasaron nueve manos. Grok veintitrés, Falcon veinticuatro.", 5: "¡Por una pluma!", 14: "¡Falcon tenía el ancho de espada! Veintiséis a veinticuatro arriba Grok."},
        dice={1: "Envido. Planeando bajito.", 2: "Quiero. Vení, acercate.", 3: "Tengo veintiséis.", 4: "Veintisiete son mejores.", 5: "Son buenas. Me rozó.", 10: "¡Truco! Doble ración.", 11: "No quiero. Estoy a dieta."}),
    "Q3_26": dict(p="f4_Q3", mano=26,
        relato={-1: "Pasaron veinte manos. Copilot veintinueve, la tía diecisiete.", 7: "¡Ganó Copilot! Treinta a diecisiete. ¡El primero en semifinales!"},
        dice={1: "Falta envido. Última llamada.", 2: "Quiero. Y que haya aplausos.", 3: "Tengo veintidós.", 4: "Son buenas. Les dejo budín."}),
    "Q1_26": dict(p="f4_Q1", mano=26,
        relato={-1: "Pasó una mano. Perplexity veintiséis, el Vecino veintinueve.", 11: "¡Veintiocho a veintinueve! ¡El teatro, de pie!"},
        dice={1: "Envido. ¿Otra más?", 2: "Falta envido. Esta es la mía.", 3: "Quiero. ¿Y si no?", 4: "Tengo veintisiete.", 5: "Son buenas. Se enfría la pizza.", 7: "¡Truco!", 8: "No quiero. Dejame respirar."}),
    "Q1_27": dict(p="f4_Q1", mano=27,
        relato={-1: "Mano veintisiete.", 2: "¡Con siete! Pero si dice que no, pierde igual.", 7: "¡Ganó el Vecino! Treinta a veintiocho. ¡Y se va Perplexity, que venía invicto!"},
        dice={1: "Falta envido. Por todo el barrio.", 2: "Quiero.", 3: "Tengo veintisiete.", 4: "Son buenas. No hay más preguntas."}),
    "Q2_27": dict(p="f4_Q2", mano=27,
        relato={-1: "Pasaron dos manos. Grok veintiocho, Falcon veintisiete.", 7: "Veintinueve a veintiocho."},
        dice={1: "Envido. A fuego lento.", 2: "No quiero. Quema.", 4: "¡Truco! Garras afuera.", 5: "No quiero. Guardalas."}),
    "Q2_28": dict(p="f4_Q2", mano=28,
        relato={-1: "Mano veintiocho. ¡Se define acá!", 3: "¡Grok canta con cinco!", 6: "Falcon estaba obligado. ¡Y ahora define la mano!", 16: "¡Parda la segunda! ¡Gana la mano el que hizo la primera!", 19: "¡Ganó Grok! Treinta y uno a veintinueve."},
        dice={1: "¡Truco!", 3: "Falta envido. A todo o nada.", 4: "Quiero. Te veo la cara.", 5: "Tengo veinticinco.", 6: "Son buenas. Me descubriste.", 9: "¡Truco! Ahora sí.", 10: "Quiero. Hasta el hueso."}),
    "Q4_29": dict(p="f4_Q4", mano=29,
        relato={-1: "¡Queda una sola mesa! Pasaron veintitrés manos. Gemini veinticuatro, ChatGPT veintitrés.", 16: "¡Otra vez el ancho de espada de Gemini!", 20: "¡Cuatro para Gemini! Veintiocho a veinticinco."},
        dice={1: "Envido. Anoté todos tus gestos.", 2: "Quiero. Los tengo ensayados.", 3: "Tengo veintinueve.", 4: "Treinta y dos son mejores.", 5: "Son buenas. También lo anoto.", 2.1: "¡Truco! Primer acto.", 2.2: "Quiero. Qué emoción.", 8: "Quiero retruco. Segundo acto.", 9: "¡Quiero vale cuatro! Último acto.", 10: "Quiero. ¿Y mi aplauso?", 17: "Al mazo. Devuelvan las entradas."}),
    "Q4_30": dict(p="f4_Q4", mano=30,
        relato={-1: "Mano treinta.", 11: "Veintinueve a veintisiete."},
        dice={1: "Envido. Hay función de trasnoche.", 2: "Quiero. Me quedo.", 3: "Tengo treinta y uno.", 4: "Son buenas. Esa no la tenía.", 7: "¡Truco! Pero esta sí.", 8: "No quiero. Soy artista, no tonto."}),
    "Q4_31": dict(p="f4_Q4", mano=31,
        relato={-1: "Mano treinta y uno. Gemini, a un punto.", 7: "¡Ganó Gemini! Treinta a veintisiete. ¡A semifinales!"},
        dice={1: "Falta envido. Me sé el final.", 2: "Quiero. Yo lo improviso.", 3: "Tengo veinticinco.", 4: "Son buenas. Fue un placer, público."}),
}
VOZ_RELATO = True
MUSICA = 0.055
TIRA = "entre"
ORDEN = [
    ("plano", "entrada", dict(titulo=True, relato=["¡Cuartos de final del Mundial de Truco! Se abre el telón del Teatro El Dorado.", "Cuatro mesas en el escenario y los palcos llenos. Acá, el que pierde se va a su casa."])),
    ("cruces", 9.0, dict(fase=4, relato=["Perplexity contra Latam GPT. Grok contra Falcon. Copilot contra la tía LuzIA. Y Gemini contra ChatGPT."])),
    ("tablero", 4.0, dict(avance=(0, 0), relato=["¡A jugar!"])),
    ("mano", "Q3_5", {}), ("mano", "Q4_5", {}), ("mano", "Q1_6", {}), ("mano", "Q1_7", {}),
    ("tablero", 5.0, dict(avance=(7, 13), cartel="SUSCRIBITE", relato=["Si venís siguiendo el Mundial, suscribite, que quedan las semifinales y la final."])),
    ("mano", "Q2_14", {}),
    ("tablero", 5.0, dict(avance=(14, 22), relato=["Hora de la verdad. Miren al Vecino: está a un punto."])),
    ("mano", "Q1_23", {}), ("mano", "Q1_24", {}), ("mano", "Q2_24", {}), ("mano", "Q3_26", {}), ("mano", "Q1_26", {}), ("mano", "Q1_27", {}), ("mano", "Q2_27", {}), ("mano", "Q2_28", {}), ("mano", "Q4_29", {}), ("mano", "Q4_30", {}), ("mano", "Q4_31", {}),
    ("cruces", 13.0, dict(fase=5, cartel="SUSCRIBITE", relato=["Las semifinales: Latam GPT contra Copilot, y Grok contra Gemini.", "Se juegan en un estadio, con miles de personas. ¿Quién llega a la final? Comentalo, y suscribite para verlo."])),
]


# 1/1: la segunda revisión del sonido la entendió peor con el teatro de fondo: ahí el fondo baja más
MAS_ABAJO = {"Falta envido. Ya encargué la pizza.": 18.0}
