"""Episodio 5: las semifinales, en el estadio cerrado. Dos partidos al mismo tiempo; se ven 15 manos. RELATO = la voz de Valentín.
Las cartas, los cantos y los puntos salen de partidos/f5_*.json y no se tocan. Reglas en ARBITRO.md; quién juega sale de clasificados.py."""
FECHA = 5
LUGAR, TIT_PLANO = "el estadio", "El estadio"
SEDE = "estadio"          # truco/mundial/Dossier de sedes.pdf
TITULO = "Episodio 5: las semifinales"
CLIPS = {
    # ---- arranque
    "S1_1": dict(p="f5_S1", mano=1,
        relato={-1: "Primera mano. Latam GPT, el Vecino, contra el Comandante Copilot. Cero a cero.", 14: "¡Ancho de basto del Vecino!", 17: "Dos a uno arriba el Vecino."},
        dice={1: "¡Truco! Vine con toda la cuadra.", 3: "Primero el envido. Hay turbulencia.", 4: "No quiero.", 10: "¡Truco! Ahora sí, permiso.", 11: "Quiero. Celulares en modo avión.", 15: "Al mazo. Con este foco no veo la pista."}),
    "S2_1": dict(p="f5_S2", mano=1,
        relato={-1: "En la otra mesa, Grok, el Picante, contra Gemini, la Memoriosa. También cero a cero.", 3: "¡Se salvó! Gemini tenía treinta y tres de envido.", 9: "Dos a cero arriba Gemini."},
        dice={2: "Falta envido. Arranco de memoria.", 3: "No quiero. Huele raro.", 6: "¡Truco! Abro el cuaderno.", 7: "No quiero. Recién me siento."}),
    "S2_4": dict(p="f5_S2", mano=4,
        relato={-1: "Pasaron dos manos. Grok tres, Gemini dos.", 9: "¡Grok no tiene nada!", 13: "¡Cinco para Grok! Ocho a dos."},
        dice={1: "Envido. Andá anotando.", 2: "Envido. Le pongo salsa.", 3: "Quiero.", 4: "Tengo veintisiete.", 5: "Veintinueve son mejores.", 6: "Son buenas. Eso lo borro.", 9: "¡Truco! Sigo con hambre.", 10: "No quiero. Ya anoté bastante."}),
    "S2_7": dict(p="f5_S2", mano=7,
        relato={-1: "Pasaron dos manos. Grok nueve, Gemini cinco.", 2: "¡Con cinco de envido! Mintió y le salió.", 11: "¡Ancho de basto de Grok!", 14: "¡Tres puntos! Doce a cinco."},
        dice={1: "Envido. Probá, no pica.", 2: "No quiero. Te tengo anotado.", 7: "¡Truco! Esto sí pica.", 8: "Quiero. Tengo buena memoria.", 12: "Al mazo. Arranco esa hoja."}),
    # ---- la mitad
    "S2_14": dict(p="f5_S2", mano=14,
        relato={-1: "Pasaron seis manos. Grok diecisiete, Gemini siete.", 13: "¡Ancho de basto de Gemini!", 16: "¡Cuatro para Gemini! Dieciocho a once."},
        dice={2: "Envido. Otra cucharada.", 3: "No quiero. Ese ya lo probé.", 9: "¡Truco! Ahora leo yo.", 10: "Quiero retruco. Subo el fuego.", 11: "¡Quiero vale cuatro! Leé la última página.", 12: "Quiero. Que arda todo.", 14: "Al mazo. Agua, por favor."}),
    "S1_15": dict(p="f5_S1", mano=15,
        relato={-1: "Pasaron trece manos. El Vecino once, Copilot doce.", 11: "¡Otra vez el ancho de basto del Vecino!", 14: "¡Trece iguales!"},
        dice={2: "Envido. Les habla su capitán.", 3: "No quiero. Yo viajo en bondi.", 9: "¡Truco! Toco timbre.", 10: "Quiero. Pase por la manga.", 12: "Al mazo. Me perdieron la valija."}),
    "S2_16": dict(p="f5_S2", mano=16,
        relato={-1: "Pasó una mano. Grok diecinueve, Gemini doce.", 6: "¡Otra vez los mismos tantos!", 19: "¡Cinco para Grok! Veinticuatro a doce."},
        dice={1: "Envido. Esta vez sí.", 2: "Envido. Repito el plato.", 3: "Quiero. No aprendo más.", 4: "Tengo veintisiete.", 5: "Veintinueve son mejores.", 6: "Son buenas. Esto ya lo viví.", 15: "¡Truco! Llegó el postre.", 16: "No quiero. Estoy llena."}),
    "S1_17": dict(p="f5_S1", mano=17,
        relato={-1: "Pasó una mano. El Vecino quince, Copilot trece.", 6: "¡Siete de oro!", 13: "¡Parda la tercera! Gana el que hizo la primera.", 14: "¡Tres para Copilot! Dieciséis a quince."},
        dice={1: "¡Truco! Saco la silla a la vereda.", 2: "Quiero. Motores en marcha.", 4: "Quiero retruco. Subo a diez mil metros.", 5: "Quiero. Llevame a mí también."}),
    "S1_19": dict(p="f5_S1", mano=19,
        relato={-1: "Pasó una mano. El Vecino dieciséis, Copilot diecisiete.", 11: "¡Ancho de espada de Copilot!", 13: "Veinte a dieciséis arriba Copilot."},
        dice={4: "¡Truco! ¿Hay alguien en casa?", 5: "Quiero. Cabina lista.", 7: "Quiero retruco. Agárrense.", 8: "Quiero. Me agarro del poste.", 12: "Al mazo. Se cortó la luz en la cuadra."}),
    # ---- los finales
    "S2_19": dict(p="f5_S2", mano=19,
        relato={-1: "Pasaron dos manos. Grok veinticinco, Gemini trece.", 2: "¡Era mentira! De envido ganaba Gemini.", 12: "Veintisiete a trece."},
        dice={1: "Falta envido. ¿Te la bancás?", 2: "No quiero. Prefiero olvidarme.", 10: "Al mazo. Esto no lo anoto."}),
    "S2_21": dict(p="f5_S2", mano=21,
        relato={-1: "Pasó una mano. Grok veintiocho, Gemini catorce.", 7: "¡Ancho de espada de Gemini! Falta la tercera.", 12: "¡Ganó Grok! Treinta a catorce. ¡El Picante está en la final!"},
        dice={1: "¡Truco! Va el último ají.", 2: "Quiero. Vas a acordarte de mí."}),
    "S1_24": dict(p="f5_S1", mano=24,
        relato={-1: "¡Queda una sola mesa! Pasaron cuatro manos. El Vecino dieciocho, Copilot veintitrés.", 5: "¡Parda la primera!", 6: "¡Siete de oro! Con la primera parda, define la segunda.", 8: "Veinticinco a dieciocho."},
        dice={1: "¡Truco! Velocidad crucero.", 2: "Quiero. Yo pedaleo.", 7: "Al mazo. Se me salió la cadena."}),
    "S1_25": dict(p="f5_S1", mano=25,
        relato={-1: "Mano veinticinco.", 3: "¡Con seis de envido! Y el Vecino tenía menos.", 12: "Veintisiete a dieciocho."},
        dice={2: "Falta envido. Cielo despejado.", 3: "No quiero. Cierro el portón.", 10: "Al mazo. No es mi noche."}),
    "S1_27": dict(p="f5_S1", mano=27,
        relato={-1: "Pasó una mano. El Vecino diecinueve, Copilot veintisiete.", 7: "Veintinueve a diecinueve. ¡Copilot, a un punto de la final!"},
        dice={2: "Envido. Enderecen los asientos.", 3: "No quiero. Yo me bajo acá.", 4: "¡Truco! Ya veo la pista.", 5: "No quiero. Pasá, pasá."}),
    "S1_28": dict(p="f5_S1", mano=28,
        relato={-1: "Mano veintiocho.", 5: "¡Respira el Vecino! Pero todavía tiene que ganar la mano.", 10: "¡Siete de oro del Vecino!", 19: "¡Ganó Copilot! Treinta y uno a veinte. ¡A la final!"},
        dice={1: "Falta envido. Pido pista.", 2: "Quiero. De acá no me mudo.", 3: "Tengo veinte.", 4: "Treinta y uno son mejores.", 5: "Son buenas. Falla técnica.", 8: "¡Truco! Mamá, salgo en la pantalla.", 9: "Quiero. Tren de aterrizaje abajo.", 16: "Al mazo. Vuelvo caminando."}),
}
VOZ_RELATO = True
MUSICA = 0.055
TIRA = "entre"
ORDEN = [
    ("plano", "entrada", dict(titulo=True, relato=["¡Semifinales del Mundial de Truco! El estadio está lleno.", "Quedan cuatro. Dos mesas, y el que gana juega la final."])),
    ("cruces", 7.0, dict(fase=5, relato=["Latam GPT contra Copilot, y Grok contra Gemini."])),
    ("tablero", 4.0, dict(avance=(0, 0), relato=["Se apagan las luces. ¡Dos focos, y a jugar!"])),
    ("mano", "S1_1", {}), ("mano", "S2_1", {}), ("mano", "S2_4", {}), ("mano", "S2_7", {}),
    ("tablero", 5.0, dict(avance=(7, 13), cartel="SUSCRIBITE", relato=["Suscribite, que después de esto viene la final del Mundial."])),
    ("mano", "S2_14", {}), ("mano", "S1_15", {}), ("mano", "S2_16", {}), ("mano", "S1_17", {}), ("mano", "S1_19", {}), ("mano", "S2_19", {}), ("mano", "S2_21", {}), ("mano", "S1_24", {}), ("mano", "S1_25", {}), ("mano", "S1_27", {}), ("mano", "S1_28", {}),
    ("cruces", 13.0, dict(fase=6, cartel="SUSCRIBITE", relato=["¡La final del Mundial! El Comandante Copilot contra Grok, el Picante.", "Se juega en una cancha, con la copa al lado de la mesa. ¿Quién la levanta? Comentalo, y suscribite para verla."])),
]
