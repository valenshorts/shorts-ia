# Sos el bicho 2: el pingüino emperador (24/12/2026). Guion aprobado por Valentín el 23/12 («hacelo y subilo»)
11:31, 1920x1080, 24 fps, -14,4 LUFS. Voz ya pagada en `demo/manual/pinguino_largo_{1,2,3}/voz_sola.m4a`: NO regenerarla.
- Calidad máxima: rama `largo-pinguino` (tramos `000.mp4`… + `mezcla.m4a`). Resultado de la subida en `youtube.json`.
- `armar.py` (une las tres voces y escribe `datos_t.js`), `efectos.py` (música por acto, ambientes y 600 efectos), `sonido.py` (mezcla; se corre dos veces: la segunda con `ref_mus.wav` = la música sola de la primera).
- `motor/`: además de lo de la tortuga, `pelenco.js` (emp = emperador adulto, poll = pichón, huevo, nada = nadando, foca, mp/mq = multitudes, carpB = carpincho con bufanda, gorrito, grito) y `psets.js` (hielo noche/alba/día/tormenta con aurora, montón con ola, colonia, bajohielo, barranco, ventisca).
  `REV=1 node shoot.js largo` prueba 9 cuadros de cada toma y avisa si falta una palabra; `hoja.py B1 B2` arma una hoja de 6 cuadros por toma.
- Quién es quién: vos = gorrito rojo, Carlos = bigote y lentes, tu viejo = corbata, tu vieja = ruleros y cartera, la ladrona = pañuelo violeta, ella = moño rosa.
- Las puteadas las tapa un grito de emperador hecho por código (dos voces que baten, `gav` en `sonido.py`).
- Música: Make Funk (HoliznaCC0), High on Loungin' (Wax Lyricist), Kaotik ice cream truck reggae (Frederic Lardon), Cumbish, I Guess What I'm Trying to Say, Nostalgic Piano, Lovely Piano Song y Romantic Inspiration (FreePD). Se dejó afuera Swingin' Richards por el riesgo de reclamo. Todo figura como CC0 en github.com/SoundSafari/CC0-1.0-Music.
