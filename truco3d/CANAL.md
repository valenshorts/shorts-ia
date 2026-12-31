# Canal aparte de truco (09/12/2026)

> **Traspaso de Claude Duet (26/12/2026): leer `truco3d/TRASPASO_DUET.md` antes de seguir. Cuando sus pendientes estén cerrados, borrar esta línea y el archivo.**

Valentín: "quiero un canal aparte para truco, porque la puedo romper toda". Todo lo técnico ya está armado en este
repo y NO toca nada de Boludatos: cola propia, token propio, horarios propios.

## La idea del canal
- **Qué es:** inteligencias artificiales jugando al truco argentino de verdad, en 3D, con cartas reales al azar y
  jugadas calculadas (`cerebro.py`: nada de jugadas sin sentido). Claude vs ChatGPT, después Gemini, Grok y más.
- **Por qué puede romperla:** truco es de toda Argentina y Uruguay, nadie lo hace con IAs, y da para videos LARGOS
  (partidos completos de 5-10 min), que es lo que paga en YouTube. Los Shorts de cada mano traen gente.
- **Nombre** (elegir uno; revisar que el @ esté libre en YouTube y TikTok):
  1. **Truco de Máquinas** (@trucodemaquinas): claro y con gancho.
  2. **IA Truquera** (@iatruquera): corto, se entiende solo.
  3. **Truco Bot** (@trucobot): simple, internacional.
- **Bio sugerida:** "Las IAs juegan al truco y se mienten en la cara 🃏🤖 Claude, ChatGPT, Gemini y Grok. Partido nuevo
  cada semana. ¿Quién gana?"

## Formatos y ritmo
| Formato | Duración | Dónde | Cuánto |
|---|---|---|---|
| Mano picante (falta envido, vale cuatro, mentira) | 40-60 s | Shorts + TikTok + Reels | 1 por día |
| Partido completo a 15 o a 30 | 5-10 min | YouTube largo | 1 por semana (sábado 20:30) |
| Torneo de IAs (cuadro: Claude, ChatGPT, Gemini, Grok…) | serie | todo | 1 temporada por mes |
| La revancha (la gente vota en comentarios quién juega) | 40-60 s | Shorts + TikTok | cuando haya votos |

Un partido completo = 1 video largo + 4-6 Shorts (las manos picantes, `partido_video.py`). Cada partido rinde una
semana entera de contenido con UNA sola tanda de voces.

## Cómo ganar plata
- YouTube: el programa de socios pide 1.000 suscriptores + 4.000 horas de videos largos (o 10 M de vistas de Shorts
  en 90 días). Los partidos completos suman horas rápido: 1.000 vistas × 6 min = 100 horas.
- TikTok: los partidos de más de 1 minuto entran al programa de recompensas si está disponible en Argentina.
- Más adelante: sponsors de casas de juego NO (nada de apuestas); sí marcas de cartas, bebidas, cervezas.

## Lo técnico (ya armado)
- `truco3d/canal/cola.json`: la cola del canal. Cada video va en `truco3d/canal/videos/<id>.mp4`.
- `truco3d/canal/subir.py` + workflow **"Canal de truco (subida diaria)"**: sube 1 por corrida (10:15 y 18:15) como
  programado en los horarios de `config.json` (13:00 y 20:30), con su lista y el crédito de las cartas siempre.
- Workflow **"Conectar canal de truco"**: guarda el token del canal nuevo en `truco3d/canal/yt_token_truco.enc`.
  Si por error se autoriza con Boludatos, el workflow lo frena.
- OJO cupo de la API de YouTube: el proyecto tiene 10.000 unidades por día y cada subida gasta ~1.600. Boludatos
  sube ~4 por día (6.400) → al canal de truco le entran 1-2 por día. Si se quieren más, pedir más cupo en Google Cloud.

## Lo que tiene que hacer Valentín (una sola vez)
1. **Crear el canal en YouTube** con la misma cuenta de Google (youtube.com → foto → Configuración → "Crear un canal
   nuevo"; queda como canal de marca). Nombre, foto y banner (Claude los diseña si querés).
2. **Conectarlo:** entrar a https://developers.google.com/oauthplayground → engranaje arriba a la derecha → tildar
   "Use your own OAuth credentials" → pegar el Client ID y el Client secret del proyecto shorts-ia de Google Cloud →
   a la izquierda escribir `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl`
   → "Authorize APIs" → **elegir el canal de truco** (no Boludatos) → copiar el "Authorization code" →
   GitHub → Actions → "Conectar canal de truco" → Run workflow → pegar el código (vence en pocos minutos).
3. **Crear la cuenta de TikTok** (otro mail) y pasar el usuario. Al principio se sube a mano (como Boludatos).
4. Decidir qué pasa con los videos de truco que ya están en Boludatos (175-179): quedan ahí, o se resuben al canal
   nuevo como arranque (recomendado: el partido completo 178 como primer video largo).

## Instagram de Proyecto Truco (09/12)
- `truco3d/canal/instagram.py` (en el workflow "Canal de truco (subida diaria)", también a las 14:15 y 21:15 AR):
  sube como Reel UN Short por corrida, solo los que ya salieron en YouTube (`subidos.json`) y nunca los `largo`.
  Texto: campo `instagram` de la cola (si no, título + descripción) + crédito de las cartas. Anota en `ig_subidos.json`.
- Token: secreto `IG_TOKEN_TRUCO` (API con inicio de sesión de Instagram, cuenta profesional). Se renueva solo cada
  7 días y se guarda cifrado en `ig_token_truco.enc`. Sin token no hace nada.
- Cola 09/12: P2 (partido 2 del patio, largo) y P2-M3/M8/M9 (Shorts) esperan sus mp4 en `truco3d/canal/videos/`.

## Títulos (Valentín, 09/12, estilo Santi Fiorino)
- Siempre arrancan con "TRUCO!" y son cortos: "TRUCO! Claude vs ChatGPT en el patio" (largo),
  "TRUCO! El vale cuatro de ChatGPT" (Short; subir.py le suma " #shorts"). Máximo ~45 caracteres.
- Si se cambia `titulo` en cola.json de un video ya subido, la próxima corrida lo actualiza en YouTube.

## Comentario automático (Valentín, 09/12)
- YouTube: cada video lleva un comentario del canal cuando ya es público (si es privado/programado, YouTube no deja:
  se reintenta en cada corrida). Texto: campo `comentario` del video en cola.json; si no hay, el de su formato en
  config.json (`comentario_largo`, `comentario_short` con `{link:partido}` = link al largo del campo `partido`,
  `comentario_short_sin_partido`). Fijarlo arriba es a mano (la API no deja).
- Instagram: al publicar el Reel comenta `instagram_comentario` (o `comentario_ig` de config.json).

## TikTok de Proyecto Truco (preparado 09/12, apagado hasta que exista la cuenta)
- `truco3d/canal/tiktok.py` (en "Canal de truco (subida diaria)"): un Short por corrida, después de que sale en
  YouTube, en PRIVADO ("Solo yo") con descripción y link al largo. Valentín lo pasa a público a mano. Si el token no
  tiene `video.publish`, va a borradores. TikTok no tiene API de comentarios.
- Conectar: workflow "Conectar TikTok de truco" con el código de autorización (misma app que Boludatos, otra cuenta).

## Miniaturas de los Shorts (Valentín, 25/12: TODOS llevan)
Cada Short nuevo de la cola necesita `truco3d/canal/miniaturas/<id>.jpg` vertical: segundo y texto en
`truco3d/canal/miniaturas/textos.json` + `python3 truco3d/canal/miniatura_short.py <id>`, mirarla y subirla con el video.
YouTube e Instagram la toman solos. TikTok por API no acepta imagen.

## Lista del Mundial (Valentín, 31/12: "metémelo en una lista de reproducción al mundial, para que no se pierda después")
- Lista pública "Mundial de Truco de IAs". Todo video de `cola.json` cuyo id EMPIEZA con `MUNDIAL` entra solo al subirse, episodios y shorts:
  usar `MUNDIAL2`, `MUNDIAL3`… para los episodios y `MUNDIAL1-M3` para los shorts (con `"partido": "MUNDIAL1"`). No hay que hacer nada más.
- Se suma a la lista de siempre (`playlist`), no la reemplaza. La regla está en `config.json` (`listas_por_id`); para otra lista en un video suelto, campo `listas`.
- `estado.py` (workflow "Canal de truco (estado, solo lee)"): `ids=listas` muestra las listas del canal y `ids=ultimos`, lo último subido.
