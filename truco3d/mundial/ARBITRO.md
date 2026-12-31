# El árbitro: ningún guion con errores llega a voces ni a render

`EPISODIO=guion_epN python3 arbitro.py` controla el guion de un episodio. Rejuega con reglas propias (sin usar el motor) todos los partidos de punta a punta y compara contra eso cada línea.

**Frena solo** (`arbitro.exigir()`): `guion_pdf.py`, `tandas.py` (voces), `cortar.py`, `armar.py` y `lote.sh` (render). Con una falla, o con una frase sin leer, no se arma nada.

**Qué controla**
- Cartas, turnos, bazas, cantos, respuestas, tantos y puntos de cada mano.
- Cada puntaje dicho contra el anotador de ese instante; manos salteadas sin avisar; número de mano; ganador; tablas, clasificados y eliminados.
- Que el truco no se conteste con el envido pendiente, que lo que se canta sea lo que se jugó, frases repetidas.
- La sede: cosas que no existen en ese lugar o a esa hora.
- Suscribite: un par en los largos.

**Tres cuentas aparte** tienen que coincidir: `arbitro.py`, `controlar.py` y `controlar_puntajes.py`. Se corre solo `arbitro.py exigir`, que llama a las otras dos.

**Lo que no puede entender** (un chiste, una frase suelta) lo lista como LEER. Se lee al lado de las cartas y recién ahí `arbitro.py leidas`. Si la frase cambia, hay que leerla de nuevo.

**Antes de mandarle un guion a Valentín**
1. `arbitro.py exigir` en cero.
2. Lectura entera de un revisor que no lo escribió (`BORRADOR=1 python3 guion_pdf.py`).
3. `arbitro.py probar`: errores puestos a propósito, los tiene que agarrar todos. Cada error nuevo que se escape se suma ahí.

**Falta:** los shorts, que tienen otro formato de guion; y comparar el video terminado (anotador en pantalla) contra el guion.
