// Sonido del sitio: música de fondo, efectos y voces (Web Audio, con volumen por canal).
// Los navegadores no dejan sonar nada hasta el primer toque del usuario: se desbloquea solo en ese momento.
const Sonido = (() => {
  const CLAVE = 'proyecto_truco_sonido';
  const cfg = Object.assign({ musica: 0.3, efectos: 0.8, voces: 0.95, mudo: false, miVoz: 'auto' },
    (() => { try { return JSON.parse(localStorage.getItem(CLAVE)) || {}; } catch { return {}; } })());
  const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify(cfg)); } catch {} };
  // Ronda 9: la música de fondo arranca apagada para todos (a Valentín no le gustó); se prende con la nota.
  if (cfg.v !== 9) { cfg.v = 9; cfg.musicaAntes = 0.3; cfg.musica = 0; guardar(); }
  // 18/12: con las pistas nuevas que hizo Valentín, la música arranca prendida y bajita (se apaga con la nota).
  if (cfg.v !== 10) { cfg.v = 10; cfg.musicaAntes = 0.3; cfg.musica = 0.3; guardar(); }
  // 18/12: Valentín pidió sacar su voz del juego. Quien la tenía elegida pasa a una voz automática.
  if (!cfg.miVoz || cfg.miVoz === 'vos') { cfg.miVoz = 'auto'; guardar(); }

  let ctx = null, master, gMus, gEf, gVoz;
  const buffers = {}, pedidos = {};
  let pistaActual = null, fuenteMus = null, gPista = null, pistaPedida = null;
  const oyentes = [];

  function crear() {
    if (ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    master = ctx.createGain(); master.connect(ctx.destination);
    gMus = ctx.createGain(); gEf = ctx.createGain(); gVoz = ctx.createGain();
    [gMus, gEf, gVoz].forEach(g => g.connect(master));
    aplicar();
  }
  function aplicar() {
    if (!ctx) return;
    master.gain.value = cfg.mudo ? 0 : 1;
    gMus.gain.value = cfg.musica; gEf.gain.value = cfg.efectos; gVoz.gain.value = cfg.voces;
    oyentes.forEach(f => f(cfg));
  }
  // primer gesto del usuario: crear/despertar el contexto y arrancar la música pedida
  const desbloquear = () => {
    crear();
    if (!ctx) return;
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {} // suena aunque el iPhone esté en silencio
    const seguir = () => { if (pistaPedida && pistaActual !== pistaPedida) musica(pistaPedida); };
    if (ctx.state !== 'running') ctx.resume().then(seguir).catch(() => {}); else seguir();
  };
  // llamada entrante / app en segundo plano: pausar y retomar
  document.addEventListener('visibilitychange', () => {
    if (!ctx) return;
    if (document.hidden) ctx.suspend().catch(() => {});
    else ctx.resume().catch(() => {});
  });
  ['pointerdown', 'keydown', 'touchend'].forEach(ev => window.addEventListener(ev, desbloquear, { passive: true }));

  function cargar(url) {
    if (buffers[url]) return Promise.resolve(buffers[url]);
    if (!pedidos[url]) {
      pedidos[url] = fetch(url).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })
        .then(a => new Promise((ok, mal) => ctx.decodeAudioData(a, ok, mal)))
        .then(b => (buffers[url] = b))
        .catch(() => (buffers[url] = null));
    }
    return pedidos[url];
  }
  function sonar(buf, destino, vol = 1, demora = 0, vel = 1) {
    if (!buf || !ctx) return null;
    const s = ctx.createBufferSource(); s.buffer = buf; s.playbackRate.value = vel;
    const g = ctx.createGain(); g.gain.value = vol;
    s.connect(g); g.connect(destino); s.start(ctx.currentTime + demora);
    return s;
  }

  // ===== Efectos =====
  function efecto(nombre, { vol = 1, demora = 0, vel } = {}) {
    if (!ctx || ctx.state !== 'running') return;
    const v = vel ?? (0.94 + Math.random() * 0.12); // leve variación para que no suene repetido
    cargar(`audio/sfx/${nombre}.mp3`).then(b => sonar(b, gEf, vol, demora, v));
  }
  const precargar = lista => { if (ctx) lista.forEach(n => cargar(`audio/sfx/${n}.mp3`)); };

  // ===== Voces (en fila: nunca se pisan dos) =====
  let cola = Promise.resolve(), pendientes = 0;
  const VARIANTES = {};
  const DOS_TOMAS = ['flor', 'conflor']; // estos tienen dos tomas en todas las voces
  function voz(personaje, clave, { espera = 2500 } = {}) {
    if (!ctx || ctx.state !== 'running' || !personaje) return Promise.resolve();
    pendientes++;
    // algunos cantos tienen dos tomas y se elige una al azar para que no suene siempre igual
    if ((VARIANTES[personaje]?.includes(clave) || DOS_TOMAS.includes(clave)) && Math.random() < .5) clave += '_b';
    const url = `audio/voces/${personaje}/${clave}.mp3`;
    const p = cargar(url), pedido = Date.now();
    cola = cola.then(() => p).then(b => new Promise(ok => {
      if (Date.now() - pedido > espera) return ok(); // llegó tarde: se descarta para no hablar a destiempo
      const s = sonar(b, gVoz, 1);
      if (!s) return ok();
      // la música baja un poco mientras alguien habla
      if (gPista) { gPista.gain.cancelScheduledValues(ctx.currentTime); gPista.gain.setTargetAtTime(0.45, ctx.currentTime, 0.05); }
      s.onended = () => { if (gPista && pendientes <= 1) gPista.gain.setTargetAtTime(1, ctx.currentTime, 0.3); ok(); };
      setTimeout(ok, b.duration * 1000 + 400); // por las dudas
    })).then(() => new Promise(ok => setTimeout(ok, 80))).finally(() => pendientes--);
    return cola;
  }
  const hablando = () => pendientes > 0;
  const libre = () => cola;

  // ===== Música =====
  function musica(nombre) {
    pistaPedida = nombre;
    if (!ctx || ctx.state !== 'running' || pistaActual === nombre) return;
    pistaActual = nombre;
    const vieja = fuenteMus, gVieja = gPista;
    if (vieja) { gVieja.gain.setTargetAtTime(0, ctx.currentTime, 0.4); setTimeout(() => { try { vieja.stop(); } catch {} }, 2000); }
    fuenteMus = null; gPista = null;
    if (!nombre) return;
    cargar(`audio/musica/${nombre}.mp3`).then(b => {
      if (!b || pistaActual !== nombre) return;
      const s = ctx.createBufferSource(); s.buffer = b; s.loop = true;
      // el mp3 trae silencio al principio y al final: el loop va de la primera a la última muestra con sonido
      const d = b.getChannelData(0); let i0 = 0, i1 = d.length - 1;
      while (i0 < d.length && Math.abs(d[i0]) < 1e-3) i0++;
      while (i1 > i0 && Math.abs(d[i1]) < 1e-3) i1--;
      s.loopStart = i0 / b.sampleRate; s.loopEnd = (i1 + 1) / b.sampleRate;
      const g = ctx.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(1, ctx.currentTime, 0.6);
      s.connect(g); g.connect(gMus); s.start(0, s.loopStart);
      fuenteMus = s; gPista = g;
    });
  }

  function set(k, v) { cfg[k] = v; guardar(); aplicar(); }
  return { efecto, voz, musica, set, cfg, precargar, hablando, libre, alCambiar: f => oyentes.push(f), activo: () => !!ctx && ctx.state === 'running' };
})();

// Personajes rivales: cada uno con su voz y su forma de jugar
const PERSONAJES = {
  nuevo: { nombre: 'El Nuevo', voz: 'tano', color: '#e8833a', ini: 'N', foto: 'img/pj/nuevo.webp', frase: 'Pibe, anteojos y sombrero de paja. Encara, canta y te apura.', pers: { bluff: 1.6, envido: 1.5 } },
  veterano: { nombre: 'El Veterano', voz: 'ramon', color: '#8b6fd6', ini: 'V', foto: 'img/pj/veterano.webp', frase: 'Boina y bigote. Juega seguro y no regala nada.', pers: { bluff: 0.6, envido: 0 } },
  tano__: { nombre: 'El Tano', voz: 'tano', color: '#e5484d', ini: 'T', frase: 'Canta todo y miente más de lo que juega.', pers: { bluff: 1.8, envido: 1 } },
  pepa__: { nombre: 'La Pepa', voz: 'pepa', color: '#a46bff', ini: 'P', frase: 'Te lee la cara. Con el envido no perdona.', pers: { bluff: 0.9, envido: 3 } },
  ramon__: { nombre: 'Don Ramón', voz: 'ramon', color: '#3d7bff', ini: 'R', frase: '40 años de club. Juega seguro.', pers: { bluff: 0.4, envido: -1 } },
  gringo__: { nombre: 'El Gringo', voz: 'gringo', color: '#22a061', ini: 'G', frase: 'Recién aprende. Le sale cualquiera… y gana.', pers: { bluff: 2.4, envido: 0 } },
};
// de a 6 hacen falta 5 máquinas y hay 4 personajes: el quinto solo se sienta en la mesa de a 6 (no aparece en otros lados)
if (!PERSONAJES.chueco) Object.defineProperty(PERSONAJES, 'chueco', { enumerable: false, value: { nombre: 'El Chueco', voz: 'ramon', color: '#f08c2e', ini: 'C', frase: 'Habla poco y mata con el ancho.', pers: { bluff: 1.1, envido: 1 } } });
// En 'Jugale a la IA' solo se muestran El Nuevo y El Veterano: los otros cuatro quedan escondidos (se usan para sus voces y la mesa de a 6).
for (const k of ['tano', 'pepa', 'ramon', 'gringo']) { Object.defineProperty(PERSONAJES, k, { enumerable: false, value: PERSONAJES[k + '__'] }); delete PERSONAJES[k + '__']; }
const VOCES_JUGADOR = { auto: 'Automática (una que no esté en la mesa)', tano: 'El Tano', pepa: 'La Pepa', ramon: 'Don Ramón', gringo: 'El Gringo', no: 'Sin voz' };

// Tu voz al cantar: la que elegiste, o en automático una de las que no están sentadas en la mesa.
function miVozEn(ocupadas = []) {
  const v = Sonido.cfg.miVoz;
  if (v === 'no') return null;
  if (v && v !== 'auto' && v !== 'vos') return v;
  return ['ramon', 'pepa', 'gringo', 'tano'].find(x => !ocupadas.includes(x)) || 'ramon';
}
