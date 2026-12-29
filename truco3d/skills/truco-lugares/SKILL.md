---
name: "truco-lugares"
description: "Lugares realistas para los videos de truco 3D, hechos solo con código en Blender: diez técnicas, orden de trabajo y control. Usala al elegir, armar o mejorar el lugar donde se juega un partido."
---

# Truco: los lugares

El lugar es el fondo del partido. Cartas, caras, cámaras, paneles y sonido están en truco-render, y esas reglas mandan.

Valentín pidió **un lugar distinto en cada partido**, para que no sea monótono, y que se basen en un video de Instagram de @aipractically (DhYAcN0BPSK): una escena plana hecha con código que se vuelve realista sumando diez técnicas, una por vez, y termina pasando de la hora dorada a la noche. Se copia la técnica, nunca esa escena (cabaña, lago y cascada).

## 1. Elegir el lugar
- Tiene que ser un lugar donde de verdad se jugaría al truco, y que se reconozca en un segundo. Ideas para proponerle: quincho en el campo, vereda de barrio a la noche, bodegón, orilla de un lago en el sur, terraza con la ciudad atrás, club de barrio, camping, estancia con galería.
- No repetir el del video anterior. El patio con parrilla ya se usó. Anotar en el repo qué lugar usó cada video.
- Cambian fondo, mesa, sillas, objetos, luz y sonido de ambiente. No cambian las cartas, la medida de la mesa ni la ronda de jugadas.
- Sin marcas ni logos reales, sin mate.

## 2. Las diez técnicas
El video las muestra en Three.js. Nosotros renderizamos en Blender, así que se traducen:

| Técnica | Qué logra | En Blender | Dónde usarla |
|---|---|---|---|
| 1. Relieve (displacement) | Lo liso pasa a tener forma real | Modificador Displace o desplazamiento del material, con malla subdividida | Cerros, piedra, tierra, paredes viejas |
| 2. Texturas procedurales | Materiales con vetas, manchas y desgaste | Nodos Noise, Voronoi y Wave mezclados por altura e inclinación | Madera de la mesa, ladrillo, revoque, piso |
| 3. Follaje con recorte | Hojas de verdad, no conos verdes | Planos con textura de hoja y canal alfa | Árboles, enredaderas, macetas |
| 4. Copias por miles (instancing) | Un pastizal con pocas matas | Geometry Nodes: Distribute Points on Faces + Instance on Points, con giro y tamaño al azar | Pasto, flores, hojas caídas, piedritas |
| 5. Sombras suaves | El sol se siente y las cosas se apoyan | Sol con ángulo mayor que cero, luces de área | Todo el lugar |
| 6. Luz que atraviesa (subsurface) | Hojas y pétalos encendidos a contraluz | Translucent BSDF en hojas; Subsurface en piel, cera y telas | Plantas y personajes |
| 7. Reflejos | El agua y lo pulido son un espejo | Rugosidad baja | Lago, piso mojado, vasos, botellas |
| 8. Normales animadas | El agua se mueve | Noise 4D al nodo Bump, animando W | Agua, pileta, charcos |
| 9. Niebla con volumen | Profundidad y aire de hora dorada | Volume Scatter; si tarda mucho, pase Mist en composición | Fondos lejanos, humo de la parrilla |
| 10. Luces que brillan (emisión y bloom) | Ventanas y lámparas encendidas | Material Emission + nodo Glare en composición | Guirnalda, faroles, ventanas, brasas |

No hace falta usar las diez. Un bodegón no lleva pasto ni agua: ahí pesan 2, 5, 7 y 10.

## 3. Orden de trabajo
1. **Bloques grises:** mesa, sillas, fondo y cámaras de truco-render. Primero que el encuadre funcione.
2. **Formas grandes:** relieve y fondo.
3. **Materiales.** Lo que está cerca de la cámara se lleva el detalle: mesa, piso, sillas.
4. **Vegetación y objetos chicos**, copiados.
5. **Luz:** sol o lámpara principal, relleno para las caras, luces de ambiente.
6. **Aire:** niebla, brillo y partículas (luciérnagas, humo, polvo).
7. **Las tres horas** del partido: tarde, atardecer y noche, probadas en el mismo lugar. En un lugar cerrado cambia lo que entra por la ventana y las lámparas que se prenden.

Después de cada paso, un cuadro de prueba comparado con el anterior. Si una técnica no se nota, se saca: solo suma tiempo de render.

## 4. Que el lugar no tape el juego
- Lo primero que se mira son las cartas y las caras. El fondo va menos contrastado y un poco fuera de foco.
- Cartas legibles en las tres horas, sin reflejos ni sombras de hojas encima.
- El brillo nunca quema las cartas, los paneles ni los textos.
- Movimiento de fondo lento y suave (hojas, agua, humo). Nada que parpadee ni ruido cuando la cámara se mueve.
- La niebla no lava las caras.
- El fondo no se deforma alrededor de las cabezas, que van en capa aparte.

## 5. Tiempo de render
- Medir un cuadro final antes de lanzar el partido entero y multiplicarlo por los cuadros. Si no entra en las máquinas de GitHub, lo primero que se achica es el volumen, después el pasto lejano y la subdivisión.
- Lo que no se mueve se renderiza una vez por cámara y por hora.
- Pasto y árboles van como copias, nunca como mallas sueltas.
- Semilla fija en todo lo que se reparte al azar: el pasto no puede saltar entre un cuadro y otro ni entre máquinas.

## 6. Antes de mostrarlo
- Un cuadro por cámara y por hora, a tamaño completo.
- ¿Se reconoce el lugar? ¿Es distinto del anterior? ¿Se leen las cartas? ¿Las caras tienen luz pareja? ¿Nada flota ni atraviesa otra cosa?
- También en vertical, para los shorts.
- Mostrarle a Valentín una prueba corta del lugar antes de renderizar un partido entero.