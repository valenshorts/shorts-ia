# Traspaso de Claude Duet a este proyecto: Proyecto Truco (26/12/2026, 22:30)

Valentín se quedó sin créditos en Duet y pidió seguir desde acá. Armado con lo que quedó en el repo, las tareas programadas y los documentos.
Los chats de Duet no se pudieron leer: si falta un detalle, preguntarle. Si él dice otra cosa, vale lo que diga él.
Canal: `truco3d/CANAL.md`. Reglas de juego, guion y render: skills `truco-juego`, `truco-guion`, `truco-render` y `truco-lugares`.

## Espera una decisión de Valentín
1. **Siete shorts de Opus 5.6 vs Sonnet 5.6** (31/12 al 2/1). Textos y fechas en `truco3d/duo/cola_sonnet1.py`, rama `truco-1v1-sonnet-opus`;
   videos en la rama `render-1v1-shorts`. Es una propuesta: no pasan a `truco3d/canal/cola.json` sin su OK.
   La mano 1 quedó afuera: Sonnet le canta retruco al último 4, y eso está prohibido.
2. **Marca del canal:** bocetos v3, cuatro ideas distintas, en `truco3d/canal/marca/v3_bocetos/`. La v2 en 3D está en `truco3d/canal/marca/v2/`.
   Las dos en la rama `claude/project-thread-6buo4t`. No hay registro de cuál eligió: preguntarle antes de cambiar la foto o el banner.

## Estado
- **Canal:** el partido completo SONNET1 ya está en YouTube (vA_6DXIq_6M). Los shorts del partido de a 6 están programados hasta el 30/12 20:30.
- **Juego:** https://proyectotruco.vercel.app/ sale de la rama `web-proyectotruco`. Lo último subido son la copa y la primera mano guiada.
  Leer `sitio_jugale_ia/LEEME.md` de esa rama. Probar primero en `web-pruebas`.

## Le toca a él
- Contador de visitas: prender Analytics en Vercel; después, `CONTAR_VISITAS = true` en `ia.js`.
- Jugar online contra gente: crear su Firebase; después, la configuración va en `online-config.js`.
