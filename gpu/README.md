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

## Partidos de truco
Celda única: `!curl -fsSL https://raw.githubusercontent.com/valenshorts/shorts-ia/main/gpu/truco_colab.sh | bash -s todo PARTIDO RAMA` (`muestra` en vez de `todo` = unos 4 segundos de prueba).
**Medido el 29/12** con GEMINI3 (316 s, 9.479 cuadros, 1600 de ancho, 14 muestras): 1,1 s por cuadro con dos Blender a la vez y 2 con uno; GitHub, 26 s por máquina. La imagen sale igual.
Montaje: 90 s cada 4 s de video (Colab tiene 2 núcleos). Entero: unas 4 horas (cálculo) contra 4 h 53 en GitHub con 14 máquinas. Va en 20 bloques y sigue donde quedó.
**30/12, primer intento con HAIKU1:** se cortó a los 15 min por un error del bloque (ya arreglado) y, al terminar la celda, la máquina se desconectó y pidió «No soy un robot»: sin Valentín ahí no se retoma. Falta un partido entero real.
El mp4 sale con el panel de archivos de Colab (`/content/truco_sal/PARTIDO/`) o por Drive; en las celdas no van claves, así que no se sube solo a GitHub.

## Límites
- La FAQ de Colab prohíbe en el plan gratis el control remoto (SSH, escritorios) y manejarlo por fuera del cuaderno: usar siempre el cuaderno, nunca túneles.
- Gratis: hasta 12 horas por sesión, sin garantía de que haya placa ni de que no se corte. Dejar la pestaña abierta. Por eso **nada diario y automático depende de esto**.
- No pagar nada ni pasar a Colab Pro. No usar varias cuentas para esquivar los límites (Google lo prohíbe).
- Un solo render a la vez: si otro chat o Duet la está usando, esperar. Anotarlo en las notas del proyecto.
- El cuaderno corre código que se baja de este repo público: no poner claves en las celdas.

## Para qué, por proyecto
| Proyecto | Uso | Estado |
|---|---|---|
| Antes del ladrillo | Todos los renders (`blend7.py`) | Probado |
| Proyecto Truco | `truco_colab.sh` (motor `truco3d/duo/partido.py`): largos | Probado con 4 s, falta un partido entero |
| BASE | `kit/estudio/base3d.py` y `videos/corto/motor.py`. La serie 3D no usa Blender | Sin probar |
| Boludatos | Escenas 3D sueltas (`boludatos3d/`). El video diario sigue igual | Sin probar |
| ICT MAZT | Transcribir sesiones largas para sacar clips | Sin probar |

Primera vez en un proyecto «sin probar»: 3 o 4 cuadros, comparar con el render de siempre y recién ahí el largo.
