---
name: truco-render
description: Cómo se ven y se arman los videos de truco 3D de Proyecto Truco (escena de Blender, cámaras, luz, cartas, caras y gestos, paneles, anotador, carteles, sonido y montaje), con todas las correcciones de Valentín. Usala SIEMPRE que haya que renderizar, corregir, mejorar o revisar la imagen o el montaje de un video o un short de truco, y antes de mostrárselo. Las jugadas salen de truco-juego y las líneas de truco-guion.
---

# Truco: la imagen y el montaje

Valentín quiere videos sin un solo error. Antes de mostrarle algo se mira cuadro por cuadro lo que cambió, y nada se publica sin su OK.

## 1. Escena
- Patio argentino con parrilla, mesa roja, sillas de plástico. Un vaso de fernet por jugador, la botella de fernet y la de gaseosa en la mesa. **Sin mate y sin marcas reales** (ni logos ni etiquetas copiadas).
- **La hora avanza con el partido:** tarde, atardecer y noche con la guirnalda prendida (`G["hora"]` 0, 1, 2; `render6.hora(n)`). Todas las tomas de una mano usan la misma hora.
- Caras con luz pareja. En Blender 5 el cielo trae su propio sol: `sun_disc = False`, o les corta la frente con una mancha blanca.

## 2. Cartas
- Tamaño real, apoyadas en la mesa, con su sombra. Nunca atraviesan la mesa, el mazo, un vaso ni otra carta (`validar_cartas` frena el render).
- Las jugadas van **en ronda**, como la mesa, no en forma de H. La tirada es 3D cuadro por cuadro.
- "N en mesa": el personaje agarra las cartas con la mano y las pone en la mesa, separadas y con brillo. Nada encima de la imagen.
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
- **La cabeza se renderiza aparte del fondo** (`capa`: fondo, cabeza y cuerpo) y el montaje la mueve suave sobre el cuello a 60 cuadros, con tres aperturas de boca según el volumen de la voz y pestañeo. Cuerpo y bufanda van adelante del pelo.
- Mira para el lado de quien le habla (`hacia`). Si la línea es larga, a mitad se corta al que escucha.
- Una reacción muda dura menos de un segundo.

## 5. Pantalla
- Letra pixelada, texto blanco con borde negro, nombre en su color. Pensamientos entre paréntesis. Nada de carteles grandes.
- **Panel de cada jugador:** alias y, chiquito, el nombre entre paréntesis: "EL CALCULADOR (Claude)". Al que le toca, recuadro y cartas encendidas. En el pica pica van solo los paneles de los dos que juegan (los otros nombres caían sobre las caras); el de otro aparece únicamente si habla. El parlante nunca pisa un panel, y en "N en mesa" va solo el del panel.
- Arriba a la izquierda, las cartas jugadas; la que va ganando, brillante. Arriba a la derecha, el anotador crema con cuadraditos.
- **Al anotar:** todo se oscurece menos el anotador, suena el toquecito, el número sube y dice cuánto, quién y por qué: "FALTA ENVIDO NO QUERIDA", "RETRUCO", "AL MAZO EN EL TRUCO", "AL MAZO SIN CANTAR".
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
