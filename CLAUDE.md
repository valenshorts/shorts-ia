# Boludatos (ex "El Porqué de Todo") — lo único que hay que leer al arrancar

Canal de Shorts de curiosidades con puteadas argentinas (YouTube @elxqdetodoyt, IG/TikTok @elporquedetodo.ok).
Todo lo mecánico lo hace `canal.py` (está en este repo). **Primer comando de cada chat: `python3 canal.py estado`**
(cola de YouTube, id libre, día libre, grilla de TikTok, pedidos, corridas en rojo y notas pendientes).
No leer los docs viejos del proyecto de Claude salvo que haga falta algo puntual: el estado y las reglas viven acá.

## Hacer un video (pedido de Valentín o de un seguidor)
1. `python3 canal.py nuevo "tema" [--pedido Nombre]` → arma carpeta, ids, día, censura y playlist.
2. Completar primero el `storyboard.json` (guion, keywords, sfx, idea) y correr `python3 canal.py guion <c>`:
   si dice RECORTAR, recortar ahí (35-55 s) ANTES de dibujar. Recién después el `film.js`.
   Antes de dibujar: `python3 canal.py dibujos <palabra>` (perro, dog, sea, brain…) para reusar dibujos hechos.
   En el film.js, solo la línea de abajo del titular admite `*resaltado*` (en la de arriba se ven los asteriscos).
3. `python3 canal.py todo <c>` (valida, sube, arma, espera, revisa). Mirar `hoja.png` solo si dice MIRAR
   o para chequear una vez el dibujo. Valentín ve el video antes de publicar si es un estilo nuevo.
4. `python3 canal.py publicar <c>` (también marca hecho el pedido).
5. TikTok: `python3 canal.py tt archivo <c> [DD/MM HH:MM] …`. Desde 04/12 sube el video ORIGINAL en calidad máxima,
   cortado en partes de 3,5 MB (file_upload no acepta más de ~3,8 MB). NUNCA volver a comprimir a 720p: se veía mal.
   Por video: pestaña nueva en tiktokstudio/upload → correr `js a` (crea inputs "parte N") → `find "parte N"` +
   `file_upload` de cada parte → correr `js c` (pega las partes, las mete en el input de TikTok y programa) →
   esperar ~10-12 min la revisión y leer `window.__st` hasta "OK … programado". UNA pestaña a la vez y no tocar
   "Programar" a mano (el cartel ofrece "Publicar ahora"). Al final, el `tt marcar …` que imprime.
   Si Valentín lo sube a mano: `python3 canal.py tt manual <c>` (original a outputs + descripción). `tt plan` = huecos.
6. Al terminar el chat: `python3 canal.py nota "…"` para lo pendiente y `python3 canal.py cierre`.

## Fórmula ganadora (08/12, pedido de Valentín: TODOS los videos nuevos así)
TikTok: panda (123) y cucaracha (113), ~1 millón de vistas CADA UNO: son el modelo. Después, lejos: ajolote, carpincho,
caracol, Messi, mosquitos (`stats/tiktok_top.md`, números de vidIQ desactualizados). IG: panda 43.600. YouTube: ornitorrinco. Temas que rinden: bichos con un rasgo extremo/asqueroso o un
superpoder, pedidos con nombre, mitos que te desarman. Física/química/cuerpo rinden menos. Leer los guiones (`demo/manual/{cucaracha,panda,ornitorrinco}_putead*/storyboard.json`) antes de escribir. Lo que tienen:
- El protagonista es UN bicho/cosa con algo extremo o asqueroso, tratado como un personaje chanta: las puteadas van
  contra él ("la hija de puta más indestructible del planeta", "el muy forro", "hasta el dedo es chanta").
- Primera frase = el dato más fuerte + puteada al protagonista, sin intro. Nada de "hoy te cuento".
- 7-8 frases cortas, un dato por frase, cada una con remate. Humor escatológico/absurdo cuando el dato lo da (caga 40 veces por día).
- Cierre que se da vuelta hacia el espectador ("y esta forra sigue acá, en tu cocina", "vos estás bien, gil").
- El llamado "Escuchame, forro:" es opcional: los tres mejores no lo tienen.

## Reglas de contenido
- Arranca fuerte: dato + puteada al protagonista (ver fórmula). El llamado zarpado ("Escuchame, forro:") es opcional, variando.
- Puteadas casi en cada frase, re picantes y variadas (la concha de la lora, la puta madre, forro de mierda, sorete,
  cabeza de termo, gil de goma, papafrita, zapallo, mamerto, pelandrún, chanta…). No repetir nabo/tarado/otario.
- Datos reales y verificados, de todos los temas. Nada de videos random (rechazado). Rioplatense con voseo.
- Pedidos de seguidores: nombrarlo en el video (al final o "el pelotudo de X me pidió…").
- 35-55 s. Cierre autoburlón sin silencio (`tail` 0.3). `idea.tiktok`: descripción graciosa, argentina, con remate.
- Calidad: render final CRF 16 slow (1080x1920, ~6-10 Mbps). No bajarla para ahorrar espacio.
- Visual: motor animation-studio (dibujo papel), Montserrat, todo se mueve siempre (`qa.txt` vacío), sin texto
  cortado, subtítulos sin tapar dibujos. Nada de carita en la esquina ni Remotion/Revideo/Manim.

## Prohibido
- Tocar secretos/tokens; usar Hugging Face; "Publicar ahora" en TikTok; borrar contenido sin que lo pida;
  publicar videos congelados; arrancar tandas sin que las pida; publicar 135, 136 ni 140 (exclusivo de suscriptores).

## Cómo hablarle
Rioplatense, directo, con humor. Pasos listos para copiar y pegar. Un solo archivo para mostrar videos.

## Trucos que siguen valiendo
- `gh workflow run` no anda: canal.py usa la API REST. Un workflow recién pusheado da 404 unos segundos.
- `publicar` sobre una carpeta con `video.mp4` viejo copia el viejo: si cambió el guion, `armar` primero
  (y base nueva para que se rehaga la voz).
- TikTok: pestañas de fondo miden 0 (clics no andan, JS sí); `__auto` necesita 12-15 s después de cargar el video;
  cancelar: `window.__fin=()=>{}`; borrar programado: `window.__delOld('texto')` en tiktokstudio/content.
- `ctx.arc` con radios que pueden dar negativo: `Math.max(0, …)`.
