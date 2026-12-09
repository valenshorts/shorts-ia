# boludatos3d — videos 3D por código para Boludatos (08/12)

Todo con Blender (bpy) y Python, sin modelos descargados. Formatos probados: bicho 3D (tardígrado),
terror interactivo "Elegí vos" (A/B en comentarios), consejo absurdo 3D. A Valentín le gustaron el terror y el absurdo.

## Pasos
1. Guion: `guiones/<base>.json` (`lineas`: texto + `plano`; terror: `mensaje`, `susto`, `gancho`, `planos_extra`,
   `final.opciones` + `final.opciones_planos`).
2. Voces: `python3 boludatos3d/voces.py <base>` (workflow voces_truco.yml; `voz` claude = voz de Valentín,
   gpt = voz argentina; una línea por pedido).
3. Render: `python3 boludatos3d/escenas.py guiones/<base>.json /home/claude/b3d_trabajo/<base>/renders 540 960 20`
   (cada escena es una función en escenas.py; el terror con niebla tarda ~1 min por cuadro).
4. Montaje: terror → `montaje_terror.py` (música de terror por código, notificación tipo iPhone, susto, A/B);
   el resto → `montaje.py`. Argumentos: guion, renders, voces, salida.mp4 [rapido].

## Reglas aprendidas
- Final corto (<1 s). Tipografías: Special Elite (subtítulos terror), Cinzel (títulos), Inter (celular) en `fuentes/`.
- Grano suave: con mucho grano el mp4 pesó 300 MB.
- En vertical el personaje tiene que entrar entero (alejar la cámara).
- GitHub no acepta archivos de más de 100 MB: para el repo, copia a ~92 MB; a TikTok va el original.
