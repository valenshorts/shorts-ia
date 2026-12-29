# Historias de Instagram (salen solas, 29/12)

Cuenta @elporquedetodo.ok. Qué sale y cuándo: `historias.json`. Quién publica: `.github/workflows/historias.yml` (mira cada media hora). `python3 historias.py` muestra la cola.

## Qué deja la API de Meta (documentación leída el 29/12/2026)
- Historias de imagen (JPEG) o video (3 a 60 s, 9:16, hasta 100 MB), con los mismos permisos que ya usan los reels.
- **NO deja stickers:** ni encuesta, ni caja de preguntas, ni link, ni ubicación, ni texto de publicación. Solo mencionar una cuenta.
- Por eso se contestan escribiendo ("contestame CUCA o PANDA"), mandándosela a alguien o con una captura. Nunca dibujar algo que parezca un sticker tocable.

## Hacer una tanda
1. Escena nueva en `demo/papel_nuevo/historias/escenas.js` (copiar una parecida). Bicho nuevo: una línea en `bichos.js`; usa los dibujos de `2d/`. No gasta voz ni créditos.
2. `python3 historias.py hoja <id>` y mirarla. `render.js` avisa solo si un texto se sale de la zona libre (y 255 a 1610) o pisa a otro.
3. `python3 historias.py armar <id>` deja `manual/historias/<id>.mp4`.
4. Agregarla a `historias.json` con número de tanda nuevo y `"aprobada": false`. Si nombra un reel, poner su id en `"necesita"`: no sale hasta que ese reel esté en Instagram.
5. Valentín ve la tanda. **Recién con su sí:** `"aprobada": true` (y `"activa": true` la primera vez).
6. Ensayo sin publicar: workflow "Historias de Instagram", modo `probar`.

## Reglas
- Dos o tres por día, una siempre para contestar o mandar. Dibujo del canal, fondo crema, todo moviéndose, música sola (no hay voz).
- Primer cuadro con el título puesto. Puteadas con asterisco, como en los subtítulos. Datos reales y chequeados.
- No prometer pedidos de videos (son de los suscriptores de TikTok), ni resultados o respuestas que nadie va a dar.
- Si algo no salió en 3 horas, se pierde a propósito. `control.py` avisa por mail. Nunca sale dos veces (`historias_done.json`).
- Apagar todo: `"activa": false`.
