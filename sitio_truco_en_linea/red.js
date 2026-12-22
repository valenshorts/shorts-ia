// red.js · Online de verdad, persona contra persona, con Firebase Realtime Database.
// Los dos navegadores corren el mismo motor con la misma semilla: así reparten las mismas cartas
// y solo viajan las jugadas (muy pocos datos). Los datos de Firebase van en online-config.js.
// Sin esos datos, el online de verdad queda apagado. Para probar sin Firebase: abrir el sitio con ?prueba
// (usa dos pestañas del mismo navegador en vez de Internet).
const RED = (() => {
  const conf = () => (window.FIREBASE_CONFIG && window.FIREBASE_CONFIG.apiKey && window.FIREBASE_CONFIG.databaseURL ? window.FIREBASE_CONFIG : null);
  const prueba = () => !conf() && /[?&]prueba\b/.test(location.search);
  const disponible = () => !!conf() || prueba();
  let tr = null; // transporte: firebase o prueba

  // ---------- transporte Firebase ----------
  function cargar(src) { return new Promise((ok, mal) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = mal; document.head.append(s); }); }
  async function trFirebase() {
    for (const m of ['app', 'auth', 'database']) if (!window.firebase || (m !== 'app' && !firebase[m])) await cargar(`lib/firebase/firebase-${m}-compat.js`);
    if (!firebase.apps.length) firebase.initializeApp(conf());
    if (!firebase.auth().currentUser) await firebase.auth().signInAnonymously();
    const uid = firebase.auth().currentUser.uid, db = firebase.database();
    const subs = [];
    return {
      uid,
      async crear(sala) {
        for (let i = 0; i < 6; i++) {
          const code = codigo();
          const r = await db.ref('salas/' + code).transaction(v => (v ? undefined : sala));
          if (r.committed) return code;
        }
        throw new Error('No se pudo crear la sala');
      },
      async unirse(code, inv) {
        const r = await db.ref(`salas/${code}/inv`).transaction(v => (v && v.uid !== uid ? undefined : inv));
        return r.committed;
      },
      poner(code, ruta, val) { return db.ref(`salas/${code}/${ruta}`).set(val); },
      empezar(code, semilla) { return db.ref(`salas/${code}`).update({ semilla, estado: 'jugando' }); },
      sala(code, cb) { const ref = db.ref('salas/' + code), f = s => cb(s.val()); ref.on('value', f); subs.push(() => ref.off('value', f)); },
      // cada jugada ocupa un casillero numerado; si los dos juegan a la vez, entra la que llegó primero al servidor
      async jugada(code, j) { const r = await db.ref(`salas/${code}/jugadas/${pad(j.L)}`).transaction(v => (v ? undefined : j), null, false); return r.committed; },
      jugadas(code, cb) { const ref = db.ref(`salas/${code}/jugadas`).orderByKey(), f = s => cb(s.val()); ref.on('child_added', f); subs.push(() => ref.off('child_added', f)); },
      presente(code) { const r = db.ref(`salas/${code}/on/${uid}`); r.onDisconnect().remove(); r.set(true); subs.push(() => { r.onDisconnect().cancel(); r.remove(); }); },
      soltar() { subs.splice(0).forEach(f => f()); },
    };
  }

  // ---------- transporte de prueba (dos pestañas del mismo navegador) ----------
  function trPrueba() {
    const uid = sessionStorage.redUid || (sessionStorage.redUid = 'p' + Math.random().toString(36).slice(2, 9));
    const canal = new BroadcastChannel('truco-red'), subs = [];
    const leer = code => JSON.parse(localStorage['redp:' + code] || 'null');
    const escribir = (code, s) => { localStorage['redp:' + code] = JSON.stringify(s); canal.postMessage(code); avisar(code); };
    const oy = [];
    const avisar = code => setTimeout(() => oy.filter(o => o.code === code).forEach(o => o.f()), 0); // asincrónico, como Internet
    canal.onmessage = e => avisar(e.data);
    const fijar = (o, ruta, val) => { const p = ruta.split('/'); let x = o; p.slice(0, -1).forEach(k => { x = x[k] = x[k] || {}; }); if (val === null) delete x[p.at(-1)]; else x[p.at(-1)] = val; };
    return {
      uid,
      async crear(sala) { const code = codigo(); escribir(code, sala); return code; },
      async unirse(code, inv) { const s = leer(code); if (!s || (s.inv && s.inv.uid !== uid)) return false; s.inv = inv; escribir(code, s); return true; },
      async poner(code, ruta, val) { const s = leer(code) || {}; fijar(s, ruta, val); escribir(code, s); },
      async empezar(code, semilla) { const s = leer(code) || {}; Object.assign(s, { semilla, estado: 'jugando' }); escribir(code, s); },
      sala(code, cb) { const o = { code, f: () => cb(leer(code)) }; oy.push(o); subs.push(() => oy.splice(oy.indexOf(o), 1)); setTimeout(o.f, 0); },
      async jugada(code, j) { const s = leer(code) || {}; s.jugadas = s.jugadas || {}; if (s.jugadas[pad(j.L)]) return false; s.jugadas[pad(j.L)] = j; escribir(code, s); return true; },
      jugadas(code, cb) {
        let vistos = 0;
        const o = { code, f: () => { const s = leer(code), js = s && s.jugadas ? Object.keys(s.jugadas).sort().map(k => s.jugadas[k]) : []; while (vistos < js.length) cb(js[vistos++]); } };
        oy.push(o); subs.push(() => oy.splice(oy.indexOf(o), 1)); setTimeout(o.f, 0);
      },
      presente(code) { const s = leer(code) || {}; fijar(s, 'on/' + uid, true); escribir(code, s); const fuera = () => { const t = leer(code); if (t && t.on) { delete t.on[uid]; localStorage['redp:' + code] = JSON.stringify(t); canal.postMessage(code); } }; addEventListener('pagehide', fuera); subs.push(() => { removeEventListener('pagehide', fuera); fuera(); }); },
      soltar() { subs.splice(0).forEach(f => f()); },
    };
  }

  const pad = n => String(n).padStart(5, '0');
  const LETRAS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const codigo = () => Array.from({ length: 5 }, () => LETRAS[Math.floor(Math.random() * LETRAS.length)]).join('');
  async function conectar() { if (!tr) tr = conf() ? await trFirebase() : trPrueba(); return tr; }
  function soltar() { if (tr) tr.soltar(); }

  // ---------- la partida: las jugadas viajan, el motor se aplica igual en los dos lados ----------
  let enJuego = null;
  function enganchar(P, c) {
    const orig = P.accion.bind(P), yo = tr.uid, code = c.red.code;
    let aplicando = false, hechas = 0, enviando = false;
    const espera = new Map();
    enJuego = { P, code, rivalFuera: 0, terminado: false };
    P.accion = (j, tipo, arg) => {
      if (aplicando) return orig(j, tipo, arg);
      if (j !== 0 || P.fin || enviando) return false;
      const op = P.opciones(0);
      if (!op.includes(tipo) && !(tipo === 'truco' && op.includes('subir'))) return false;
      const m = { u: yo, t: tipo, L: hechas };
      if (tipo === 'jugar') { const k = P.cartas[0][arg]; if (!k) return false; m.c = k.id; }
      enviando = true;
      Promise.resolve(tr.jugada(code, m)).catch(() => toast('Se cortó la conexión. Probá de nuevo.')).finally(() => { enviando = false; });
      return true;
    };
    // las jugadas se aplican en orden de casillero, iguales en los dos navegadores
    const aplicar = m => {
      const j = m.u === yo ? 0 : 1;
      let arg;
      if (m.t === 'jugar') { arg = P.cartas[j].findIndex(k => k.id === m.c); if (arg < 0) return; }
      const op = P.opciones(j);
      if (P.fin || !(op.includes(m.t) || (m.t === 'truco' && op.includes('subir')))) return; // vieja o ya no vale: se saltea igual en los dos lados
      aplicando = true;
      try { orig(j, m.t, arg); } finally { aplicando = false; }
    };
    // si la mano anterior todavía se está mostrando acá, la jugada del otro espera a que se reparta la nueva
    let reintento = null;
    const drenar = () => {
      reintento = null;
      if (!enJuego || enJuego.P !== P) return;
      while (espera.has(hechas)) {
        if (P.manoTerminada && !P.fin) { reintento = setTimeout(drenar, 150); return; }
        const x = espera.get(hechas); espera.delete(hechas); hechas++; aplicar(x);
      }
    };
    tr.jugadas(code, m => {
      if (!m || !enJuego || enJuego.P !== P || typeof m.L !== 'number') return;
      espera.set(m.L, m);
      if (!reintento) drenar();
    });
    tr.presente(code);
    // si el rival se va de la mesa, cierra la página o se queda sin Internet 25 s, ganás por abandono
    tr.sala(code, s => {
      if (!enJuego || enJuego.P !== P || P.fin) return;
      const otro = c.red.host ? s && s.inv && s.inv.uid : s && s.host && s.host.uid;
      if (otro && s.fuera && s.fuera[otro]) return rivalSeFue('abandonó');
      const esta = !!(s && s.on && otro && s.on[otro]);
      if (esta) { enJuego.rivalFuera = 0; return; }
      if (!enJuego.rivalFuera) {
        enJuego.rivalFuera = Date.now();
        const marca = enJuego.rivalFuera;
        setTimeout(() => { if (enJuego && enJuego.P === P && enJuego.rivalFuera === marca && !P.fin) rivalSeFue('se desconectó'); }, 25000);
      }
    });
  }
  function rivalSeFue(como) {
    if (!enJuego || enJuego.terminado) return;
    enJuego.terminado = true;
    const suya = enJuego.P;
    toast(`Tu rival ${como}. Ganaste por abandono.`);
    if (typeof finPartido === 'function' && typeof P !== 'undefined' && P === suya) finPartido(0);
  }
  function abandonar() { if (enJuego && tr && !enJuego.terminado) { enJuego.terminado = true; tr.poner(enJuego.code, 'fuera/' + tr.uid, true); } }
  function terminar() { enJuego = null; soltar(); }

  return { disponible, prueba, conectar, enganchar, abandonar, terminar, soltar, get uid() { return tr && tr.uid; }, get tr() { return tr; } };
})();

// ---------- pantallas: crear sala, compartir link, esperar y arrancar ----------
function red(code) {
  RED.soltar();
  if (code) return salaRed(code.toUpperCase());
  const r = E.reglasRed || { meta: 15, flor: false };
  app.innerHTML = `<section class="hero chico"><h1>Contra gente de verdad</h1>
    <p class="gris">Creá una sala y mandale el link a quien quieras. Juegan los dos desde su celu o su compu, cada uno en su casa.</p></section>
    ${RED.disponible() ? `<div class="tarjeta-red">
      <div class="campo"><span>Puntos</span><div class="segmento" id="rMeta"><button data-v="15" class="${r.meta === 15 ? 'activo' : ''}">A 15</button><button data-v="30" class="${r.meta === 30 ? 'activo' : ''}">A 30</button></div></div>
      <div class="campo"><span>Flor</span><div class="segmento" id="rFlor"><button data-v="no" class="${!r.flor ? 'activo' : ''}">Sin flor</button><button data-v="si" class="${r.flor ? 'activo' : ''}">Con flor</button></div></div>
      <button class="btn amarillo ancho" id="rCrear">Crear sala</button>
      ${RED.prueba() ? '<p class="gris chico">Modo prueba: funciona entre dos pestañas de este mismo navegador.</p>' : ''}
    </div>` : `<div class="tarjeta-red"><p><b>El online contra gente todavía no está conectado.</b></p><p class="gris chico">Falta poner los datos de Firebase en el archivo online-config.js del sitio.</p></div>`}
    <a class="practica-link" href="#/practica"><span class="robot">🤖</span><span><b>Mientras tanto, practicá contra la máquina</b><br><span class="gris chico">Sin reloj y sin ranking.</span></span><span class="der">›</span></a>`;
  if (!RED.disponible()) return;
  const sel = { ...r };
  ['rMeta', 'rFlor'].forEach(id => $('#' + id).querySelectorAll('button').forEach(b => b.onclick = () => {
    $('#' + id).querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b));
    if (id === 'rMeta') sel.meta = +b.dataset.v; else sel.flor = b.dataset.v === 'si';
  }));
  $('#rCrear').onclick = async () => {
    const b = $('#rCrear'); b.disabled = true; b.textContent = 'Creando…';
    try {
      E.reglasRed = sel; guardar();
      const tr = await RED.conectar();
      const code = await tr.crear({ creada: Date.now(), meta: sel.meta, flor: sel.flor, estado: 'esperando', host: { uid: tr.uid, nombre: E.apodo } });
      location.hash = '#/red/' + code;
    } catch (e) { b.disabled = false; b.textContent = 'Crear sala'; toast('No se pudo crear la sala. Probá de nuevo.'); }
  };
}

async function salaRed(code) {
  app.innerHTML = `<section class="hero chico"><h1>Sala ${esc(code)}</h1><p class="gris" id="rEst">Conectando…</p></section><div class="tarjeta-red" id="rSala"></div>`;
  if (!RED.disponible()) { $('#rEst').textContent = 'El online contra gente todavía no está conectado.'; return; }
  let tr;
  try { tr = await RED.conectar(); } catch { $('#rEst').textContent = 'No se pudo conectar. Revisá tu Internet y recargá.'; return; }
  const link = location.origin + location.pathname + location.search + '#/red/' + code;
  let arrancado = false, unido = false, sembrado = false;
  tr.sala(code, async s => {
    if (arrancado || location.hash.toUpperCase() !== ('#/red/' + code).toUpperCase()) return;
    const box = $('#rSala'), est = $('#rEst'); if (!box) return;
    if (!s || !s.host) { est.textContent = 'Esa sala no existe o ya cerró.'; box.innerHTML = '<a class="btn amarillo ancho" href="#/red">Crear otra sala</a>'; return; }
    const soyHost = s.host.uid === tr.uid, soyInv = s.inv && s.inv.uid === tr.uid;
    if (!soyHost && !soyInv) {
      if (s.inv) { est.textContent = 'La sala ya está llena.'; box.innerHTML = '<a class="btn amarillo ancho" href="#/red">Crear tu propia sala</a>'; return; }
      if (!unido) { unido = true; const ok = await tr.unirse(code, { uid: tr.uid, nombre: E.apodo }); if (!ok) { est.textContent = 'La sala ya está llena.'; } }
      return;
    }
    const reglas = `Partido a ${s.meta}${s.flor ? ' · con flor' : ''}`;
    if (soyHost && !s.inv) {
      est.textContent = `${reglas}. Esperando a tu rival…`;
      if (!$('#rLink')) {
        box.innerHTML = `<div class="radar">${avYo('g')}<i></i><i></i><i></i></div>
          <p>Mandale este link a quien quieras desafiar:</p>
          <div class="link-red"><input id="rLink" readonly value="${esc(link)}"><button class="btn" id="rCopiar">Copiar</button></div>
          <a class="btn verde ancho" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent('¿Un truco? Entrá a mi sala: ' + link)}">Mandar por WhatsApp</a>
          <a class="btn fantasma ancho" href="#/red">Cancelar</a>`;
        $('#rCopiar').onclick = () => { navigator.clipboard?.writeText(link).then(() => toast('Link copiado'), () => { $('#rLink').select(); }); };
      }
      return;
    }
    // ya están los dos: el que creó la sala tira la semilla y arrancan
    if (soyHost && s.estado === 'esperando') { if (!sembrado) { sembrado = true; tr.empezar(code, Math.floor(Math.random() * 4294967295)); } return; }
    if (s.estado === 'jugando' && s.semilla != null) {
      arrancado = true;
      const rival = soyHost ? s.inv.nombre : s.host.nombre;
      history.replaceState(null, '', '#/mesa/red/' + code);
      arrancarMesa({ hash: '#/mesa/red/' + code, apuesta: 0, modo: 'red', meta: s.meta, flor: !!s.flor, rival, rivalKey: personajeDe(rival),
        etapa: 'Online contra gente', volver: '#/red', reloj: RELOJ, red: { code, host: soyHost, semilla: s.semilla } });
      return;
    }
    est.textContent = `${reglas}. Entrando…`;
  });
}
rutas.red = red;
if (/^#\/red(\/|$)/.test(location.hash)) ir(); // link de invitación abierto directo
