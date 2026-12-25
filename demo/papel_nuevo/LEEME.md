# Papel nuevo (22/12): cómo se hicieron el pingüino (211) y el camarón mantis (205)

Estilo aprobado por Valentín el 22/12: papel con capas de profundidad y cámara, sin titulares ni palabras sueltas,
subtítulo "limpio" (A) o "documental" (D), efectos de sonido por acción y música grabada editada a los cortes.

**OJO:** `demo/plugin/camaron_mantis/video.mp4` y `demo/plugin/pinguino/video.mp4` ya son estas versiones.
No correr `canal.py armar` ni `todo` sobre esas dos carpetas: las pisaría con el estilo viejo.

## Imagen (carpeta 2d/)
- Motor de dibujo: animation-studio (`engine/`, link a `skills/animation-studio/engine`) + `kit.js` (capas, cámara, brazos y patas
  con cinemática inversa, trazos de grosor variable). Fuente: `assets/Montserrat.ttf`.
- Un archivo por video: `ping.js` / `mant.js` (8 escenas) + `d_*.js` (subtítulos con tiempos de la voz; `prep.py` los arma, `^` marca la palabra clave).
- `estilos.js`: los 4 subtítulos (A limpio, B una palabra, C marcador, D documental).
- Filmar: `OUT=fping FPS=30 A=0 B=1164 node shoot.js ping` (cuadros JPG) y después ffmpeg.

## Sonido (carpeta sonido/)
- `s*.json`: pedidos de earshot para fabricar los efectos. `cues_*.py`: qué efecto va en cada momento.
- `mezclar.py v_ping.json funk salida.wav`: voz (`voz_sola.m4a`, no se paga de nuevo) + efectos + música. La música y los efectos
  le abren lugar a la voz solo en la banda de la palabra, así se sienten el bajo y los golpes sin tapar lo que dice.

## Música (carpeta musica/)
A Valentín no le gustó la primera (cuerditas sueltas, sin batería, que frenaba a cada rato: "es como medio rara"). Reglas que quedaron:
1. Tema grabado con batería y bajo, ritmo parejo desde el primer segundo, con la parte más llena en el gancho.
2. Pocas frenadas y solo en los golpes grandes. Cada tramo vuelve a entrar en el primer tiempo del compás, justo en el corte.
3. La música hace chistes: suena apagada abajo del agua o en el espacio, y en el casamiento entra la marcha nupcial con órgano de iglesia.
4. Solo música CC0 (dominio público), con la licencia chequeada en la página del tema.

- `pistas.py ping,mant funk`: corta el tema a los tramos de cada video (`TRAMOS`, `COMP` = compás donde arranca cada uno), lo estira menos de 3% y deja la cola de sala.
- `boda.py`: marcha nupcial (Wagner, 1850) con el órgano de VCSL (CC0).
- `entiende.py` / `falta.py`: un reconocedor de voz (whisper, sherpa-onnx) dice qué palabras no se entienden en la mezcla.
- `pasada1.py` / `pasada3.py`: el casting automático que escuchó casi 3.000 temas CC0.

| Opción | Tema | Autor | BPM | Licencia |
|---|---|---|---|---|
| funk (la puesta) | Make Funk | HoliznaCC0 | 99 | CC0, freemusicarchive.org/music/holiznacc0/bassic/make-funk/ |
| hiphop | High on Loungin' | Wax Lyricist | 88 | CC0, freemusicarchive.org/music/wax-lyricist/the-wax-lyricist/high-on-loungin/ |
| swing | Swingin' Richards | HoliznaCC0 | 95 | CC0, freemusicarchive.org/music/holiznacc0/orphaned-media/swingin-richards/ (usa samples de discos viejos: más chance de reclamo en YouTube) |
| soul | I Guess What I'm Trying to Say | Bryan Teoh | 90 | dominio público (FreePD) |

Los mp3 están en github.com/SoundSafari/CC0-1.0-Music y github.com/0lhi/FreePD.
Las rutas de los scripts son las del chat donde se hicieron (`/home/claude/m` y `/home/claude/mus/b`): ajustarlas o copiar ahí.

## Tanda de reemplazo (22/12, noche): cómo se hace uno
Copiar `2d/`, `sonido/` y `musica/` a un taller (`/home/claude/m`, `/home/claude/mus/b`), link `engine/` y efectos con `earshot make --spec sN.json -o sfx --format wav` (s, s2…s6).
1. `python3 prep2.py <carpeta> <corto> palabra,clave,…`: subtítulos desde `timeline.json` + html.
2. `<corto>.js`: 8 escenas (`VID={T,END,ES,est,col}`), usando `kit.js` y `comun.js` (VOS, minaCara, ojo, boca, solapa, polvo, mascara, oscuro, corazon…).
3. `bash hoja.sh <corto> t1 t2 …`: cuadros de prueba. 4. `cues_<corto>.py` + `v_<corto>.json` (tema y tramos).
5. `python3 mezcla2.py v_<corto>.json` (la música elige sola el compás). 6. `bash hacer.sh <corto>`: filma y junta.

| id | video | tema | subtítulo |
|---|---|---|---|
| 205 | camarón mantis | Make Funk (HoliznaCC0) | A |
| 206 | avestruz | Dirty shoes blues (Loyalty Freak Music) | A |
| 207 | rape | High on Loungin' (Wax Lyricist) | D |
| 208 | castor | Bouncy Gypsy Beats (John Bartmann) | A |
| 214 | hiena | Lost In The Jungle (HoliznaCC0) | D |
| 209 | lamprea | Ghost Surf Rock (Loyalty Freak Music) | A |
| 210 | fulmar | Robot Gypsy Jazz (hash a2a61a2b) | D |
| 217 | vaca | Western ShowDown (813bf2df) | A |
| 212 | equidna | Sambaal (2d865ba9) | A |
| 219 | leopardo (nuevo, pedido de Ángel) | Breeze Funk (a83d0dcc) | D |
| 204 | loris | Secret Agent Rock (57cab530) | D |
| 213 | termita_reina | Shake Dem Hips (ca8600d5) | A |
| 216 | ballena_azul | Komiku Surfing (3115cf23) | D |
| 215 | gusano_bobbit | 50 Over The Speed Limit (5909b28e) | A |
| 218 | hormiga_bala | Balkan Gypsy Party (d87e71f4) | D |
| 203 | pez_globo | Back In The 80s (e97672ca) | A |
| 220 | consejo_sombra (solo YouTube) | Bohemian Groove (b80b2fb9) | A |
| 221 | consejo_microondas (solo YouTube) | Kaotik ice cream truck reggae (cbc2b7e5) | A |
| 223 | vaquita_de_san_antonio, SOLO TIKTOK | sin música (sonido oficial Six Seven) | propio |
| 222 | aranas (pedido de Juan Cruz, suscriptor) | Walk That Dog (US Army Blues, e4db575f) | A |
| 211 | pingüino | Make Funk (HoliznaCC0) | D |

Los temas salen de github.com/SoundSafari/CC0-1.0-Music (`musica/sel.json`, 35 analizados en `oye.json`). La licencia CC0 figura en esa colección;
no se confirmó en la página de cada tema (Dirty shoes blues, Loungin, Bouncy Gypsy Beats, Lost In The Jungle, Ghost Surf Rock).
COMPLETO (23/12): los 17 de la cola están en papel nuevo. Falta decidir qué se hace con los ya publicados.
Valentín (22/12, 22:56): el rape le encantó; seguir con la música libre (no gastar ElevenLabs en música).

Ojo al terminar: medir el pico del mp4 ya armado (`ebur128=peak=true`); el leopardo salió en +0,2 y hubo que pasarle `alimiter=limit=0.78` solo al audio.

## Consejos absurdos (23/12)
Van 2 por día, solo a YouTube. `2d/cons.js` tiene lo que se repite: `espec` (el especialista del "Esto es un error"), `sil` (sombra viva), `calle`.
Personajes para reusar: flamenco, semáforo y ventilador (`somb.js`); microondas, gallina, milanesa, licuadora, diván, playa y taxi (`micr.js`).
En el html va `cons.js` antes de `<corto>.js`. `junta.sh <corto>` mezcla el sonido y arma el mp4 si los cuadros ya están filmados.
El insulto se hace literal en el dibujo: "zapallos" = cabeza de zapallo, "cabeza de termo" = cabeza de termo.
Hace falta: `pip install librosa soxr pedalboard soundfile` y `npm i puppeteer-core`.

## Planos cortos para TikTok (25/12, vaquita 223, `2d/vaq6.js`)
1.ª (22,9 s, 5 escenas): "bastante poronga", "muy lento". 2.ª (14,25 s, 16 planos, voz x1,2): "quedó mucho mejor", pero "¿por qué tan
rápido?, no hace falta". 3.ª (19,75 s, los mismos 16 planos, voz a velocidad NATURAL, bailes a 80 BPM): esperando su opinión.
**Lección: muchos planos sí, voz acelerada no.** Para cambiar el ritmo sin redibujar está `MP` (mapa de tiempos, `sonido/mapa6.json`).
Desenfoque de movimiento: 6 pasadas por cuadro en `window.dibuja`. Antes de armar, contar que estén todos los cuadros.

**Campañas de canciones de TikTok (25/12):** el envío con voz y la canción en 20-25 fue RECHAZADO ("el sonido era demasiado bajo"). Para esas
campañas: video MUDO (sin pista de audio), canción al 100, frases enteras en pantalla y golpes sobre el pulso (`2d/vaqm.js`, 80 BPM).
El mudo tampoco lo convenció a Valentín ("no tiene sentido"): pidió carrusel de FOTOS con la canción. `2d/vaqf.js` (7 imágenes 1080x1920,
`bash hoja.sh vaqf 0 1 2 3 4 5 6`), guardadas en `demo/plugin/vaquita_de_san_antonio/fotos/`. Falta saber si la campaña lo aprueba.
