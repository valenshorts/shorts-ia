# Antes del ladrillo: por dónde seguir (26/12/2026, 15:00)

> **Traspaso de Claude Duet (26/12/2026): leer `arquitectura3d/TRASPASO_DUET.md` antes de seguir. Cuando sus pendientes estén cerrados, borrar esta línea y el archivo.**

Reglas: publicar rápido y seguido, siempre con miniatura en todas las plataformas. Sin puteadas. Valentín pone contraseñas y códigos.

## Falta
1. **La escalera en Instagram** (YouTube https://youtube.com/shorts/l06xzgW6hRY, TikTok y Facebook ya están programados para el 26/12 a las 19:00).
   Instagram NO quedó vinculado a la página de Facebook, así que se publica directo desde instagram.com (la web no programa).
   Video y portada: `arquitectura3d/publicar/`.
2. Miniaturas de los 4 Shorts de YouTube: Valentín tiene que verificar el teléfono en youtube.com/verify.
3. Lunes 28/12 a la mañana: los 3 mensajes aprobados, por Instagram. Están en la "Hoja de ruta". Los otros 6 esperan su OK.
4. Actualizar la Hoja de ruta. Fiverr: alrededor del 4/1.

## Trucos del navegador
- Claude in Chrome, el Chrome con las cuentas de la marca: "Browser a7b5". El "Browser 462c" es el perfil personal: no usar.
- Una pestaña y un sitio por tanda. file_upload acepta hasta 3,8 MB: cortar el video (`split -b 3600000 -d -a 2`),
  inyectar un input propio con aria-label, subir las partes de a una, unirlas con `new Blob(partes)` y chequear el tamaño
  exacto, ponerlas en el input de la página con DataTransfer y disparar `change`.
- Instagram web: Publicación > subir > recorte 9:16 > Siguiente > portada > Siguiente > texto > Compartir.
- Vincular Instagram con Facebook: Business Suite abre una ventana aparte. Si se pisa `window.open` para que no pase
  medidas, se abre como pestaña común y se puede manejar ("Iniciar sesión como antesdelladrillo").
