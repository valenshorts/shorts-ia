# Papel nuevo (22/12): cómo se hicieron el pingüino (211) y el camarón mantis (205)

Estilo aprobado por Valentín el 22/12: papel con capas de profundidad y cámara, sin titulares ni palabras sueltas,
subtítulo "documental" (D) en todos desde el 29/12 (antes también "limpio", A), efectos de sonido por acción y música grabada editada a los cortes.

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
| 224 | chinche (chin) | tema 57cab530 | tanda 25/12 |
| 225 | bonobo (bono) | tema 2d865ba9 | tanda 25/12 |
| 226 | zorro_gris (zorr) | tema 170fd4e9 | tanda 25/12 |
| 227 | conejo (cone) | tema ca8600d5 | tanda 25/12 |
| 228 | oso_wojtek (wojt) | tema 0290fe38 | tanda 25/12 |
| 229 | tigre (tigr) | tema d8b110b4 | tanda 25/12 |
| 230 | elefante (elef) | tema 59e9467f | tanda 25/12 |
| 231 | lobo_marino (lobo) | tema 3115cf23 | tanda 25/12 |
| 232 | toro (toro) | tema 813bf2df | tanda 25/12 |
| 233 | chancho (chan) | tema a83d0dcc | tanda 25/12 |
| 234 | pulpo_paul (paul) | tema a2a61a2b | tanda 25/12 |
| 235 | balano (bala) | tema 858efd34 | tanda 25/12 |
| 236 | consejo_papa_noel (noel), YouTube e Instagram | tema 82cbf487 | tanda 25/12 |
| 237 | consejo_perro (perr), YouTube e Instagram | tema e4db575f | tanda 25/12 |
| 238 | consejo_pan_dulce (pand), YouTube e Instagram | tema 7020953e | tanda 25/12 |
| 239 | consejo_cama (cama), YouTube e Instagram | tema aac366cb | tanda 25/12 |
| 240 | consejo_medias (medi), YouTube e Instagram | tema 5909b28e | tanda 25/12 |
| 241 | consejo_suegra (sueg), YouTube e Instagram | tema cbc2b7e5 | tanda 25/12 |
| 242 | consejo_gps (gps), YouTube e Instagram | tema 107c8120 | tanda 25/12 |
| 243 | consejo_gimnasio (gimn), YouTube e Instagram | tema e97672ca | tanda 25/12 |
| 244 | consejo_espejo (esp2; la primera versión es espe), YouTube | tema e4db575f | versión rápida 29/12 |
| 245 | consejo_2026 (anio), YouTube e Instagram | tema d87e71f4 | tanda 25/12 |
| 246 | mosca_nueva (mosc), clásico rehecho | Make Funk (59e9467f) | A |
| 247 | cucaracha_nueva (cuc2), clásico rehecho | Secret Agent Rock (57cab530) | A |
| 248 | panda_nuevo (pand2), clásico rehecho | Robot Gypsy Jazz (a2a61a2b) | A |
| 249 | calamar_nuevo (cala), clásico rehecho, en cola | Pirates libertaires (Komiku) (858efd34) | A |
| 250 | pez_payaso_nuevo (paya), clásico rehecho, en cola | Sambaal (Malaventura) (2d865ba9) | A |
| 251 | anguila_nueva (angu), clásico rehecho, en cola | High on Loungin' (Wax Lyricist) (53597ace) | A |
| 252 | escarabajo_nuevo (esca), clásico rehecho, en cola | Western ShowDown (HoliznaCC0) (813bf2df) | A |
| 253 | estrella_nueva (estr), clásico rehecho, en cola | Surfing (Komiku) (3115cf23) | A |
| 254 | pato_nuevo (pato), clásico rehecho, en cola | Balkan Gypsy Party (John Bartmann) (d87e71f4) | A |
| 255 | zangano_nuevo (zang), clásico rehecho, en cola | Breeze Funk (Malaventura) (a83d0dcc) | A |
| 256 | perezoso_nuevo (pere), clásico rehecho, en cola | Lost In The Jungle (HoliznaCC0) (d8b110b4) | A |
| 257 | jirafa_nueva (jira), clásico rehecho, en cola | Bouncy Gypsy Beats (John Bartmann) (170fd4e9) | A |
| 258 | moscardon_nuevo (ura), clásico rehecho, en cola | Shake Dem Hips (Irockus) (ca8600d5) | A |
| 259 | pepino_nuevo (pepi), clásico rehecho, en cola | Back In The 80s (HoliznaCC0) (e97672ca) | A |
| 260 | pez_gota_nuevo (gota), clásico rehecho, en cola | Bohemian Groove (HoliznaCC0) (b80b2fb9) | A |
| 261 | pollo_mike_nuevo (poll), clásico rehecho, en cola | Dirty shoes blues (Loyalty Freak Music) (aac366cb) | A |
| 211 | pingüino | Make Funk (HoliznaCC0) | D |

Los temas salen de github.com/SoundSafari/CC0-1.0-Music (`musica/sel.json`, 35 analizados en `oye.json`). La licencia CC0 figura en esa colección;
no se confirmó en la página de cada tema (Dirty shoes blues, Loungin, Bouncy Gypsy Beats, Lost In The Jungle, Ghost Surf Rock).
COMPLETO (23/12): los 17 de la cola están en papel nuevo. Falta decidir qué se hace con los ya publicados.
Valentín (22/12, 22:56): el rape le encantó; seguir con la música libre (no gastar ElevenLabs en música).

Ojo al terminar: medir el pico del mp4 ya armado (`ebur128=peak=true`); el leopardo salió en +0,2 y hubo que pasarle `alimiter=limit=0.78` solo al audio.

## Consejos absurdos (23/12)
**Desde el 29/12 van en versión rápida: `reglas/consejos.md` y `2d/absu.js`.** Lo de abajo sirve para reusar piezas.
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

## Tanda del 25/12 (224-245)
Orden: `prep3.py <corto>` (tiempos, subtítulos y html) → `filmar.sh` → `armar_v.py` + `mezcla2.py v_<corto>.json` → `junta2.sh`. `tanda.js` y `cons2.js` tienen lo que se repite.
**Acentos de la voz (26/12, Valentín):** en la chinche "aguanta" sonaba "aguantá". El reconocedor de voz NO lo detecta: hay que mirar el tono de cada sílaba.
Si la sílaba tónica queda grave y pareja y el tono salta en la última, suena aguda. Evitar en el guion verbos que cambian de sentido con el acento
(aguanta/aguantá, banca sin "te", levanta/levantá) al principio de una frase. Para cambiar una sola frase: carpeta temporal con esas líneas y el workflow "Voz sola".

## Clásicos rehechos (26/12, Valentín: "resubí a todos los que les fue bien, sin gastar voces")
Criterio: 100 mil vistas o más en TikTok o en Instagram. Son videos NUEVOS (id y carpeta propios, base `<carpeta>_2612`); los viejos no se borran.
En cola de YouTube/Instagram: 246 mosca (28/12), 247 cucaracha (29/12), 248 panda (30/12), 249 calamar (7/1), 250 pez payaso (8/1), 251 anguila (9/1). OK de Valentín 26/12.
TikTok de esos seis: cuando avise que prendió la compu (mosca 28/12 19:00, cucaracha 1/1 19:00, panda 2/1 19:00, calamar 2/1 13:00, pez payaso 3/1 13:00, anguila 4/1 13:00).
**Los 13 clásicos están hechos.** 29/12: Valentín aprobó 252 a 261; en cola de YouTube/Instagram del 5/1 al 14/1 (uno por día, en el orden de la propuesta) con miniatura C. FALTA programarlos en TikTok (preguntarle antes qué Chrome usar): 252 escarabajo, 253 estrella, 254 pato, 255 zángano, 256 perezoso, 257 jirafa, 258 moscardón (ura), 259 pepino, 260 pez gota, 261 pollo Mike.
Propuesta (TikTok 13:00, uno por día; YouTube/IG): escarabajo 5/1 y 10/1, estrella 6/1 y 11/1, perezoso 7/1 y 12/1, zángano 8/1 y 13/1, ura 9/1 y 14/1, jirafa 10/1 y 15/1, pez gota 11/1 y 16/1, pepino 12/1 y 17/1, pato 13/1 y 18/1 (lejos del pato viejo del 27/12), pollo Mike 14/1 y 19/1. TikTok deja programar hasta 10 días para adelante.
Para encolar: copiar demo/plugin/<c>/video.mp4 a manual/<id>.mp4 y agregar la idea del storyboard a ideas.json con "id" y "desde" (como el commit 80801ce).
Dibujos nuevos para reusar: jirz.js (jirafa, vértebra, corazón, perro verde), uraz.js (moscardón, larva, mosquito, piel en corte, Sudamérica, valija, panceta), pepz.js (pepino, pez perla, pez grande, faroles, billetes), gotz.js (pez gota, pez normal, urna, submarino, red), polz.js (pollo sin cabeza, cabeza suelta, granjero, gotero, jeringa, micro).
La mosca y la estrella de mar NUNCA salieron en YouTube ni en Instagram.
1. Taller: copiar `2d/`, `sonido/` a /home/claude/m; `musica/` a /home/claude/mus/b; bajar temas a /home/claude/mus/t (sel.json); efectos con earshot s.json … s7.json (s7 = los que faltaban).
2. `voz/<corto>.mez.m4a` = voz.m4a vieja (o `.sola.m4a` si ya hay voz_sola) y `voz/<corto>.json` = timeline. `python3 sep.py <corto>` saca la música vieja
   con UVR-MDX-NET-Voc_FT.onnx (releases de k2-fsa/sherpa-onnx, etiqueta source-separation-models): cero ElevenLabs, ~1 min por video. En segundo plano se corta: correrlo adelante.
3. `python3 prep4.py <corto> "claves" [segundo_de_corte]` (corta saludos personales o finales en loop: el pez payaso termina en "porque").
4. `<corto>.js` con las piezas de `clas.js` (mosca `mos`, sánguche `sang`, mantel `mesa`) y de `pand2.js` (`pan`, `bosque`, `sorete`, `mano`, `bebe`); `hoja.sh` para mirar.
5. `cues_<corto>.py`, `python3 armar4.py <corto> <tema> '[[palabra,escena,corrimiento,escena_que_vuelve,corr],…]'`, `mezcla2.py`, `filmar.sh`, `junta2.sh`.
**Sin Chrome ni earshot (26/12, probado en 3 videos):** `shoot_nc.js` filma con Skia (`npm i @napi-rs/canvas` en /home/claude/nc), igual que Chrome y en ~35 s; `banco.py` arma 141 efectos con los wav de `demo/manual/*/sfx`
y síntesis; `sep_ort.py` separa la voz con onnxruntime. Al html hay que agregarle `<script src="mar4.js">` antes del corto. Dibujos nuevos para reusar: `mar4.js` (calamar, tiburón, celu, chori, copa, transeúnte), `paya.js`, `angu.js`.
`mezcla2.py` baja solo los efectos que tapan una palabra; `tapa.py` lo mide, `acento.py` revisa acentos por tono, `medir.sh` da volumen y pico (pico máximo -1).
Cierre: agregar el video a `clas_datos.py`, `python3 guardar.py <corto>` (repo sin encolar + miniatura + copia para Valentín) y `previa4.py` (varios en un solo archivo).
