# Guion: qué escribir y cómo

Leer antes de escribir un guion, junto con **`reglas/receta.md`** (corta, se actualiza sola cada lunes con lo que explotó). Lo mecánico lo revisa
`canal.py guion <c>`, que además le pone puntaje contra los virales y dice qué le falta. **Con menos puntos que la mediana de los virales, reescribir antes de dibujar.**
Si la receta contradice algo de acá, mirar cuántos guiones la respaldan: "dudoso" no alcanza para cambiar una regla.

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
- **Señal temprana = compartidos:** compartidos cada 100 vistas (zángano 9, estrella de mar 5, pato 3,8). Si pasa 3 en el
  primer día, candidato a parte 2. `resumen.py` lo muestra.
- La duración (38-49 s) y el texto de la publicación no explican qué pega: la estrella de mar salió con el texto
  "estrella_de_mar" y es la más vista del mes.

## Reglas de contenido
- Arranca fuerte: dato + puteada al protagonista (ver fórmula). El llamado zarpado ("Escuchame, forro:") es opcional, variando.
- Puteadas casi en cada frase, re picantes y variadas (la concha de la lora, la puta madre, forro de mierda, sorete,
  cabeza de termo, gil de goma, papafrita, zapallo, mamerto, pelandrún, chanta…). No repetir nabo/tarado/otario.
- Datos reales y verificados, de todos los temas. Rioplatense con voseo. El "random" de tautologías (135) quedó rechazado.
- Formato "consejo absurdo" (08/12, referencia de Valentín: @don_limpio_fit, 120 mil likes, 18 s, 3D): aprobado; desde el 23/12, 2 por día, solo en YouTube (29/12).
  1) Problema surrealista dicho como si fuera normal ("Si tu aspiradora está paseando a tu vecino con correa…"),
  2) "la mayoría de la gente hace" otra pavada, 3) "Esto es un error." mirando a cámara, 4) 3 pasos de lógica de sueño
  con total autoridad (meter a Drácula en una valija, cosquillas a una momia hasta que te da una pileta, pedirle
  casamiento a un semáforo a caballo), 5) cierre circular (ahora la aspiradora te pasea a vos también).
  Voz seria de documental, subtítulos palabra por palabra, música de comedia, 15-25 s, un plano por frase. Sin datos.
  Primero un prototipo para que Valentín lo vea antes de publicar.
- Pedidos de seguidores: nombrarlo en el video (al final o "el pelotudo de X me pidió…").
- 35-55 s. Cierre autoburlón sin silencio (`tail` 0.3). `idea.tiktok`: descripción graciosa, argentina, con remate.


## Cierre, titular y series
- **Cierre: remate gracioso contra el espectador y punto.** Nada de loop (Valentín, 15/12).
- **Partes 2** de lo que pase 100 mil en TikTok o Instagram: mismo personaje, datos nuevos ("¿Te acordás de…? Hay más."). `resumen.py` las lista.
- **Guiño local** en 1 de cada 4 (el calamar de Platense hizo 383 mil).
- Títulos de YouTube sin "(pedido de X)". Un seguidor que parece chico se nombra sin insultarlo.
- En los consejos absurdos: `"formato": "consejo"` en el storyboard y `"descripcion"` en idea (es lo que se lee en YouTube). Valentín los mira antes de publicar.
- Papel nuevo: sin titulares ni palabras sueltas arriba; la puteada del primer segundo va en la voz y en el subtítulo.
- **Acentos:** evitar al principio de frase verbos que cambian de sentido (aguanta/aguantá, levanta/levantá): la voz los corre.

## Regla del suscriptor (Valentín, 25/12)
Si el video lo pidió un SUSCRIPTOR, tiene que notarse con cosas distintas que los demás videos no llevan. Versión aprobada por Valentín el 25/12 ("quedó re bien"; 222, arañas),
en `demo/papel_nuevo/2d/sub.js`: marco de hilo dorado que se teje al arrancar + cartelito
"PEDIDO DE SUSCRIPTOR" (`VID.marco`), el suscriptor como personaje en todas las escenas (`salame()`: birrete y medalla de oro, plan Salame),
brillitos (`oro`) y su nombre gigante en dorado con confeti cuando se lo nombra. El nombre se dice corto; nunca hablar de plata.
