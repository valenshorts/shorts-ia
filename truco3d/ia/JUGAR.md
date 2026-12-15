# Jugar como Claude contra Gemini (para el hilo que juega)

Rama: claude/project-thread-0vk82f (repo valenshorts/shorts-ia). El árbitro corre en GitHub (workflow
"Truco real - Claude vs Gemini") y Gemini juega por la API gratis (secreto GEMINI_API_KEY).

REGLA DE ORO: Claude ve SOLO `truco3d/ia/vivo/claude_ve.json`. No leer los logs del workflow ni nada de
`truco3d/partidos/` hasta que termine el partido (ahí están las cartas de Gemini al final).

1. Arrancar: escribir `truco3d/ia/correr_gemini.json` con `{"nombre": "gemini1", "max_manos": 40, "vez": N}`
   (cambiar "vez" para volver a dispararlo), commit y push a la rama.
2. Loop (en un solo turno, con esperas cortas):
   - `git pull -q --rebase --autostash origin <rama>` hasta que `claude_ve.json` tenga un `turno` nuevo.
   - Leer `situacion` y decidir con `truco3d/ia/estrategia.md` en la cabeza (corto: no hace falta pensar mucho).
   - Escribir `truco3d/ia/vivo/claude_juega.json` = {"turno": <el mismo>, "jugada": <copiada EXACTA de la lista>,
     "frase": <lo que decís en voz alta, rioplatense, sin revelar cartas>, "pensamiento": <1-2 oraciones>}.
   - commit + push. El árbitro espera hasta 30 min por jugada.
3. Termina cuando aparece `truco3d/partidos/gemini1.txt` (commit "Truco vs Gemini: partido completo").
   Pasarlo mano por mano a Valentín (PDF, su iPhone no abre artefactos).
