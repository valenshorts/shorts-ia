# Que hace la musica en cada momento de cada video (tiempos de la voz y de los golpes de la animacion)
# capas por escena: b bombo/redoblante  h platillos  p percusion  B bajo  g guitarra  k teclado  m melodia  v vientos  c palmas  s sigiloso (aro en vez de tambor)
PING=dict(n='ping',T=[3.96,8.52,12.92,19.0,23.3,29.02,33.0],END=38.8,bpm=dict(funk=107.5,cumbia=94.75,hiphop=93.25,disco=122.25),
 capas=['bhBgpck','bhBg','bhBkpg','bhBgkpcvm','hBk','shBpg','bhBgkpcvm','bhBgkpcvm'],
 frenos=[(2.42,3.42,'nada'),(7.24,8.24,'nada'),(10.80,11.28,'nada'),(17.32,18.46,'nada'),(27.80,28.72,'nada'),(30.96,32.50,'nada'),(33.84,34.76,'nada'),(37.38,99,'nada')],
 golpes=[(0,.8),(2.42,1),(7.0,.7),(10.80,1),(17.28,1),(27.78,.8),(30.94,.9),(33.86,1),(37.36,.9)],
 llega=[1,2,3,4,5,6,7],motivo=[2,4,7],redoble=(33.02,33.8),filtro=[(19.0,21.62,650,2600)],fiesta=[(34.76,37.36)],remate=38.24,fin_mus=99)
MANT=dict(n='mant',T=[4.28,9.88,14.84,20.32,24.64,30.49,34.70],END=41.8,bpm=dict(funk=110.5,cumbia=99.5,hiphop=84.75,disco=124.5),
 capas=['bhBgpck','bhBg','bhBk','shBpg','bhBgpk','bhBgkpcvm','shBpk','bhBgkpcvm'],
 frenos=[(3.34,4.0,'nada'),(8.28,9.32,'nada'),(12.22,13.74,'nada'),(17.68,19.2,'nada'),(23.38,24.36,'nada'),(29.20,30.2,'nada'),(32.42,33.36,'nada'),(35.94,36.70,'nada'),(38.28,38.82,'nada'),(40.34,99,'nada')],
 golpes=[(0,.8),(3.36,1),(6.97,.6),(8.30,1),(12.24,1),(17.72,1),(18.55,1),(23.42,1),(29.18,.8),(32.44,.9),(35.98,1),(38.26,.7),(40.36,1)],
 llega=[1,2,3,4,5,6,7],motivo=[2,5,7],redoble=(7.2,8.2),filtro=[(9.88,14.30,900,1300)],fiesta=[(38.82,40.32)],remate=41.06,fin_mus=99)
