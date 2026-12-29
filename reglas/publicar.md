# Publicar: YouTube, Instagram y TikTok

## YouTube (sale solo desde `ideas.json`)
- 3 Shorts por día: 09:30, 14:30 y 21:30. El orden lo decide `en_orden()` de generate.py: primero lo más atrasado, máximo 2 consejos por día.
- **Hasta 5 por día para ponerse al día con TikTok (Valentín, 29/12):** 12:00 y 19:00 (`extra_slots_ar`) se usan solo si hay 3 o más atrasados (`extra_si_atrasados`). Después vuelve solo a 3.
- Van completos. El corto (`yt_corto`) está dado de baja: no tocarlo sin OK.
- Fecha obligada: `"publicar_ar": "2026-12-25 20:00"` en ideas.json (la respetan YouTube e Instagram). Nunca un chat ni un recordatorio de Claude para publicar.
- Consejos absurdos: `"solo_youtube": true` = **solo YouTube** (29/12, Valentín: se sacaron de Instagram; a TikTok tampoco van).
- `control.py` avisa por mail si algo falló o si algo lleva más de 7 días en TikTok y falta en YouTube.

## Instagram (sale solo)
- `cola_ig.py` es la única lógica: entra lo que ya salió en YouTube o TikTok, hasta 5 por día, de 10:00 a 01:00, con 2 h y media entre dos. `python3 cola_ig.py` la muestra.

## TikTok (se programa desde el Chrome de Valentín, cuenta @boludatos.ok; **preguntarle siempre qué navegador usar** antes de abrir paneles; el confirmado el 29/12 es el fa111f19: TikTok, YouTube Studio e Instagram de Boludatos. Si no está conectado, pedirle que lo abra, sin nombres técnicos)
- 13:00 (el fuerte del día), 19:00 y 21:30. **Nunca dos a la misma hora.** Nunca "Publicar ahora".
- Texto: arranca con "Este bicho…", sin "hijo de puta", termina en pregunta. **Variar el cierre y los hashtags**: `python3 canal.py tt textos` dice cuáles se repiten.
  El texto y la portada de un video ya programado no se pueden editar.
- `python3 canal.py tt archivo <c> [DD/MM HH:MM] …` imprime los pasos y las líneas de JS. Sube el original en partes de 3,5 MB; no volver a comprimir a 720p.
- Portada: "Editar portada" → "Cargar portada" con `file_upload` → "Guardar" → recién ahí `js e`.
- Una pestaña a la vez. Esperar 12-15 s después de cargar y 10-12 min la revisión; leer `window.__st` hasta "OK … programado".
- Mirar en TikTok Studio que el título de la lista sea el texto (una vez quedó "aranas"). La lista tarda unos 2 min: no borrar el viejo hasta ver el nuevo.
- Al final: `python3 canal.py tt marcar …`. Cancelar: `window.__fin=()=>{}`. Borrar: `window.__delOld('texto')` en tiktokstudio/content, solo si él lo pide.
- Si lo sube él: `python3 canal.py tt manual <c>` o `tt semana`.

## Vuelta mensual de los virales (`virales.py`, 29/12)
- Lo que pasó las 85 mil vistas en TikTok o Instagram vuelve a salir 30 días después de su última vez, en cualquier red: mismo guion y misma voz, **la animación levemente distinta**
  (`espejo`, `baile`, `exagerado`, `cerca`: cambian cómo se mueven los bichos, los gestos, para qué lado miran y la cámara; nunca filtros ni bordes, Valentín 29/12), otra música, otro título y otro texto (`virales_textos.json`). No gasta voz.
- `virales.yml` corre los lunes: analiza, arma las que tocan esa semana (hasta 5) y las encola en YouTube; Instagram las sigue. **TikTok se programa como siempre** (`canal.py estado` las lista).
- Solo salen las animaciones aprobadas por Valentín: `config.json` → `virales.estilos_ok`. Las demás quedan armadas y no se publican.
- `python3 virales.py mes --dias 40` muestra el calendario. Un viral nuevo necesita versión en papel nuevo y dos textos en `virales_textos.json`.
- Reemplaza a `mejores.py`, que resubía el mismo archivo viejo.

## Números
- YouTube e Instagram: `stats/resumen.md` (lunes), gratis por API. TikTok: `stats/tiktok.md` cuando estén los permisos `user.info.stats` y `video.list`; mientras, TikTok Studio.
- No usar vidIQ para números propios: cobra 5 créditos por consulta y su perfil público esconde videos.
