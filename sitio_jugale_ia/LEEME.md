# Jugale a la IA (versión pública)

En línea: https://proyectotruco.vercel.app/ · Vercel publica la carpeta `sitio_jugale_ia/` de la rama `web-proyectotruco`.
La rama `web-pruebas` es para probar (no publica: ver vercel.json) y corre `.github/workflows/probar_juego.yml`.
Volver atrás: en Vercel, Deployments, elegir la anterior y "Promote to Production"; o `git revert` en la rama.
Versión anterior a la tanda del 26/12: commit `0f80a28`.

Límite de Vercel (plan gratis): unas 100 publicaciones por día, contando las de todas las ramas. Desde el 26/12 las ramas que
salen de main no crean ninguna (sitio_jugale_ia/vercel.json en main). Si el commit dice "Deployment rate limited", la versión
anterior sigue andando y hay que volver a subir más tarde.

## Archivos
- `ia.js`: lo propio de esta versión (tapa, desafío del día, manos de los videos, partido guardado, cartel final,
  compartir, ayuda, logros). Prende `window.MODO_IA` y carga antes de app.js.
- `rivales.js`: los ocho personajes, su forma de jugar y las chicanas (nunca dicen un canto ni cuentan sus cartas).
- `manos.js`: jugadas reales de los videos. Lo arma un script a partir de los partidos del repo.
- `motor.js`: reglas y cabeza de la máquina de a dos. `mesa4.js`: de a cuatro y de a seis. `juego.css`: estilos nuevos.
- `app.js`, `torneos.js`, `pagos.js`, `red.js`: compartidos con el sitio grande; acá no se ven monedas, copas ni tienda.

## Reglas que dio Valentín para el juego
Sin su voz, sin mate, sin festejos de hinchada, sin logos reales. No generar voces ni música sin preguntarle. Cantos a velocidad
normal y sin signos de exclamación. "Son buenas" automático. Todos los botones de respuesta juntos: Quiero primero, No quiero
al final. Al último 4 no se le canta truco. "El envido está primero" solo si todavía no tiraste.

## Pendiente de él
- Contador de visitas: prender Analytics en Vercel y poner `CONTAR_VISITAS = true` en ia.js.
- Online contra gente: crear su Firebase y pegar la configuración en online-config.js.

Lista de espera: formulario de Google (ver ia.js). Cartas: "Baraja española completa" de Basquetteur, Wikimedia Commons (CC BY-SA 3.0).
## La copa y la primera mano (27/12)
- `copa.js`: torneo de ocho (vos y siete personajes; uno queda afuera por sorteo). El cuadro vive en `E.copaIA`; los partidos de los demás los juegan de verdad dos máquinas entre ellas. Rutas `#/copa` y `#/mesa/copa`.
- `leccion.js`: diez pasos escritos (no usa el motor). Ruta `#/leccion`; el paso queda en `E.leccionPaso`.
- Lo que queda a medio jugar se guarda por separado: `truco_partida` (suelto), `truco_diario` (desafío del día) y `truco_copa`.
