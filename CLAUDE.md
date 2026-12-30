# Boludatos: lo único que hay que leer al arrancar

Canal de Shorts de curiosidades con puteadas argentinas: YouTube @elxqdetodoyt, Instagram @boludatos.ok (antes @elporquedetodo.ok), TikTok @boludatos.ok.
Todo lo mecánico lo hacen `canal.py`, `papel.py` y `virales.py`. Correr cualquiera sin argumentos muestra la ayuda.

## Arranque (liviano: sin bajar los ~10 GB de videos)
```
git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/valenshorts/shorts-ia /home/claude/shorts-ia
cd /home/claude/shorts-ia && git sparse-checkout set --no-cone '/*' '!/truco3d/' '!/truco3d.zip' '!/boludatos3d/' '!/sitio_jugale_ia/' '!*.mp4' '!*.m4a' '!*.wav' '!*.part*' && git checkout -q
python3 canal.py estado
```
Los videos y voces que hagan falta se bajan solos.

## Leer SOLO lo que toque
| Tarea | Archivo |
|---|---|
| Escribir un guion | `reglas/receta.md`, `reglas/guion.md` y `reglas/estructuras.md` |
| Ritmo de los virales de afuera y 3 guiones de bichos sin grabar | `reglas/virales_afuera_3012.md` |
| Consejo absurdo (guion y dibujo) | `reglas/consejos.md` |
| Dibujar, sonido, armar, miniatura | `reglas/papel_nuevo.md` |
| Programar o publicar, números, vuelta mensual | `reglas/publicar.md` |
| Decisiones pendientes que dejó Duet | `TRASPASO_DUET.md` |
| Render 3D con placa gratis (Colab) | `gpu/README.md` |
| Historias de Instagram | `reglas/historias.md` |
| Videos largos | `demo/papel_nuevo/largo/LEEME.md` |
| Algo que no está en ningún lado | buscar con grep en `reglas/historial_2912.md` y `notas_archivo.md` |

## Un video, de punta a punta
`canal.py nuevo "tema"` → guion → `canal.py guion <c>` → dibujo y sonido → `papel.py hoja <c>` → `canal.py todo <c>` → miniatura → `canal.py publicar <c>`.

## Para gastar poco
- **Modelos (Valentín, 29/12):** lo simple va a los que gastan menos. Buscar o leer muchos archivos: agente `Explore` (Haiku). Pasos mecánicos ya decididos: agente `mecanico` (Sonnet).
  Guiones, diseño, código difícil y decisiones: Opus. Para algo de uno o dos comandos no abrir un agente: arrancarlo cuesta más que hacerlo.
- **No mirar cuadros si el control dio OK.** Si no, mirar solo `problemas.jpg`.
- Dibujar y corregir con tiempos estimados; la voz se paga al final y una sola vez (`canal.py voz` cuenta y frena).
- Reusar dibujos (`papel.py piezas <palabra>`) y efectos (`papel.py efectos <palabra>`) antes de hacer nuevos.
- Leer archivos por partes, nunca enteros los `.js` de dibujos.
- Al terminar: `canal.py nota "…"` para lo pendiente (con "FIJA" adelante si no tiene que vencer) y `canal.py cierre`. Las notas de más de 10 días se archivan solas.

## Reglas que no se rompen
- El insulto ES el hook: puteada en las primeras 8 palabras. Datos reales y verificados. 35-55 s. Cierre contra el espectador, completo, sin loop.
- Todo en papel nuevo, minimalista, con música baja. Nunca texto cortado, textos pisados ni imagen quieta.
- Subtítulos: siempre el de la estrella de mar (una línea, letra blanca chica, clave subrayada en amarillo; Valentín, 29/12). Lo pone solo el motor.
- Todos los Shorts con miniatura. Un estilo nuevo lo ve Valentín antes de publicar.
- Si lo pidió un SUSCRIPTOR, el video lleva cosas distintas (`reglas/guion.md`, al final).
- **Prohibido:** tocar secretos o tokens; videos con IA de Hugging Face; "Publicar ahora" en TikTok; borrar contenido sin que lo pida; arrancar tandas sin que las pida;
  publicar 135, 136, 140 o 153; truco y terror en este canal (el truco va a Proyecto Truco: `truco3d/README.md`); pagar dos veces una voz.

## GitHub
- Todo workflow nuevo lleva `sparse-checkout` (copiar `papel.yml`): un checkout entero tarda 10 min. Lo cortado por tiempo figura "cancelled".
- `gh workflow run` no anda acá: `canal.py` usa la API. Un workflow recién subido da 404 unos segundos.
- Los cambios del motor viajan con `canal.py subir`: nunca lanzar `armar` con cambios sin subir.

## Cómo hablarle
Rioplatense, directo, con humor. Pasos listos para copiar y pegar. Un solo archivo para mostrar videos.
