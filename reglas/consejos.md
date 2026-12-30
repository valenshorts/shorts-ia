# Consejos absurdos: versión rápida (29/12, pedido de Valentín: "más dinámicos y absurdos")

Van solo a YouTube, hasta 2 por día (`"formato": "consejo"`, `"solo_youtube": true`). Valentín los mira antes de publicar. Modelos: 244 espejo (`2d/esp2.js`), 262 chicle (`chic.js`), 263 cuñado (`cuna.js`), 264 milanesa (`mila.js`), 267 lunes (`lune.js`, noticiero), 268 Rubén (`rube.js`, contestador), 269 Estufa (`estu.js`).

## Por qué se cambió (retención de heladera, sombra y microondas, gente que se va por segundo; canal: 3,1 %)
problema 4,0 · **"la mayoría…" 6,6 · "esto es un error" 7,4** · paso 1 4,9 · paso 2 2,9 · paso 3 2,6 · cierre 1,5.
Se van en la mitad previsible; el que llega a los pasos se queda. Son solo 3 videos: volver a medir con los nuevos.

## Guion (18 a 26 s)
1. **Problema imposible dicho como si nada**, con insulto. Hasta 14 palabras.
2. **"La mayoría…" en 8 palabras como mucho y "Error." pegado en la misma escena.** Nunca "Esto es un error" como escena aparte.
3. **Tres pasos encadenados: cada uno existe por culpa del anterior.** No tres pavadas sueltas. Lo que entra en el paso 1 vuelve en el 3 y en el cierre.
4. **Cada paso es más grande:** casa → barrio → país o planeta.
5. **Un detalle demasiado preciso por paso** (un número, un trámite, un horario). Lo absurdo dicho con papeles en regla da más risa que lo raro porque sí.
6. **Cierre:** el problema se arregla y vos quedás peor. Insulto final.

## Dibujo
- `"libs"` termina en `"absu"`. Cada escena es `reg(i,[[segundo,dibujo,{e:entrada}],…])` y la cámara va con `cm(...)`.
- **Una toma nueva cada 0,8 s, ninguna de más de 1,3 s.** Lo mide `papel.py controlar`.
- **Cada toma cambia de lugar, tamaño o cantidad.** Prohibido repetir "dos muñecos parados en la misma pieza".
- **El dibujo exagera lo que dice la voz, no lo ilustra.** "Le pide perdón" = una secta arrodillada; "ocho minutos" = envejece hasta quedar en calavera.
- El especialista (`espCab`) sale cada vez de otro lado: inodoro (244), después heladera, horno, tacho, bolsillo de otro.
- Los personajes se acumulan y vuelven todos juntos en "Listo".
- **Último chiste mudo** en el segundo que queda después de la voz.
- Un sonido por toma, atado a la misma palabra: `sonido/lib_absu.py` (`P`, `rafaga`, `z`, `escalon`); ejemplo, `cues_chic.py`.
- Elenco para reusar en `2d/absp.js`: paloma, Obelisco y obelisquito, colectivo 60, tacho, cuñado, cabra, caja, blister, ticket, limón, tupper, jueza berenjena, huevo abogado, heladera por dentro, sorete con cara.
- Más elenco: en `lune.js`, `dia` (día de almanaque con patas), conductor y estudio de noticiero, `barba`; en `rube.js`, `hcab`/`ruben`/`cabs` (caballos), `tubo`, `tecla`, `pelado`, `pelV` (el pelo solo), fábrica; en `estu.js`, `nomb` (cartelito con nombre), `estV` (vos hecho estufa), `sent` (señora tejiendo).
- El control no ve si algo tapa una cara o queda fuera de cuadro: mirar una hoja con dos cuadros por toma antes de armar.

## No siempre "Si tu X hizo Y"
Alternar formatos (nunca dos iguales seguidos): consejo, noticiero, documental, tutorial, contestador, juicio, telecompras, reacción en cadena, horóscopo, receta, novela.
Lo que no cambia: insulto en las primeras 8 palabras, algo del principio que vuelve al final, cierre contra vos, 18 a 26 s.
Hay 9 escritos sin grabar en `reglas/consejos_guiones.md`.
