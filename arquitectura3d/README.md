# LEER SOLO ESTO: hacer un video gastando poco uso
Todo lo mecánico lo hace `arq.py`. No abrir main5.js, blend7.py ni ov7.html: `python3 arq.py indice` da las funciones de la biblioteca.
1. Guion aprobado y voz (una sola vez). `palabras.py N` da los tiempos; van a `vN/words.js`.
2. Escribir `vN/escena.js` y `vN/conf.py` (copiar la forma de v4 sin la línea `FPS=30`; `PORT` es la portada, con el segundo del video).
3. `python3 arq.py chequear vN` hasta que diga OK. No cuesta imágenes ni render.
4. `armar.py` + `hoja.py` para encuadres.
5. **Render en la placa gratis de Colab (OK de Valentín, 29/12): 3 a 5 s por cuadro, unas 3,5 horas por video.** Instrucciones: https://github.com/valenshorts/shorts-ia/blob/main/gpu/README.md .
   Subir `vN/esc.xz` al cuaderno, correr `blend7.py` ahí y traer los cuadros a `vN/base`; el paso 6 no cambia.
   Respaldo si no hay placa: `render.sh vN`, en el chat (NO en GitHub, regla del proyecto), a 1080 × 1920 y 60 cuadros por segundo (pedido de Valentín, 26/12).
   Espera 9 minutos y da una sola línea: repetir el mismo comando, sin mirar cuadros ni comentar nada, hasta que diga LISTO. Dar 600000 ms de límite.
   Medido: unos 21 s por cuadro, 17 horas para 48 s de video. El proceso se corta si el chat se detiene; al repetir el comando sigue donde quedó.
   Preparar una vez por máquina: Python 3.13 con `bpy==5.3.1 numpy scipy librosa soundfile playwright`, `npm i three@0.170.0 esbuild@0.25.0` acá adentro y los enlaces
   `/home/claude/arqtest` (esta carpeta) y `/home/claude/shorts-ia` (el repo).
   Los cuadros se copian solos a `/mnt/project-files/cuadros_vN/` (1,3 GB por video): así no se pierden y varios chats pueden hacer tramos distintos (`render.sh vN 0:1000`).
   Si se cambia la escena, borrar los cuadros viejos de las dos carpetas. Con el video aprobado, borrar la compartida.
6. Con los cuadros en `vN/base`: `montar.sh vN SALIDA` hace textos, música, efectos, portada y control de una vez. Si el control dice OK, mirar solo la hoja.
7. Publicar: `arq.py partes VIDEO` da las partes y el código listo para Chrome.
Los efectos de sonido están en `a/` (31 .wav). Los originales se perdieron: estos salen del audio publicado de v1, v3 y v4, restando voz y música.
Vueltos a mezclar dan lo mismo que lo publicado (correlación 0,994 a 0,998). `can`, `clink`, `ham` y `who` quedaron con restos de otros sonidos: no usarlos.

# Videos de arquitectura 3D (prueba del 22/12)
**Video 2, casa en un lote** (main4.js, index4.html, film4.py, mix4.py; 22/12): nueve errores, 1:50, sin línea de progreso (a Valentín no le gusta). Voz: `demo/b3d/arq_lote/voces/01.wav`, ya pagada; words4g.js tiene los tiempos con las pausas de los rebobinados.
**Versión que vale: la 3** (main3.js, index3.html, film3.py, mix3.py), con el lenguaje del video de referencia: cámara elevada, casa sin techo, piezas que caen, rebobinado VHS, una palabra por vez. La 2 es la primera prueba.
Three.js filmado con Chromium. Voz: `demo/b3d/arq_norte/voces/01.wav` (ElevenLabs, ya pagada: NO regenerar).
1. `npm i three@0.170 esbuild && npx esbuild main2.js --bundle --minify --outfile=b2.js`
2. `python3 film2.py still 5 10 20` (hoja de control) o `film2.py full 0 1908` (video sin audio). La ruta está fija en /home/claude/arqtest.
3. `python3 mix.py` (voz + música + efectos de earshot en `a/`) y unir con ffmpeg.
Sol con ángulos reales de Buenos Aires: 18 h de enero 24°, mediodía de diciembre 79°, mediodía de junio 32°.

## Terminación (22/12)
1. `blend.py` se renderiza en GitHub (`lanzar.txt`). Si falla solo la unión, poner el id de la corrida en `juntar.txt`: no re-renderiza.
2. Bajar `base.mp4.part*` y `cuadros.txt` de `arq-render`, extraer a `base/` (cada cuadro lleva el número de `cuadros.txt` + 1).
3. `ov.py` + `ov.html` + `comp.py`: subtítulos, carteles y capítulos. `musica5.py` + `mix5.py`: música y mezcla.
La voz ya está paga (`demo/b3d/arq_lote/voces/01.wav`): no regenerarla.

## Videos sueltos (v3, v1, v4): motor reutilizable
Cada video es una carpeta con `escena.js` (la escena), `conf.py` (título, palabras clave, música, efectos) y `words.js` (tiempos de la voz ya paga).
Orden: `palabras.py N` → `armar.py v3` → `hoja.py v3 t1 t2…` (vista rápida) → `exportar.py v3` → `blend6.py v3/esc.xz v3/base 0:N:1 810 1440 8`
→ `ov7.py v3` → `comp7.py v3 full 0 N` → `musica7.py v3` → `mix7.py v3`. El render se hace en el chat (unos 21 s por cuadro) y sigue donde quedó.
Los personajes son Nico y Juli. La brújula nunca va detrás de los subtítulos.
