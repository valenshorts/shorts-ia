# Truco 3D: lo único que hay que leer para hacer un video (29/12/2026)

> **Placa gratis para renderizar (29/12, OK de Valentín):** `gpu/README.md`. El motor `duo/` anda ahí (29/12): `gpu/truco_colab.sh`, unas 4 h un largo. Si Colab no da placa, `truco.py lanzar` en GitHub, como siempre.

Lo mecánico lo hace `python3 truco3d/truco.py` (sin argumentos muestra la ayuda). El motor vigente es `truco3d/duo/`, y está en main:
no buscarlo en otras ramas. Reglas de juego, guion e imagen: skills `truco-juego`, `truco-guion`, `truco-render` y `truco-lugares`.

**Los partidos son a 30 puntos (Valentín, 30/12).** Ya es lo que juega `ia/duelo.py` solo. La falta envido vale lo que le falta al que va
ganando para llegar a 30, también en las malas. La presentación tiene que decir "a treinta" (`truco.py reglas` lo controla).
Uno a 30 son unas 16 manos, 10 minutos y 6.000 créditos de voz.

## Un partido, de punta a punta
| Paso | Comando | Quién |
|---|---|---|
| Jugarlo | `ia/duelo.py mesa` (con Gemini: `ia/silla_gemini.py`) | los modelos |
| Guion | `prueba4/lineas_<partido>.py` (copiar `lineas_gemini3.py`; lleva `RIVAL`, `LUGAR` y `VOCES`) | Claude |
| Revisar | `truco.py reglas <partido>` | solo |
| Voces | `truco.py voces <partido>` dice el costo; con `--lanzar` las graba | solo |
| Render | `truco.py lanzar <partido> largo` (a 15 eran 4 a 6 h en GitHub, a 30 calcular 10; `truco.py corridas` para ver cómo va) | solo |
| Bajarlo | `truco.py traer <partido> --largo` (control y miniatura incluidos) | solo |
| A la cola | `truco.py cola <partido> --largo --escribir` | solo |
| Shorts | `truco.py shorts <partido>`, leer los textos de `duo/shorts_<partido>.json`, `truco.py lanzar <partido> shorts` | Claude lee |
| Shorts a la cola | `truco.py traer <partido>` y `truco.py cola <partido> --escribir` | solo |

El render de los shorts necesita el largo en `canal/videos/` (de ahí toma el sonido).

## Para gastar poco
- **No mirar cuadros si `truco.py control` dio OK.** Si no, mirar solo `problemas.jpg`. Un lugar o un personaje nuevo sí se mira.
- No esperar un render con el hilo abierto: lanzarlo, programar un aviso y cerrar el turno.
- Las voces se pagan una sola vez y al final, con `truco.py reglas` en OK. Lo que más ahorra es acortar las líneas largas.
- No leer enteros los `montaje_*.py` ni `escena*.py`: buscar con grep.
- `truco.py estado` dice qué sale y qué falta: no hace falta leer `cola.json`.

Lo que sigue es la historia de los motores anteriores: leerlo solo si hace falta.

---

# truco3d — videos de truco en 3D (Claude vs ChatGPT y la serie)

Videos verticales hechos 100% por código: escena en Blender (bpy), montaje en Python (PIL + ffmpeg),
voces con ElevenLabs en GitHub. Ya salieron: **175** (mano 1, gana GPT) y **176** (la revancha, gana Claude).
**La final** (`guiones/final.json`, Claude vs ChatGPT otra vez, cartas repartidas al azar de verdad) ya usa el **montaje v3** (implementado el 08/12).

## Arrancar en un chat nuevo (lo que hay que hacer, en orden)
1. `add_repo(valenshorts, shorts-ia, access="push")`, clonar en `/home/claude/shorts-ia`, `python3 canal.py estado`.
2. Leer este README entero (no hace falta leer nada más del proyecto).
3. Si Valentín aprobó el **montaje v3**: implementarlo en `montaje.py` (ver lista) y probarlo con los renders
   de la revancha (`hacer.py truco3d/guiones/revancha.json render` los regenera si no están; tarda ~35 min) o,
   más barato, directo con el guion nuevo.
4. Escribir `truco3d/guiones/<base>.json` (copiar `revancha.json`). Validar las reglas del truco A MANO (abajo).
5. `python3 truco3d/hacer.py truco3d/guiones/<base>.json todo` (voces ~5 min + render ~35-45 min + prueba ~2 min).
   Correr el render con `run_in_background` y esperar en el mismo turno (si el turno termina, el proceso muere).
6. Mirar `control/hoja.jpg`. Si está bien: `hacer.py … final` y mandarle el mp4 a Valentín (UN archivo).
7. Con su OK, publicar (ver "Publicar").

## Partido completo (08/12)
- `partido.py [--a 15|30] [--salida truco3d/partidos/<x>.json]`: simula un partido entero con cartas al azar de verdad y
  reglas reales (envido/real/falta, "el envido está primero" (que YA es el envido: una sola línea, nunca "...: real envido"), truco/retruco/vale cuatro, mazo, pardas). Imprime el log
  y el "picante" de cada mano (para elegir Shorts).
- `cerebro.py`: las decisiones se CALCULAN: chance de ganar el partido según el marcador (programación dinámica sobre la
  distribución real de puntos por mano) + Monte Carlo de las cartas que no se ven (incluido cómo piensa el rival).
  Por eso a 27 iguales con 30 de mano canta falta, y con 29 no se manda faroles. Personalidad: ChatGPT miente más
  (`MENTIRA` en partido.py), pero solo cuando le cuesta poca chance de partido. **Nada de jugadas sin sentido**
  (Valentín, 08/12: "¿por qué va a cantar truco si está a un punto de ganar?").
- Guiones: `guiones/<partido>/armar.py` escribe un `mNN.json` por mano (diálogos a mano, cartas y puntos chequeados
  contra la simulación con asserts).
- `partido_video.py <partido> voces|render|montaje|todo`: TODAS las voces en una corrida del workflow; render mano por
  mano con los primeros planos compartidos (`CU_DIR`); un mp4 por mano (cada uno sirve de Short) + el largo concatenado.
  El partido 1 (15-13, 11 manos) tardó ~2 h de render en el contenedor (2 núcleos).
- Voces: el workflow ahora genera UNA LÍNEA POR PEDIDO (antes iban todas juntas y cada frase terminaba con tono de
  "sigo hablando"; Valentín lo notó).

## Archivos
- `escena.py`: escena Blender. Lee una lista de trabajos (json) y renderiza todo en una sesión.
  Cámaras: `WIDE`, `MESA`, `MESA_BAJA` (a ras de la mesa, para la cámara lenta), `CU_claude`, `CU_gpt`.
  Poses por jugador: `boca` 0/1, `ceja` 1 enojo / -1 arriba (seña), `sonrisa`, `sorpresa` (boca en O),
  `mirada` (abajo), `sudor`, `salto`. Jugadores: discos con cara (Claude naranja, GPT verde), **sin logos reales**.
- `trabajos.py guion.json renders/ trabajo/`: arma `trab_alta.json` (planos) y `trab_baja.json` (tiradas y reparto).
- `montaje.py salida.mp4 [voces]`: montaje completo (cold open, cantos, pensamientos, seña, mostrar envido,
  barra de probabilidad, anotador, subtítulos karaoke, música y efectos por código, humo, luz roja).
- `hacer.py`: orquesta todo (voces → render → montaje). Trabaja en `/home/claude/truco3d_trabajo/<base>/`.
- `cartas/`: baraja española clásica, 40 cartas + `dorso.png` (500x770). **Licencia CC BY-SA 3.0** (ver `cartas/LICENCIA.md`):
  el crédito va SIEMPRE en la descripción → campo `credito` en `ideas.json` (generate.py e instagram.yml lo agregan solos).
  Valentín rechazó cartas dibujadas por código: tienen que ser las del mazo de truco normal.

## Formato del guion (`guiones/*.json`)
- `base`, `puntos_inicio`, `mano` (quién es mano), `manos` ({"claude": ["1e","6c","5c"], "gpt": [...]}; palos o/c/e/b),
  `cold_open` (índice del evento que se muestra primero), `probabilidad` ([[índice_evento, %Claude], …]),
  `censura` ({"puta": "p*ta"}), `voz_gpt` (opcional, ID de ElevenLabs).
- `eventos`: `{"tipo":"titulo"}` · `{"tipo":"cierre"}` · líneas `{"quien","texto", "pose":{…}, "canto":"TRUCO",
  "accion":"repartir|tirar|mostrar", "carta":"4b", "lenta":1, "pensamiento":"…", "pensamiento_antes":"…",
  "sena":"ancho de espada", "tension":1, "puntos":{"claude":3}}`.
- Voces: Claude = voz clonada de Valentín; ChatGPT = voz de stock. Para otros personajes (Gemini, Grok) hay que
  agregar su voz al workflow `voces_truco.yml` (hoy solo sabe `claude` y `gpt`) y su color/nombre en escena y montaje.

## Reglas del truco que hay que chequear siempre (1 vs 1, sin flor, a 15 o a 30)
- Orden: 1e > 1b > 7e > 7o > 3 > 2 > 1c/1o > 12 > 11 > 10 > 7c/7b > 6 > 5 > 4.
- Envido: dos del mismo palo = 20 + valores (10-12 valen 0); si no, la carta más alta. Mentir se descubre al final.
- Falta envido: vale lo que le falta al que va ganando para llegar al final. A 15: siempre eso (12-7 → vale 3; si la
  gana el de 7 queda 10-12, NO pasa adelante; Valentín 15/12). A 30: en las malas (líder < 15) vale el partido.
  No querida de entrada: 1; después de otros cantos: lo querido antes. Fuente: reglamento oficial de los Juegos
  Bonaerenses (regla 9.2) y pagat.com/put/truco_ar.html.
- **Antes de grabar voces:** `python3 truco3d/revisar_puntos.py truco3d/guiones/<partido>` (lo corre solo
  `partido_video.py … voces`): calcula cuánto vale cada falta con el marcador, controla los marcadores dichos en voz
  alta y frena si un pensamiento dice "quedo arriba"/"gano el partido" cuando la cuenta no da.
- Truco 2, retruco 3, vale cuatro 4 (si se quiere). Gana la mano quien gana 2 de 3; el que gana una baza sale en la siguiente.

## Montaje v3 — IMPLEMENTADO 08/12 (pedido de Valentín: "hay demasiadas cosas en pantalla, subtítulos muy grandes")
Zona segura medida (TikTok/Reels/Shorts): arriba tapan las pestañas hasta y≈210; a la derecha los botones en
x>930, y 820-1560; abajo el texto y la música desde y≈1520. Hoy el marcador queda debajo de las pestañas, las
manos caen en el texto de abajo y la mano de GPT bajo los botones.
1. **Un solo HUD arriba, chico** (y 230-300): "CLAUDE 24 · 27 GPT" en una barra fina cuyo relleno ES la probabilidad
   (se fusionan marcador y "¿Quién gana?"). Los palitos solo cuando cambian los puntos (aparecen, suman, se van).
2. **Subtítulos chicos y sin caja**: Montserrat 900 de 44-48 px, máximo 2 líneas, borde negro y sombra, karaoke en
   amarillo, en y≈1300-1420. Sin el nombre (el color del texto dice quién habla: naranja Claude, verde GPT).
3. **Manos fuera de la pantalla fija**: mostrar la mano solo del que juega, chiquita y al lado de su disco, 1 s
   antes de tirar; en la mesa se ven las cartas en 3D (cámara MESA más cerca para que se lean).
4. **Máximo 2 elementos encima a la vez** (HUD + subtítulo, o HUD + canto). El canto reemplaza al subtítulo.
5. **Cantos más prolijos**: más chicos (≈150 px), sin rotar todo el tiempo; golpe de zoom + flash de 2 cuadros.
6. **Seña sin tapar la cara**: cartel arriba (y≈420) y flechas a las cejas; el disco se ve entero.
7. **Encuadre**: bajar la cámara de los primeros planos para usar el tercio de abajo (hoy es piso oscuro vacío) y
   dejar el disco centrado en y≈45 %.
8. **Cartas que se lean**: cámara MESA más cerca. El plano detalle con la carta grande quedó APAGADO (Valentín, 08/12: "que se vea la carta en la mesa y listo"); se prende con `detalle_carta: true` en el guion.
9. **Menos rojo, más contraste**: la tensión con viñeta y latido de luz, no con filtro rojo fuerte.
10. **Audio**: bajar la música cuando hablan (ducking), limitador, voces 2-3 dB más arriba.
11. **Ritmo**: pensamientos de 1,6-1,8 s, cortes en el beat; apuntar a 55-65 s (más de 60 s cuenta para Creator Rewards).
12. **Portada**: primer cuadro con el canto más fuerte y los dos discos, para la miniatura de TikTok.

## Truco en el patio — horizontal 16:9 (09/12, referencia de Valentín: el video de Santi Fiorino)
- Guion con `"formato": "h"` y `"set": "patio"` → `escena.py` arma el patio de día (parrilla de ladrillo, mesa de plástico
  roja, cerveza, sifón, limonero, sillas blancas) y usa `CAMS_H` (WIDE, MESA, CU_*, POV_*); `hacer.py` renderiza 960x540
  y monta con `montaje_h.py` (1920x1080): paneles a los costados con las 3 cartas de cada uno, anotador con palitos arriba,
  subtítulos abajo, cantos grandes.
- **Patio v2 (15/12, pedido de Valentín: "más decorado, que se vea la parrilla, cosas argentinas, reposeras")**:
  `patio_deco.py` (lo llama `escena.py` solo): parrilla abierta con brasas y asado (tira, vacío, chorizos, morcillas,
  provoleta), leña, pala y atizador, bandera en la campana, guirnalda de lamparitas, soga con camiseta celeste y blanca,
  toalla y repasador, malvones y macetas colgadas, manguera, farol, conservadora, cajón de cerveza, reposera de fondo y
  sillas de lona a rayas. `"decorado": 1` en el guion = el patio viejo.
- **Bebida de la mesa** (campo `"bebida"` del guion, igual en todas las manos): `"fernet"` (fernet con coca),
  `"mate"` (mate, termo, yerba y bizcochitos), `"quilmes"` (litros ámbar, etiqueta celeste y blanca, sin logo) o
  `"cerveza"` (la vieja con sifón). Si falta, se elige sola por el nombre de la carpeta del partido. Ir variando.
- **Cantos**: si la línea tiene cartel grande de canto (verde/naranja), NO lleva subtítulo en ningún momento (15/12).
- **Cartas en pantalla**: los paneles con las cartas de cada uno aparecen recién al terminar el reparto (15/12).
- **Pensamientos con voz**: `pensamiento_antes` / `pensamiento` se mandan al workflow como líneas `i+300` / `i+600`
  (`partido_video.py`), se ven en plano punto de vista (`pov_<q>_J<n>.png`: el rival enfrente y las cartas propias en
  primer plano) con el globo del lado del que piensa. La voz va un poco apagada, sin reverb. `montaje.py` (vertical)
  también los usa si existen.
- **Relator**: líneas con `quien: "narrador"` (+ `plano`: wide_pre / cu_claude / cu_gpt / mesa, y `rotulo` opcional).
  Voz: input `voz_narrador` del workflow (`argentina_relator` = segunda voz argentina, distinta de la de GPT).
- Partido 2: `guiones/partido2/armar.py` (m00 presentación + m01…m09; cartas de la simulación, jugadas revisadas a
  mano) y `cortes.py` (v03, v08, v09 = Shorts verticales con cold open, mismas voces y mismo set).
- Correr: `python3 truco3d/partido_video.py partido2 voces|render|montaje`. Los cortes: copiar `voces/` de la mano y
  `CU_DIR=…/partido2v_cu python3 truco3d/hacer.py truco3d/guiones/partido2/vNN.json render` + `final`.

## Estilo Santi (15/12, Valentín lo eligió para el partido 4)
- Guion con `"estilo_video": "santi"` (además de `formato: h`, `set: patio`, `bebida`, `apodos`). `hacer.py` usa
  `trabajos_santi.py` + `montaje_santi.py`; el plan de tomas está en `santi_plan.py` (lo comparten los dos).
- Tomas en PRIMERA PERSONA con cámara quieta (`POVS_claude` / `POVS_gpt` en escena.py): cuando habla uno se ve con los
  ojos del otro (sus cartas en la mano, abajo, del lado contrario a las botellas); los pensamientos, con los ojos del
  que piensa; al tirar, la carta vuela vista por el rival; después de un canto con tensión, reacción del otro.
  Cada imagen se renderiza una vez (boca cerrada/abierta); el montaje pone el movimiento. Las cartas en vuelo sí van
  cuadro por cuadro: una mano de 60 s son ~125 renders.
- HUD: apodos con las 3 cartas a los costados (después del reparto), anotador de papel arriba a la derecha,
  parlante en el que habla, subtítulos chicos del lado libre, cantos grandes SIN subtítulo, globo de pensamiento abajo.
- Partido 4: `guiones/partido4/armar.py` (semilla 931931, gana Claude 15-14). Render: workflow "Truco partido en 1080"
  con `partido=partido4` (el job de montaje ya elige trabajos_santi.py).

## Publicar (como 175 y 176)
- Carpeta `demo/plugin/<base>/` con `video.mp4`, `plugin.json` ({"base","id"}) y `qa.txt` vacío; `demo/manual/<base>/storyboard.json`
  con el bloque `idea` (incluido `credito`); `manual/<id>.mp4`; entrada en `ideas.json` con `desde` (indent 2) después
  de los puteadores pendientes. **No** usar `canal.py publicar` (re-armaría con plugin.yml): commit + push a mano.
- Instagram lo sube solo cuando sale en YouTube. TikTok: `canal.py tt archivo <base> DD/MM HH:MM` (19:00 rinde más) o lo sube Valentín.
