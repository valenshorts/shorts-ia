# Placa de video gratis (Google Colab) para los renders 3D
Valentín aprobó usarla en todos los proyectos el 29/12/2026. Es una **Tesla T4 de 16 GB en una máquina de Google**, no la de su compu. Se maneja desde su Chrome.

**Medido el 29/12** con la casa de Antes del ladrillo (`esc5.xz`, `blend7.py`, 1080 x 1920, 8 muestras): **3,3 a 4,9 s por cuadro**, contra unos 21 s en el chat.
48 s a 60 cuadros: unas 3 horas y media (cálculo, no se probó entero) en vez de 17. OptiX es clave: con CUDA y limpieza en el procesador dio 38 s donde OptiX dio 11.

## Cómo se usa
1. Chrome "Browser a7b5" > colab.research.google.com > cuaderno nuevo > Entorno de ejecución > Cambiar tipo > **GPU T4**.
2. Al conectar suele salir «No soy un robot»: **lo marca Valentín**.
3. Celda 1: `!curl -fsSL https://raw.githubusercontent.com/valenshorts/shorts-ia/main/gpu/preparar.sh | bash`
4. Celda 2: `!/content/b5/blender -b -P /content/gpu_on.py -- SCRIPT.py argumentos` (los mismos argumentos de siempre).
   Sirve para cualquier script que llame a `bpy.ops.render.render(`, él o sus módulos; no hay que tocarlo.
   Las librerías que use el script van en el Python de Blender: `!/content/b5/5.3/python/bin/python3.13 -m pip install soundfile`.
   Ejemplo: `… -- /content/blend7.py /content/esc.xz /content/base 0:2880 1080 1920 8`
5. Bajar los cuadros **antes** de cerrar: al cortarse la sesión se borra todo. Para renders largos, montar Drive y escribir ahí
   (el permiso de Drive lo da Valentín): si se corta, el mismo comando sigue donde quedó.

## Límites
- Gratis: hasta 12 horas por sesión, sin garantía de que haya placa ni de que no se corte. Dejar la pestaña abierta. Por eso **nada diario y automático depende de esto**.
- No pagar nada ni pasar a Colab Pro. No usar varias cuentas para esquivar los límites (Google lo prohíbe).
- Un solo render a la vez: si otro chat o Duet la está usando, esperar. Anotarlo en las notas del proyecto.
- El cuaderno corre código que se baja de este repo público: no poner claves en las celdas.

## Para qué, por proyecto
| Proyecto | Uso | Estado |
|---|---|---|
| Antes del ladrillo | Todos los renders (`blend7.py`) | Probado |
| Proyecto Truco | `truco3d/duo/partido.py` (motor vigente): partidos largos, más luz y muestras | Sin probar |
| BASE | `kit/estudio/base3d.py` y `videos/corto/motor.py`. La serie 3D no usa Blender | Sin probar |
| Boludatos | Escenas 3D sueltas (`boludatos3d/`). El video diario sigue igual | Sin probar |
| ICT MAZT | Transcribir sesiones largas para sacar clips | Sin probar |

Primera vez en un proyecto «sin probar»: 3 o 4 cuadros, comparar con el render de siempre y recién ahí el largo.
