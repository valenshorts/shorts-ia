# Proyecto Truco · sitio de torneos (prototipo)

Prototipo del sitio para jugar truco online con torneos (idea de Valentín, 15/12). Todo corre en el navegador,
sin servidor: los rivales son bots y lo tuyo se guarda en localStorage.

Abrir: `cd sitio_truco && python3 -m http.server 8765` y entrar a http://localhost:8765

- `motor.js`: truco 1 contra 1 sin flor (envido / real / falta, truco / retruco / vale cuatro, pardas, mazo) + bot.
- `torneos.js`: Mundial (64, 16 grupos de 4 → 16avos, octavos, cuartos, semi, final y 3er puesto), copas de
  eliminación directa (4 a 64), grupos+llaves desde 16, privados con código de 6 letras. Pozo = 90% de las
  entradas (50/25/15/10).
- `app.js`: lobby, torneos, mesa, tienda de monedas (compra simulada), perfil.
- Cartas: "Baraja española completa" de Basquetteur, Wikimedia Commons (CC BY-SA 3.0).

Para que sea real falta: servidor con cuentas y partidas en vivo entre personas (WebSocket), anti-trampa (las
cartas las reparte el servidor), pagos con Mercado Pago y revisar lo legal si los premios pasan a ser plata.
