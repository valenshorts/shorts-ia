# Jugale a la IA (primera versión pública, BORRADOR 22/12)

Copia de `sitio_truco_en_linea/` con `ia.js` (carga antes de app.js y prende `window.MODO_IA`):
portada propia, solo dos rivales (El Nuevo y El Veterano, caras sacadas del video opus1), partidos a 15/30 con o sin
flor, sin monedas, copas, tienda ni perfil. El que juega es el cerebro del sitio (motor.js) con la personalidad de cada
personaje, NO el modelo de IA en vivo: los textos lo dicen así.

Pendiente antes de publicar (decide Valentín): nombre del juego y dirección; voces propias de los dos personajes (hoy
usan las de El Tano y Don Ramón: Valentín dijo que quedan esas, 22/12).
Nombre: Proyecto Truco. Falta el OK para publicarlo y la dirección.

Lista de espera: CONECTADA (22/12) al Formulario de Google de Valentín (valenwohlfeiler): ver ia.js. Con null no guarda nada:
`window.LISTA_ESPERA = { url: 'https://docs.google.com/forms/d/e/<ID>/formResponse', campo: 'entry.<número>' };`
Cartas: "Baraja española completa" de Basquetteur, Wikimedia Commons (CC BY-SA 3.0).

## Publicación (23/12)
- En línea: https://proyectotruco.vercel.app/ (Vercel, equipo proyecto-truco, proyecto proyectotruco).
- Vercel publica desde la rama liviana `web-proyectotruco` (solo esta carpeta), no desde main: cada cambio al juego
  hay que llevarlo también a esa rama.
