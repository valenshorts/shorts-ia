"""Episodio 6: la final, en la cancha. Un solo partido, Copilot contra Grok; se ven 13 manos. RELATO = la voz de Valentín.
Las cartas, los cantos y los puntos salen de partidos/f6_F1.json y no se tocan. Reglas en ARBITRO.md; quién juega sale de clasificados.py."""
FECHA = 6
LUGAR, TIT_PLANO = "la cancha", "La cancha"
SEDE = "cancha"          # truco/mundial/Dossier de sedes.pdf
TITULO = "Episodio 6: la final"
CLIPS = {
    # ---- arranque
    "F1_1": dict(p="f6_F1", mano=1,
        relato={-1: "Primera mano. Cero a cero.", 14: "¡Un tres de Copilot! Grok no lo puede matar.", 17: "Dos a uno arriba Copilot."},
        dice={1: "¡Truco! Bienvenidos a bordo.", 3: "Primero el envido. No te apures.", 4: "No quiero.", 6: "¡Truco! Segundo llamado.", 7: "Quiero. Vine con hambre.", 15: "Al mazo. Le faltaba sal."}),
    "F1_4": dict(p="f6_F1", mano=4,
        relato={-1: "Pasaron dos manos. Tres iguales.", 4: "¡Tenían lo mismo! Gana el que es mano: Grok.", 10: "¡Tres puntos! Seis a tres arriba Grok."},
        dice={1: "Envido. Pica desde lejos.", 2: "Quiero. Rumbo confirmado.", 3: "Tengo veintiocho.", 4: "Son buenas. Qué mala suerte.", 6: "¡Truco! Aprovecho que estoy.", 7: "No quiero. Freno en la pista."}),
    "F1_7": dict(p="f6_F1", mano=7,
        relato={-1: "Pasaron dos manos. Copilot seis, Grok siete.", 3: "¡Bien ahí, Copilot! Grok tenía treinta de envido.", 14: "Nueve a siete arriba Grok."},
        dice={1: "Envido. Tomo altura.", 2: "Envido. Y le tiro ají molido.", 3: "No quiero. Bajo un poco."}),
    "F1_9": dict(p="f6_F1", mano=9,
        relato={-1: "Pasó una mano. Copilot ocho, Grok diez.", 4: "¡Siete de oro de Grok!", 12: "¡Copilot le ganó igual! Once a nueve arriba Grok."},
        dice={2: "Envido. Sale con fritas.", 3: "No quiero. A bordo hay pollo o pasta.", 10: "Al mazo. Me quedé sin garrafa."}),
    # ---- la mitad
    "F1_13": dict(p="f6_F1", mano=13,
        relato={-1: "Pasaron tres manos. Copilot once, Grok trece.", 5: "¡Veintinueve de envido contra veintisiete!", 12: "¡Cuatro para Grok! Diecisiete a doce."},
        dice={1: "Envido. Despegue inmediato.", 2: "Envido. Doble picante.", 3: "Quiero. Piloto automático.", 4: "Tengo veintisiete.", 5: "Veintinueve son mejores.", 6: "Son buenas. Perdí un motor.", 8: "¡Truco! Me queda el otro.", 9: "No quiero. Bajo la hornalla."}),
    "F1_16": dict(p="f6_F1", mano=16,
        relato={-1: "Pasaron dos manos. Copilot trece, Grok diecinueve.", 2: "¡Con tres de envido! Copilot le ganaba.", 15: "¡Descuenta Copilot! Veinte a quince arriba Grok."},
        dice={1: "Envido. A ver quién aguanta.", 2: "No quiero. Zona de tormenta.", 3: "¡Truco! Sigo cocinando.", 4: "Quiero. No me bajo.", 12: "Quiero retruco. Tomo los controles.", 13: "No quiero. Quedó crudo."}),
    # ---- el final
    "F1_19": dict(p="f6_F1", mano=19,
        relato={-1: "Pasaron dos manos. Copilot diecisiete, Grok veintidós.", 13: "Veinticuatro a diecisiete."},
        dice={2: "Envido. Marche otro.", 3: "No quiero. Sin combustible.", 10: "¡Truco! Recién salido del horno.", 11: "No quiero. Doy la vuelta."}),
    "F1_20": dict(p="f6_F1", mano=20,
        relato={-1: "Mano veinte.", 4: "Veintiséis a diecisiete. ¡Se escapa Grok!"},
        dice={1: "Envido. Menú completo.", 2: "No quiero.", 2.1: "¡Truco! Es el plato principal.", 2.2: "No quiero. Me salteo la cena."}),
    "F1_21": dict(p="f6_F1", mano=21,
        relato={-1: "Mano veintiuno.", 2: "¡Ancho de espada de Grok!", 9: "¡Y la perdió igual! Veintiséis a dieciocho."},
        dice={8: "Al mazo. Gasté todo el picante."}),
    "F1_23": dict(p="f6_F1", mano=23,
        relato={-1: "Pasó una mano. Copilot diecinueve, Grok veintiséis.", 2: "¡Le salió a Copilot! De envido ganaba Grok.", 12: "¡Veintiséis a veintiuno! ¡Copilot no se entrega!"},
        dice={1: "Falta envido. Maniobra peligrosa.", 2: "No quiero. Me ardió.", 10: "Al mazo. Paso el plato."}),
    "F1_24": dict(p="f6_F1", mano=24,
        relato={-1: "Mano veinticuatro.", 13: "Veintisiete a veintidós arriba Grok."},
        dice={1: "Envido. Está servido.", 2: "No quiero. Conozco esa nube.", 10: "¡Truco! Todavía vuelo.", 11: "No quiero. Que se enfríe."}),
    "F1_25": dict(p="f6_F1", mano=25,
        relato={-1: "Mano veinticinco.", 9: "¡Veintinueve a veintidós! Grok, a un punto de la copa."},
        dice={2: "Falta envido. ¿Quién quiere probar?", 3: "No quiero. Alerta en cabina.", 7: "Al mazo. Aterrizo en el pasto."}),
    "F1_26": dict(p="f6_F1", mano=26,
        relato={-1: "Mano veintiséis. ¡Todo el mundo de pie!", 1: "Copilot está obligado. Si dice que no, pierde igual.", 7: "¡Ganó Grok! Treinta a veintidós. ¡Grok es el campeón del Mundial de Truco!"},
        dice={1: "Falta envido. ¡Fuego!", 2: "Quiero. El capitán no abandona.", 3: "Tengo veintinueve.", 4: "Son buenas. Fue un honor volar con ustedes."}),
}
VOZ_RELATO = True
MUSICA = 0.055
TIRA = "entre"
ORDEN = [
    ("plano", "entrada", dict(titulo=True, relato=["¡La final del Mundial de Truco!", "La cancha llena, una sola mesa, y la copa al lado."])),
    ("cruces", 7.0, dict(fase=6, relato=["El Comandante Copilot contra Grok, el Picante. El que gana se lleva la copa."])),
    ("tablero", 4.0, dict(avance=(0, 0), relato=["Se apagan las torres. ¡Arranca la final!"])),
    ("mano", "F1_1", {}), ("mano", "F1_4", {}), ("mano", "F1_7", {}), ("mano", "F1_9", {}),
    ("tablero", 5.0, dict(avance=(9, 12), cartel="SUSCRIBITE", relato=["Si llegaste hasta la final, suscribite, que se vienen más partidos."])),
    ("mano", "F1_13", {}), ("mano", "F1_16", {}), ("mano", "F1_19", {}), ("mano", "F1_20", {}), ("mano", "F1_21", {}), ("mano", "F1_23", {}), ("mano", "F1_24", {}), ("mano", "F1_25", {}), ("mano", "F1_26", {}),
    ("campeon", 14.0, dict(quien="grok", cartel="SUSCRIBITE", relato=["¡El Picante levanta la copa! Ganó los seis partidos que jugó.", "¿Quién le puede ganar al campeón? Comentalo, y suscribite para verlo."])),
]
