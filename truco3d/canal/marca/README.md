# Marca del canal de truco (Proyecto Truco)

Todo el paquete visual sale de acá, por código (PIL), con la misma estética de los videos.

```
python3 truco3d/canal/marca/hacer_todo.py /tmp/marca   # perfil/, banner/, miniaturas/
```

- `marca.py`: paleta, discos-personaje planos (caras: neutral, angry, smile, surprise, smug, sweat, wink),
  cartas reales (`truco3d/cartas`, CC BY-SA 3.0: crédito siempre), logo (`NOMBRE` = las dos líneas del logo).
- `perfiles.py`: 5 fotos de perfil 800x800 + lámina de cómo se ven en chiquito.
- `banners.py`: 3 banners 2560x1440 (zona segura 1546x423 al medio) + guía + vista celular.
- `miniaturas.py`: plantillas reutilizables, se importan desde otros scripts:
  `miniatura_partido`, `miniatura_torneo`, `miniatura_mano`, `miniatura_3d`, `portada_short`,
  `pantalla_final`, `marca_de_agua`. Ejemplo:
  ```python
  import sys; sys.path.insert(0, "truco3d/canal/marca")
  from miniaturas import miniatura_partido
  miniatura_partido("mini.jpg", titulo=("EL ENVIDO", "ESTÁ PRIMERO"), marcador=("CLAUDE", 30, 28, "GPT"),
                    izq=("claude", "angry"), der=("gpt", "sweat"), sello="¡GANÓ CLAUDE!",
                    fondo="truco3d/canal/marca/renders/mesa.jpg")
  ```
- `renders/`: fotos 3D de la escena (escena.py, set bar) para fondos. Se rehacen con
  `GUION=renders/guion_render.json python3 truco3d/escena.py renders/trabajos_render.json truco3d/cartas 2560 1440 40`
  (≈18 min por cuadro a 2560x1440 en 4 núcleos; a 1280x720 ≈5 min).
- `fuentes/`: Anton, Archivo Black, Montserrat (Google Fonts, OFL).

Reglas: ningún texto encima de otro ni de una cara; máximo 2 líneas de 4 palabras en miniaturas; sin logos reales.

## Proyecto Truco en 3D (09/12)
El canal se llama **Proyecto Truco**. Logo, fotos de perfil y banners salen de renders de Blender (`marca3d.py`):
`python3 marca3d.py <logo|versus|pt|logosolo|torneo|banner> <salida.png> <ancho> <alto> <muestras>`.
Los renders quedan en `renders/` y `perfiles.py` / `banners.py` / `miniaturas.py` los usan. `marca.logo()` devuelve
`renders/logo_3d.png` si existe (si cambia el nombre, re-renderizar con `logosolo`).
