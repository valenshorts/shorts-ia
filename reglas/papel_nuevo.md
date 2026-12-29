# Papel nuevo: armar un video

Estilo fijo desde el 22/12 (piso: el camarón mantis; "siempre mejor"). Papel con capas y cámara, minimalista.
**Subtítulo: uno solo para TODOS los videos (Valentín, 29/12), el de la estrella de mar (253):** una línea abajo, letra blanca chica, cada palabra se prende al decirse y la
palabra clave va subrayada en amarillo. Lo pone solo `2d/estilos.js`; lo que diga `est` en los dibujos viejos ya no cuenta. No volver al grueso y grande del pez gota.

## Pasos
1. `python3 canal.py nuevo "tema" [--pedido Nombre] [--estrella] [--serie] [--corto abcd]` crea todo con ESCRIBIR donde falta.
2. Guion en `demo/manual/<base>/storyboard.json` → `python3 canal.py guion <c>`.
3. Dibujo: `demo/papel_nuevo/2d/<corto>.js`, una función por escena.
   - Buscar antes qué hay hecho: `python3 papel.py piezas <palabra>`. El nombre de la izquierda va en `"libs"` de `demo/plugin/<c>/papel.json`.
   - Ejemplo para copiar la forma: `2d/pepi.js`. `K('palabra')` = segundo en que se dice; `t` = tiempo, para que todo se mueva siempre.
4. Mirar: `python3 papel.py hoja <c> [segundos…]`. Sin voz usa tiempos estimados: **no gasta nada**.
5. Sonido: `sonido/cues_<corto>.py`, con `ad('efecto', segundo, dB)`. `python3 papel.py efectos [palabra]` lista el banco (320, en `sfx/`).
   Si falta uno: `earshot make "…" -o demo/manual/<base>/sfx/nombre.wav` (se toma solo).
6. `papel.json`: `claves` (palabras resaltadas), `tema` (`papel.py temas`: nunca dos seguidos iguales) y `frenadas`
   (`["palabra", escena, corrimiento, escena_donde_vuelve, corrimiento]`; la última con `null` no vuelve hasta el remate).
7. `python3 canal.py todo <c>`: paga la voz una vez, filma en GitHub y controla. **Si dice control OK, no mirar cuadros.** Si no, mirar solo `problemas.jpg`.
8. Miniatura (ver abajo) y `python3 canal.py publicar <c>`.

Cambiar el dibujo o el sonido de uno ya hecho: editar y `canal.py armar <c>`. No gasta voz. Para probar en el chat: `papel.py armar <c>` (1 a 2 minutos).

## Reglas
- **Música baja:** unos 13,5 dB debajo de la voz (`mus` -25,5). No subirla.
- **Nunca** texto cortado, textos que se pisan ni imagen quieta: lo mide `papel.py controlar`. Lo que NO mide: un texto o un subtítulo encima de la cara del bicho.
- Reusar siempre la voz pagada (`voz_sola.m4a`).
- Muchos planos sí; voz acelerada no.
- El insulto se dibuja literal ("cabeza de termo" = cabeza de termo).

## Miniatura (todos los Shorts)
Estilo C (Valentín, 26/12): fondo crema, círculo de color, el bicho dibujado y UNA palabra en minúscula. Nada zarpada.
Agregar una línea a `MINI` en `2d/minic.js` (`v` = corto, `w` = palabra, `c` = color, `f` = dibujo) → `python3 papel.py miniatura <id>` → mirarla.
La palabra da curiosidad y no repite el título. `publicar` se niega si falta. A YouTube llega sola (`miniaturas_yt.py`); a Instagram, por `cover_url`.

Historia, tabla de videos y campañas: `demo/papel_nuevo/LEEME.md`. Largos: `demo/papel_nuevo/largo/LEEME.md`.
