# Checklist de los videos de truco (19/12)

Valentín aprobó la sexta prueba del partido de a 4 el 19/12 y pidió que todo lo corregido quede guardado, así cada video nuevo sale bien de entrada. Esta checklist junta todo. Se repasa entera antes de entregar cualquier video de truco. Incluye las especificaciones del 18/12 (*Especificacion videos de truco (18-12).md*, puntos 16.1 a 16.4) y todo lo que pidió hasta el 19/12.

**Cómo se usa:**
- [auto] = lo frena el código si falla.
  - Los chequeos de líneas y estrategia están en `truco3d/prueba4/guion_partido.py`. Con `REVISAR=1` lista todas las fallas juntas.
  - Las jugadas salen de `truco3d/prueba4/partido4.py`.
  - El lugar del tanto en mesa lo elige `escena4.py`.
- [video] = se revisa mirando el video renderizado, no el guion. No se da nada por corregido sin verlo en el render.

## 1. Cartas y mesa
- [video] Las cartas de la mano tienen tamaño real y nunca atraviesan la mesa, el mazo ni a otro jugador.
- [video] Las cartas jugadas quedan apoyadas sobre la mesa, con sombra acorde, sin sombras raras ni parpadeos, y con la escala constante. La animación al tirar es limpia.
- [video] Hay un vaso de fernet por jugador y las botellas de fernet y de Coca en la mesa. Tienen la forma y los colores reales, con etiquetas inventadas y sin marca ni logo reales (no se copian aunque él insista). Nada de mate.
- [auto] "N en mesa": las dos cartas del tanto se separan sobre la mesa, recuadradas con brillo, sin cartel encima. El motor busca un lugar donde ningún vaso, botella, mazo ni mano las tape desde la cámara (rayos desde la cámara) y frena si no lo encuentra.
- [video] La cámara se acerca y las cartas del tanto se leen.

## 2. Imagen y edición
- [video] No hay ruido ni bajón de calidad cuando se mueve la cámara, y los ladrillos no se deforman.
- [video] El ícono de volumen no pisa el recuadro del nombre.
- [video] Al anotar los puntos:
  - suena el sonidito, se resalta el puntaje y el resto queda más oscuro;
  - se ve "+N" con quién sumó y por qué;
  - si no fue querido, lo dice: "FALTA ENVIDO NO QUERIDA", "TRUCO NO QUERIDO" (19/12). Ya está en `montaje_santi5.py`.
- [video] La mesa nunca queda 2 segundos quieta y en silencio, y el paso entre manos es fluido.
- [video] Final: no se toca la pantalla "¿Quién jugó mejor?". De fondo va la música del menú del sitio de truco, más baja que las voces, y no hay cartel "Ganó X y Y".
- [video] El crédito "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)" está siempre.

## 3. Sonido
- [video] El fondo es de patio argentino (pajaritos), no murmullo de restaurante.
- [video] La mezcla va así: diálogos, después los sonidos del juego, después el patio y por último la música, sin saltos.
- [video] Las voces no se aceleran y nunca se usa la voz de Valentín.
- Antes de gastar créditos de ElevenLabs (regrabar, fondos, música), se le avisa cuántos se van a usar.

## 4. Cantos y habla
- [auto] Decir "truco", "envido" o "quiero" es cantar: no aparecen ni en los pensamientos ni en la charla. Entre compañeros se habla en código:
  - "tantos" para el envido;
  - "el turco" o "el rabón" para el truco;
  - "Navidad" para 24-25 y "Año Nuevo" para 30-31.
- [auto] Nadie dice su tanto en voz alta si no está cantado. Se usa "no tengo nada", "tengo poco", "no me alcanza".
- [auto] Con el envido ya cantado, nadie vuelve a decir "envido".
- [auto] Los tantos (envido, real envido, falta envido) y el retruco se cantan sin signos de exclamación, en tono normal. El truco puede ir con ¡! (19/12).
- [auto] Recanto del truco: cuando "el envido está primero" anuló el truco, el que lo había cantado lo vuelve a cantar natural ("Y el truco, ¿van a querer?"). Nada de "vamos de nuevo con lo importante", "ahora lo otro" ni "sigamos con lo otro" (19/12).
- [auto] Nadie anuncia en voz alta qué carta tira ni nombra cartas: la gente ya lo ve (19/12).
- [auto] "Son buenas":
  - lo dice uno solo por pareja;
  - no lo dice el que tiene un compañero con más tanto que todavía no habló;
  - después del "son buenas", esa pareja ya no habla más de tantos.
- [auto] El que gana el envido muestra las cartas y dice "N en mesa". Si no las muestra, todo lo cantado va para el rival.
- "Envido y truco" juntos se puede. Las respuestas son "No quiero", "Quiero", "Paso el primero, quiero el segundo" y "Paso el segundo, quiero el primero".

## 5. Lo que sabe cada uno
- Señas (19/12): nadie sabe las cartas de su compañero. Se entera por las señas que se ven en el video (fruncir la nariz, levantar las cejas…), y a veces un rival ve la seña y también se entera.
  - [auto] Si un pensamiento nombra una carta del compañero que todavía no se jugó, tiene que venir de una seña vista. Si no, el guion frena.
  - Pendiente en el motor para el próximo video: que las jugadas (`partido4.py`) también se calculen sin conocer la mano del compañero, solo con las señas, y renderizar los gestos de las señas.
- [auto] Los pensamientos no saben cartas que no se ven. Que el rival tenga 28 no dice qué guarda; como mucho piensa "no me alcanza con lo que ya tiré".
- [auto] Los pensamientos reflejan lo que tiene el que piensa. Si acepta un envido con 28 o más, lo piensa con su número; no razona como si no tuviera nada (error del 11:20 de la sexta prueba).

## 6. Estrategia (las jugadas se simulan, nunca se deciden a ojo)
- [auto] Con 29 a 30 se canta siempre la falta envido (si no la quieren, vale 1 y gana). A la pareja que le falta 1 no se le canta truco ni envido, solo la falta.
- [auto] El que va muy abajo (por ejemplo, 10 a 29) no canta una falta que vale 3 o menos: como mucho real envido.
- [auto] La pareja que va perdiendo contra un rival que está a 1 punto sube siempre: retruco y vale cuatro.
- [auto] Con 30 o más de tanto en la pareja, primero van los puntos (real envido) y no el truco. Se sacó la "pesca" del motor (error del 10:20 de la sexta prueba).
- [auto] Con 28 o más se canta el envido igual.
- Nada de jugadas sin sentido. Por ejemplo, no se canta retruco cuando el rival cantó 28 y ya tiró el 7 de espada y el 7 de basto (le queda un ancho).
- El pie a veces miente con los tantos: si nadie cantó en la primera y le toca tirar último, de vez en cuando canta la falta sin nada para rascar un punto. Está en `partido4.py` (marca "roba"), con una chance distinta por personaje.
- [auto] Las cartas salen al azar de verdad (SystemRandom), y se controlan el orden de las cartas, el envido, las pardas, quién sale y los puntos.

## 8. Shorts verticales (agregado 20/12)
Pedido de Valentín: "para que nunca vuelva a pasar". `montaje_vertical.py` corre `validar_vertical` antes de renderizar y frena si algo falla.
- [auto] Los paneles de los cuatro jugadores no se pisan: ni el recuadro de turno (con su brillo y el parlante) de uno toca el nombre o las cartas de otro. Pasó en la primera tanda de shorts verticales (El Chamuyero sobre El Picante, El Calculador sobre La Memoriosa).
- [auto] Los subtítulos no pisan ningún panel.
- [auto] Todo queda en la zona segura de TikTok y Shorts (pedido 20/12, medida con su captura de TikTok): nada importante en la columna de botones (x>880 entre y=900 y y=1750: perfil, like, comentar, guardar, compartir), ni debajo de y=1650 (nombre y descripción), ni arriba de y=235 (pestañas), ni en los 60 px de cada costado (TikTok recorta los bordes en los teléfonos largos). Cada texto que se dibuja se controla cuadro por cuadro y el render frena si alguno cae ahí. Lo centrado va centrado en la zona libre (x=465), no en el medio de la pantalla.
- [video] Mirar cuadros con la zona de TikTok marcada encima (en especial el cierre y la votación) antes de subir.
- Sin marcas reales en ningún video (botellas sin etiqueta real). Los shorts viejos de recuadro tenían la botella con el logo de Coca-Cola.
- [auto] Ningún texto queda cortado: cada renglón entra en el ancho, cada pensamiento termina de escribirse (con su paréntesis) antes de irse, y ninguna línea queda partida por el principio, el final o un corte del short.
- [video] Mirar cuadros sueltos con el recuadro de turno en cada fila (arriba y abajo, izquierda y derecha) antes de armar los shorts enteros.

## 7. Antes de entregar
1. Correr `REVISAR=1 python3 guion_partido.py` con el partido nuevo: tiene que dar 0 fallas.
2. Renderizar y mirar el video completo: una hoja de contactos cada 6 s y cuadros en cada tanto en mesa, cada anotación de puntos y el final.
3. Medir el audio: alrededor de -16 LUFS, sin saturar, y escuchar los cantos.
4. Repasar las secciones 1 a 6 de esta checklist y los puntos 16.1 a 16.4 de la especificación del 18/12.
5. Si hay shorts verticales: `montaje_vertical.py` tiene que pasar `validar_vertical` (sección 8) y hay que mirar la hoja de contactos de cada short.
6. Entregar un solo mp4 de 16:9 sin publicar. No se sube nada a YouTube, Instagram ni TikTok sin su OK.

## Agregado 22/12 (idea de Valentín para los próximos partidos)
- [auto] Irse al mazo: si un rival tiene una carta que mata todo lo que les queda, primero uno le pregunta al compañero si tiene para darle ("che, ¿tenés para darle a eso?"). Si no, se van al mazo: dan vuelta las cartas boca abajo y dicen "me voy al mazo", sin mostrarlas.
- [auto] De vez en cuando mienten en ese caso: no tienen nada para matarlo, pero retrucan igual.
- [video] Las voces nunca son la de Valentín (la voz "Valentin" del secreto ELEVEN_VOICE_ID): voces_truco frena si Claude la usaría.

## Agregado 22/12 08:18 UTC (correcciones del partido de a 6)
- [video] Cartas jugadas en círculo sobre la mesa, cada una frente a su dueño, como la mesa (nunca en forma de H).
- [auto] Señas en pantalla: solo las que ve un rival (que después lo piensa) y alguna mentirosa. No se muestra cada seña entre compañeros.
- [video] Al mostrar los tantos, la mano del personaje agarra y apoya las cartas.
- [video] Sin sonido de reparto en el pica pica 2 y 3 de 3.
- [auto] "Quiero, veintinueve." en una sola línea cuando el que quiere el envido es el primero en cantar los tantos.
- [auto] Pensamientos sin "me gustan los puntos" ni "nadie me frunció la nariz"; siempre se pregunta a los compañeros por los tantos.
- [auto] Con 27 o más se canta envido (salvo a uno de ganar o si el compañero ya cantó).
- [auto] No se quiere truco sin cartas: sin brava ni dos cartas entre el 3 y el 2 propias o señadas, no se quiere (salvo desesperado o la mano ya ganada).
- [auto] Nadie menciona la seña de una carta que ya se jugó.
- [auto] No se sube (retruco o vale cuatro) si lo ya querido alcanza para ganar.

## Agregado 23/12 22:06 a 22:21 UTC (correcciones del a 6 corregido)
- [auto] En el pica pica la falta envido querida vale 6 como máximo: si al que va ganando le faltan menos de 6, vale lo que le falta (corregido 24/12).
- [video] Panel: alias y nombre chiquito entre paréntesis, "EL CALCULADOR (Claude)".
- [video] Al anotar un "se fueron al mazo", dice en qué estaba la mano: "AL MAZO SIN CANTAR", "AL MAZO EN EL TRUCO / RETRUCO / VALE CUATRO".
- [auto] El partido tiene que dar cero marcas en `revisar6.py` (mira todas las cartas: la carta que salvaba la mano, trucos sin cartas, brava gastada, subidas que regalan el partido) y además se lee entero a mano.
- [auto] Con el rival en 29 se canta truco y se aprieta. Con 29 iguales, la falta se quiere siempre.
- [auto] Nadie piensa ni dice nada que dependa de los tantos del rival antes de que se canten ("si empatamos", "empate", "por uno").
- [auto] Sin muletillas ("está para cantarle", "hay que subirle", "les pregunto por los tantos") ni frases repetidas en todo el video.
- [auto] A la pesca: el compañero que dice "no tengo nada" con mucho tanto lo explica con un pensamiento.
- [video] Charla de verdad: chicanas, mentiras y chamuyo entre compañeros y rivales, y pocos pensamientos.
- [video] Escenas: la luz avanza de tarde a noche, las cabezas se mueven al hablar, hay reacciones, tomas por arriba del hombro en el pica pica y como mucho dos cámaras lentas.
- Cómo se hace cada cosa: skills truco-juego, truco-guion y truco-render (`/mnt/project-files/truco/skills/`).
- [auto] El parlante de la mesa no pisa ningún panel en ningún momento de la toma; en "N en mesa" va solo el del panel (24/12).
- [auto] Pica pica: solo los paneles de los dos que juegan, así ningún nombre cae sobre una cara (24/12).
- [auto] A la pesca se va para subir: si el rival pica y canta envido o real envido, el que pescó lo sube, nunca "quiero" solo (24/12, minuto 2 del a6c). Lo frenan revisar6.py y guion_partido6.py.

## Agregado 24/12 18:41 UTC (correcciones del a 6 nuevo)
- [auto] Falta en el pica pica: la menor entre 6 y lo que le falta al que va ganando (con alguien en 29, vale 1). `partido6.falta_de`.
- [auto] Un real envido (o envido + real envido) se quiere con 29 o más, o 28 siendo mano. Con 27, no.
- [auto] No se sube a real envido con 29 sin ser mano. En los partidos aparece también el envido envido.
- [auto] Pesca: si el rival canta, se le sube siempre.
- [auto] Después de "33 son mejores" nadie dice "paso": un rival dice "son buenas".
- [video] Anotador con toda la cadena y si fue querida: "ENVIDO + REAL ENVIDO QUERIDO".
- [auto] El brazo no se estira: dos tramos de largo fijo con codo; para llegar se mueven el hombro, el torso y la cabeza. El render frena si un tramo cambia de largo, toca la mesa o hay saltos.
- [video] Las tres cartas jugadas de cada uno, una al lado de la otra: ninguna tapa a otra.
- [auto] "¡Real envido! + frase corta" en la misma toma, distinta cada vez, para todos los personajes (aprobó la muestra el 24/12). Ningún "real envido" viejo se reusa.
- [auto] Rioplatense con tilde ("soplá", "mirá") y ninguna palabra suelta de menos de 4 letras que la voz pueda deletrear ("Fe.").
- [video] Antes de entregar: mirar cada punto de su lista en el video terminado, con su minuto.
- [auto] El 4 de los carteles y del anotador se lee como 4 (letra PixelNegrita; en la negrita original parecía un 9).
- [auto] En el cartel del 2do y 3er mano a mano del pica pica, solo los paneles de los dos que juegan.

## Agregado 25/12 18:39 UTC (para los próximos videos)
- [auto] Cabezas sin vaivén: solo se mueven cuando algo las hace mirar; los ojos llegan primero. `duo/animar.py` (`revisar_cabeza`) frena el render si hay idas y vueltas, un giro sin motivo o un giro demasiado brusco.
- [video] Un lugar distinto en cada partido: `duo/lugares.py` (`USADOS` anota cuál usó cada video).
- [video] Personajes de siempre: disco redondo con el nombre en la cara y su accesorio (`duo/personajes.py`). El 25/12 descartó los rediseñados: no cambiarlos.
- [auto] "Tampoco... quiero": el que acaba de no querer el envido puede contestar así el truco; está querido. El guion frena si la línea no dice "quiero".
- [auto] Contra el ancho de basto, sin nada y con el de espada sin salir, a veces se retruca o se canta vale cuatro.
- [auto] A veces se sube en vez de irse al mazo.
- [auto] Más pesca: también el que es mano en el pica pica se calla con 29 o más y sube cuando el otro canta. La falta en el pica pica se canta con 30 (29 de mano), y a veces sin nada.
- [auto] Si un compañero dice "tengo algo" (o Año Nuevo), se canta o se pregunta "¿lo canto entonces?". Frenan `revisar6.py` y el guion.
- [auto] La primera se parda por elección solo con el ancho de espada (propio o señado). Si no, se intenta ganarla.
- [auto] Con una sola carta buena y ninguna baza a favor no se quiere el truco (5, 6 y ancho de espada), salvo que perder ya sea perder el partido.
- [auto] Para subir el envido se dice "envido" una sola vez, o "¿Envido dijiste?" y nada más.
- [auto] Mano a mano entre dos IA: cada una juega desde su propia silla y solo ve sus cartas (`ia/duelo.py`). El programa reparte, cuenta y frena jugadas ilegales; nunca decide por ellas.
- [auto] Mano a mano: subtítulos, paneles, cartas jugadas, libreta y carteles son los del pica pica de a 6 (`duo/interfaz.py`), y ninguno tapa una cara (26/12).
