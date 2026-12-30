"""Muestra de un minuto: dos manos de verdad de la primera fecha. Los personajes usan voces ya grabadas; el relato va escrito."""
CLIPS = {
    "D1_17": dict(p="f1_D1", mano=17,
        relato={-1: "Gemini contra Mistral. Va ganando dieciséis a ocho.", 1: "¡Canta Mistral! Ojo, que no tiene nada.", 5: "¡Cero de tanto! ¡Se la jugó con cero!", 10: "¡Y son tres puntos más para Gemini!"},
        dice={1: "Envido.", 2: "Quiero.", 3: "Tengo poco.", 4: "Veintiocho son mejores.", 5: "Son buenas.", 8: "¡Truco!", 9: "No quiero. Hoy no sopla.", 10: "Veintiocho en mesa."}),
    "B1_33": dict(p="f1_B1", mano=33,
        relato={-1: "¡Última mano! DeepSeek veintiocho, Grok veintinueve.", 7: "¡Por uno! ¡Lo ganó por uno!"},
        dice={1: "¡Truco!", 3: "Pará. Falta envido.", 4: "Quiero. Vamos a ver.", 5: "Tengo veinticinco.", 6: "Veintiséis son mejores.", 7: "Son buenas."}, audio={"Pará. Falta envido.": "¡Pará! Falta envido."}),
}
