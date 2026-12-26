// "Jugale a la IA": la versión pública del sitio. Rehecha el 26/12: ocho rivales de los videos, desafío del día,
// "¿Vos qué hacías?", partido guardado, compartir el resultado y mesas de a cuatro y de a seis.
// Gratis, sin cuenta y sin monedas. Quien juega es el cerebro del sitio (motor.js) con la personalidad de cada uno,
// NO el modelo de IA en vivo: los textos lo dicen así a propósito. Todo lo del jugador queda en su teléfono (localStorage).
// Se carga antes de app.js; las funciones se usan recién cuando corre el router.
window.MODO_IA = true;
window.SITIO = 'https://proyectotruco.vercel.app/';
window.CANAL = 'https://www.youtube.com/@ProyectoTruco';

// Contador de visitas de Vercel (anónimo, sin cookies). Queda apagado hasta que Valentín prenda "Analytics" en Vercel:
// recién ahí poner true. Con false no se carga nada.
window.CONTAR_VISITAS = false;
if (window.CONTAR_VISITAS) { const s = document.createElement('script'); s.defer = true; s.src = '/_vercel/insights/script.js'; document.head.append(s); }

// Dónde se guardan los mails de "Avisame cuando salga el online". Con null no se guarda NADA (el formulario avisa
// que es una prueba). Los mails caen en las respuestas del formulario.
window.LISTA_ESPERA = { // Formulario de Google "Proyecto Truco: avisame cuando salga el online" (cuenta de Valentín, 22/12)
  url: 'https://docs.google.com/forms/d/e/1FAIpQLSeLsLiAuqgpJOUxQB9HfmnupR5WA4i2hye6SHm3KsFonoKYRw/formResponse',
  campo: 'entry.1013346924',
};

const VIDEOS_CANAL = [
  { id: 'VhBh7prezMU', txt: 'Los yanquis contra el resto del mundo', sub: '3 contra 3, a 30', caras: ['calculador', 'gasolero'] },
  { id: 'vA_6DXIq_6M', txt: 'El Profe contra El Alumno', sub: 'Mano a mano, a 15', caras: ['nuevo', 'calculador'] },
  { id: 's1FyoG3EZx0', txt: 'El Nuevo contra El Veterano', sub: 'Mano a mano, a 15', caras: ['nuevo', 'veterano'] },
];
const verVideo = (id, seg) => `https://www.youtube.com/watch?v=${id}${seg ? `&t=${seg}s` : ''}`;
const CLAVE_PARTIDA = 'truco_partida';
// Desafío del día: qué mezcla toca cada día (1 a 366). Elegidas jugando cada una 20 veces contra el rival de ese día, para que
// ninguna sea imposible ni regalada (la mitad de las mezclas al azar lo eran).
const DIAS_PAREJOS = '04g305301420032a0j585g420on17k2di4a13122504g338b82611920c370e0q01214ce86416521149160008l57i10044110321d262121d2420320c00021i512811251a1q2561447736206535470b60341744203104a5g48054b93d40171c30b002o0542g5140692d621695ic93d4c21b4bw32fd9b7f4e5515332849j28f19672031ib00c05f4cd86m204d0d1344e07k313hegeah71dn020644275240043fl071d76i110210782181914i321086cd130a5f7327h50l4q16';

window.addEventListener('resize', () => IA.ajustar());
const IA = {
  rutaOk(r, arg) {
    if (!r || ['aprender', 'avisame', 'diario', 'manos', 'copa', 'leccion'].includes(r)) return true;
    return r === 'mesa' && ['bot', 'pareja', 'trio', 'diario', 'copa'].includes(arg);
  },
  rutas: {
    '': () => IA.portada(),
    mesa: (a, s) => (a === 'diario' ? IA.mesaDiario() : a === 'copa' ? IA.mesaCopa() : rutas.mesa(a, s)),
    aprender: (a, s) => rutas.aprender(a, s),
    diario: () => IA.paginaDiario(),
    manos: a => IA.paginaManos(a),
    copa: () => IA.paginaCopa(),
    leccion: () => IA.paginaLeccion(),
    avisame: () => { IA.portada(); setTimeout(() => { const f = $('#avisame'); if (f) { f.scrollIntoView({ behavior: 'smooth', block: 'center' }); $('input', f)?.focus({ preventScroll: true }); } }, 60); },
  },

  // ===== Portada =====
  record(k) { return (E.ia ||= {})[k] || { pj: 0, pg: 0 }; },
  vencidos() { return RIVALES.filter(k => IA.record(k).pg > 0); },
  // el que te toca: el primero de la lista (van de más fácil a más difícil) al que todavía no le ganaste
  sugerido() { return RIVALES.find(k => !IA.record(k).pg) || E.iaUltimo || 'calculador'; },
  hashDe(k) { const m = E.iaMeta || 15; return `#/mesa/bot/${k}/${m}${E.practicaFlor ? '/flor' : ''}`; },

  portada() {
    const meta = E.iaMeta || 15, flor = !!E.practicaFlor, g = IA.guardado(), sug = IA.sugerido(), d = IA.hoyDiario(), hecho = IA.diarioHecho();
    const venc = IA.vencidos().length, vistas = Object.keys(E.manos || {}).length, nuevos = !Object.keys(E.ia || {}).length;
    const cop = E.copaIA, cm = cop && IA.miCruce(cop);
    const tarjeta = k => {
      const p = PERSONAJES[k], r = IA.record(k), sigue = g && g.cfg.rivalKey === k;
      return `<button class="riv${r.pg ? ' vencido' : ''}" data-rival="${k}" style="--c:${p.color}" aria-label="Jugar contra ${p.nombre}, ${NIVEL_TXT[p.dif].toLowerCase()}">
        <span class="riv-cara"><img src="${caraDe(k)}" alt="" loading="lazy" width="96" height="96">${r.pg ? '<i class="riv-tilde" aria-hidden="true">✓</i>' : ''}</span>
        <b>${p.nombre}</b><span class="riv-dif d${p.dif}">${NIVEL_TXT[p.dif]}</span><span class="riv-frase">${p.frase}</span>
        <small>${sigue ? `En juego: ${g.P.pts[0]} a ${g.P.pts[1]}` : r.pj ? `Ganaste ${r.pg} de ${r.pj}` : 'Sin jugar'}</small></button>`;
    };
    const lg = IA.logros(), tengo = lg.filter(l => l.si).length;
    app.innerHTML = `
    <section class="ia-hero">
      <div class="ia-ronda" aria-hidden="true">${['ventarron', 'veterano', 'calculador', 'nuevo', 'chamuyero'].map(k => `<img src="${caraDe(k)}" alt="" width="90" height="90">`).join('')}</div>
      <h1 class="ia-titulo">Jugale a la IA</h1>
      <p class="ia-sub">Truco argentino contra los personajes de <b>Proyecto Truco</b>. Gratis y sin registrarte.</p>
      <button class="btn amarillo ia-ya" id="iaYa">${nuevos ? 'Jugar ahora' : `Jugar contra ${PERSONAJES[sug].nombre}`}</button>
      ${nuevos ? `<p class="ia-nota">Arrancás contra ${PERSONAJES[sug].nombre}, a ${meta}. ¿Nunca jugaste? <a href="#/leccion">${E.leccionPaso && !E.leccionHecha ? 'Seguí tu primera mano' : 'Te guío en tu primera mano'}</a></p>` : ''}
    </section>
    ${g ? `<section class="ia-seguir" id="seguir"><img src="${caraDe(g.cfg.rivalKey)}" alt="" width="52" height="52">
      <div><b>Seguí contra ${esc(g.cfg.rival)}</b><span>Van ${g.P.pts[0]} a ${g.P.pts[1]} · a ${g.cfg.meta}</span></div>
      <a class="btn amarillo chico" href="${esc(g.cfg.hash)}">Seguir</a></section>` : ''}
    <section class="ia-hoy">
      <a class="tile diario" href="#/diario"><span class="tile-ico"><img src="${caraDe(d.rival)}" alt="" width="54" height="54"></span>
        <div><small>DESAFÍO DEL DÍA · #${d.n}</small><b>${hecho ? `Hiciste ${hecho.pts[0]} a ${hecho.pts[1]}` : '5 manos, las mismas cartas para todos'}</b>
        <span>${hecho ? `${IA.cuadritos(hecho.hist)} · Mañana hay otro` : IA.guardado('diario') ? 'Lo dejaste a medio jugar: seguilo' : `Hoy contra ${PERSONAJES[d.rival].nombre}`}${E.diarioRacha > 1 ? ` · ${E.diarioRacha} días seguidos` : ''}</span></div></a>
      <a class="tile copa" href="#/copa"><span class="tile-ico" aria-hidden="true"><i>🏆</i></span>
        <div><small>LA COPA</small><b>${cop && cm ? `Estás en ${['cuartos', 'semifinal', 'la final'][cm.r]}` : 'Tres partidos y es tuya'}</b><span>${cop && cm && cm.rival ? `Te toca ${PERSONAJES[cm.rival].nombre}` : IA.st().copas ? `Ya ganaste ${IA.st().copas} ${IA.st().copas === 1 ? "copa" : "copas"}` : 'Cuartos, semifinal y final'}</span></div></a>
      <a class="tile manos" href="#/manos"><span class="tile-ico cartas-ico"><img src="img/cartas/1b.webp" alt="" loading="lazy"><img src="img/cartas/7e.webp" alt="" loading="lazy"></span>
        <div><small>MANOS DE LOS VIDEOS</small><b>¿Vos qué hacías?</b><span>${vistas ? `Contestaste ${vistas} de ${MANOS_VIDEO.length}` : `${MANOS_VIDEO.length} jugadas reales para decidir`}</span></div></a>
    </section>
    <h2 id="rivales">Elegí rival <span class="ver">${venc ? `Le ganaste a ${venc} de ${RIVALES.length}` : ''}</span></h2>
    <div class="ia-opciones">
      <div class="segmento" id="pts" role="group" aria-label="A cuántos puntos"><button data-v="15" class="${meta === 15 ? 'activo' : ''}">A 15</button><button data-v="30" class="${meta === 30 ? 'activo' : ''}">A 30</button></div>
      <div class="segmento" id="flor" role="group" aria-label="Con flor o sin flor"><button data-v="no" class="${flor ? '' : 'activo'}">Sin flor</button><button data-v="si" class="${flor ? 'activo' : ''}">Con flor</button></div>
    </div>
    <div class="rivs">${RIVALES.map(tarjeta).join('')}</div>
    <h2>En equipo</h2>
    <div class="ia-equipos">
      <button class="equipo" data-eq="pareja"><span class="eq-caras"><img src="${caraDe('memoriosa')}" alt="" loading="lazy"><img src="${caraDe('ventarron')}" alt="" loading="lazy"></span><div><b>2 contra 2</b><span>Con un compañero de la mesa y señas.</span></div></button>
      <button class="equipo" data-eq="trio"><span class="eq-caras"><img src="${caraDe('gasolero')}" alt="" loading="lazy"><img src="${caraDe('calladita')}" alt="" loading="lazy"></span><div><b>3 contra 3, con pica pica</b><span>Vos y el resto del mundo contra los yanquis.</span></div></button>
    </div>
    <details class="ia-aclara ia-logros"><summary>Tus logros <span class="ver">${tengo} de ${lg.length}</span></summary>
      <ul>${lg.map(l => `<li class="${l.si ? 'si' : ''}"><i aria-hidden="true">${l.ico}</i><div><b>${l.nom}</b><span>${l.txt}</span></div></li>`).join('')}</ul></details>
    <section class="ia-canal"><h2>Miralos jugar entre ellos</h2>
      <p class="gris">Los partidos completos están en el canal: lo que piensa cada uno, las mentiras y quién jugó mejor.</p>
      <div class="ia-videos">${VIDEOS_CANAL.map(v => `<a href="${verVideo(v.id)}" target="_blank" rel="noopener"><span class="vid-caras">${v.caras.map(k => `<img src="${caraDe(k)}" alt="" loading="lazy">`).join('')}<i aria-hidden="true">▶</i></span><b>${v.txt}</b><small>${v.sub}</small></a>`).join('')}</div>
      <a class="btn rojo ancho" href="${window.CANAL}?sub_confirmation=1" target="_blank" rel="noopener">Suscribirme en YouTube</a></section>
    <details class="ia-aclara"><summary>¿Es una IA de verdad?</summary>
      <p>Son los personajes de los videos del canal, pero acá no juega el modelo de IA en vivo: juega la máquina de este sitio, armada para jugar como cada uno. No hace trampa: decide con sus cartas y con lo que ve en la mesa, igual que vos. Tus partidas no salen de tu teléfono.</p>
    </details>
    <section class="ia-espera" id="avisame">
      <span class="chip violeta">PRÓXIMAMENTE</span>
      <h2>Online contra gente de verdad</h2>
      ${E.anotadoEspera ? '<p class="gris">Ya estás anotado: te avisamos cuando salga.</p>' : `<p class="gris">Mesas con amigos por código y torneos del canal. Dejá tu mail y te avisamos cuando salga. Nada más que eso: un solo mail.</p>
      <form id="formEspera" class="ia-form" novalidate>
        <input type="email" name="email" placeholder="tu@mail.com" autocomplete="email" inputmode="email" required aria-label="Tu mail">
        <button class="btn amarillo" type="submit">Avisame</button>
      </form>
      <p class="chico gris" id="esperaMsg" role="status">${window.LISTA_ESPERA ? 'Usamos tu mail solo para este aviso. Te podés borrar cuando quieras.' : 'Versión de prueba: todavía no guardamos ningún mail.'}</p>`}
    </section>
    ${pie()}`;
    const seg = (id, f) => $(id).onclick = e => { const b = e.target.closest('button'); if (!b) return; f(b.dataset.v); $(id).querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b)); };
    seg('#pts', v => { E.iaMeta = +v; guardar(); });
    seg('#flor', v => { E.practicaFlor = v === 'si'; guardar(); });
    app.querySelectorAll('[data-rival]').forEach(b => b.onclick = () => IA.jugar(b.dataset.rival));
    app.querySelectorAll('[data-eq]').forEach(b => b.onclick = () => { location.hash = `#/mesa/${b.dataset.eq}/${E.iaMeta || 15}${E.practicaFlor ? '/flor' : ''}`; });
    $('#iaYa').onclick = () => IA.jugar(sug);
    const f = $('#formEspera'); if (f) f.onsubmit = e => { e.preventDefault(); IA.anotar(e.target.email.value.trim()); };
  },
  // contra el rival del partido guardado se sigue donde quedó; contra otro, el guardado se deja y arranca uno nuevo
  jugar(k) {
    const g = IA.guardado();
    if (g && g.cfg.rivalKey === k) { location.hash = g.cfg.hash; return; }
    if (g) IA.borrarPartida();
    location.hash = IA.hashDe(k);
  },

  async anotar(mail) {
    const msg = $('#esperaMsg');
    if (!/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(mail)) { msg.textContent = 'Revisá el mail, parece que le falta algo.'; return; }
    if (!window.LISTA_ESPERA) { msg.textContent = 'Gracias. Esto todavía es una prueba: tu mail NO se guardó.'; return; }
    try {
      // Google Forms: se manda al formulario y la respuesta cae en su planilla (no se puede leer la respuesta: no-cors).
      const { url, campo } = window.LISTA_ESPERA, fd = new FormData(); fd.append(campo, mail);
      await fetch(url, { method: 'POST', mode: 'no-cors', body: fd, credentials: 'omit' });
      E.anotadoEspera = true; guardar();
      msg.textContent = '¡Listo! Te avisamos cuando salga el online.';
    } catch { msg.textContent = 'No se pudo anotar. Probá de nuevo en un rato.'; }
  },

  // ===== Partido guardado: si cerrás o se recarga la página, seguís donde quedó =====
  CFG: ['modo', 'rivalKey', 'rival', 'meta', 'flor', 'etapa', 'volver', 'hash', 'diario', 'torneo', 'apuesta'],
  cfgLimpia(c) { const o = {}; IA.CFG.forEach(k => { if (c[k] !== undefined) o[k] = c[k]; }); return o; },
  // cada cosa se guarda aparte: un partido suelto no pisa el desafío del día ni la copa
  clave: tipo => ({ diario: 'truco_diario', copa: 'truco_copa' }[tipo] || CLAVE_PARTIDA),
  tipoDe: c => (c.diario ? 'diario' : c.torneo ? 'copa' : 'libre'),
  guardarPartido() {
    if (!P || !ctx || ctx.modo !== 'bot' || ctx.registrado) return;
    if (P.fin) return IA.borrarPartida(IA.tipoDe(ctx));
    try { localStorage.setItem(IA.clave(IA.tipoDe(ctx)), JSON.stringify({ t: Date.now(), cfg: { ...IA.cfgLimpia(ctx), hist: ctx.hist, peor: ctx.peor || 0 }, P: P.foto() })); } catch { /* sin lugar: se juega igual, sin guardar */ }
  },
  guardado(tipo = 'libre') {
    try {
      const g = JSON.parse(localStorage.getItem(IA.clave(tipo)) || (tipo === 'diario' && localStorage.getItem(CLAVE_PARTIDA)) || 'null');
      if (!g || !PERSONAJES[g.cfg.rivalKey] || !Array.isArray(g.P.cartas) || g.P.fin || IA.tipoDe(g.cfg) !== tipo || (tipo === 'libre' && Date.now() - g.t > 7 * 864e5)) return null;
      if (tipo === 'copa' && (!E.copaIA || E.copaIA.id !== g.cfg.torneo.id || IA.miCruce(E.copaIA)?.r !== g.cfg.torneo.r)) return null;
      if (g.cfg.diario ? g.cfg.diario.n !== IA.hoyDiario().n || IA.diarioHecho() : false) return null;
      return g;
    } catch { return null; }
  },
  borrarPartida(tipo = 'libre') { try { localStorage.removeItem(IA.clave(tipo)); } catch { /* nada */ } },

  // ===== Desafío del día: 5 manos con las mismas cartas para todos, un solo intento =====
  hoyDiario() {
    let f; try { f = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Argentina/Buenos_Aires', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date()); } catch { f = new Date(Date.now() - 3 * 36e5).toISOString().slice(0, 10); }
    const n = Math.max(1, Math.round((Date.parse(f + 'T00:00:00Z') - Date.parse('2026-12-25T00:00:00Z')) / 864e5));
    const c = parseInt(DIAS_PAREJOS[(n - 1) % DIAS_PAREJOS.length] || '0', 36);
    return { n, semilla: Math.imul(n + 101 + c * 100003, 2654435761) >>> 0, rival: RIVALES[(n * 3 + 1) % RIVALES.length], manos: 5 };
  },
  diarioHecho() { const d = E.diario; return d && d.n === IA.hoyDiario().n ? d : null; },
  // un cuadrito por mano: verde si sumaste más que el rival, rojo si sumó más él, amarillo si quedaron iguales
  cuadritos(hist) { let a = 0, b = 0; return (hist || []).map(([x, y]) => { const d = (x - a) - (y - b); a = x; b = y; return d > 0 ? '🟩' : d < 0 ? '🟥' : '🟨'; }).join(''); },
  textoDiario(d) {
    const r = PERSONAJES[d.rival].nombre, [a, b] = d.pts;
    return `Desafío del día #${d.n} · Jugale a la IA\n${a > b ? `Le gané ${a} a ${b} a ${r}` : a < b ? `${r} me ganó ${b} a ${a}` : `Empaté ${a} a ${b} con ${r}`}\n${IA.cuadritos(d.hist)}\n¿Vos cuánto hacés con las mismas cartas?`;
  },
  mesaDiario() {
    const d = IA.hoyDiario(), g = IA.guardado('diario');
    if (IA.diarioHecho()) { location.replace('#/diario'); return; }
    if (g) return arrancarMesa({ ...g.cfg, sigue: g.P });
    arrancarMesa({ modo: 'bot', rivalKey: d.rival, rival: PERSONAJES[d.rival].nombre, meta: 999, flor: false, etapa: `Desafío del día #${d.n}`, volver: '#/diario', hash: '#/mesa/diario', apuesta: 0, diario: { n: d.n, semilla: d.semilla, manos: d.manos } });
  },
  paginaDiario() {
    const d = IA.hoyDiario(), h = IA.diarioHecho(), g = IA.guardado('diario'), p = PERSONAJES[d.rival], med = !!g;
    const falta = () => { const ar = new Date(Date.now() - 3 * 36e5), m = 1440 - ar.getUTCHours() * 60 - ar.getUTCMinutes(); return `${Math.floor(m / 60)} h ${m % 60} min`; };
    app.innerHTML = `<section class="diario-pag"><span class="chip amarillo">DESAFÍO DEL DÍA · #${d.n}</span>
      <img class="diario-cara" src="${caraDe(d.rival, h ? (h.pts[0] > h.pts[1] ? 's' : h.pts[0] < h.pts[1] ? 'r' : 'n') : 'n')}" alt="${p.nombre}" width="150" height="150" style="--c:${p.color}">
      ${h ? `<h1>${h.pts[0] > h.pts[1] ? `Le ganaste a ${p.nombre}` : h.pts[0] < h.pts[1] ? `Ganó ${p.nombre}` : `Empataste con ${p.nombre}`}</h1>
        <div class="marc-g">${h.pts[0]}<span>–</span>${h.pts[1]}</div><p class="cuadritos" aria-label="Mano por mano">${IA.cuadritos(h.hist)}</p>
        <p class="gris">${E.diarioRacha > 1 ? `${E.diarioRacha} días seguidos. ` : ''}El próximo sale en ${falta()}.</p>
        ${IA.botonesCompartir()}
        <a class="btn fantasma ancho" href="#/">Jugar un partido entero</a>`
      : `<h1>5 manos contra ${p.nombre}</h1>
        <ul class="diario-reglas"><li>Las mismas cartas para todos los que jueguen hoy.</li><li>Un solo intento: gana el que hace más puntos en las 5 manos.</li><li>Sin flor, y la falta envido vale 6 como mucho.</li></ul>
        <a class="btn amarillo ancho" href="#/mesa/diario">${med ? `Seguir: van ${g.P.pts[0]} a ${g.P.pts[1]}` : 'Jugar el desafío'}</a>
        <p class="gris chico">${E.diarioRacha > 1 ? `Venís de ${E.diarioRacha} días seguidos. ` : ''}Mañana hay otro, con otro rival.</p>`}</section>${pie()}`;
    if (h) IA.engancharCompartir(app, { texto: IA.textoDiario(h), hash: '#/diario', img: { tit: `Desafío del día #${h.n}`, rival: h.rival, pts: h.pts, cuad: h.hist } });
  },

  // ===== ¿Vos qué hacías? Manos reales de los videos =====
  manoDe(id) { return MANOS_VIDEO.find(m => m.id === id); },
  paginaManos(id) {
    const R = E.manos ||= {}, resp = m => R[m.id] !== undefined;
    const hechas = MANOS_VIDEO.filter(resp), igual = hechas.filter(m => R[m.id] === m.hizo).length;
    let m = id && IA.manoDe(id);
    if (!m && !(id === 'todas') ) m = MANOS_VIDEO.find(x => !resp(x));
    if (!m) return IA.resumenManos(hechas, igual);
    const n = MANOS_VIDEO.indexOf(m) + 1, k = R[m.id], ya = k !== undefined;
    const C = (id, x = '') => { const c = { n: parseInt(id), p: id.slice(-1) }; return `<img class="carta ${x}" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`; };
    const mano = m.mias.filter(c => !m.tire.includes(c)), quedan = m.suyas.filter(c => !m.tiro.includes(c)), bz = Math.max(m.tire.length, m.tiro.length);
    app.innerHTML = `<section class="mv"><div class="mv-top"><a class="icono" href="#/" aria-label="Volver">‹</a><div><small>${esc(m.partido)}</small><b>¿Vos qué hacías?</b></div><span class="mv-n">${n} de ${MANOS_VIDEO.length}</span></div>
      <div class="mv-mesa">
        <div class="mv-marc"><span>${esc(m.yo)} (vos) <b>${m.pts[0]}</b></span><span>${esc(m.el)} <b>${m.pts[1]}</b></span></div>
        <div class="mv-fila"><small>${esc(m.el)}${m.mano ? ' · es mano' : ''}</small><div class="mv-cartas ch">${ya ? quedan.map(c => C(c, 'dada')).join('') : quedan.map(() => `<img class="carta" src="${DORSO}" alt="carta tapada">`).join('')}</div></div>
        <div class="mv-centro">${bz ? [...Array(bz).keys()].map(i => `<div class="mv-baza">${m.tiro[i] ? C(m.tiro[i]) : '<i></i>'}${m.tire[i] ? C(m.tire[i]) : '<i></i>'}</div>`).join('') : '<span class="gris">Nadie tiró todavía</span>'}</div>
        <div class="mv-fila"><div class="mv-cartas">${mano.map(c => C(c)).join('')}</div><small>Te queda${mano.length > 1 ? 'n' : ''}${m.mano ? '' : ' · sos mano'}</small></div>
      </div>
      ${m.dicho.length || m.tantos.length ? `<div class="mv-dicho">${m.dicho.map(([y, t]) => `<span class="${y ? 'yo' : 'el'}"><small>${y ? 'Vos' : esc(m.el)}</small>${esc(t)}</span>`).join('')}${m.tantos.map(([y, t]) => `<span class="${y ? 'yo' : 'el'}"><small>${y ? 'Vos' : esc(m.el)}</small>Tengo ${t}</span>`).join('')}</div>` : ''}
      <h1 class="mv-preg">${esc(m.pregunta)}</h1>
      <div class="mv-ops">${m.op.map((o, i) => `<button data-op="${i}" ${ya ? 'disabled' : ''} class="${ya ? `${i === m.hizo ? 'hizo' : ''} ${i === k ? 'mia' : ''}` : ''}">${esc(o)}${ya ? `<span>${i === m.hizo ? esc(m.yo) : ''}${i === m.hizo && i === k ? ' y vos' : i === k ? 'Vos' : ''}</span>` : ''}</button>`).join('')}</div>
      ${ya ? `<div class="mv-res" id="mvRes"><b>${k === m.hizo ? `Pensaste igual que ${esc(m.yo)}` : `${esc(m.yo)} hizo otra cosa`}</b>
        <p class="mv-pienso">“${esc(m.pienso)}”</p><p>${esc(m.fin)}</p>
        <div class="mv-bot"><a class="btn amarillo ancho" href="#/manos/${(MANOS_VIDEO.find(x => !resp(x)) || { id: 'todas' }).id}">${hechas.length < MANOS_VIDEO.length ? 'Otra mano' : 'Ver cómo te fue'}</a>
        <a class="btn ancho" target="_blank" rel="noopener" href="${verVideo(m.video, m.seg)}">Verla en el video</a></div>
        <p class="gris chico">Coincidiste en ${igual} de ${hechas.length}.</p></div>` : ''}</section>`;
    if (!ya) app.querySelectorAll('[data-op]').forEach(b => b.onclick = () => {
      R[m.id] = +b.dataset.op; guardar(); Sonido.efecto(R[m.id] === m.hizo ? 'gana_baza' : 'tirar', { vol: .5 });
      const y = scrollY; history.replaceState(null, '', `#/manos/${m.id}`); IA.paginaManos(m.id); scrollTo(0, y); $('#mvRes')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    });
  },
  resumenManos(hechas, igual) {
    const tot = hechas.length, p = tot ? igual / tot : 0;
    const tit = p >= .75 ? 'Pensás como una máquina' : p >= .45 ? 'Mitad máquina, mitad club' : 'Jugás a tu manera';
    app.innerHTML = `<section class="diario-pag"><span class="chip violeta">¿VOS QUÉ HACÍAS?</span><h1>${tit}</h1><div class="marc-g">${igual}<span>de</span>${tot}</div>
      <p class="gris">Son las veces que elegiste lo mismo que la IA en el video. No siempre fue lo mejor.</p>${IA.botonesCompartir()}
      <div class="mv-lista">${MANOS_VIDEO.map((m, i) => `<a href="#/manos/${m.id}"><b>${i + 1}</b><span>${esc(m.pregunta)}</span><i>${(E.manos || {})[m.id] === undefined ? '' : E.manos[m.id] === m.hizo ? 'Igual' : 'Distinto'}</i></a>`).join('')}</div>
      <button class="btn fantasma ancho" id="mvCero">Contestarlas de nuevo</button></section>${pie()}`;
    $('#mvCero').onclick = () => { E.manos = {}; guardar(); location.hash = '#/manos'; };
    IA.engancharCompartir(app, { texto: `Vi ${tot} manos reales de los videos de Proyecto Truco y elegí lo mismo que la IA en ${igual}. ¿Vos qué hacías?`, hash: '#/manos', img: { tit: '¿Vos qué hacías?', rival: 'nuevo', pts: [igual, tot], sep: 'de', sub: 'veces pensé igual que la IA' } });
  },

  // ===== En la mesa =====
  alSentarse(cfg) {
    ctx.sent = Date.now(); ctx.ultChi = 0; ctx.usadas = new Set(); ctx.peor = cfg.peor || 0; ctx.registrado = false;
    if (!cfg.diario && !cfg.torneo) { E.iaUltimo = cfg.rivalKey; guardar(); }
    const pj = PERSONAJES[cfg.rivalKey], yo = P;
    // caras y cartas listas antes de que hagan falta, para que nada aparezca de golpe
    const ocio = window.requestIdleCallback || (f => setTimeout(f, 700));
    ocio(() => { const l = [...(pj.caras || 'n')].map(g => caraDe(cfg.rivalKey, g)); for (const p of 'eboc') for (const n of [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]) l.push(carta({ n, p })); l.forEach(u => { new Image().src = u; }); });
    if (!cfg.sigue) setTimeout(() => { if (P === yo) IA.chicana('ini', 1); }, 2300);
  },
  cara(g, ms = 2600) {
    const im = $('#jug1 .cara img'); if (!im || !ctx) return;
    clearTimeout(ctx.tCara); im.src = caraDe(ctx.rivalKey, g);
    const base = P && P.meta - P.pts[0] <= 2 && P.pts[1] < P.pts[0] && !P.maxManos ? 's' : 'n'; // si estás por ganarle, transpira
    ctx.tCara = setTimeout(() => { const x = $('#jug1 .cara img'); if (x && ctx) x.src = caraDe(ctx.rivalKey, base); }, ms);
  },
  chicana(tipo, prob = .55) {
    if (!ctx || !P || ctx.modo !== 'bot' || E.aj.chicanas === false) return;
    const l = (CHICANAS[ctx.rivalKey] || {})[tipo]; if (!l) return;
    if (tipo !== 'ini' && (Date.now() - ctx.ultChi < 9000 || Math.random() > prob)) return;
    const jg = $('#jug1'); if (!jg || jg.querySelector('.dicho')) return; // un canto siempre tiene prioridad
    const nuevas = l.filter(t => !ctx.usadas.has(t)); if (!nuevas.length) return;
    const t = azar(nuevas); ctx.usadas.add(t); ctx.ultChi = Date.now();
    const d = document.createElement('span'); d.className = 'dicho chicana'; d.textContent = t; jg.append(d); setTimeout(() => d.remove(), 3000);
  },
  evento(ev) {
    if (!ctx || !P || ctx.modo !== 'bot') return;
    const yo = P, luego = (f, ms) => setTimeout(() => { if (P === yo) f(); }, ms);
    if (ev.tipo === 'mano') { ctx.falta = false; ctx.mazo = null; }
    if (ev.tipo === 'canto') {
      if (/FALTA/.test(ev.txt)) ctx.falta = true;
      if (/MAZO/.test(ev.txt)) ctx.mazo = ev.j;
      if (ev.txt === 'NO QUIERO') ctx.mazo = ev.j;
      if (ev.j === 1 && /ENVIDO|TRUCO|VALE/.test(ev.txt)) IA.cara('p');
    }
    if (ev.tipo === 'envido') { if (ev.gana === 0 && ctx.falta) IA.st().falta++; luego(() => { IA.cara(ev.gana ? 'r' : 's'); IA.chicana(ev.gana ? 'ge' : 'pe'); }, 1500); }
    if (ev.tipo === 'baza' && ev.gana !== 'p') {
      const k = P.bazas.length - 1, mia = P.mesa[0][k], suya = P.mesa[1][k];
      if (mia && suya) { if (ev.gana === 1 && Truco.jerarquia(mia) >= 9) luego(() => IA.chicana('mata', .45), 700); else if (ev.gana === 0 && Truco.jerarquia(suya) >= 11) luego(() => { IA.cara('s'); IA.chicana('lm', .6); }, 700); }
    }
    if (ev.tipo === 'finmano') {
      if (ev.gana === 0 && P.truco.nivel === 3 && ctx.mazo === null) { IA.st().v4++; guardar(); }
      const antes = [...P.pts], mazoMio = ctx.mazo === 0;
      setTimeout(() => {
        if (P !== yo) return;
        const [a, b] = P.pts; ctx.peor = Math.max(ctx.peor || 0, b - a); IA.guardarPartido();
        if (P.fin) return;
        luego(() => {
          IA.cara(ev.gana ? 'r' : 's');
          const meta = P.maxManos ? Infinity : P.meta;
          if (b === meta - 1 && antes[1] < b) IA.chicana('uno', .9);
          else if (b === a && ctx.fueAbajo) { ctx.fueAbajo = false; IA.chicana('vuelta', 1); }
          else IA.chicana(ev.gana ? (mazoMio ? 'sf' : 'gm') : 'pm', .5);
          if (a - b >= 6) ctx.fueAbajo = true;
        }, 350);
      }, 0);
    }
    if (ev.tipo === 'fin') IA.registrar(ev.gana);
  },

  // ===== Resultado =====
  st() { return E.iaSt ||= { g: 0, racha: 0, mejor: 0, v4: 0, falta: 0, remonta: 0, a30: 0, eq: 0 }; },
  logros() {
    const s = IA.st(), v = k => IA.record(k).pg > 0, m = Object.entries(E.manos || {}).filter(([id, i]) => IA.manoDe(id)?.hizo === i).length;
    return [
      { ico: '🏆', nom: 'La primera', txt: 'Ganá un partido.', si: s.g > 0 || RIVALES.some(v) },
      { ico: '🔥', nom: 'Tres al hilo', txt: 'Ganá tres partidos seguidos.', si: s.mejor >= 3 },
      { ico: '4️⃣', nom: 'Hasta el fondo', txt: 'Ganá una mano jugada a vale cuatro.', si: s.v4 > 0 },
      { ico: '🎯', nom: 'Falta y adentro', txt: 'Ganá una falta envido querida.', si: s.falta > 0 },
      { ico: '⛰️', nom: 'De atrás', txt: 'Ganá un partido que ibas perdiendo por 8 o más.', si: s.remonta > 0 },
      { ico: '📏', nom: 'De los largos', txt: 'Ganá un partido a 30.', si: s.a30 > 0 },
      { ico: '🤝', nom: 'Buen compañero', txt: 'Ganá de a cuatro o de a seis.', si: s.eq > 0 },
      { ico: '📅', nom: 'Todos los días', txt: 'Jugá el desafío tres días seguidos.', si: (E.diarioMejor || 0) >= 3 },
      { ico: '🧠', nom: 'Cabeza de máquina', txt: 'Coincidí con la IA en 8 manos de los videos.', si: m >= 8 },
      { ico: '🐣', nom: 'Primera clase', txt: 'Terminá la mano guiada.', si: !!E.leccionHecha },
      { ico: '🥇', nom: 'Copero', txt: 'Ganá una copa.', si: (s.copas || 0) > 0 },
      { ico: '🎓', nom: 'Los difíciles', txt: 'Ganale a El Veterano, La Calladita y El Calculador.', si: ['veterano', 'calladita', 'calculador'].every(v) },
      { ico: '👑', nom: 'Los ocho', txt: 'Ganale a los ocho.', si: RIVALES.every(v) },
    ];
  },
  // se anota apenas termina el partido, así no se pierde si cierran la página antes de ver el cartel
  registrar(g) {
    if (!ctx || ctx.registrado) return;
    const antes = IA.logros().filter(l => l.si).length ? new Set(IA.logros().filter(l => l.si).map(l => l.nom)) : new Set();
    ctx.registrado = true; const c = ctx, pts = [...P.pts], s = IA.st();
    if (c.diario) {
      const ayer = E.diario && E.diario.n === c.diario.n - 1;
      E.diarioRacha = ayer ? (E.diarioRacha || 1) + 1 : 1; E.diarioMejor = Math.max(E.diarioMejor || 0, E.diarioRacha);
      E.diario = { n: c.diario.n, rival: c.rivalKey, pts, hist: c.hist.map(x => [...x]) };
    } else {
      const r = (E.ia ||= {})[c.rivalKey] ||= { pj: 0, pg: 0 }; c.primera = g === 0 && !r.pg; r.pj++;
      if (g === 0) { r.pg++; s.g++; s.racha++; s.mejor = Math.max(s.mejor, s.racha); if (c.meta === 30) s.a30++; if ((c.peor || 0) >= 8) s.remonta++; } else s.racha = 0;
    }
    if (c.torneo) IA.anotarCopa(c, pts);
    guardar(); IA.borrarPartida(IA.tipoDe(c));
    c.nuevos = IA.logros().filter(l => l.si && !antes.has(l.nom));
  },
  finPartido(g) {
    IA.registrar(g);
    const c = ctx, pts = [...P.pts]; clearTimeout(c.tCara);
    P = null; pararReloj();
    if (c.diario) { Sonido.efecto(g === 0 ? 'victoria' : 'derrota', { vol: .8 }); location.hash = '#/diario'; if (g === 0) setTimeout(() => papelitos(document.body), 200); return; }
    if (c.torneo) { Sonido.efecto(g === 0 ? 'victoria' : 'derrota', { vol: .8 }); location.hash = '#/copa'; return; }
    const gane = g === 0, p = PERSONAJES[c.rivalKey], r = IA.record(c.rivalKey), venc = IA.vencidos().length;
    Sonido.efecto(gane ? 'victoria' : 'derrota', { vol: gane ? 1 : .8 });
    const frase = E.aj.chicanas === false ? '' : azar((CHICANAS[c.rivalKey] || {})[gane ? 'fp' : 'fg'] || ['']);
    const sig = RIVALES.find(k => !IA.record(k).pg);
    const d = modal(`<div class="fin-tit ${gane ? 'victoria' : 'derrota'}"><b>${gane ? '¡Victoria!' : 'Derrota'}</b></div>
      <div class="ia-fin"><img src="${caraDe(c.rivalKey, gane ? 's' : 'r')}" alt="${p.nombre}" width="104" height="104" style="--c:${p.color}">
        <div><div class="marc-g ${gane ? 'gane' : ''}">${pts[0]}<span>–</span>${pts[1]}</div><b>${gane ? `Le ganaste a ${p.nombre}` : `Perdiste con ${p.nombre}`}</b>${frase ? `<p>“${frase}”</p>` : ''}</div></div>
      ${c.nuevos && c.nuevos.length ? `<div class="ia-nuevos">${c.nuevos.map(l => `<span>${l.ico} Logro: ${l.nom}</span>`).join('')}</div>` : ''}
      <p class="gris chico">${c.primera ? `Ya le ganaste a ${venc} de ${RIVALES.length}. ` : ''}${p.nombre}: ganaste ${r.pg} de ${r.pj}.</p>
      ${gane && sig ? `<button class="btn amarillo ancho" id="iaSig">Ahora contra ${PERSONAJES[sig].nombre}</button><button class="btn ancho" id="otra">Revancha</button>` : '<button class="btn amarillo ancho" id="otra">Revancha</button>'}
      ${IA.botonesCompartir()}
      <div class="ia-fin-pie"><a data-cerrar href="#/">Cambiar de rival</a><a href="${window.CANAL}" target="_blank" rel="noopener">Ver los videos</a></div>`, null, true);
    d.classList.add(gane ? 'fin-gane' : 'fin-perdi', 'fin-ia');
    if (gane) papelitos(document.body);
    d.querySelector('#otra').onclick = () => { d.remove(); arrancarMesa(IA.cfgLimpia(c)); };
    d.querySelector('#iaSig')?.addEventListener('click', () => { d.remove(); location.hash = IA.hashDe(sig); });
    IA.engancharCompartir(d, { texto: gane ? `Le gané ${pts[0]} a ${pts[1]} a ${p.nombre} al truco. ¿Vos le ganás?` : `${p.nombre} me ganó ${pts[1]} a ${pts[0]} al truco. A ver si vos podés.`, hash: '', img: { tit: gane ? 'Le gané a la IA' : 'Me ganó la IA', rival: c.rivalKey, pts } });
  },
  // la mesa de a cuatro o de a seis se achica entera para que entren también los botones, sin tapar las cartas
  ajustar() {
    const p = $('#paño4'); if (!p) return;
    p.style.zoom = 1; const libre = innerHeight - (p.getBoundingClientRect().top + scrollY) - (innerWidth <= 720 ? 158 : 122);
    p.style.zoom = Math.max(.6, Math.min(1, libre / p.offsetHeight)).toFixed(3);
  },
  // de a cuatro y de a seis
  finEquipo({ pts, gane, n, compa, hash, rivales }) {
    if (gane) { IA.st().eq++; guardar(); }
    Sonido.efecto(gane ? 'victoria' : 'derrota', { vol: gane ? 1 : .8 });
    const k = n === 6 ? 'practica6' : 'practica4', l = n / 2;
    const d = modal(`<div class="fin-tit ${gane ? 'victoria' : 'derrota'}"><b>${gane ? '¡Victoria!' : 'Derrota'}</b></div>
      <div class="ia-fin eq">${rivales.map(x => `<img src="${caraDe(x, gane ? 's' : 'r')}" alt="${PERSONAJES[x].nombre}" width="72" height="72" style="--c:${PERSONAJES[x].color}">`).join('')}</div>
      <div class="marc-g ${gane ? 'gane' : ''}">${pts[0]}<span>–</span>${pts[1]}</div>
      <p><b>${gane ? `Ganaste con ${esc(compa)}` : 'Ganaron ellos'}</b></p>
      <p class="gris chico">${l} contra ${l}: ganaste ${E[k].pg} de ${E[k].pj}.</p>
      <button class="btn amarillo ancho" id="otra4">Otra partida</button>${IA.botonesCompartir()}
      <div class="ia-fin-pie"><a data-cerrar href="#/">Volver al inicio</a><a href="${window.CANAL}" target="_blank" rel="noopener">Ver los videos</a></div>`, null, true);
    d.classList.add(gane ? 'fin-gane' : 'fin-perdi', 'fin-ia');
    if (gane) papelitos(document.body);
    $('#otra4', d).onclick = () => { d.remove(); history.replaceState(null, '', hash); mesa4(hash.split('/')[3], n); };
    IA.engancharCompartir(d, { texto: gane ? `Ganamos ${pts[0]} a ${pts[1]} el ${l} contra ${l} de truco contra la IA. ¿Te sentás?` : `La IA nos ganó ${pts[1]} a ${pts[0]} un ${l} contra ${l} de truco. ¿Vos podés?`, hash: '', img: { tit: gane ? 'Le ganamos a la IA' : 'Nos ganó la IA', rival: rivales[0], pts, sub: `${l} contra ${l}` } });
  },

  // ===== Compartir =====
  botonesCompartir() {
    return `<div class="ia-comp"><button class="btn verde" data-comp="wa">WhatsApp</button><button class="btn" data-comp="img">Compartir</button><button class="btn" data-comp="copiar" aria-label="Copiar el texto con el link">Copiar</button></div>`;
  },
  engancharCompartir(el, { texto, hash, img }) {
    const url = window.SITIO + (hash || ''), todo = `${texto}\n${url}`;
    let archivo = null; // se dibuja antes: el iPhone solo deja compartir si no hay esperas después del toque
    IA.dibujar(img).then(b => { if (b) archivo = new File([b], 'jugale-a-la-ia.png', { type: 'image/png' }); }).catch(() => {});
    const copiar = async () => { try { await navigator.clipboard.writeText(todo); toast('Copiado: pegalo donde quieras'); } catch { const t = document.createElement('textarea'); t.value = todo; document.body.append(t); t.select(); try { document.execCommand('copy'); toast('Copiado: pegalo donde quieras'); } catch { toast(esc(url)); } t.remove(); } };
    el.querySelectorAll('[data-comp]').forEach(b => b.onclick = async e => {
      e.stopPropagation(); const k = b.dataset.comp;
      if (k === 'wa') { window.open(`https://wa.me/?text=${encodeURIComponent(todo)}`, '_blank', 'noopener'); return; }
      if (k === 'copiar') return copiar();
      try {
        if (archivo && navigator.canShare && navigator.canShare({ files: [archivo] })) return await navigator.share({ files: [archivo], text: todo });
        if (navigator.share) return await navigator.share({ text: texto, url });
        if (archivo) { const a = document.createElement('a'); a.href = URL.createObjectURL(archivo); a.download = archivo.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); toast('Imagen guardada'); return; }
        copiar();
      } catch (err) { if (err && err.name !== 'AbortError') copiar(); }
    });
  },
  // la imagen del resultado (1080 x 1080), dibujada en el teléfono de quien juega: no se sube a ningún lado
  async dibujar({ tit, rival, pts, cuad, sep = 'a', sub = '', copa = false }) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 1080; const x = cv.getContext('2d'); if (!x) return null;
    try { await document.fonts.load('80px "Bebas Neue"'); } catch { /* usa la que haya */ }
    const foto = await new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = caraDe(rival); });
    const gr = x.createRadialGradient(540, 470, 80, 540, 520, 820); gr.addColorStop(0, '#16714b'); gr.addColorStop(1, '#07251a'); x.fillStyle = gr; x.fillRect(0, 0, 1080, 1080);
    x.strokeStyle = 'rgba(255,210,30,.55)'; x.lineWidth = 6; x.strokeRect(34, 34, 1012, 1012);
    const F = (t, y, px, col) => { x.fillStyle = col; let s = px; do { x.font = `${s}px "Bebas Neue", Impact, sans-serif`; s -= 4; } while (x.measureText(t).width > 940 && s > 30); x.textAlign = 'center'; x.fillText(t, 540, y); };
    F(tit.toUpperCase(), 172, 118, '#ffd21e');
    const cy = 385, rr = 165; x.save(); x.beginPath(); x.arc(540, cy, rr, 0, 7); x.closePath(); x.fillStyle = PERSONAJES[rival].color; x.fill(); x.clip(); if (foto) x.drawImage(foto, 540 - rr, cy - rr, rr * 2, rr * 2); x.restore();
    x.lineWidth = 10; x.strokeStyle = PERSONAJES[rival].color; x.beginPath(); x.arc(540, cy, rr, 0, 7); x.stroke();
    if (copa) { x.font = '150px sans-serif'; x.textAlign = 'center'; x.fillText('🏆', 760, 540); }
    F(sub || (copa ? `Final contra ${PERSONAJES[rival].nombre}` : PERSONAJES[rival].nombre), 632, 58, '#dfe9e3');
    F(`${pts[0]} ${sep} ${pts[1]}`.toUpperCase(), 838, 220, '#ffffff');
    if (cuad) { const L = 74, G = 16, W = cuad.length * L + (cuad.length - 1) * G; [...IA.cuadritos(cuad)].forEach((e, i) => { x.fillStyle = e === '🟩' ? '#35c26e' : e === '🟥' ? '#ef5350' : '#ffd21e'; x.beginPath(); const px = 540 - W / 2 + i * (L + G); if (x.roundRect) x.roundRect(px, 866, L, L, 14); else x.rect(px, 866, L, L); x.fill(); }); }
    else F(sep === 'de' ? '¿Y vos?' : '¿Vos le ganás?', 912, 62, '#ffd21e');
    F('proyectotruco.vercel.app', 1004, 46, '#b9d3c6');
    return new Promise(ok => cv.toBlob(ok, 'image/png'));
  },

  // ===== Ayuda en la mesa =====
  ayuda() {
    if (!P || !ctx) return;
    const escala = [['1e'], ['1b'], ['7e'], ['7o'], ['3e', '3b', '3o', '3c'], ['2e', '2b', '2o', '2c'], ['1o', '1c'], ['12e', '12b', '12o', '12c'], ['11e', '11b', '11o', '11c'], ['10e', '10b', '10o', '10c'], ['7b', '7c'], ['6e', '6b', '6o', '6c'], ['5e', '5b', '5o', '5c'], ['4e', '4b', '4o', '4c']];
    const mias = P.cartas[0].map(c => c.id), tuya = P.inicial[0];
    const diez = p => { const n = Math.round(p * 10); return n <= 0 ? 'casi nunca' : n >= 10 ? 'casi siempre' : `${n} de cada 10 veces`; };
    let l = [];
    if (P.manoTerminada || P.fin) l.push('La mano ya terminó. Abrí la ayuda en la que viene.');
    else if (ctx.diario) l.push(`Tenés <b>${P.envidoTengo[0]}</b> de envido.`, 'En el desafío del día la ayuda no da consejos, así todos juegan igual.');
    else {
      const pt = Truco.chanceTruco(P, 0, 300);
      l.push(`Jugando bien, con esto ganás la mano <b>${diez(pt)}</b>.`);
      const op = P.opciones(0);
      if (!P.env.hecho && (P.env.pend || op.some(o => ['envido', 'real', 'falta'].includes(o)))) l.push(`Tenés <b>${P.envidoTengo[0]}</b> de envido: le ganás <b>${diez(Truco.chanceEnvido(P, 0))}</b>.`);
      if (op.length && op[0] !== 'buenas' && !op.includes('tanto')) {
        const d = Truco.bot(P, 0, 1, { bluff: 0, envido: 0, nivel: 1, pesca: 0 });
        const NT = ['Cantar truco', 'Cantar retruco', 'Cantar vale cuatro'], ni = P.truco.pend ? P.truco.pend.nivel : P.truco.nivel;
        const tx = !d ? '' : d.tipo === 'jugar' ? `Tirar el ${Truco.nombreCarta(P.cartas[0][d.arg])}` : { quiero: 'Quererlo', noquiero: 'No quererlo', envido: 'Cantar envido', real: 'Cantar real envido', falta: 'Cantar falta envido', mazo: 'Irte al mazo', flor: 'Cantar la flor', truco: NT[ni], subir: NT[ni] }[d.tipo];
        if (tx) l.push(`Lo seguro ahora: <b>${tx}</b>. Mentir corre por tu cuenta.`);
      }
    }
    modal(`<h2>Ayuda</h2><div class="ay-txt">${l.map(t => `<p>${t}</p>`).join('')}</div>
      <p class="gris chico">De la más alta a la más baja. Las tuyas están marcadas; las del mismo cuadro empatan.</p>
      <div class="ay-escala">${escala.map(g => `<div class="${g.some(i => mias.includes(i)) ? 'mia' : tuya.some(c => g.includes(c.id)) ? 'ya' : ''}">${(g.find(i => mias.includes(i)) ? g.filter(i => mias.includes(i)) : [g[0]]).map(i => `<img src="img/cartas/${i}.webp" alt="${Truco.nombreCarta({ n: parseInt(i), p: i.slice(-1) })}">`).join('')}${g.length > 1 && g.length !== 2 ? `<small>los ${parseInt(g[0])}</small>` : ''}</div>`).join('')}</div>
      <button class="btn amarillo ancho" data-cerrar>Seguir jugando</button>`).classList.add('ay');
  },

  PREGUNTAS: [
    ['Nunca jugué, ¿por dónde empiezo?', 'Por <a href="#/leccion" style="text-decoration:underline">tu primera mano</a>: te lleva paso a paso y tarda unos minutos.'],
    ['¿Cómo es la copa?', 'Son ocho en la llave, vos y siete personajes: cuartos, semifinal y final, a 15 puntos. Si perdés, quedás afuera, y podés empezar otra. Los partidos de los demás los juegan las máquinas entre ellas.'],
    ['¿Hay que registrarse o pagar?', 'No. Entrás y jugás, sin cuenta, sin monedas y sin publicidad.'],
    ['¿Juega una IA de verdad?', 'Los rivales son los personajes de los videos del canal, pero acá juega la máquina de este sitio, armada para jugar como cada uno. No es el modelo de IA en vivo.'],
    ['¿La máquina ve mis cartas?', 'No. Decide con sus cartas, con lo que está en la mesa y con los tantos que se dijeron en voz alta. Las cartas se mezclan al azar en cada mano.'],
    ['¿Qué es el desafío del día?', 'Cinco manos contra el rival del día, con las mismas cartas para todos los que jueguen. Hay un solo intento y cambia a la medianoche de Argentina.'],
    ['¿Si cierro la página pierdo el partido?', 'No. Queda guardado en tu teléfono por una semana y lo seguís desde la portada.'],
    ['¿Dónde se guardan mis partidas?', 'Solo en tu teléfono o tu computadora. Si borrás los datos del navegador, se borran también.'],
    ['¿Cómo apago la música o las chicanas?', 'La música, con la notita de arriba. Las chicanas del rival, desde el engranaje, en "Chicanas y atajos".'],
    ['¿Se puede jugar contra otra persona?', 'Todavía no. Dejá tu mail en "Online" y te avisamos cuando salga.'],
    ['¿Por qué no puedo cantar algo?', 'El envido va solo en la primera y antes de tirar tu carta. Y si el rival ya tiró un 4 de última, no se le canta truco: se tira la carta y listo.'],
  ],
};
