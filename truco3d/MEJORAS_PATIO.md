# Proyecto Truco: Claude vs ChatGPT en 3D (estado al 09/12/2026)

Videos de truco argentino jugado por IAs, hechos con código: Blender (render 3D) + Python (montaje, audio) +
ElevenLabs (voces, por un workflow de GitHub). El código vive en el repo **valenshorts/shorts-ia**, carpeta `truco3d/`
(en esta carpeta va una copia en `codigo/`). Primer paso en un chat nuevo: leer este archivo y `codigo/truco3d/README.md`.

## Cómo le gusta a Valentín (reglas que salieron de sus correcciones)
- **Jugadas con sentido, siempre.** Las cartas salen al azar, pero cada jugada tiene que ser la que haría un buen
  jugador según el marcador. Revisar mano por mano antes de renderizar; si la simulación hace una pavada, se corrige
  a mano y el marcador sale de lo que pasa. Errores que ya marcó (no repetir):
  - Cantar truco teniendo un punto para ganar (a 14 de 15 no se canta: el rival te retruca y si gana se lleva 3).
  - No cantar falta envido con 30 estando 27-27; cantar truco con 29 de envido y basura.
  - No querer un truco con un tres jugado y un dos en la mano.
  - **El tanto lo dice primero el que es mano.** Nada de "decí vos" si sos mano.
  - "El envido está primero" ya es cantar envido: si después dice "real envido", no tiene sentido. O canta envido,
    o canta real envido directo.
  - Truco ganado = 2 puntos aunque con eso pase de 15 (el anotador corta en 15, pero se suman los 2).
- **Diálogo argentino de verdad**, natural, con jerga de truco ("vení", "son buenas", "quiero retruco", "parda",
  "entrar como caballo", "arrugar"). Nunca "chatarra" (nadie lo dice). Nada robótico. Estabilidad de voz 0.35.
- **Como un partido grabado:** las cartas que se tiran se ven sobre la mesa (sin carta gigante en el medio); el tanto
  se muestra en la mesa; las cartas jugadas quedan en la mesa hasta que termina la mano (nunca desaparecen).
- **El mazo a la derecha del que reparte** (cambia de lado cada mano).
- Recuadro chico con las 3 cartas de cada uno para el espectador (las jugadas, apagadas).
- Nada encima de la cara de los personajes; nada que se pise. El final, corto.
- Prohibido: "Publicar ahora" en TikTok, publicar formatos nuevos sin que Valentín los vea, tocar tokens/secretos.

## Formato "truco en el patio" (estilo Santi Fiorino, el que más le gustó)
Referencia: https://www.youtube.com/watch?v=-Poq4ho22Ek
- **Horizontal 16:9 a 15** (video largo, ~7 min) + **cortes verticales** de las manos picantes (Shorts/TikTok).
- Patio de día después del asado: parrilla de ladrillo con brasas y chorizos, mesa de plástico roja grande,
  cerveza, sifón, vasos, limonero, ropa colgada, sillas blancas.
- Personajes: disco con cara (Claude naranja, GPT verde) con cuerpo, cuello, brazos y guantes blancos apoyados en la
  mesa al lado de sus cartas.
- **Relator** al principio (presenta el patio y a cada uno con un cartelito: "Cuenta todo. Miente poco." /
  "Canta todo. Miente mucho.") y portada "TRUCO EN EL PATIO".
- **Pensamientos con voz**: plano desde los ojos del que piensa (el rival enfrente, sus cartas en primer plano) y
  globo de su lado. En vertical, el globo va debajo de la cara.
- HUD horizontal: paneles a los costados (nombre + 3 cartas), anotador con palitos arriba al centro, subtítulos abajo
  con karaoke, cantos grandes.
- Partido 2 (el que se hizo): gana Claude 15-12 en 9 manos (se pone 13-8, GPT remonta a 13-12, la última la gana con
  una parda). Shorts: mano 3 (vale cuatro), mano 8 (la remontada), mano 9 (la última).

## Cómo se hace un partido (comandos, desde la raíz del repo)
1. Simular cartas: `python3 truco3d/partido.py` (genera `truco3d/partidos/partidoN.json`; el "cerebro" calcula
   jugadas por probabilidad de ganar el partido). Revisar las jugadas.
2. Guion: copiar `truco3d/guiones/partido2/armar.py` → escribir manos, diálogos, pensamientos (`pensamiento_antes`),
   puntos. El script valida que las cartas tiradas sean de la mano y que el marcador dé lo esperado.
   `python3 truco3d/guiones/partidoN/armar.py` → m00.json (presentación) … mNN.json.
3. `python3 truco3d/partido_video.py partidoN voces` (workflow `voces_truco.yml`: Claude = voz clonada de Valentín,
   GPT = voz argentina, relator = `argentina_relator`; pensamientos van como líneas i+300 / i+600).
4. `python3 truco3d/partido_video.py partidoN render` (Blender, 960x540, ~2-3 h con 2 núcleos).
5. `python3 truco3d/partido_video.py partidoN montaje` → `partidoN_completo.mp4` (1920x1080, CRF 16).
6. Cortes verticales: `python3 truco3d/guiones/partido2/cortes.py` (elige manos y cold open), copiar `voces/` de la mano,
   `python3 truco3d/hacer.py truco3d/guiones/partido2/vNN.json render` y `… final`.
7. Antes de entregar: mirar `control/hoja.jpg` de cada mano (cartas, mazo, caras, textos).

## Archivos clave
| Archivo | Qué hace |
|---|---|
| `truco3d/escena.py` | Escena Blender: set `bar` o `patio`, personajes, cartas, cámaras (`CAMS` vertical, `CAMS_H` horizontal: WIDE, MESA, CU_*, POV_*, MESA_BAJA), mazo según quién reparte |
| `truco3d/trabajos.py` | Lista de cuadros a renderizar por mano (en el patio, primeros planos por jugada, no compartidos) |
| `truco3d/montaje_h.py` | Montaje horizontal (paneles, anotador, globo, relator, rótulos, portada, audio de patio) |
| `truco3d/montaje.py` | Montaje vertical v3 (Shorts) |
| `truco3d/hacer.py` | Una mano: voces / render / prueba / final |
| `truco3d/partido_video.py` | Partido entero: voces de todas las manos en una corrida, render, montaje y concatenado |
| `truco3d/partido.py`, `cerebro.py` | Simulador y cerebro (probabilidad de ganar, envido humano) |
| `.github/workflows/voces_truco.yml` | Voces ElevenLabs (inputs voz_gpt, voz_narrador, estabilidad) |
| `truco3d/CANAL.md` | Plan del canal aparte de truco (cola propia, workflows de subida y conexión) |

Cartas: "Baraja española completa" de Basquetteur, Wikimedia Commons (CC BY-SA 3.0): crédito siempre.

## Para los próximos videos (Valentín, 09/12 tarde: el partido 2 quedó "perfecto para subir")
**Mentiras y apuradas (que sea más divertido, pero sin abusar: un par de manos por partido):**
- Mentir más con el envido: si el mano no canta, el pie puede cantar real envido o falta envido sin nada.
- Apuradas en cadena: por ejemplo, GPT tiene 3 de envido y Claude 7; Claude tira sin cantar, GPT lo apura con
  envido, y Claude, sin nada, le sube con envido otra vez, real envido o falta envido.
- Apurar con truco o retruco en la última baza, tirando la última carta sin tener nada.
- **Obligación de cantar:** si el rival está a un punto de ganar (ej. GPT 12 vs Claude 14), GPT TIENE que cantar truco
  aunque no tenga nada: si Claude no quiere, GPT suma uno, y si quiere, Claude igual ganaba con cualquier mano.
  (En el partido 2 no lo cantó: corregir esa lógica en el cerebro.)
**Cantos más reales:**
- Nada de vale cuatro con un 2 y un 3: es muy poco. Que la mano se vaya desarrollando (ver una o dos bazas) antes de
  retrucar o pedir vale cuatro, salvo con cartas muy fuertes (ancho de espada, de basto, sietes bravos).
**Visual:**
- Anotador mejor, más lindo, como el del video de Santi Fiorino (pizarra o anotador de papel con fósforos/palitos
  dibujados de verdad, que se tachan al sumar).
- Tipografía más linda y **minimalista**: menos cosas en pantalla, menos contornos gruesos, una o dos fuentes como
  mucho, jerarquía clara.
**Partido "real" con 2 IAs de verdad (Valentín preguntó si se puede: SÍ):**
- Un árbitro en Python reparte al azar y le pasa a cada IA SOLO lo que puede ver (sus 3 cartas, las de la mesa, el
  marcador, lo cantado). Claude (API de Anthropic) y ChatGPT (API de OpenAI) deciden cada jugada por su cuenta y
  devuelven la jugada + una frase para decir + un pensamiento. El árbitro valida que sea legal y registra todo en
  `partidos/partidoN.json`; de ahí sale el guion y el video con el pipeline de siempre.
- Necesita las claves de API (Anthropic y OpenAI) como secretos de GitHub y correr en un workflow. Cuesta centavos
  por partido. Ventaja: "nadie arregló nada", el resultado es real (bueno para el título y para el canal).

## Pendiente
- Que Valentín cree el canal de truco ("Truco de Máquinas" / "IA Truquera") y corra el workflow
  "Conectar canal de truco". Recomendación: partido largo + shorts en ese canal (el short enlaza al video largo
  solo dentro del mismo canal, y Boludatos tiene otro público).
- Partido 2 y sus 3 shorts: OK de Valentín para publicar (09/12). Falta decidir dónde (canal de truco o Boludatos).
- Ideas para mejorar los shorts: que duren 35-45 s (hoy 54-59), gancho todavía más fuerte, serie de revanchas a 30
  votadas en comentarios, sumar Gemini y Grok (torneo).
- La final vieja 177 (cola del 31/12) tiene jugadas sin sentido: rehacer o sacar.
