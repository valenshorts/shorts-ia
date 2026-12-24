---
name: "truco-juego"
description: "Reglas, estrategia y motor de juego del truco argentino de a 2, 4 y 6 (con pica pica). Usala antes de simular, elegir o revisar un partido, o para decidir si una jugada, un canto o un puntaje está bien."
---

# Truco: reglas y estrategia

Para lo que se dice, ver truco-guion; para lo que se ve, truco-render.

Se juega sin flor salvo que Valentín diga otra cosa. Las jugadas se simulan con el motor, nunca se inventan a ojo. Si algo de acá choca con `truco-3d-videos` (la skill vieja, de a 2), manda esta.

## 1. Cartas
De mayor a menor: ancho de espada · ancho de basto · siete de espada · siete de oro · treses · doses · anchos falsos (1 de copa y de oro) · doces · onces · dieces · sietes de copa y de basto · seis · cincos · cuatros.
- **Bravas:** las cuatro primeras. **Buenas:** treses y doses.
- 40 cartas, tres por jugador, mezcladas al azar de verdad (`SystemRandom`).

## 2. La mano
- Empieza el que está a la derecha del que reparte (el **mano**). Se juegan hasta tres bazas; gana la mano el equipo que gana dos.
- **Parda:** si empata la primera, gana el que gana la segunda. Si empata la segunda o la tercera, gana el que ganó la primera. Todo pardo: gana el equipo del mano.
- El que gana una baza sale en la siguiente.
- **Irse al mazo:** se dan vuelta las cartas sin mostrarlas y el rival cobra lo que estaba en juego. Hay que decir en qué estaba la mano: sin cantar, truco, retruco o vale cuatro.

## 3. Puntos
| Canto | Querido | No querido |
|---|---|---|
| Truco / retruco / vale cuatro | 2 / 3 / 4 | 1 / 2 / 3 |
| Envido | 2 | 1 |
| Envido envido | 4 | 2 |
| Real envido | 3 (o 3 más lo ya cantado) | 1 (o lo ya cantado) |
| Falta envido | lo que le falta al que va ganando para llegar a 30 | 1 (o lo ya cantado) |
| **Falta envido en el pica pica** | **6 como máximo:** si al que va ganando le faltan más de 6 para llegar a 30, vale 6; si le faltan menos, vale lo que le falta, como una falta normal (con alguien en 29, vale 1) | 1 (o lo ya cantado) |

- Mano sin cantar: 1. Se juega a 30; si con lo que gana se pasa, el anotador muestra todo (28 y un vale cuatro: 32). Primero se anota el envido, después el truco: si el envido alcanza, termina ahí.

## 4. Envido
- Dos cartas del mismo palo: 20 + lo que valen (figuras 0). Si no, la carta más alta. Empate: gana el más cercano al mano.
- Se canta solo en la primera baza y antes de tirar. De a 4 y de a 6 **solo canta y contesta el pie** (el último de cada equipo).
- **"El envido está primero"** contesta un truco cantado en la primera, y ya ES cantar envido. El truco queda anulado: si lo quieren, lo cantan de nuevo.
- "Envido y truco" juntos se puede. Respuestas: "Quiero", "No quiero", "Paso el primero, quiero el segundo" (solo truco), "Paso el segundo, quiero el primero" (solo envido).
- Los tantos se dicen en orden de mano: "Tengo N", "N son mejores", "Paso". Cuando alguien canta 33, ya ganó: los que siguen no dicen "paso", un rival dice "son buenas" y listo. "Son buenas" lo dice uno solo por equipo, y nunca si le falta hablar a un compañero que puede tener más.
- El que gana muestra las cartas en la mesa ("28 en mesa"). Si no las muestra, todo lo cantado va para el rival.

## 5. De a 2, de a 4 y de a 6
- **De a 2:** los dos son pie, los dos cantan. No hay señas.
- **De a 4:** parejas cruzadas. Hay señas y pie.
- **De a 6:** tres contra tres, alternados. Mientras el que va ganando tiene de 5 a 24, se alterna una **redonda** (los seis) y una vuelta de **pica pica**: tres mano a mano, cada uno contra el que tiene enfrente, con las cartas ya repartidas. Los puntos van al equipo. Afuera de ese rango, todo redonda.

## 6. Lo que sabe cada uno
Cada jugador decide **solo** con sus cartas, lo que está en la mesa, lo que se dijo en voz alta y las señas que vio. Nunca sabe las cartas de un compañero, ni qué tanto tiene el rival si no lo cantó.
- **Señas:** ancho de espada = levantar las cejas; ancho de basto = guiño; siete de espada = boca a la derecha; siete de oro = boca a la izquierda; tres = morderse el labio; dos = trompita; buen tanto (27 o más) = fruncir la nariz. Se hace la de la mejor carta.
- La seña la ven los compañeros y, cada tanto, un rival. Hay señas mentirosas para que las vea el rival.
- El pie siempre les pregunta los tantos a los compañeros. Contestan en clave: 24-25 "Navidad", 26-29 "algo tengo", 30 o más "Año Nuevo", lo demás "nada". Eso lo oyen todos.

## 7. Cómo se juega bien
**Cartas**
- El último de la baza gana con la más chica que alcance, y si ya la gana un compañero tira la peor.
- Si perder esta baza es perder la mano, va la que más chances tiene de ganarla (error de La Calladita: tiró el 2 con el siete de espada en la mano).
- De a 4 y de a 6 no se abre con una brava si hay otra. Con una brava segura para después, se puede dejar pasar la primera.
- En el mano a mano, con cartas flojas, por lo menos hacer primera.

**Truco**
- Se canta con chances de verdad: una brava, dos buenas, o una buena con una baza ganada (en el mano a mano también un tres con un ancho falso), contando lo que señó el compañero.
- **Sin cartas no se quiere** (3-sota-10, sota-rey-6, 5-6-caballo no son cartas).
- No se sube si con lo querido ya se gana el partido.
- Contra una brava en la mesa que nadie puede matar: "¿tenés para darle a eso?". Si no, al mazo. Si ya se sabe por la seña que un compañero la mata, no se pregunta.

**Envido**
- Con 27 o más se canta. Con 30 o más en el equipo, primero los puntos y después el truco. Para querer un envido hacen falta 26. Un real envido, o un envido más real envido, se quiere con 29 o más, o con 28 siendo mano: con 27, no. Una falta que vale mucho pide por lo menos lo mismo.
- **Subir:** con 29 sin ser mano no se sube a real envido. El paso intermedio es "envido envido", que se tiene que usar en los partidos.

**Según el anotador**
- Con 29: falta envido, siempre (si no la quieren, ese punto gana el partido). Nada de truco ni de envido común.
- **29 iguales:** la falta se quiere siempre, con lo que haya: decir que no es perder. Se canta solo si es más probable ganarla que ganar la mano.
- **El rival con 29: apretar.** Se canta truco con lo que sea y se sube, porque perder la mano es perder igual.
- El que va muy abajo no canta una falta que vale 3 o menos.

**Mentiras, pocas y con sentido** (una o dos por partido)
- *A la pesca:* un compañero con 30 o más dice "no tengo nada" después de fruncirle la nariz al pie, para que cante el rival. Solo si el pie rival todavía no habló y nadie está a uno. **Se va a la pesca para subirle:** si el rival muerde y canta, se le retruca siempre (envido envido, real envido o falta, según el anotador). Nunca se contesta "quiero" y nada más: así la pesca no sirvió para nada. La única excepción es que con lo ya cantado alcance para ganar el partido. Si el pie no lo va a subir, no hay pesca.
- *Robar:* el último de la mesa canta la falta sin nada cuando el otro pie ya pasó.
- *Truco mentiroso:* solo si en la mesa no hay nada bravo del rival y no perdió una baza.
- *Subir sin nada* en vez de irse al mazo.

## 8. El motor (repo valenshorts/shorts-ia, `truco3d/prueba4`)
- `partido6.py`: juega. `motor6.cpp` + `motor.py`: sortean cientos de manos posibles según lo que sabe ese jugador y prueban cada carta. Se compila solo (necesita g++).
- El motor nuevo cubre de a 2 y de a 6. **De a 4 todavía usa el motor anterior** (al 24/12/2026): antes de un video de a 4, fijarse si ya se pasó al nuevo.
- `python3 simular6.py 300 /tmp/lote 4`: juega 300 partidos y guarda los que tienen 0 a 2 marcas.
- `python3 revisar6.py partido.json`: marca, con todo a la vista como el espectador, cada jugada que quedaría mal.
- `python3 elegir6.py /tmp/lote 10`: ordena los de cero marcas por lo entretenidos que son.
- La semilla no repite el partido. El elegido se guarda en `truco3d/partidos/`.

**Para un video se usa un partido con cero marcas**, y además se lee entero a mano. Preguntas para cada mano: ¿cantó con qué?, ¿la quiso con qué?, ¿podía ganar la baza y no la ganó?, ¿los puntos suman lo que corresponde (sobre todo cada falta del pica pica, según cuánto le falta al que va ganando)?, ¿el que fue a la pesca subió el envido cuando el rival mordió? Si una jugada necesita explicación, se elige otro partido: no se toca una jugada para que quede linda.
