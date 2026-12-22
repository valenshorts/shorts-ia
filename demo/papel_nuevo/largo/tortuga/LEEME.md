# Sos el bicho 1: la tortuga (piloto largo, 22/12/2026). Aprobado por Valentín el 22/12; se sube con el workflow «Subir largo a YouTube» (resultado en `youtube.json`)
8:34, 1920x1080, 24 fps, -14,3 LUFS. Voz ya pagada en `demo/manual/tortuga_larga_{1,2}/voz_sola.m4a`: NO regenerarla.
- El video en calidad máxima está en la rama `largo-tortuga` (tramos `000.mp4`… + `mezcla.m4a`). Los `video_N.mp4` que hubo acá tenían los cortes de voz viejos.
- **Cortes de voz:** los tiempos de palabra de ElevenLabs se atrasan hasta 0,2 s; `armar.py` corta en el silencio medido en la onda, nunca en el tiempo de la palabra. Lo mismo al tapar puteadas: verificar con `oye.py`.
- `guion.txt` / `Guion_final.md`: texto por toma y fuentes. `datos.json`: tiempos de cada toma y palabra.
- `armar.py`: une las dos voces, mete silencios, tapa las palabrotas y escribe `datos_t.js` (tomas y subtítulos).
- `efectos.py` (ambientes, efectos y música por acto) y `sonido.py` (mezcla: cada efecto queda 3-10 dB sobre la música). Usan la librería de efectos y los temas CC0 de la sesión; la mezcla hecha está en `mezcla.m4a`.
- `motor/`: `elenco.js` (personajes: tortu, cara, gaviota, garza, cangrejo, mapache, tiburon, pez, gente, carpi), `sets.js` (playa, agua, nido en corte, contador, subtítulos), `tomasA/B.js` (una función por toma), `run_t.js`, `largo.html`, `shoot.js`, `filma.sh` (tramos de 20 s en dos procesos, ~20 min). Van junto a `engine/` y `assets/` de animation-studio. Para corregir una toma, refilmar solo su tramo.
- Música: Make Funk y Swingin' Richards (HoliznaCC0), High on Loungin' (Wax Lyricist), Cumbish, Calm Sketch for Piano y I Guess What I'm Trying to Say (FreePD). Todo CC0.
