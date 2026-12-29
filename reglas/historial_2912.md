> **Copia entera del CLAUDE.md viejo (29/12). Es historia: si contradice a CLAUDE.md o a otro archivo de reglas/, valen los otros.**

# Boludatos (ex "El Porqué de Todo") — lo único que hay que leer al arrancar

> **Traspaso de Claude Duet (26/12/2026): leer `TRASPASO_DUET.md` (Boludatos), `truco3d/TRASPASO_DUET.md` (Proyecto Truco) o, en la rama `arq-prueba`, `arquitectura3d/TRASPASO_DUET.md` (Antes del ladrillo) antes de seguir. Cuando sus pendientes estén cerrados, borrar esta línea y el archivo.**

Canal de Shorts de curiosidades con puteadas argentinas (YouTube @elxqdetodoyt, IG @elporquedetodo.ok, TikTok @boludatos.ok).
**Terror y truco están cancelados para este canal** (Valentín, 18/12): todo lo de truco va a Proyecto Truco. Los loops, también dados de baja.
Todo lo mecánico lo hace `canal.py` (está en este repo). **Primer comando de cada chat: `python3 canal.py estado`**
(cola de YouTube, id libre, día libre, grilla de TikTok, pedidos, corridas en rojo y notas pendientes).
No leer los docs viejos del proyecto de Claude salvo que haga falta algo puntual: el estado y las reglas viven acá.

## Papel nuevo = estilo fijo (Valentín, 22/12)
- TODOS los videos se están rehaciendo con el estilo de `demo/papel_nuevo/` (piso: el camarón mantis; "siempre mejor"). Receta y
  estado en `demo/papel_nuevo/LEEME.md`. Carpeta con archivo `PAPEL_NUEVO` = ya hecha; `canal.py armar` se niega a pisarla.
- **Música BAJA:** Valentín dijo que estaba "bastante alta" en la mayoría. Queda ~13,5 dB debajo de la voz (`mus` -25,5). No subirla.
- **Alternar temas** según el video (nunca dos seguidos iguales) y reusar siempre la voz pagada (`voz_sola.m4a`).

## Miniaturas: TODOS los Shorts (Valentín, 25/12)
- **ESTILO C, elegido por Valentín el 26/12:** fondo crema, círculo de color, el bicho dibujado a propósito (no un cuadro del video) y UNA
  palabra chica en minúscula (letra Gabarito). Minimalista, nada zarpada. Las viejas (cuadro + dos líneas amarillas) no van más.
- **Cómo se hace:** agregar una línea a `MINI` en `demo/papel_nuevo/2d/minic.js` (`v` = nombre corto del video, `w` = palabra, `c` = color, `f` = la
  función del bicho en (0,0); se mide y centra sola). En el taller (LEEME.md, + `assets/gabarito.woff2` de `mini/`): `node minic.cjs ID` → `fr/minic/ID.jpg`.
  MIRARLA, copiarla a `manual/miniaturas/ID.jpg`, anotar `{"estilo":"C","texto":["palabra"]}` en `miniaturas.json`, commit y push.
  Respaldo sin dibujo: `canal.py miniatura <c> <segundo> "palabra" ""` pone un cuadro del video adentro del círculo. `publicar` se niega si falta.
- La palabra da curiosidad o hace un chiste con el dato y NO repite el título. **Sin puteadas** (YouTube no paga si la miniatura putea).
- YouTube la recibe del workflow «Miniaturas de YouTube» (`miniaturas_yt.py`) cuando termina de procesar el video; registro en
  `mini_yt.json`. Para cambiar una: pisar el jpg y subirlo. Si no hay diseñada, generate.py hace una automática con el título.
- Instagram: `cover_url` en crosspost.py. Si Instagram la rechaza, el video sale igual sin ella.
- **Vale para todos los proyectos** (BASE, truco, ICT MAZT, Antes del ladrillo; Valentín, 25/12). TikTok se sube SIEMPRE desde la compu: la portada va en ese momento.
- **TikTok (probado el 26/12, anda):** la API no acepta imagen; se carga en TikTok Studio al programar, desde el Chrome 462c (cuenta Boludatos).
  Con el video ya cargado: "Editar portada" → input "Cargar portada" con `file_upload` del png → "Guardar" → recién ahí `js e`. La portada
  y el texto de un video YA programado no se pueden editar: habría que volver a subirlo y borrar el viejo.
  `__auto`, `__sched` y `__fin` (localStorage de ese Chrome) solo entendían "dic 2026": arreglados el 26/12, sirven para cualquier mes y año.

## Regla del suscriptor (Valentín, 25/12)
Si el video lo pidió un SUSCRIPTOR, tiene que notarse con cosas distintas que los demás videos no llevan. Versión aprobada por Valentín el 25/12 ("quedó re bien"; 222, arañas),
en `demo/papel_nuevo/2d/sub.js`: marco de hilo dorado que se teje al arrancar + cartelito
"PEDIDO DE SUSCRIPTOR" (`VID.marco`), el suscriptor como personaje en todas las escenas (`salame()`: birrete y medalla de oro, plan Salame),
brillitos (`oro`) y su nombre gigante en dorado con confeti cuando se lo nombra. El nombre se dice corto; nunca hablar de plata.

## Cambios del 23/12 (Valentín aprobó el análisis de la semana 14-20/12)
Números de TikTok Studio, YouTube Studio e Insights: doc `claude/ANALISIS_SEMANAL_14-20_12.md` del proyecto. OJO: el perfil
público de TikTok (vidIQ) esconde videos; el 22/12 no mostraba 7 de esa semana, entre ellos los 3 más vistos. Mirar TikTok Studio.
- **Texto de TikTok sin "hijo de puta"** (ni "El bicho más hijo de puta #N"): arranca con "Este bicho…". La serie con esa frase
  hizo ~10 mil de mediana contra ~70 mil del resto, y medusa y zángano casi no salieron en Para ti. Es una sospecha, no está
  probado (ácaros y avispa hicieron 50 y 44 mil). El insulto sigue en la voz y en el video. `validar` da ERROR si aparece.
- **El fuerte del día va a las 13:00** (prueba de una semana desde el 28/12; antes 19:00): `TT_FUERTE` en canal.py.
- **YouTube: 3 Shorts por día** = 1 bicho + **2 consejos absurdos**. Los consejos van a YouTube **y a Instagram** (24/12, Valentín, a prueba),
  **a TikTok no**: llevan `"solo_youtube": true` en el bloque idea, que hoy significa "no va a TikTok" (`tt plan` los saltea). Son lo más visto en YouTube y de lo menos visto en Instagram.
  **25/12: horarios fijos 09:30, 14:30 y 21:30** (`publish_slots_ar`). Primero sale lo que toca por `"desde"`; si queda un horario
  vacío, `adelantables()` de generate.py lo llena con lo que ya salió en TikTok, sin esperar su `"desde"`. No hace falta tocar fechas.
  **29/12: el orden lo decide `en_orden()`** (generate.py): primero lo más atrasado (cuándo salió en TikTok o su `"desde"`, lo que pase antes), y
  máximo 2 consejos por día. Antes iba por posición en ideas.json y 11 bichos ya publicados en TikTok quedaron sin salir en YouTube.
  **Hasta 5 por día para ponerse al día (Valentín, 29/12):** 12:00 y 19:00 (`extra_slots_ar`) se usan solo si hay 3 o más videos que ya salieron en
  TikTok y en YouTube no (`extra_si_atrasados`). Cuando se empareja, vuelve solo a 3.
  Un video con fecha obligada (ej. fin de año) lleva `"publicar_ar"`. control.py avisa si algo lleva más de 7 días en TikTok y falta en YouTube.
- **Consejo absurdo:** `"formato": "consejo"` en el storyboard y `"descripcion"` en idea (es lo que se lee en YouTube: en 167
  y 168 salió publicada la nota interna del guion). Se dibuja en papel nuevo. Valentín los mira antes de publicar.

## Hacer un video (pedido de Valentín o de un seguidor)
1. `python3 canal.py nuevo "tema" [--pedido Nombre] [--serie] [--estrella]` → arma carpeta, ids, día, censura y playlist.
   `--serie`: "El bicho más hijo de puta #N" (numera solo con `serie_bichos` de config.json). Temas: `ideas_bichos.md`.
2. Completar primero el `storyboard.json` (guion, keywords, sfx, idea) y correr `python3 canal.py guion <c>`:
   si dice RECORTAR, recortar ahí (35-55 s) ANTES de dibujar. Recién después el `film.js`.
   Antes de dibujar: `python3 canal.py dibujos <palabra>` (perro, dog, sea, brain…) para reusar dibujos hechos.
   En el film.js, solo la línea de abajo del titular admite `*resaltado*` (en la de arriba se ven los asteriscos).
2b. **Sonido con earshot (estándar desde los ácaros, 15/12; a Valentín le encantó):** un efecto por escena, fabricado
   para ESA palabra (cachetada, plop, patitas, grillos, lata, pedito…), mono 48 kHz en `demo/manual/<base>/sfx/` y en
   el storyboard `{"tipo": "wav", "archivo": "sfx/x.wav", "escena": N, "palabra": "…", "gain": 0.5}` (el pico cae en la
   palabra solo). `earshot make "…" -o x.wav`; si dice "makes no X", receta (`earshot make --recipe x.json`). Referencia:
   `demo/manual/acaros_1512/storyboard.json`. Después de armar: `earshot measure` del `voz.m4a` (pico ≤ -1 dBTP) y
   chequear que cada efecto quede 6-13 dB sobre la música. El titular con curvas GSAP ya viene prendido en la plantilla
   (`C.film([...], { titular: 'gsap' })`). Antes de gastar una corrida, filmar cuadros en el chat con el motor
   (`/tmp/as`, `node engine/render.js sheet`) y una voz `--fake` para corregir el dibujo.
3. `python3 canal.py todo <c>` (valida, sube, arma, espera, revisa). Mirar `hoja.png` solo si dice MIRAR
   o para chequear una vez el dibujo. Valentín ve el video antes de publicar si es un estilo nuevo.
4. `python3 canal.py publicar <c>` (también marca hecho el pedido). **Desde el 22/12 (Valentín) YouTube sube el video
   COMPLETO, igual que TikTok e Instagram**: el corte quedaba feo y le pareció que anduvo peor. El corto de `corto.py`
   (25-32 s) ya no se hace al publicar; solo vuelve si `config.json` tiene `"yt_corto": true` (no tocarlo sin su OK).
   `canal.py corto <c>` sigue andando a mano, pero no se sube.
5. TikTok: `python3 canal.py tt archivo <c> [DD/MM HH:MM] …`. Desde 04/12 sube el video ORIGINAL en calidad máxima,
   cortado en partes de 3,5 MB (file_upload no acepta más de ~3,8 MB). NUNCA volver a comprimir a 720p: se veía mal.
   Por video: pestaña nueva en tiktokstudio/upload → correr `js a` (crea inputs "parte N") → `find "parte N"` +
   `file_upload` de cada parte → `js c` (pega las partes y carga el video) → portada (paso d) → `js e` (programa) →
   esperar ~10-12 min la revisión y leer `window.__st` hasta "OK … programado". UNA pestaña a la vez y no tocar
   "Programar" a mano (el cartel ofrece "Publicar ahora"). Al final, el `tt marcar …` que imprime.
   Si Valentín lo sube a mano: `python3 canal.py tt manual <c>` (original a outputs + descripción). `tt plan` = huecos.
6. Al terminar el chat: `python3 canal.py nota "…"` para lo pendiente y `python3 canal.py cierre`.

## Fórmula ganadora (08/12, pedido de Valentín: TODOS los videos nuevos así)
TikTok REAL (`stats/tiktok_top.md`, TikTok Studio): cucaracha 1,9 M, panda 1,2 M, calamar de Platense 383 mil, perezoso
146 mil, jirafa 133 mil, ajolote 97 mil. Todos los de +100 mil son BICHOS con un dato extremo/asqueroso, salieron a las
19:00 y el texto de la publicación arranca con "Este bicho/animal…" + el dato, sin nombrarlo. Cuerpo/física/historia: 4-20 mil.
Leer los guiones (`demo/manual/{cucaracha,panda,ornitorrinco}_putead*/storyboard.json`) antes de escribir. Lo que tienen:
- El protagonista es UN bicho/cosa con algo extremo o asqueroso, tratado como un personaje chanta: las puteadas van
  contra él ("la hija de puta más indestructible del planeta", "el muy forro", "hasta el dedo es chanta").
- **EL INSULTO ES EL HOOK (Valentín, 08/12, lo más importante):** los que más vistas tuvieron putean en las PRIMERAS
  palabras: "La cucaracha es la hija de puta más indestructible…", "Este hijo de puta en blanco y negro…" (panda),
  "El perezoso es el hijo de puta más vago…". Si la puteada llega tarde, el video no pega. La primera frase arranca
  con el bicho + insulto (o directo el insulto) y el dato va pegado después. `validar` da ERROR si no hay puteada en
  las primeras 8 palabras. Nada de "hoy te cuento" ni de dato primero y puteada al final de la frase.
- 7-8 frases cortas, un dato por frase, cada una con remate. Humor escatológico/absurdo cuando el dato lo da (caga 40 veces por día).
- Cierre que se da vuelta hacia el espectador ("y esta forra sigue acá, en tu cocina", "vos estás bien, gil").
- El llamado "Escuchame, forro:" es opcional: los tres mejores no lo tienen.

## Lo que pega (análisis del 22/12, Valentín: "suma todo lo que se pueda sumar")
Detalle y números en `stats/analisis_22-12.md`. TikTok del 06/12 al 21/12: estrella de mar 155 mil, pollo Mike 94 mil,
arena del Caribe 51 mil, Bora 47 mil, ácaros 46 mil; los bichos sin "vos" 20-25 mil; curiosidades sin bicho 9-15 mil.
- **El dato toca al espectador en las dos primeras frases:** tu cara, tu playa, tu cocina, tu vieja ("viven en TU cara
  y ahora mismo están cogiendo", "esa arena donde te tirás es caca de pez"). `validar` avisa si en las frases 0-1 no hay
  "tu/vos/te".
- **Cierre contra vos, completo y en una línea:** "tiene menos cerebro que vos, y mirá que es difícil", "a vos no te
  festejan ni el cumpleaños", "hay más acción en tu cara que en tu vida". `validar` da ERROR (ids 219+) si la última frase
  termina cortada ("porque", "…", coma, sin punto) y avisa si no le habla al espectador o pasa ~30 palabras.
- **Ritmo estrella de mar:** al menos 2 remates de 1-3 palabras por video ("Cero.", "Cuarenta.", "Dieciocho.") y ninguna
  frase de más de 20 palabras en las tres primeras escenas. `validar` avisa.
- **Prioridad de temas: sexo, caca o mito roto**, dichos sin vueltas (cogen en tu cara, la arena es caca, el pito de 42 cm,
  las tripas por el culo, el jugo de tomate no sirve, Nemo es mentira). En `ideas_bichos.md` van marcados con 🔥.
  Curiosidades sin bicho (cuerpo, espacio, historia) solo si hay un bicho o el espectador en el centro.
- **Formato "bicho famoso" (1 de cada 5):** un caso real con nombre propio, como Mike el pollo: año, lugar, qué hizo,
  gira/fama, final absurdo, y el cierre contra vos. Lista en `ideas_bichos.md` (sección Bichos famosos).
- **Nunca dos videos a la misma hora en TikTok** (pato y bagre salieron juntos el 19/12 19:00: 8-9 mil en TikTok contra
  180 mil y 66 mil del mismo video en Instagram). `tt archivo` y `tt marcar` frenan si el horario ya está anotado
  (`--forzar` solo si se borró el otro en TikTok Studio). Antes de programar, mirar también TikTok Studio: el registro
  puede no tener todo.
- **Respuestas a comentarios con video:** solo cuando el tema es fuerte (bicho o nicho argentino: Bora 47 mil, calamar de
  Platense 383 mil; agujero negro 9 mil y mate 11 mil no). Respuestas en texto: borrador primero, Valentín las ve antes.
- **Señal temprana = compartidos:** compartidos cada 100 vistas (zángano 9, estrella de mar 5, pato 3,8). Si pasa 3 en el
  primer día, candidato a parte 2. `resumen.py` lo muestra.
- **TikTok en el resumen de los lunes:** mientras falten los permisos de la API, el resumen lee `stats/tiktok_publico.json`
  (perfil público; se actualiza con vidIQ `vidiq_tiktok_profile_videos`, 5 créditos por página de 10, o desde TikTok Studio).
- La duración (38-49 s) y el texto de la publicación no explican qué pega: la estrella de mar salió con el texto
  "estrella_de_mar" y es la más vista del mes.

## Mejoras del 08/12 (Valentín: "hacelas todas"; detalle en claude/PROPUESTAS_08-12.md del proyecto)
- ~~YouTube = corto~~ (del 10/12 al 22/12). **Dado de baja el 22/12 por Valentín**: en YouTube van completos, como en
  las demás plataformas ("suena mucho más natural, si no está todo cortado y queda feo").
- **Insulto también EN PANTALLA desde el primer segundo:** el titular de la escena 0 putea (censura con `#`: "Este hijo
  de p#ta / *vive sin cabeza*"; el `*` sigue siendo la palabra amarilla). `validar` da ERROR si no.
- **Cierre: remate gracioso y punto** (Valentín 15/12: el loop NO lo convenció). Nada de empalmar con el arranque ni
  "y mientras tanto…": la última frase es el chiste que se da vuelta hacia el espectador, y ahí termina.
- **`tiktok` termina en pregunta** (mejor si pide un bicho: "¿Qué bicho querés que putee? 👇"). `validar` avisa si no.
- **Títulos de YouTube sin "(pedido de X)"** (generate.py los saca solo). El nombre va en el video de TikTok.
- **Las 13:00 son para el fuerte del día (desde el 23/12; antes 19:00):** storyboard `"estrella": true` (lo pone `--serie`/`--estrella`) y `tt plan`
  los manda primero a esa franja. Pruebas y temas flojos: 19:00 y 21:30.
- **Partes 2** de cualquiera que pase **100 mil** en TikTok o en Instagram (bajado de 300 mil el 22/12, Valentín):
  mismo personaje, datos nuevos, arranque tipo "¿Te acordás de la hija de puta sin cabeza? Hay más." Ya califican
  (22/12): estrella de mar (155 mil TT), pollo Mike (94 mil TT, casi), pato zambullidor (180 mil IG). `resumen.py` las lista.
- **Guiño local** en 1 de cada 4 (el calamar de Platense hizo 383 mil).
- **Instagram** sube el video COMPLETO del repo con el texto `tiktok` (el panda hizo 43.600 vistas en IG).
- **Cola de Instagram = `cola_ig.py`** (24/12): entra todo lo que ya salió en YouTube **o en TikTok** (según `tt marcar`), lo que pase
  primero; no depende del ritmo de YouTube. Hasta 5 por día, 10:00 a 01:00 AR, 2 h y media entre dos. `python3 cola_ig.py` la muestra.
  **Hora exacta** (25/12): `"publicar_ar": "2026-12-25 20:00"` en ideas.json. YouTube queda programado e Instagram lo lanza solo
  `instagram_hora.yml` (espera prendido en GitHub). Nunca usar un chat ni un recordatorio de Claude para publicar.
  Quedan afuera `largo`, los que están en pausa y `no_publicar`. No volver a escribir esa lógica en otro archivo.

## Mejoras del 09/12
- **Recopilado largo** (`canal.py recopilado`): "Los 10 bichos más hijos de puta", #10→#1 con placas animadas, sin voz
  nueva, a la cola de YouTube sin #shorts (`largo: true`). Uno por mes, con los que más anduvieron (TOP en recopilado.py).
- **Serie:** playlist propia "El bicho más hijo de puta" (sola con `--serie`), y el texto de TikTok y el comentario
  dicen que el próximo número lo eligen los subs (beneficio "Elegís el tema" de Forro de Oro).
- **Portadas** (`canal.py portada <c>`): cuadro del gancho + "#N" enorme si es de la serie. Van en el paquete semanal.
- **Paquete semanal de TikTok** (`canal.py tt semana [N]`): video original + portada + semana.txt con descripción y
  horario (los "estrella" a las 13:00). Valentín programa todo de una sentada; después `tt marcar`.
- **Corte de YouTube con datos reales:** `retencion.py` (workflow "Retención por escena", los lunes) cruza la curva de
  retención de YouTube con las escenas → `stats/escenas.json` y `stats/retencion.md` (qué rasgo espanta: sin puteada,
  escena larga, número, pregunta…). `corto.py` usa ese modelo cuando hay 40+ escenas; si no, cuenta puteadas.
- **Prueba de ganchos** (`canal.py gancho <c> "arranque nuevo"`): copia con otra primera frase; al publicarla, su video
  (completo, en `manual/yt_gancho/<id>.mp4`) reemplaza el de YouTube y TikTok/IG siguen con el original. Gasta la voz ENTERA (la voz se genera de una para que
  suene natural): usar de a una, con OK de Valentín.
- **Saldo de ElevenLabs** en `canal.py estado` (workflow "Saldo de ElevenLabs", todos los días → stats/eleven.json).
- **Ranking de pedidos** en `canal.py estado`: qué bichos piden más en los comentarios.
- **Canal aparte de truco:** todo en `truco3d/CANAL.md` (cola propia en truco3d/canal/, workflows "Conectar canal de
  truco" y "Canal de truco (subida diaria)"). No toca Boludatos.

## Videos de truco 3D (para Proyecto Truco: en Boludatos NO se publican más)
Todo en `truco3d/` (leer `truco3d/README.md`): un comando hace voces + render Blender + montaje
(`python3 truco3d/hacer.py truco3d/guiones/<base>.json todo`). Ya salieron 175 y 176. Lo próximo: la final con el
"montaje v3" (menos cosas en pantalla, zona segura). Las cartas son CC BY-SA 3.0: crédito siempre (campo `credito`).

## Reglas de contenido
- Arranca fuerte: dato + puteada al protagonista (ver fórmula). El llamado zarpado ("Escuchame, forro:") es opcional, variando.
- Puteadas casi en cada frase, re picantes y variadas (la concha de la lora, la puta madre, forro de mierda, sorete,
  cabeza de termo, gil de goma, papafrita, zapallo, mamerto, pelandrún, chanta…). No repetir nabo/tarado/otario.
- Datos reales y verificados, de todos los temas. Rioplatense con voseo. El "random" de tautologías (135) quedó rechazado.
- Formato "consejo absurdo" (08/12, referencia de Valentín: @don_limpio_fit, 120 mil likes, 18 s, 3D): aprobado; desde el 23/12, 2 por día solo en YouTube.
  1) Problema surrealista dicho como si fuera normal ("Si tu aspiradora está paseando a tu vecino con correa…"),
  2) "la mayoría de la gente hace" otra pavada, 3) "Esto es un error." mirando a cámara, 4) 3 pasos de lógica de sueño
  con total autoridad (meter a Drácula en una valija, cosquillas a una momia hasta que te da una pileta, pedirle
  casamiento a un semáforo a caballo), 5) cierre circular (ahora la aspiradora te pasea a vos también).
  Voz seria de documental, subtítulos palabra por palabra, música de comedia, 15-25 s, un plano por frase. Sin datos.
  Primero un prototipo para que Valentín lo vea antes de publicar.
- Pedidos de seguidores: nombrarlo en el video (al final o "el pelotudo de X me pidió…").
- 35-55 s. Cierre autoburlón sin silencio (`tail` 0.3). `idea.tiktok`: descripción graciosa, argentina, con remate.
- Calidad: render final CRF 16 slow (1080x1920, ~6-10 Mbps). No bajarla para ahorrar espacio.
- Visual: motor animation-studio (dibujo papel), Montserrat, todo se mueve siempre (`qa.txt` vacío), sin texto
  cortado, subtítulos sin tapar dibujos. Nada de carita en la esquina ni Remotion/Revideo/Manim.
- **NUNCA texto que se salga de su caja** (orden de Valentín, 08/12, pasó en 167): globos de diálogo y carteles SOLO con
  `C.globo(ctx,t,t0,txt,x,y,{col,size})` / `C.cartel(ctx,t,t0,txt,x,y,{col,size})` (miden el texto y agrandan la caja).
  `validar` tira ERROR si un film.js arma su propio globo/cartel. Igual, mirar en la hoja que ningún texto toque el borde.
- **NUNCA textos que se pisan** (Valentín, 09/12, pasó en el cierre de panda2: VAGO/MEÓN/CARÍSIMO en una fila).
  Palabras sueltas: apiladas (una debajo de otra) o una por vez, nunca varias en la misma fila. Un texto grande
  reemplaza al cartelito que estaba en ese lugar (no se suman). Ningún texto encima de la cara del bicho.
  Contadores con unidad en plural ("6 VECES"): texto fijo con pop, no `C.count` (muestra "1 VECES").
  **El motor ya lo impide solo** (09/12, `C.lugar` en demo/plugin/_base/canal.js): cada C.text / C.pill / C.globo /
  C.cartel anota su caja y, si va a pisar a otro texto del mismo cuadro o se sale de la pantalla, se corre solo al
  primer lugar libre entre el titular y los subtítulos (y se queda ahí, sin saltar). Los adornos de 1 letra o < 40 px
  no se acomodan; para excluir uno a propósito: `{ libre: false }`. Lo que el motor NO sabe es dónde está la cara del
  bicho: eso sigue siendo cosa del film.js. `revisar` igual deja `denso_<c>.png` (1,5 cuadros por segundo).

## Voz de ElevenLabs: nunca pagarla dos veces (Valentín 15/12)
- El workflow guarda `voz.m4a` + `voz_sola.m4a` + `timeline.json` en el repo APENAS se genera la voz (commit "Voz: …"),
  antes de filmar: si la corrida se corta o se cancela, la próxima la reusa.
- `canal.py subir` sube SIEMPRE los cambios del motor (render.py, _base/, canal.py, workflows…) junto con el video:
  nunca lanzar `armar` con cambios del motor sin subir (la corrida usaría el código viejo).
- Cada video tiene su propia fila en GitHub (concurrency por carpeta): otro chat armando otro video ya no cancela el tuyo.
- Para cambiar sonido/música/efectos sin voz nueva: remezclar desde `voz_sola.m4a`. Para cortar el final, recortar la
  voz y el timeline (como se hizo con los ácaros), no regenerarla.

## Prohibido
- Tocar secretos/tokens; hacer videos con IA de Hugging Face (bajar de ahí los modelos de ESCUCHA de earshot sí está
  permitido: Valentín 15/12); "Publicar ahora" en TikTok; borrar contenido sin que lo pida;
  publicar videos congelados; arrancar tandas sin que las pida; publicar 135, 136 ni 140 (exclusivo de suscriptores).

## Cómo hablarle
Rioplatense, directo, con humor. Pasos listos para copiar y pegar. Un solo archivo para mostrar videos.

## Workflows: bajar solo lo que se usa (22/12)
El repo pesa ~10 GB y un `checkout` entero tarda 9-10 min. Todo workflow que no necesite los videos lleva `sparse-checkout`
(copiar el de `stats.yml`); el que los necesite, `timeout-minutes` de 40 o más. Lo que se corta por tiempo figura como
«cancelled», no como «failure», y puede perder lo que estaba guardando (por ejemplo, el token de TikTok o de Instagram).

## Trucos que siguen valiendo
- `gh workflow run` no anda: canal.py usa la API REST. Un workflow recién pusheado da 404 unos segundos.
- `publicar` sobre una carpeta con `video.mp4` viejo copia el viejo: si cambió el guion, `armar` primero
  (y base nueva para que se rehaga la voz).
- TikTok: pestañas de fondo miden 0 (clics no andan, JS sí); `__auto` necesita 12-15 s después de cargar el video;
  cancelar: `window.__fin=()=>{}`; borrar programado: `window.__delOld('texto')` en tiktokstudio/content.
- `ctx.arc` con radios que pueden dar negativo: `Math.max(0, …)`.

## Herramientas nuevas (15/12, Valentín las sumó a su Claude)
Skills `earshot`, `gsap` y `hyperframes` (si no aparecen en la lista de skills del chat, están en
github.com/Leonxlnx/earshot, greensock/gsap-skills y heygen-com/hyperframes).
- **earshot** (sonido): ya hay sfx en `generate.py` (`make_sfx`: whooshes/pops en los cortes). Usar earshot para
  ESCUCHAR y medir el audio final antes de publicar (sync con los cortes, volumen, clics) y para fabricar el efecto que
  falte (`earshot make "…"`, `earshot sfx` / `earshot kit`, sin red ni modelos). Instalar: `pip install --break-system-packages
  "earshot @ git+https://github.com/Leonxlnx/earshot"`. Openverse (efectos con licencia libre) anda en GitHub Actions
  y en la compu; en la nube de Claude suele estar bloqueado. Efectos `by`: crédito en la descripción.
- **Escucha automática** (15/12): `canal.py escuchar <c>` lanza el workflow `escuchar.yml` (GitHub sí llega a
  huggingface.co) y deja `demo/plugin/<c>/escucha.md`: qué suena en cada efecto, si cae sobre su palabra, volumen y
  puntaje general. `canal.py todo` la corre sola al final. Leerla antes de publicar; si un efecto suena a otra cosa o
  queda tapado, cambiarlo. En el chat también anda si Valentín habilitó huggingface.co y download.pytorch.org
  (Configuración → Capacidades de claude.ai): `pip install "earshot[listen] @ git+…"` + torch CPU.
- **gsap**: ya integrado al motor del canal (titular `{ titular: 'gsap' }`, en la plantilla de `nuevo`).
- **hyperframes**: para pruebas y formatos nuevos (ej. "consejo absurdo", terror 3D). El motor del canal SIGUE
  siendo animation-studio: no cambiar el motor de los videos sin el OK de Valentín.
- **rea-video** (skill): desarma un video de referencia toma por toma (qué es filmado/IA/código, textos, sonido, ritmo)
  y arma el plan para replicarlo. Usarla cuando Valentín pase un video para copiar el estilo (ej. el truco estilo
  Fiorino de la nota del 09/12). Aprender la técnica, no copiar imágenes ni música ajenas.
- (15/12) Ya probado con los ácaros (197) y aprobado por Valentín: earshot + titular GSAP son el estándar de todos los videos nuevos.
