---
name: "truco-render"
description: "Lo gráfico de los videos de truco 3D: escena de Blender, cámaras, luz, cartas, caras, paneles, anotador, sonido y montaje. Usala al renderizar, corregir o revisar la imagen de un video o short de truco, y antes de mostrarlo."
---

# Truco: la imagen y el montaje

Las jugadas salen de truco-juego y las líneas de truco-guion.

Valentín quiere videos sin un solo error. Antes de mostrarle algo se mira cuadro por cuadro lo que cambió, y nada se publica sin su OK.

## 1. Escena
- **Un lugar distinto en cada partido**, para que no sea monótono. No repetir el del video anterior; anotar en el repo cuál usó cada uno. El patio con parrilla, mesa roja y sillas de plástico ya se usó. Cada lugar cambia fondo, mesa, luz, objetos y sonido de ambiente.
- En todos: un vaso de fernet por jugador, la botella de fernet y la de gaseosa en la mesa. **Sin mate y sin marcas reales** (ni logos ni etiquetas copiadas).
- **La hora avanza con el partido:** tarde, atardecer y noche con la guirnalda prendida (`G["hora"]` 0, 1, 2; `render6.hora(n)`). Todas las tomas de una mano usan la misma hora.
- Caras con luz pareja. En Blender 5 el cielo trae su propio sol: `sun_disc = False`, o les corta la frente con una mancha blanca.

## 2. Cartas
- Tamaño real, apoyadas en la mesa, con su sombra. Nunca atraviesan la mesa, el mazo, un vaso ni otra carta (`validar_cartas` frena el render).
- Las jugadas van **en ronda**, como la mesa, no en forma de H. Las tres de cada uno quedan una al lado de la otra, cerca de su dueño: ninguna tapa a otra. La tirada es 3D cuadro por cuadro.
- "N en mesa": el personaje agarra las cartas con la mano y las pone en la mesa, separadas y con brillo. Nada encima de la imagen.
- **El brazo nunca se estira.** Tiene siempre el mismo largo: para llegar a las cartas, el personaje mueve el hombro y se inclina hacia adelante con el cuerpo, como una persona. Son dos tramos con codo (`BRAZOS`, `poner_brazo` y `validar_brazos` en `escena6.py`): el render frena si un tramo cambia de largo, si el brazo se mete en la mesa o si algo pega un salto de un cuadro a otro. Si las cartas del tanto ya estaban jugadas y quedan lejos, las señala con la mano y se iluminan ahí. Mirarlo cuadro por cuadro cada vez que alguien agarra o deja cartas lejos.
- Se fueron al mazo: las que quedan, boca abajo.
- Las cartas son de Basquetteur (CC BY-SA 3.0): el crédito va siempre en el cierre.

## 3. Cámaras
| Toma | Para qué |
|---|---|
| `ALTA` / `ALTA2` | La mesa: tirar cartas, pensar, contar puntos. La misma en toda la vuelta. |
| `CU_x` | Primer plano del que habla. |
| `OTS_x` | Por arriba del hombro del rival de enfrente: el mano a mano del pica pica, alternada con `CU`. |
| `SENA_x` | La cara, bien cerca, para una seña que alguien vio. |
| `POV_a_b` | Lo que ve `a` cuando `b` le habla. |
| `FEST_A` / `FEST_B` | El equipo festejando y el otro sufriendo. |
| cámara lenta | La carta que define la mano: arranca en la cara del que la tira y se cierra sobre la carta. **Dos por partido como mucho.** |

- En las tomas por arriba del hombro, la cabeza de adelante nunca tapa al que habla.
- Giro del reparto solo en la redonda y en el primer mano a mano. En el 2 y el 3 las cartas ya están repartidas: ni giro ni sonido de reparto.

## 4. Caras
- Expresiones: normal, ceja, sudor, sorpresa, risa, pícaro, enojo. La cara acompaña lo que dice.
- **La cabeza se renderiza aparte del fondo** (`capa`: fondo, cabeza y cuerpo) y el montaje la mueve sobre el cuello a 60 cuadros, con tres aperturas de boca según el volumen de la voz y pestañeo. **Nada de vaivén de un lado para el otro:** una persona no mueve así la cabeza. En reposo queda casi quieta (respiración mínima, parpadeo, mirada a las cartas o al que habla). Se mueve solo con motivo: girar para mirar a otro (eso está bien y se mantiene), asentir, inclinarse a ver una carta, reírse. Cada movimiento arranca, llega y se queda; nunca un ciclo que se repite, ni todos a la vez. Cuerpo y bufanda van adelante del pelo.
- Mira para el lado de quien le habla (`hacia`). Si la línea es larga, a mitad se corta al que escucha.
- Una reacción muda dura menos de un segundo.
- **Los personajes son los de siempre:** disco redondo con el nombre en la cara, accesorio propio, cuerpo liso de su color y guantes blancos. El 25/12/2026 Valentín probó unos con cabeza, manos y ropa y los descartó ("no me gustaron esos personajes. Volvé a lo de antes"). No rediseñarlos; un jugador nuevo es el mismo disco con otro color, nombre y accesorio. En el mano a mano están en `truco3d/duo/personajes.py`. Como de perfil el disco no se ve, en cada toma los dos se abren hacia la cámara (`ABRE` en `duo/mesa.py`), fijo durante toda la toma, y los ojos siguen en el rival.

## 5. Pantalla
- Letra pixelada, texto blanco con borde negro, nombre en su color. Pensamientos entre paréntesis. Nada de carteles grandes.
- **Panel de cada jugador:** alias y, chiquito, el nombre entre paréntesis: "EL CALCULADOR (Claude)". Al que le toca, recuadro y cartas encendidas. En el pica pica van solo los paneles de los dos que juegan (los otros nombres caían sobre las caras), también en el cartel del segundo y el tercer mano a mano; los seis paneles se ven solo cuando se reparte; el de otro aparece únicamente si habla. El parlante nunca pisa un panel, y en "N en mesa" va solo el del panel.
- **Mano a mano entre dos:** la interfaz es la del pica pica, igual (26/12/2026, Valentín: "los subtítulos como el video de a 6 de pica pica... toda la interfaz, las cartas y eso"). `truco3d/duo/interfaz.py` toma las funciones de `montaje6.py`, así que lo que se corrige allá sale igual acá. Cambia solo lo que obliga ser dos: un panel por lado, abajo, y la libreta con una cara por columna y tres cuadraditos. El render frena si un panel, la libreta o las cartas jugadas tapan una cara.
- Arriba a la izquierda, las cartas jugadas; la que va ganando, brillante. Arriba a la derecha, el anotador crema con cuadraditos.
- **Al anotar:** todo se oscurece menos el anotador, suena el toquecito, el número sube y dice cuánto, quién y por qué: "FALTA ENVIDO NO QUERIDA", "RETRUCO", "AL MAZO EN EL TRUCO", "AL MAZO SIN CANTAR". Si hubo más de un canto, va la cadena entera, para que se entienda la suma: "ENVIDO + REAL ENVIDO QUERIDO" y suma 5 ("real envido" solo parece que vale 3). Los números grandes van con la letra PixelNegrita: en la negrita original el 4 parece un 9.
- Señas: solo la que ve un rival ("LA VIO QWEN") o la de mentira.
- Final aprobado, no tocarlo: los que ganaron, el resultado y "¿Quién jugó mejor?". La música, baja.
- **Shorts:** render vertical de verdad (1080x1920), nada debajo de los botones de TikTok ni de la descripción, ningún panel encima de otro (`validar_vertical`).

## 6. Sonido
Diálogos arriba, después los sonidos del juego, el patio con pajaritos y la música. Un golpecito en cada canto, el roce y el golpe de cada carta. En la cámara lenta, un soplido que crece y un golpe sordo. Sin música generada ni hinchada.

## 7. Cómo se hace (repo valenshorts/shorts-ia, `truco3d/prueba4`)
1. `TOMAS=1 … python3 montaje6.py <voces> x.mp4` escribe qué caras hacen falta (`partidos/<x>_tomas.json`). Repetirlo cada vez que cambia el guion.
2. Prueba en chico: `NECESITO=lista.json RES=480,270,4 python3 render6.py` y `TRAMO="a,b" python3 montaje6.py …`.
3. Render completo: copiar la rama de trabajo a `truco-a6-render` cambiando `render6.txt` (20 máquinas de GitHub, unos 45 minutos). Solo montaje: cambiar `montaje6.txt` con `RUN=<id del render>`.
4. El video queda en partes en `demo/truco/<carpeta>/video/`, con hojas de control. Revisar `FALLAS.txt`.
5. **Antes de mostrarlo:** pasar la checklist de `/mnt/project-files/truco/reglas/`, mirar un cuadro de cada segmento, y a tamaño completo todo lo nuevo.
6. Si cambia algo que ya se le mostró, decirle qué y en qué minuto.