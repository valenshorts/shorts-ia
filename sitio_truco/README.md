# Proyecto Truco · sitio de torneos (prototipo)

Sitio para jugar truco online con copas, con la metodología de trucogame.com. Todo corre en el navegador,
sin servidor: los rivales son bots y lo tuyo se guarda en localStorage.

Abrir: `cd sitio_truco && python3 -m http.server 8765` y entrar a http://localhost:8765

- `motor.js`: truco 1 contra 1 sin flor (envido / real / falta con malas y buenas, truco / retruco / vale cuatro,
  pardas, mazo) + bot con personalidad (cuánto miente, cuánto le gusta el envido).
- `torneos.js`: copas de 8/16/32 (grupos de 4, pasan 2, después semi/cuartos/octavos; premio a campeón y
  subcampeón), Mundial de 64 (16avos … final + 3er puesto), privados con código. Desempate: partido entre ellos
  (si son 2) y diferencia de tantos. Abandono: perdés 0 a 15 lo que te queda y suma al % de abandonos.
- `app.js`: lobby, misiones diarias, bono diario con racha (corta con 300 monedas), salvavidas, ranking semanal y
  global con XP y niveles, tienda (packs, primera compra doble; pago simulado), perfil (avatar 30, apodo 100).
- `audio.js`: Web Audio con volumen por canal (música, efectos, voces), cola de voces, música en loop.
- Voces (`audio/voces/`): El Tano, La Pepa, Don Ramón, El Gringo, la voz del canal y un relator. Se generan con
  el workflow "Voces del truco" (ElevenLabs) desde `demo/truco/sitio_voces/` (manifiesto.json dice qué es cada una).
- Música (`audio/musica/`): milonga sintetizada con `herramientas/musica.py` (sin licencias).
- Efectos (`audio/sfx/`): hechos con earshot.
- Cartas: "Baraja española completa" de Basquetteur, Wikimedia Commons (CC BY-SA 3.0).

Para que sea real falta: servidor con cuentas y partidas en vivo entre personas (WebSocket), reparto de cartas en
el servidor (anti-trampa), pagos con Mercado Pago y revisar lo legal si los premios pasan a ser plata.
