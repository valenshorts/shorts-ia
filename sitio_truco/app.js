// Proyecto Truco — prototipo (todo corre en el navegador, sin servidor; se guarda en localStorage)
// Economía y copas con la metodología de trucogame: jugar es gratis, las monedas son escasas y sirven para
// copas, mesas privadas y personalizar el perfil; se ganan con el bono diario (racha) y ganando copas.
const $ = (s, el = document) => el.querySelector(s);
const app = $('#app');
const T = Torneos;
const CLAVE = 'proyecto_truco_v2';
const carta = c => `img/cartas/${c.n}${c.p}.webp`;
const DORSO = 'img/cartas/dorso.webp';
const fmt = n => Number(n).toLocaleString('es-AR');
const mon = n => `<span class="moneda">$</span> ${fmt(n)}`;
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const azar = l => l[Math.floor(Math.random() * l.length)];

// ===== Economía =====
const COSTO = { privado: 2, avatar: 30, apodo: 100, desafio: 1 };
const BONO = [5, 8, 10, 12, 15, 20, 30];        // día 1..7 de racha
const TOPE_BONO = 300;                           // con 300 o más no hay bono (como trucogame)
const SALVAVIDAS = 30;                           // si te quedás en 0, una vez por semana
const BIENVENIDA = 100;
const PACKS = [
  { m: 50, p: 2500 }, { m: 100, p: 4900 }, { m: 200, p: 7500 },
  { m: 400, bonus: 100, p: 14900, extra: 'MÁS VENDIDO' }, { m: 800, bonus: 200, p: 24900, extra: '+25%' },
];
const NIVELES = [[0, 'Principiante'], [100, 'Aprendiz'], [300, 'Truquero'], [700, 'Mentiroso'], [1500, 'Cantor'], [3000, 'Maestro'], [6000, 'Leyenda']];
const XP = { gana: 20, pierde: 5, copa: 100, mundial: 300 };
const AVATARES = ['🧉', '🃏', '🐎', '🦉', '🔥', '⭐', '🐂', '🎩', '👑', '🥩'];

// Copas que siempre hay abiertas (cuando una se llena, aparece otra igual)
const PLANTILLAS = [
  { clave: 'rapida', nombre: 'Copa Rápida', cupo: 8, entrada: 10, empieza: 'Abierta 24 h · arranca al llenarse' },
  { clave: 'clasica', nombre: 'Copa Clásica', cupo: 16, entrada: 20, empieza: 'Abierta 24 h · arranca al llenarse' },
  { clave: 'grande', nombre: 'Copa Grande', cupo: 32, entrada: 40, empieza: 'Abierta 24 h · arranca al llenarse' },
  { clave: 'noche', nombre: 'Copa Nocturna a 30', cupo: 16, entrada: 30, meta: 30, empieza: 'Todas las noches · 23:00' },
  { clave: 'free', nombre: 'Freeroll del día', cupo: 16, entrada: 0, pozoFijo: 60, empieza: 'Gratis · una por día' },
  { clave: 'mundial', nombre: 'Mundial de Truco', tipo: 'mundial', cupo: 64, entrada: 80, empieza: 'Sábados · 18:00' },
];

// ===== Estado =====
const semana = () => { const d = new Date(); const e = new Date(d.getFullYear(), 0, 1); return d.getFullYear() + '-' + Math.ceil(((d - e) / 864e5 + e.getDay() + 1) / 7); };
const hoy = () => new Date().toDateString();
function semilla() {
  const rk = T.bots(40).map(b => ({ nombre: b.nombre, xp: Math.floor(200 + Math.random() * 7000), sem: Math.floor(Math.random() * 600), copas: Math.floor(Math.random() * 25) }));
  return {
    v: 2, monedas: BIENVENIDA, xp: 0, xpSem: 0, semana: semana(), pj: 0, pg: 0, abandonos: 0, copas: 0, copasGanadas: 0,
    apodo: 'Vos', avatar: '🧉', avatares: ['🧉'], racha: 0, ultimoBono: null, salvavidas: null,
    torneos: [], historial: [], ranking: rk, nuevo: true, freeroll: null, compras: 0, mis: null,
  };
}
let E;
try { E = JSON.parse(localStorage.getItem(CLAVE)); } catch { E = null; }
if (!E || E.v !== 2) E = semilla();
const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify(E)); } catch {} };
E.compras ??= 0; E.freeroll ??= null;
const MISIONES = [
  { k: 'jugar', txt: 'Jugá 3 partidas', meta: 3, premio: 5 },
  { k: 'ganar', txt: 'Ganá 2 partidas', meta: 2, premio: 10 },
  { k: 'truco', txt: 'Ganá una mano con truco querido', meta: 1, premio: 5 },
];
function misiones() { if (!E.mis || E.mis.dia !== hoy()) E.mis = { dia: hoy(), jugar: 0, ganar: 0, truco: 0, cobradas: [] }; return E.mis; }
function avanceMision(k, n = 1) {
  const m = misiones(); m[k] += n;
  const mi = MISIONES.find(x => x.k === k);
  if (m[k] >= mi.meta && !m.cobradas.includes(k)) { m.cobradas.push(k); setTimeout(() => { toast(`✅ Misión cumplida: ${mi.txt} · +${mi.premio}`); acreditar(mi.premio, 'Misión: ' + mi.txt, false); }, 1500); }
  guardar();
}
if (E.semana !== semana()) { E.semana = semana(); E.xpSem = 0; E.ranking.forEach(r => (r.sem = Math.floor(Math.random() * 120))); }

function asegurarCopas() {
  for (const p of PLANTILLAS) {
    if (E.torneos.some(t => t.plantilla === p.clave && t.fase === 'inscripcion' && !t.privado)) continue;
    const est = ['Verano', 'Otoño', 'Invierno', 'Primavera'][[0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0][new Date().getMonth()]];
    const t = T.crear({ ...p, nombre: p.clave === 'mundial' ? `${p.nombre} · Edición ${est}` : p.nombre });
    t.plantilla = p.clave; if (p.pozoFijo) t.pozoFijo = p.pozoFijo;
    E.torneos.push(t);
  }
}
asegurarCopas(); guardar();
const torneo = id => E.torneos.find(t => t.id === id);
const nivel = (xp = E.xp) => { let i = 0; NIVELES.forEach(([x], k) => { if (xp >= x) i = k; }); const sig = NIVELES[i + 1]; return { n: i + 1, nombre: NIVELES[i][1], desde: NIVELES[i][0], hasta: sig ? sig[0] : null }; };
const pctAbandono = () => (E.abandonos <= 2 ? 0 : Math.round(E.abandonos / Math.max(1, E.pj) * 100));
const bloqueadoCopas = () => pctAbandono() > 10;
const personajeDe = nombre => { let h = 0; for (const c of nombre) h = (h * 31 + c.charCodeAt(0)) >>> 0; return Object.keys(PERSONAJES)[h % 4]; };

function cobrar(n, motivo) {
  if (E.monedas < n) { toast(`Te faltan ${fmt(n - E.monedas)} monedas`); location.hash = '#/tienda'; return false; }
  E.monedas -= n; E.historial.unshift({ f: Date.now(), n: -n, motivo }); guardar(); pintarMonedas(); Sonido.efecto('moneda', { vol: .6 }); return true;
}
function acreditar(n, motivo, conRelator = true) {
  if (!n) return;
  E.monedas += n; E.historial.unshift({ f: Date.now(), n, motivo }); E.historial = E.historial.slice(0, 50); guardar(); pintarMonedas();
  Sonido.efecto('monedas'); if (conRelator) relator('r_monedas');
  const m = $('.monedas'); m.classList.remove('brilla'); void m.offsetWidth; m.classList.add('brilla');
}
function sumarXP(n) { const antes = nivel().n; E.xp += n; E.xpSem += n; guardar(); if (nivel().n > antes) setTimeout(() => { toast(`¡Subiste a nivel ${nivel().n}: ${nivel().nombre}!`); Sonido.efecto('victoria', { vol: .5 }); }, 600); }

const relator = k => Sonido.voz('relator', k, { espera: 20000 });
function toast(txt) {
  document.querySelectorAll('.toast').forEach(t => t.remove());
  const d = document.createElement('div'); d.className = 'toast'; d.innerHTML = txt; document.body.append(d);
  setTimeout(() => d.remove(), 2400);
}
function pintarMonedas() { $('#monedas').innerHTML = mon(E.monedas); }
function modal(html, alCerrar) {
  document.querySelectorAll('.modal').forEach(m => m.remove());
  const d = document.createElement('div'); d.className = 'modal';
  d.innerHTML = `<div>${html}</div>`;
  d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-cerrar]')) { d.remove(); alCerrar && alCerrar(); } });
  document.body.append(d); return d;
}

// ===== Bono diario con racha =====
(function () { const ayer = new Date(Date.now() - 864e5).toDateString(); if (E.monedas >= TOPE_BONO && E.ultimoBono === ayer) { E.ultimoBono = hoy(); guardar(); } })();
function puedeBono() { return E.ultimoBono !== hoy() && E.monedas < TOPE_BONO; }
function bonoDiario(forzar) {
  if (!puedeBono()) { if (forzar) toast(E.monedas >= TOPE_BONO ? `Con ${TOPE_BONO} monedas o más no hay bono` : 'Ya lo reclamaste hoy, volvé mañana'); return; }
  const ayer = new Date(Date.now() - 864e5).toDateString();
  const dia = E.ultimoBono === ayer ? Math.min(E.racha + 1, 7) : 1;
  const m = modal(`<div style="font-size:42px">🎁</div><h2 style="margin:0">Bono del día</h2>
    <p class="gris chico">Entrá todos los días seguidos y el bono crece. Con ${TOPE_BONO} monedas o más no hay bono.</p>
    <div class="calendario">${BONO.map((b, i) => `<div class="${i + 1 < dia ? 'hecho' : i + 1 === dia ? 'hoy' : ''}"><small>Día ${i + 1}</small><b>${b}</b></div>`).join('')}</div>
    <button class="btn amarillo ancho" id="reclamar">Reclamar ${mon(BONO[dia - 1])}</button>`);
  $('#reclamar', m).onclick = () => {
    E.racha = dia; E.ultimoBono = hoy(); guardar();
    acreditar(BONO[dia - 1], `Bono diario (día ${dia})`, false); relator('r_bono');
    m.remove(); ir();
  };
}

// ===== Router =====
const rutas = { '': inicio, copas: lista, torneos: lista, torneo: verTorneo, jugar: elegirRival, mesa, tienda, crear: crearPrivado, unirse, perfil, ranking };
function ir() {
  const [r, arg, sub] = location.hash.replace(/^#\/?/, '').split('/');
  const sec = r === 'torneo' || r === 'crear' || r === 'unirse' || r === 'torneos' ? 'copas' : r === 'mesa' ? 'jugar' : r;
  document.querySelectorAll('[data-r]').forEach(a => a.classList.toggle('activo', a.dataset.r === (sec || '')));
  if (P && ctx?.t && !P.fin && r !== 'mesa') {
    const destino = location.hash, t = ctx.t, pts = [...P.pts];
    history.replaceState(null, '', ctx.hash);
    const m = modal(`<h2 style="margin:0">¿Te vas de la mesa?</h2><p class="gris">Si te vas, perdés este partido ${pts[0]} a ${t.meta} y te cuenta como abandono.</p>
      <button class="btn amarillo ancho" data-cerrar>Me quedo</button><button class="btn rojo ancho" id="meVoy">Me voy igual</button>`);
    $('#meVoy', m).onclick = () => { T.cargarMio(t, pts[0], t.meta); E.pj++; E.abandonos++; guardar(); P = null; m.remove(); location.hash = destino; };
    return;
  }
  document.body.classList.toggle('en-mesa', r === 'mesa');
  document.querySelectorAll('.modal').forEach(m => m.remove());
  if (r !== 'mesa') { pararMesa(); Sonido.musica('lobby'); }
  asegurarCopas();
  (rutas[r] || inicio)(arg, sub);
  pintarMonedas();
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', ir);
document.addEventListener('click', e => { if (e.target.closest('.btn, .pestañas a, .barra nav a, .tabs button, .tabs a, .opciones button, .rivalcard')) Sonido.efecto('clic', { vol: .5 }); });

function pintarSonido() { $('#sonido').textContent = Sonido.cfg.mudo ? '🔇' : '🔊'; }
$('#sonido').onclick = () => { Sonido.set('mudo', !Sonido.cfg.mudo); pintarSonido(); };
pintarSonido();

// ===== Vistas =====
function tarjeta(t, destacado) {
  const lleno = Math.round(t.inscriptos / t.cupo * 100);
  const et = t.privado ? '<span class="etiqueta privado">Privado</span>'
    : t.tipo === 'mundial' ? '<span class="etiqueta mundial">🏆 Mundial</span>'
    : t.entrada === 0 ? '<span class="etiqueta gratis">Gratis</span>' : `<span class="etiqueta">Copa de ${t.cupo}</span>`;
  const vivo = t.fase !== 'inscripcion' && t.fase !== 'fin' ? '<span class="etiqueta vivo">● Jugando</span>' : '';
  const pr = T.premios(t);
  return `<a class="torneo ${destacado ? 'destacado' : ''}" href="#/torneo/${t.id}">
    <div class="botonera">${et}${vivo}</div>
    <h3>${esc(t.nombre)}</h3>
    <div class="pozo">${mon(pr[0])}<span class="gris chico" style="font-weight:600">&nbsp;al campeón</span></div>
    <div class="datos"><span><b>${t.cupo}</b> jugadores</span><span>Entrada <b>${t.entrada ? fmt(t.entrada) : 'gratis'}</b></span><span>A <b>${t.meta}</b></span>
      <span>${t.formato === 'grupos' ? 'Grupos + llaves' : 'Eliminación directa'}</span></div>
    ${destacado ? `<div class="fases">${T.etapas(t).map(e => `<span class="fase">${e}</span>`).join('')}</div>` : ''}
    <div class="barra-cupo"><i style="width:${lleno}%"></i></div>
    <div class="gris chico">${t.fase === 'inscripcion' ? `${t.inscriptos}/${t.cupo} anotados · ${t.empieza}` : T.etapaActual(t)}</div>
  </a>`;
}
function cuentaMundial() {
  const d = new Date(), s = new Date(d); s.setDate(d.getDate() + ((6 - d.getDay() + 7) % 7)); s.setHours(18, 0, 0, 0);
  if (s <= d) s.setDate(s.getDate() + 7);
  const h = Math.floor((s - d) / 36e5);
  return `arranca en ${h >= 24 ? Math.floor(h / 24) + ' d ' : ''}${h % 24} h`;
}
function rivalCard(k, p) {
  return `<button class="rivalcard" data-rival="${k}" style="--c:${p.color}"><span class="cara">${p.emoji}</span><b>${p.nombre}</b><span class="gris chico">${p.frase}</span></button>`;
}

function inicio() {
  const mundial = E.torneos.find(t => t.plantilla === 'mundial' && t.fase === 'inscripcion');
  const enJuego = E.torneos.filter(t => t.fase !== 'inscripcion' && t.fase !== 'fin');
  const copas = E.torneos.filter(t => t.fase === 'inscripcion' && !t.privado && t.plantilla !== 'mundial').slice(0, 4);
  const nv = nivel();
  app.innerHTML = `
  <section class="hero">
    <h1>Truco online con <span>copas de verdad</span>.</h1>
    <p>Jugá gratis contra el Tano, la Pepa, Don Ramón o el Gringo, cada uno con su voz y sus mañas. Anotate en copas de 8, 16 y 32, o en el Mundial de 64 con 16avos, final y tercer puesto.</p>
    <div class="botonera">
      <a class="btn amarillo" href="#/jugar">▶ Jugar gratis</a>
      <a class="btn" href="#/copas">Ver copas</a>
    </div>
    <div class="cartas-hero"><img src="img/cartas/1e.webp" alt=""><img src="img/cartas/1b.webp" alt=""><img src="img/cartas/7e.webp" alt=""></div>
  </section>
  <div class="tira">
    <a href="#/perfil" class="mini"><span class="avatar yo">${E.avatar}</span><div><b>${esc(E.apodo)}</b><div class="gris chico">Nivel ${nv.n} · ${nv.nombre}</div></div></a>
    ${puedeBono() ? '<button class="mini brillo" id="bono"><span class="ico">🎁</span><div><b>Bono del día</b><div class="gris chico">Reclamalo</div></div></button>' : `<div class="mini"><span class="ico">🔥</span><div><b>Racha de ${E.racha} día${E.racha === 1 ? '' : 's'}</b><div class="gris chico">Volvé mañana</div></div></div>`}
    <a href="#/ranking" class="mini"><span class="ico">🏅</span><div><b>Ranking</b><div class="gris chico">${E.xp ? `Puesto #${posicion('sem')} esta semana` : 'Jugá 1 partida y entrás'}</div></div></a>
  </div>
  <h2>Misiones de hoy</h2><div class="lista">${MISIONES.map(mi => { const m = misiones(), v = Math.min(m[mi.k], mi.meta), ok = m.cobradas.includes(mi.k);
    return `<div class="partido ${ok ? 'hecha' : ''}"><span>${ok ? '✅' : '🎯'} ${mi.txt}</span><span class="res gris chico">${v}/${mi.meta}</span><span class="res">${mon(mi.premio)}</span></div>`; }).join('')}</div>
  ${enJuego.length ? `<h2>Tus copas en juego</h2><div class="grilla">${enJuego.map(t => tarjeta(t)).join('')}</div>` : ''}
  <h2>Torneo estrella <span class="cuenta">${cuentaMundial()}</span></h2>
  <div class="grilla">${tarjeta(mundial, true)}</div>
  <h2>Copas abiertas</h2>
  <div class="grilla">${copas.map(t => tarjeta(t)).join('')}</div>
  <h2>Elegí tu rival</h2>
  <div class="rivales">${Object.entries(PERSONAJES).map(([k, p]) => rivalCard(k, p)).join('')}</div>
  ${pie()}`;
  $('#bono')?.addEventListener('click', () => bonoDiario(true));
  app.querySelectorAll('[data-rival]').forEach(b => b.onclick = () => { location.hash = `#/mesa/rapida/${b.dataset.rival}/15`; });
}

function elegirRival() {
  app.innerHTML = `<h1>Jugar gratis</h1><p class="gris" style="margin:6px 0 18px">Mano a mano, sin gastar monedas. Cada partida suma experiencia para el ranking.</p>
  <div class="opciones" id="pts" style="max-width:260px"><button data-v="15" class="activo">A 15 puntos</button><button data-v="30">A 30 puntos</button></div>
  <h2>Elegí rival</h2><div class="rivales">${Object.entries(PERSONAJES).map(([k, p]) => rivalCard(k, p)).join('')}</div>
  <h2>Mesa privada</h2>
  <div class="torneo"><span class="etiqueta privado">${COSTO.privado} monedas</span><h3>Jugá con un amigo</h3><p class="gris chico">Creás la mesa y le pasás el código. En el prototipo la completa un bot.</p>
  <button class="btn" id="privada">Crear mesa privada · ${mon(COSTO.privado)}</button></div>
  <p class="gris chico" style="margin-top:14px">Mesas de 2 contra 2 y 3 contra 3: próximamente.</p>${pie()}`;
  let meta = 15;
  $('#pts').onclick = e => { const b = e.target.closest('button'); if (!b) return; meta = +b.dataset.v; $('#pts').querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b)); };
  app.querySelectorAll('[data-rival]').forEach(b => b.onclick = () => { location.hash = `#/mesa/rapida/${b.dataset.rival}/${meta}`; });
  $('#privada').onclick = () => {
    if (!cobrar(COSTO.privado, 'Mesa privada')) return;
    const cod = Math.random().toString(36).slice(2, 8).toUpperCase();
    modal(`<h2 style="margin:0">Mesa privada lista</h2><div class="codigo">${cod}</div>
      <p class="gris chico">Pasale este código a tu amigo. Mientras tanto se sienta un bot.</p>
      <a class="btn amarillo" data-cerrar href="#/mesa/rapida/${azar(Object.keys(PERSONAJES))}/${meta}">Sentarme a la mesa</a>`);
  };
}

function lista() {
  const pub = E.torneos.filter(t => !t.privado && t.fase === 'inscripcion');
  const mias = E.torneos.filter(t => t.fase !== 'inscripcion' && t.fase !== 'fin');
  const priv = E.torneos.filter(t => t.privado && t.fase === 'inscripcion');
  const fin = E.torneos.filter(t => t.fase === 'fin').slice(-6).reverse();
  app.innerHTML = `<h1>Copas</h1>
  <p class="gris" style="margin-top:6px">Grupos de 4, pasan los 2 primeros y sigue por eliminación directa. Arrancan cuando se llena el cupo. Premio en monedas al campeón y al subcampeón (en el Mundial, también al 3ro).</p>
  ${bloqueadoCopas() ? `<div class="aviso rojo" style="margin-top:12px">Tenés ${pctAbandono()}% de abandonos. Con más de 10% no podés entrar a copas: terminá partidas para bajarlo.</div>` : ''}
  <div class="botonera" style="margin-top:14px"><a class="btn amarillo" href="#/crear">+ Armar torneo privado</a><a class="btn" href="#/unirse">Entrar con código</a></div>
  ${mias.length ? `<h2>Jugando ahora</h2><div class="grilla">${mias.map(t => tarjeta(t)).join('')}</div>` : ''}
  ${priv.length ? `<h2>Tus privados</h2><div class="grilla">${priv.map(t => tarjeta(t)).join('')}</div>` : ''}
  <h2>Abiertas</h2><div class="grilla">${pub.map(t => tarjeta(t, t.tipo === 'mundial')).join('')}</div>
  ${fin.length ? `<h2>Terminadas</h2><div class="lista">${fin.map(t => `<a class="partido" href="#/torneo/${t.id}">${esc(t.nombre)}<span class="res">${typeof t.puesto === 'number' ? ['🏆 Campeón', '🥈 Subcampeón', '🥉 Tercero'][t.puesto - 1] : esc(t.puesto || '—')}</span></a>`).join('')}</div>` : ''}
  ${pie()}`;
}

const pestaña = {};
function relatar(ev, t) {
  if (!ev) return;
  const mapa = { fecha2: 'r_fecha2', fecha3: 'r_fecha3', '16avos': 'r_16avos', Octavos: 'r_octavos', Cuartos: 'r_cuartos', Semi: 'r_semi', Final: 'r_final' };
  if (ev.afuera) { relator('r_afuera'); Sonido.efecto('derrota', { vol: .6 }); return; }
  if (ev.evento === 'campeon') { relator('r_campeon'); Sonido.efecto('hinchada'); return; }
  if (mapa[ev.evento] && !t.eliminado) { relator(mapa[ev.evento]); if (ev.evento === 'Final' && t.tercero_activo && T.miPartido(t)?.clave === 'tercero') relator('r_tercero'); }
}

function verTorneo(id, tab) {
  const t = torneo(id);
  if (!t) return lista();
  const fases = T.etapas(t), act = T.etapaActual(t);
  const iAct = fases.indexOf(act);
  const m = T.miPartido(t);
  const pr = T.premios(t);
  let bloque = '';
  if (t.fase === 'inscripcion') {
    bloque = `<div class="aviso">Una vez inscripto no podés salir: cada partido que no juegues cuenta como abandono. El campeón juega ${T.partidasCampeon(t)} partidos.
      <b>En el prototipo el cupo se llena al toque con bots</b> para que lo puedas probar entero.</div>
      <div class="botonera" style="margin-top:12px"><button class="btn amarillo" id="anotar" ${bloqueadoCopas() || (t.plantilla === 'free' && E.freeroll === hoy()) ? 'disabled' : ''}>${t.plantilla === 'free' && E.freeroll === hoy() ? 'Ya jugaste el de hoy · volvé mañana' : `Inscribirme · ${t.entrada ? mon(t.entrada) : 'gratis'}`}</button></div>
      ${t.codigo ? `<h2>Código para tus amigos</h2><div class="codigo">${t.codigo}</div><p class="gris chico" style="margin-top:8px">Pasalo por WhatsApp: entran desde "Entrar con código".</p>` : ''}`;
  } else if (t.fase === 'fin') {
    const pod = t.podio || [];
    const nom = id => id === T.YO ? E.apodo : T.nombre(t, id);
    bloque = `<div class="campeon"><div class="copa">🏆</div><h1>${esc(nom(pod[0]))}</h1><p class="gris">Campeón · ${esc(t.nombre)}</p>
      <p style="margin-top:10px;line-height:1.7">🥈 ${esc(nom(pod[1]))}${pod[2] ? `<br>🥉 ${esc(nom(pod[2]))}` : ''}</p>
      <p style="margin-top:14px;font-weight:800">${t.premio ? `Ganaste ${mon(t.premio)}` : `Tu resultado: ${typeof t.puesto === 'number' ? t.puesto + 'º' : 'afuera en ' + esc(t.puesto || '—')}`}</p></div>`;
  } else if (m) {
    const riv = T.rivalDe(t, m.p), nom = T.nombre(t, riv), pj = PERSONAJES[personajeDe(nom)];
    bloque = `<div class="aviso"><div class="gris chico">${m.etapa}</div>
      <h3 style="margin:4px 0 10px">Tu partido: vos vs ${esc(nom)} <span class="gris chico">${pj.emoji} juega como ${pj.nombre} · rating ${T.rating(t, riv)}</span></h3>
      <div class="botonera"><a class="btn amarillo" href="#/mesa/${t.id}">▶ Jugar partido a ${t.meta}</a><button class="btn" id="simMio">Simular (solo prototipo)</button></div><button class="link-rojo" id="abandonar">Abandonar la copa</button></div>`;
  } else {
    bloque = `<div class="aviso">${t.eliminado ? `Quedaste afuera en <b>${esc(t.puesto)}</b>. Podés seguir mirando cómo termina.` : 'Tu partido de esta fecha ya está. Esperando que terminen los demás.'}
      <div class="botonera" style="margin-top:10px"><button class="btn amarillo" id="avanzar">${t.eliminado ? 'Ver siguiente ronda' : 'Seguir'}</button>${t.eliminado ? '<button class="btn" id="simTodo">Ver hasta la final</button>' : ''}</div></div>`;
  }

  const tabs = [];
  if (t.formato === 'grupos' && t.grupos.length) tabs.push(['grupos', 'Grupos']);
  if (t.llaves.length || t.fase !== 'inscripcion') tabs.push(['llaves', 'Llaves']);
  tabs.push(['premios', 'Premios']);
  const guardada = pestaña[id];
  const tabSel = tab || (tabs.some(x => x[0] === guardada) ? guardada : (t.fase === 'llaves' || t.fase === 'fin') ? 'llaves' : tabs[0][0]);

  app.innerHTML = `
    <a class="gris chico" href="#/copas">← Copas</a>
    <h1 style="margin-top:8px">${esc(t.nombre)}</h1>
    <div class="datos gris chico" style="display:flex;gap:14px;flex-wrap:wrap;margin:8px 0 12px">
      <span>${t.cupo} jugadores</span><span>Partidos a ${t.meta}</span><span>Entrada ${t.entrada ? fmt(t.entrada) : 'gratis'}</span><span>Campeón <b style="color:var(--amarillo)">${fmt(pr[0])}</b></span>${t.codigo ? `<span>Código <b>${t.codigo}</b></span>` : ''}</div>
    <div class="fases">${fases.map((f, i) => `<span class="fase ${t.fase === 'fin' || i < iAct ? 'hecha' : i === iAct ? 'actual' : ''}">${f}</span>`).join('')}</div>
    <div style="margin-top:16px">${bloque}</div>
    <div class="tabs">${tabs.map(([k, n]) => `<button data-tab="${k}" class="${k === tabSel ? 'activo' : ''}">${n}</button>`).join('')}</div>
    <div id="cont"></div>${pie()}`;

  const cont = $('#cont');
  const pintar = (k, clic) => {
    if (clic) pestaña[id] = k;
    app.querySelectorAll('[data-tab]').forEach(b => b.classList.toggle('activo', b.dataset.tab === k));
    cont.innerHTML = k === 'grupos' ? grupos(t) : k === 'llaves' ? llaves(t) : premios(t);
  };
  app.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => pintar(b.dataset.tab, true));
  pintar(tabSel);

  $('#anotar')?.addEventListener('click', () => {
    if (t.entrada && !cobrar(t.entrada, `Inscripción ${t.nombre}`)) return;
    if (t.plantilla === 'free') E.freeroll = hoy();
    E.copas++;
    T.arrancar(t); guardar(); asegurarCopas();
    relator('r_inscripto'); relator(t.tipo === 'mundial' ? 'r_mundial' : 'r_copa'); if (t.tipo === 'mundial') relator('r_fecha1');
    toast('¡Adentro! Se llenó el cupo y arrancó'); verTorneo(id);
  });
  $('#simMio')?.addEventListener('click', () => {
    const gano = Math.random() < .45, otro = Math.floor(Math.random() * t.meta);
    const s = gano ? [t.meta, otro] : [otro, t.meta];
    T.cargarMio(t, s[0], s[1]); guardar(); // simulado: no suma XP ni misiones
    Sonido.efecto(gano ? 'gana_baza' : 'pierde_baza');
    toast(gano ? `Ganaste ${s[0]} a ${s[1]}` : `Perdiste ${s[0]} a ${s[1]}`); seguir(t);
  });
  $('#abandonar')?.addEventListener('click', () => {
    const mm = modal(`<h2 style="margin:0">¿Abandonar la copa?</h2><p class="gris">Perdés 0 a ${t.meta} los partidos que te quedan y suma a tu porcentaje de abandonos. No se devuelve la entrada.</p>
      <button class="btn rojo ancho" id="si">Abandonar</button><button class="btn ancho" data-cerrar>Seguir jugando</button>`);
    $('#si', mm).onclick = () => { const n = T.abandonar(t); E.abandonos += n; E.pj += n; guardar(); mm.remove(); toast(`Abandonaste: ${n} partido${n === 1 ? '' : 's'} perdido${n === 1 ? '' : 's'}`); verTorneo(id); };
  });
  $('#avanzar')?.addEventListener('click', () => seguir(t));
  $('#simTodo')?.addEventListener('click', () => { T.simularTodo(t); premiar(t); guardar(); verTorneo(id); });
}
// Avanza el torneo hasta que te vuelva a tocar (o hasta que quedes afuera / termine)
function seguir(t) {
  let ev = null, n = 0;
  while (!T.miPartido(t) && t.fase !== 'fin' && n++ < 10) {
    const r = T.avanzar(t);
    if (r.error) break;
    ev = r;
    if (r.afuera) break;
  }
  relatar(ev, t); premiar(t); guardar(); verTorneo(t.id);
}
function premiar(t) {
  if (t.fase !== 'fin' || t.cobrado) return;
  t.cobrado = true;
  if (t.puesto === 1) { E.copasGanadas++; sumarXP(t.tipo === 'mundial' ? XP.mundial : XP.copa); }
  if (t.premio) setTimeout(() => acreditar(t.premio, `Premio ${t.nombre}`), 900);
}

function grupos(t) {
  const n = id => (id === T.YO ? `<b>${esc(E.apodo)}</b>` : esc(T.nombre(t, id)));
  return `<div class="grupos">${t.grupos.map(g => {
    const tb = T.tabla(t, g);
    return `<div class="grupo"><h4>GRUPO ${g.letra}</h4><table>
      <tr><th>#</th><th>Jugador</th><th>PJ</th><th>PG</th><th>Dif</th><th>Pts</th></tr>
      ${tb.map((f, i) => `<tr class="${i < 2 && f.pj ? 'pasa' : ''} ${f.id === T.YO ? 'yo' : ''}"><td>${i + 1}</td><td>${n(f.id)}</td><td>${f.pj}</td><td>${f.pg}</td><td>${f.tf - f.tc > 0 ? '+' : ''}${f.tf - f.tc}</td><td><b>${f.pts}</b></td></tr>`).join('')}
    </table></div>`;
  }).join('')}</div><p class="gris chico" style="margin-top:10px">Pasan los 2 primeros. Ganar = 3 puntos. Desempate: el partido entre ellos, después diferencia de tantos.</p>`;
}
function cruce(t, p, extra = '') {
  const jug = p.ra !== null;
  const nom = id => id === T.YO ? esc(E.apodo) : id ? esc(T.nombre(t, id)) : 'A definir';
  const lado = (id, r, gana) => `<div class="${jug ? (gana ? 'gana' : 'pierde') : ''} ${id === T.YO ? 'yo' : ''}"><span>${nom(id)}</span><span>${jug ? r : ''}</span></div>`;
  const mio = p.a === T.YO || p.b === T.YO;
  return `<div class="cruce ${mio ? 'mio' : ''} ${extra}">${lado(p.a, p.ra, p.ra > p.rb)}${lado(p.b, p.rb, p.rb > p.ra)}</div>`;
}
function llaves(t) {
  if (!t.llaves.length) {
    const n = t.formato === 'grupos' ? t.cupo / 2 : t.cupo;
    return `<div class="aviso">Las llaves se arman ${t.formato === 'grupos' ? `cuando termina la fase de grupos (1º A vs 2º B, 1º B vs 2º A…). Arranca en <b>${T.RONDAS[n]}</b>` : 'cuando arranca el torneo'}.</div>`;
  }
  const cols = [...t.llaves];
  let n = cols[cols.length - 1].length;
  while (n > 1) { n /= 2; cols.push(Array.from({ length: n }, () => ({ a: null, b: null, ra: null, rb: null }))); }
  return `<div class="llaves">${cols.map(r => `<div class="ronda"><h4>${T.RONDAS[r.length * 2]}</h4>${r.map(p => cruce(t, p)).join('')}
    ${r.length === 1 && t.tercero_activo ? `<h4 style="margin-top:18px">Tercer puesto</h4>${cruce(t, t.tercero || { a: null, b: null, ra: null, rb: null }, 'tercero')}` : ''}</div>`).join('')}</div>`;
}
function premios(t) {
  const pr = T.premios(t);
  return `<div class="lista">${pr.map((p, i) => `<div class="partido"><span>${['🏆 Campeón', '🥈 Subcampeón', '🥉 Tercero'][i]}</span><span class="res">${mon(p)}</span></div>`).join('')}</div>
    <p class="gris chico" style="margin-top:10px">${t.pozoFijo ? 'Premio garantizado por la casa.' : `Pozo = ${t.cupo} × ${fmt(t.entrada)} menos ${Math.round(T.CASA * 100)}% de la casa. Se acredita al terminar la copa.`}</p>`;
}

function crearPrivado() {
  const sel = { cupo: 8, grupos: true, meta: 15, entrada: 0, tercero: false };
  app.innerHTML = `<h1>Armá tu torneo privado</h1><p class="gris" style="margin:6px 0 18px">Solo entra quien tenga el código. Crear el torneo cuesta ${COSTO.privado} monedas.</p>
  <div class="form">
    <label>Nombre<input id="nom" value="Torneo de los pibes" maxlength="40"></label>
    <label>Jugadores<div class="opciones" data-k="cupo">${[4, 8, 16, 32, 64].map(n => `<button data-v="${n}">${n}</button>`).join('')}</div></label>
    <label>Formato<div class="opciones" data-k="grupos"><button data-v="true">Grupos + llaves</button><button data-v="false">Eliminación directa</button></div></label>
    <label>Partido por el 3er puesto<div class="opciones" data-k="tercero"><button data-v="true">Sí</button><button data-v="false">No</button></div></label>
    <label>Partidos a<div class="opciones" data-k="meta"><button data-v="15">15 puntos</button><button data-v="30">30 puntos</button></div></label>
    <label>Entrada (monedas)<div class="opciones" data-k="entrada">${[0, 5, 10, 20, 50].map(n => `<button data-v="${n}">${n ? fmt(n) : 'Gratis'}</button>`).join('')}</div></label>
    <p class="gris chico" id="resumen"></p>
    <button class="btn amarillo" id="crear">Crear y sacar código · ${mon(COSTO.privado)}</button>
  </div>${pie()}`;
  const pint = () => {
    const okGr = sel.cupo >= 8;
    app.querySelector('[data-k=grupos] [data-v=true]').disabled = !okGr;
    if (!okGr) sel.grupos = false;
    app.querySelectorAll('.opciones').forEach(o => o.querySelectorAll('button').forEach(b => b.classList.toggle('activo', String(sel[o.dataset.k]) === b.dataset.v)));
    const f = T.etapas({ cupo: sel.cupo, formato: sel.grupos ? 'grupos' : 'llaves', tercero_activo: sel.tercero });
    $('#resumen').innerHTML = `Fases: ${f.join(' → ')}${sel.cupo < 8 ? ' · (grupos desde 8 jugadores)' : ''}`;
  };
  app.querySelectorAll('.opciones').forEach(o => o.onclick = e => {
    const b = e.target.closest('button'); if (!b || b.disabled) return;
    const v = b.dataset.v; sel[o.dataset.k] = v === 'true' ? true : v === 'false' ? false : +v; pint();
  });
  pint();
  $('#crear').onclick = () => {
    if (!cobrar(COSTO.privado, 'Crear torneo privado')) return;
    const t = T.crear({ nombre: $('#nom').value.trim() || 'Torneo privado', tipo: 'privado', cupo: sel.cupo, entrada: sel.entrada, meta: sel.meta, privado: true, empieza: 'Cuando se llene', tercero: sel.tercero, grupos: sel.grupos });
    E.torneos.push(t); guardar(); location.hash = `#/torneo/${t.id}`;
  };
}

function unirse() {
  app.innerHTML = `<h1>Entrar con código</h1><div class="form" style="margin-top:16px">
    <label>Código de 6 letras<input id="cod" maxlength="6" placeholder="Ej: K7TRUQ" style="text-transform:uppercase;font-size:22px;letter-spacing:6px;text-align:center"></label>
    <button class="btn amarillo" id="ent">Entrar</button>
    <p class="gris chico">En el prototipo cualquier código abre un torneo de ejemplo de 8 jugadores.</p></div>${pie()}`;
  $('#ent').onclick = () => {
    const c = $('#cod').value.trim().toUpperCase().replace(/[^A-Z0-9]/g, '');
    if (c.length < 4) return toast('Poné el código completo');
    let t = E.torneos.find(x => x.codigo === c);
    if (!t) { t = T.crear({ nombre: 'Privado de un amigo', tipo: 'privado', cupo: 8, entrada: 0, privado: true }); t.codigo = c; t.inscriptos = 5; E.torneos.push(t); guardar(); }
    location.hash = `#/torneo/${t.id}`;
  };
}

function posicion(tipo) {
  const yo = tipo === 'sem' ? E.xpSem : E.xp;
  return 1 + E.ranking.filter(r => (tipo === 'sem' ? r.sem : r.xp) > yo).length;
}
function ranking(tab = 'sem') {
  const campo = tab === 'global' ? 'xp' : 'sem';
  const filas = [...E.ranking.map(r => ({ ...r, yo: false })), { nombre: E.apodo, xp: E.xp, sem: E.xpSem, copas: E.copasGanadas, yo: true }]
    .sort((a, b) => b[campo] - a[campo]);
  const mia = filas.findIndex(f => f.yo);
  const mostrar = filas.slice(0, 25).concat(mia >= 25 ? [filas[mia]] : []);
  app.innerHTML = `<h1>Ranking</h1><p class="gris" style="margin-top:6px">Cada partida suma experiencia: ganar ${XP.gana}, perder ${XP.pierde}, ganar una copa ${XP.copa}, el Mundial ${XP.mundial}. El semanal arranca de cero cada semana y el top 10 cobra: 1º 100 monedas, 2º 60, 3º 40, del 4º al 10º 15.</p>
  <div class="tabs"><a class="${campo === 'sem' ? 'activo' : ''}" href="#/ranking/sem">Semanal</a><a class="${campo === 'xp' ? 'activo' : ''}" href="#/ranking/global">Global</a></div>
  <div class="grupo"><table><tr><th>#</th><th>Jugador</th><th>Nivel</th><th>Copas</th><th>XP</th></tr>
  ${mostrar.map(f => {
    const pos = filas.indexOf(f) + 1, nv = nivel(f.xp);
    return `<tr class="${f.yo ? 'yo' : ''}"><td>${pos <= 3 ? ['🥇', '🥈', '🥉'][pos - 1] : pos}</td><td>${f.yo ? E.avatar + ' ' : ''}${esc(f.nombre)}</td><td>${nv.n}</td><td>${f.copas}</td><td><b>${fmt(f[campo])}</b></td></tr>`;
  }).join('')}</table></div>${pie()}`;
}

function tienda() {
  app.innerHTML = `<h1>Tienda</h1>
  <p class="gris" style="margin:6px 0 18px">Jugar es gratis. Las monedas sirven para anotarte en copas, crear mesas y torneos privados y personalizar tu perfil. No se cambian por plata. Pago con Mercado Pago (en el prototipo es simulado: no se cobra nada).</p>
  ${E.compras ? '' : '<div class="aviso" style="margin-bottom:14px">🔥 <b>Primera compra: monedas al doble.</b> Cualquier pack.</div>'}
  <div class="packs">${PACKS.map((k, i) => `<div class="pack">${k.extra ? `<span class="cinta">${k.extra}</span>` : ''}
    <div class="pila">${'<span class="moneda">$</span>'.repeat(Math.min(i + 2, 6))}</div>
    <div class="cant">${fmt(k.m)}${k.bonus ? `<small> +${k.bonus}</small>` : ''}</div><div class="gris chico">monedas${k.bonus ? ' + bonus' : ''}</div>
    <div class="precio">$ ${fmt(k.p)}</div>
    <button class="btn amarillo ancho" data-i="${i}">Comprar</button><button class="btn ancho sinborde" data-regalo="${i}">🎁 Regalar</button></div>`).join('')}</div>
  <p class="gris chico" style="margin-top:8px">Precios de ejemplo en pesos, a partir de los packs de trucogame (50 monedas ≈ US$ 2).</p>
  <h2>Gratis</h2><div class="lista">
    <div class="partido">🎁 Bono diario (sube con la racha, hasta ${BONO[6]})<span class="res"><button class="btn" id="bono" ${puedeBono() ? '' : 'disabled'}>${puedeBono() ? 'Reclamar' : E.monedas >= TOPE_BONO ? `Tenés +${TOPE_BONO}` : 'Mañana'}</button></span></div>
    <div class="partido">🛟 Salvavidas: si te quedan menos de 10, ${SALVAVIDAS} monedas por semana<span class="res"><button class="btn" id="salva" ${E.monedas < 10 && E.salvavidas !== semana() ? '' : 'disabled'}>Pedir</button></span></div>
    <div class="partido">🏆 Ganar copas<span class="res gris chico">campeón y subcampeón</span></div></div>
  <h2>En qué se gastan</h2><div class="lista">
    <div class="partido">Inscripción a copas<span class="res">${mon(10)} a ${mon(80)}</span></div>
    <div class="partido">Mesa o torneo privado<span class="res">${mon(COSTO.privado)}</span></div>
    <div class="partido">Cambiar avatar<span class="res">${mon(COSTO.avatar)}</span></div>
    <div class="partido">Cambiar apodo<span class="res">${mon(COSTO.apodo)}</span></div></div>
  <h2>Movimientos</h2><div class="lista">${E.historial.length ? E.historial.slice(0, 10).map(h => `<div class="partido chico">${esc(h.motivo)}<span class="res" style="color:${h.n > 0 ? '#5fd68f' : '#ff8a8d'}">${h.n > 0 ? '+' : ''}${fmt(h.n)}</span></div>`).join('') : '<p class="gris chico">Todavía no hay movimientos.</p>'}</div>${pie()}`;
  app.querySelectorAll('[data-i]').forEach(b => b.onclick = () => {
    const k = PACKS[b.dataset.i];
    const m = modal(`<h2 style="margin:0">Confirmar compra</h2><p>${fmt((k.m + (k.bonus || 0)) * (E.compras ? 1 : 2))} monedas por <b>$ ${fmt(k.p)}</b></p><p class="gris chico">Prototipo: no se cobra nada.</p>
      <button class="btn amarillo ancho" id="ok">Pagar con Mercado Pago (simulado)</button><button class="btn ancho" data-cerrar>Cancelar</button>`);
    $('#ok', m).onclick = () => { m.remove(); const x = E.compras ? 1 : 2; E.compras++; acreditar((k.m + (k.bonus || 0)) * x, `Compra pack ${fmt(k.m)}${x > 1 ? ' (primera: doble)' : ''}`); tienda(); };
  });
  app.querySelectorAll('[data-regalo]').forEach(b => b.onclick = () => toast('Regalar packs con mensaje: próximamente'));
  $('#bono').onclick = () => bonoDiario(true);
  $('#salva').onclick = () => { E.salvavidas = semana(); acreditar(SALVAVIDAS, 'Salvavidas'); tienda(); };
}

function perfil() {
  const nv = nivel(), pct = nv.hasta ? Math.round((E.xp - nv.desde) / (nv.hasta - nv.desde) * 100) : 100;
  const mios = E.torneos.filter(t => t.fase !== 'inscripcion').slice(-8).reverse();
  const c = Sonido.cfg;
  app.innerHTML = `<div class="perfil-cab"><span class="avatar yo grande-av">${E.avatar}</span><div><h1>${esc(E.apodo)}</h1>
    <div class="gris">Nivel ${nv.n} · ${nv.nombre}</div><div class="barra-cupo" style="margin-top:8px;width:220px;max-width:100%"><i style="width:${pct}%"></i></div>
    <div class="gris chico" style="margin-top:4px">${fmt(E.xp)} XP${nv.hasta ? ` · faltan ${fmt(nv.hasta - E.xp)} para nivel ${nv.n + 1}` : ''}</div></div></div>
  <div class="grilla cuatro" style="margin-top:16px">
    <div class="torneo"><span class="gris chico">Monedas</span><div class="pozo">${mon(E.monedas)}</div></div>
    <div class="torneo"><span class="gris chico">Partidos ganados</span><h1>${E.pg}/${E.pj}</h1></div>
    <div class="torneo"><span class="gris chico">Copas ganadas</span><h1>${E.copasGanadas} 🏆</h1><span class="gris chico">de ${E.copas} jugadas</span></div>
    <div class="torneo"><span class="gris chico">Abandonos</span><h1>${pctAbandono()}%</h1><span class="gris chico">${pctAbandono() > 10 ? 'Bloqueado para copas' : 'Más de 10% bloquea las copas'}</span></div>
  </div>
  <h2>Sonido</h2>
  <div class="ajustes">
    <label>🎵 Música <input type="range" min="0" max="1" step="0.05" value="${c.musica}" data-s="musica"></label>
    <label>🃏 Efectos <input type="range" min="0" max="1" step="0.05" value="${c.efectos}" data-s="efectos"></label>
    <label>🗣️ Voces <input type="range" min="0" max="1" step="0.05" value="${c.voces}" data-s="voces"></label>
    <label>Tu voz al cantar <select id="miVoz">${Object.entries(VOCES_JUGADOR).map(([k, v]) => `<option value="${k}" ${c.miVoz === k ? 'selected' : ''}>${v}</option>`).join('')}</select></label>
    <button class="btn" id="probar">▶ Probar voces</button>
  </div>
  <h2>Avatar</h2>
  <div class="avatares">${AVATARES.map(a => `<button data-av="${a}" class="${E.avatar === a ? 'activo' : ''}">${a}${E.avatares.includes(a) ? '' : `<small>${COSTO.avatar}</small>`}</button>`).join('')}</div>
  <div class="form" style="margin-top:14px"><label>Apodo<input id="apodo" value="${esc(E.apodo)}" maxlength="16"></label><button class="btn" id="cambiarApodo">Cambiar apodo · ${mon(COSTO.apodo)}</button></div>
  <h2>Tus copas</h2><div class="lista">${mios.length ? mios.map(t => `<a class="partido" href="#/torneo/${t.id}">${esc(t.nombre)}<span class="res">${t.fase === 'fin' ? (typeof t.puesto === 'number' ? t.puesto + 'º' : 'Afuera') : T.etapaActual(t)}</span></a>`).join('') : '<p class="gris">Todavía no jugaste ninguna.</p>'}</div>
  <div class="botonera" style="margin-top:22px"><button class="btn rojo" id="reset">Reiniciar prototipo</button></div>${pie()}`;
  app.querySelectorAll('[data-s]').forEach(r => r.oninput = () => Sonido.set(r.dataset.s, +r.value));
  $('#miVoz').onchange = e => Sonido.set('miVoz', e.target.value);
  $('#probar').onclick = () => { const v = Sonido.cfg.miVoz; if (v !== 'no') { Sonido.voz(v, 'truco'); Sonido.voz(v, 'chicana1'); } relator('r_final'); };
  app.querySelectorAll('[data-av]').forEach(b => b.onclick = () => {
    const a = b.dataset.av;
    if (!E.avatares.includes(a)) { if (!cobrar(COSTO.avatar, 'Avatar ' + a)) return; E.avatares.push(a); }
    E.avatar = a; guardar(); perfil();
  });
  $('#cambiarApodo').onclick = () => {
    const v = $('#apodo').value.trim().slice(0, 16);
    if (!v || v === E.apodo) return toast('Escribí un apodo nuevo');
    if (!cobrar(COSTO.apodo, 'Cambio de apodo')) return;
    E.apodo = v; guardar(); toast('Listo, ahora sos ' + esc(v)); perfil();
  };
  $('#reset').onclick = () => { E = semilla(); E.nuevo = false; asegurarCopas(); guardar(); toast('Listo, como nuevo'); location.hash = '#/'; ir(); };
}

function pie() {
  return `<p class="pie">Proyecto Truco · prototipo. Cartas: "Baraja española completa" de Basquetteur, Wikimedia Commons (CC BY-SA 3.0).
  Voces generadas con ElevenLabs. Música original de Proyecto Truco. Las monedas no se pueden cambiar por plata.</p>`;
}

// ===== Mesa de juego =====
let P = null, timer = null, ctx = null;
const vistas = new Set();
function pararMesa() { clearTimeout(timer); timer = null; P = null; }

function mesa(arg, sub) {
  const t = arg && arg !== 'rapida' ? torneo(arg) : null;
  const partes = location.hash.split('/');
  let rivalKey = PERSONAJES[sub] ? sub : 'tano', meta = +(partes[4] || 15) === 30 ? 30 : 15, etapa = 'Partida libre', rival;
  if (t) {
    const m = T.miPartido(t);
    if (!m) { location.hash = `#/torneo/${t.id}`; return; }
    rival = T.nombre(t, T.rivalDe(t, m.p)); rivalKey = personajeDe(rival); meta = t.meta; etapa = `${t.nombre} · ${m.etapa}`;
  } else rival = PERSONAJES[rivalKey].nombre;
  const pj = PERSONAJES[rivalKey];
  const decisivo = t && /Final|Semi|Tercer/.test(etapa);
  ctx = { t, rival, etapa, pj, rivalKey, voz: pj.voz, hash: location.hash };
  P = new Truco.Partida({ meta, nombres: [E.apodo, rival] });
  P.on(ev => alEvento(ev));
  Sonido.musica(decisivo ? 'final' : 'mesa');
  app.innerHTML = `<div class="mesa-pag">
    <div class="gris chico" style="margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;gap:8px"><span>${esc(etapa)}</span><button class="sinfondo" id="mesaSonido">🎚️ Sonido</button></div>
    <div class="marcador">
      <div class="lado yo"><span class="avatar yo">${E.avatar}</span><span class="nombre">${esc(E.apodo)}</span><span class="pts" id="p0">0</span></div>
      <div class="meta">a ${meta}</div>
      <div class="lado" style="border-color:${pj.color}88"><span class="avatar" style="background:${pj.color}33;border-color:${pj.color}">${pj.emoji}</span><span class="nombre">${esc(rival)}</span><span class="pts" id="p1">0</span></div>
    </div>
    <div class="paño" id="paño">
      <div class="mano rival" id="manoRival"></div>
      <div class="centro" id="centro"></div>
      <div class="estado" id="estado"></div>
      <div class="mano mia" id="manoMia"></div>
    </div>
    <div class="acciones" id="acc"></div>
    <details class="registro"><summary>Lo que pasó en la partida</summary><div id="log"></div></details>
  </div>`;
  $('#mesaSonido').onclick = () => {
    const c = Sonido.cfg;
    const m = modal(`<h2 style="margin:0">Sonido</h2><div class="ajustes">
      <label>🎵 Música <input type="range" min="0" max="1" step="0.05" value="${c.musica}" data-s="musica"></label>
      <label>🃏 Efectos <input type="range" min="0" max="1" step="0.05" value="${c.efectos}" data-s="efectos"></label>
      <label>🗣️ Voces <input type="range" min="0" max="1" step="0.05" value="${c.voces}" data-s="voces"></label></div>
      <button class="btn ancho" data-cerrar>Listo</button>`);
    m.querySelectorAll('[data-s]').forEach(r => r.oninput = () => Sonido.set(r.dataset.s, +r.value));
  };
  repartirSonido();
  render();
}
function repartirSonido() {
  Sonido.efecto('mezclar', { vol: .8 });
  for (let i = 0; i < 6; i++) Sonido.efecto('tirar', { vol: .4, demora: 1.1 + i * 0.12, vel: 1.2 });
}

function globo(j, txt) {
  const paño = $('#paño'); if (!paño) return;
  paño.querySelectorAll('.globo.' + (j ? 'arriba' : 'abajo')).forEach(g => g.remove());
  const g = document.createElement('div'); g.className = 'globo ' + (j ? 'arriba' : 'abajo'); g.textContent = txt;
  paño.append(g); setTimeout(() => g.remove(), 1600);
}
const CANTO_VOZ = { 'ENVIDO!': ['envido', 'envido_b'], 'REAL ENVIDO!': ['real'], 'FALTA ENVIDO!': ['falta'], 'TRUCO!': ['truco', 'truco_b'],
  'RETRUCO!': ['retruco'], 'VALE CUATRO!': ['vale4'], QUIERO: ['quiero', 'quiero_b'], 'NO QUIERO': ['noquiero', 'noquiero_b'], 'ME VOY AL MAZO': ['mazo'] };
const vozDe = j => (j === 1 ? ctx.voz : Sonido.cfg.miVoz === 'no' ? null : Sonido.cfg.miVoz);
const chicana = () => Sonido.voz(ctx.voz, azar(['chicana1', 'chicana2', 'chicana3', 'chicana4']));

function alEvento(ev) {
  if (!P) return;
  if (ev.tipo === 'canto') {
    globo(ev.j, ev.txt);
    const claves = CANTO_VOZ[ev.txt];
    if (claves) Sonido.voz(vozDe(ev.j), azar(claves));
    if (/TRUCO|VALE/.test(ev.txt)) Sonido.efecto('canto', { vol: .7 });
  }
  if (ev.tipo === 'jugada') Sonido.efecto(Truco.jerarquia(ev.c) >= 12 ? 'tirar_fuerte' : 'tirar', { vol: .85 });
  if (ev.tipo === 'baza' && ev.gana !== 'p') setTimeout(() => Sonido.efecto(ev.gana === 0 ? 'gana_baza' : 'pierde_baza', { vol: .3 }), 250);
  if (ev.tipo === 'envido') {
    // se cantan los tantos: primero el mano; el otro dice los suyos si gana, si no "son buenas"
    const mano = P.manoDe, otro = 1 - mano, tm = ev.tantos[mano], to = ev.tantos[otro];
    const ganaOtro = ev.gana === otro, empate = tm === to;
    Sonido.voz(vozDe(mano), 'n' + tm, { espera: 8000 });
    Sonido.voz(vozDe(otro), ganaOtro || empate ? 'n' + to : 'buenas', { espera: 8000 });
    setTimeout(() => globo(mano, String(tm)), 400);
    setTimeout(() => globo(otro, ganaOtro || empate ? String(to) + (empate ? ' · gana el mano' : '') : 'Son buenas'), 1500);
    setTimeout(() => { $('#estado') && ($('#estado').textContent = `Tantos: ${E.apodo} ${ev.tantos[0]} · ${ctx.rival} ${ev.tantos[1]} → +${ev.q} para ${ev.gana ? ctx.rival : E.apodo}`); }, 20);
    if (ev.gana === 1 && Math.random() < .25) chicana();
  }
  if (ev.tipo === 'finmano') {
    render();
    $('#estado').textContent = `${ev.gana ? ctx.rival : E.apodo} +${ev.p}`;
    Sonido.efecto('punto', { vol: .5 });
    if (ev.gana === 0 && P.truco.nivel >= 1 && P.bazas.length) avanceMision('truco');
    if (ev.gana === 1 && P.truco.nivel >= 1 && Math.random() < .35) chicana();
    if (ev.gana === 0 && P.truco.nivel >= 1 && Sonido.cfg.miVoz !== 'no' && Math.random() < .25) Sonido.voz(Sonido.cfg.miVoz, 'mia');
    const yo = P;
    const espera = () => setTimeout(() => {
      if (P !== yo || P.fin) return;
      if (Sonido.hablando()) return espera();
      P.siguiente(); repartirSonido();
    }, 1700);
    espera();
    return;
  }
  if (ev.tipo === 'fin') setTimeout(() => finPartido(ev.gana), 900);
  render();
}

const ETIQ = { envido: 'Envido', real: 'Real envido', falta: 'Falta envido', quiero: '¡Quiero!', noquiero: 'No quiero', mazo: 'Irse al mazo' };
function render() {
  if (!P || !$('#paño')) return;
  $('#p0').textContent = P.pts[0]; $('#p1').textContent = P.pts[1];
  $('#manoRival').innerHTML = P.cartas[1].map(() => `<img class="carta" src="${DORSO}" alt="">`).join('');
  const puede = P.opciones(0).includes('jugar');
  const mm = $('#manoMia');
  mm.classList.toggle('puede', puede);
  mm.innerHTML = P.cartas[0].map((c, i) => `<img class="carta" data-i="${i}" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`).join('');
  mm.querySelectorAll('.carta').forEach(im => im.onclick = () => { if (P.opciones(0).includes('jugar')) P.accion(0, 'jugar', +im.dataset.i); });
  if (!P.mesa[0].length && !P.mesa[1].length) vistas.clear();
  $('#centro').innerHTML = [0, 1, 2].map(k => {
    const a = P.mesa[1][k], b = P.mesa[0][k], r = P.bazas[k];
    const im = (c, gano) => c ? `<img class="carta ${vistas.has(c.id) ? '' : 'tirada'} ${gano ? 'gano' : ''}" src="${carta(c)}" alt="">` : '<div class="vacia"></div>';
    return `<div class="baza">${im(a, r === 1)}<div class="res">${r === undefined ? '' : r === 'p' ? 'parda' : r === 0 ? 'tuya' : 'suya'}</div>${im(b, r === 0)}</div>`;
  }).join('');
  [...P.mesa[0], ...P.mesa[1]].forEach(c => vistas.add(c.id));
  const op = P.opciones(0);
  const bot = [];
  const nivelSig = (P.truco.pend ? P.truco.pend.nivel : P.truco.nivel) + 1;
  const NT = ['', 'Truco', 'Retruco', 'Vale cuatro'];
  for (const o of op) {
    if (o === 'jugar') continue;
    const txt = o === 'truco' || o === 'subir' ? NT[nivelSig] : ETIQ[o];
    const cls = o === 'quiero' ? 'verde' : o === 'noquiero' || o === 'mazo' ? 'rojo' : o === 'truco' || o === 'subir' ? 'amarillo' : 'canto';
    bot.push(`<button class="btn ${cls}" data-o="${o}">${txt}</button>`);
  }
  const est = $('#estado');
  if (!P.manoTerminada && !P.fin) {
    const quien = P.quienActua();
    if (P.env.pend && quien === 0) est.textContent = `Te cantaron ${P.env.pend.cadena.map(x => ETIQ[x]).join(' + ')} · tenés ${P.envidoTengo[0]}`;
    else if (P.truco.pend && quien === 0) est.textContent = `Te cantaron ${NT[P.truco.pend.nivel].toLowerCase()}`;
    else if (quien === 0) est.textContent = `Te toca · ${P.truco.nivel ? `en juego: ${NT[P.truco.nivel].toLowerCase()}` : `tus tantos: ${P.envidoTengo[0]}`}`;
    else if (!est.textContent.startsWith('Tantos')) est.textContent = `Piensa ${ctx.rival}…`;
  }
  $('#acc').innerHTML = bot.join('');
  $('#acc').querySelectorAll('[data-o]').forEach(b => b.onclick = () => P.accion(0, b.dataset.o));
  $('#log').innerHTML = P.log.slice(0, 40).map(esc).join('<br>');
  turnoBot();
}
function turnoBot() {
  if (!P || P.fin || P.manoTerminada || P.quienActua() !== 1 || timer) return;
  const yo = P;
  timer = setTimeout(() => {
    timer = null;
    if (P !== yo || P.fin || P.manoTerminada || P.quienActua() !== 1) return;
    if (Sonido.hablando()) return turnoBot();          // que termine de hablar antes de jugar
    const d = Truco.bot(P, 1, 1, ctx.pj.pers);
    if (d) P.accion(1, d.tipo, d.arg);
  }, 900 + Math.random() * 500);
}

function finPartido(g) {
  if (!P) return;
  const pts = [...P.pts], meta = P.meta;
  E.pj++; if (g === 0) E.pg++;
  sumarXP(g === 0 ? XP.gana : XP.pierde);
  avanceMision('jugar'); if (g === 0) avanceMision('ganar');
  const t = ctx.t;
  if (t) T.cargarMio(t, pts[0], pts[1]);
  guardar();
  if (g === 0) { Sonido.efecto('victoria'); Sonido.efecto('aplausos', { demora: .6, vol: .7 }); Sonido.voz(ctx.voz, 'pierdo', { espera: 8000 }); }
  else { Sonido.efecto('derrota', { vol: .8 }); Sonido.voz(ctx.voz, 'gano', { espera: 8000 }); }
  const d = modal(`<div style="font-size:46px">${g === 0 ? '🏆' : '😤'}</div><div class="grande">${pts[0]} – ${pts[1]}</div>
    <h3>${g === 0 ? '¡Ganaste!' : `Te ganó ${esc(ctx.rival)}`}</h3><p class="gris chico">+${g === 0 ? XP.gana : XP.pierde} XP</p>
    ${t ? `<button class="btn amarillo" data-cerrar id="volver">Volver a la copa</button>` : `<button class="btn amarillo" data-cerrar id="otra">Revancha</button><a class="btn" data-cerrar href="#/jugar">Otro rival</a>`}`);
  const rk = ctx.rivalKey;
  d.querySelector('#otra')?.addEventListener('click', () => mesa('rapida', rk));
  d.querySelector('#volver')?.addEventListener('click', () => { location.hash = `#/torneo/${t.id}`; setTimeout(() => seguir(t), 0); });
}

ir();
if (E.nuevo) {
  E.nuevo = false; guardar();
  const m = modal(`<img src="img/logo.webp" alt="Proyecto Truco" style="width:200px;margin:0 auto">
    <h2 style="margin:0">¡Bienvenido!</h2><p class="gris">Te regalamos ${mon(BIENVENIDA)} para tu primera copa. Jugar contra los bots es gratis.</p>
    <p class="gris chico">🔊 Este sitio tiene música y voces. Las bajás o apagás desde el parlante de arriba.</p>
    <button class="btn amarillo ancho" data-cerrar id="dale">¡Dale!</button>`);
  $('#dale', m).addEventListener('click', () => setTimeout(() => { relator('r_bienvenida'); bonoDiario(); }, 300));
} else if (puedeBono()) setTimeout(() => bonoDiario(), 600);
