// Proyecto Truco — prototipo (todo corre en el navegador, sin servidor; se guarda en localStorage)
// Economía y copas con la metodología de trucogame: jugar es gratis, las monedas son escasas y sirven para
// copas, mesas privadas y personalizar el perfil; se ganan con el bono diario (racha), misiones y copas, o se compran.
const $ = (s, el = document) => el.querySelector(s);
const app = $('#app');
const T = Torneos;
const CLAVE = 'proyecto_truco_v2';
const carta = c => `img/cartas/${c.n}${c.p}.webp`;
const DORSO = 'img/cartas/dorso.webp';
const fmt = n => Number(n).toLocaleString('es-AR');
const mon = n => `<span class="moneda">$</span>${fmt(n)}`;
const pesos = n => '$ ' + fmt(n);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const azar = l => l[Math.floor(Math.random() * l.length)];
const DIA = 864e5;

// ===== Economía =====
const COSTO = { privado: 2, avatar: 30, foto: 50, apodo: 100 };
const BONO = [5, 8, 10, 12, 15, 20, 30];        // día 1..7 de racha
const TOPE_BONO = 300;                           // con 300 o más no hay bono (como trucogame), salvo VIP
const SALVAVIDAS = 30;
const BIENVENIDA = 100;
const NIVELES = [[0, 'Principiante'], [100, 'Aprendiz'], [300, 'Truquero'], [700, 'Mentiroso'], [1500, 'Cantor'], [3000, 'Maestro'], [6000, 'Leyenda']];
const XP = { gana: 20, pierde: 5, copa: 100, mundial: 300 };
const AVATARES = ['🧉', '🃏', '🐎', '🦉', '🔥', '⭐', '🐂', '🎩', '🥩'];

// Tienda. Técnicas: comparación por moneda contra el pack chico (sin precios "antes" inventados: es publicidad
// engañosa en Argentina), señuelo (140 cuesta casi lo mismo que 300), "más elegido" en el del medio, pack de arranque una sola vez con reloj, oferta del día
// que rota, y un pase mensual que es lo que más rinde (ingreso que se repite). Precios: servidor_pagos/catalogo.js
const PACKS = [
  { id: 'p50', m: 50, p: 2500 },
  { id: 'p140', m: 140, p: 5900 },
  { id: 'p300', m: 300, p: 7900, cinta: 'MÁS ELEGIDO', dest: true },
  { id: 'p700', m: 700, p: 14900, cinta: 'MEJOR PRECIO', verde: true },
  { id: 'p1600', m: 1600, p: 29900, cinta: 'PARA EL CLUB' },
];
const PRECIO_BASE = 2500 / 50;                    // $ por moneda en el pack más chico (ancla)
const ARRANQUE = { id: 'arranque', m: 150, p: 1990, horas: 48, avatar: '👑' };
const VIP = { id: 'vip', p: 4900, dias: 30, entrada: 100, diario: 15 };
const OFERTA_EXTRA = 0.3;                         // oferta del día: +30% de monedas en un pack que rota

const PLANTILLAS = [
  { clave: 'rapida', nombre: 'Copa Rápida', cupo: 8, entrada: 10, empieza: 'Arranca al llenarse' },
  { clave: 'clasica', nombre: 'Copa Clásica', cupo: 16, entrada: 20, empieza: 'Arranca al llenarse' },
  { clave: 'grande', nombre: 'Copa Grande', cupo: 32, entrada: 40, empieza: 'Arranca al llenarse' },
  { clave: 'noche', nombre: 'Copa Nocturna a 30', cupo: 16, entrada: 30, meta: 30, empieza: 'Todas las noches · 23 h' },
  { clave: 'free', nombre: 'Freeroll del día', cupo: 16, entrada: 0, pozoFijo: 60, empieza: 'Gratis · una por día' },
  { clave: 'mundial', nombre: 'Mundial de Truco', tipo: 'mundial', cupo: 64, entrada: 80, empieza: 'Sábados · 18 h' },
];

// ===== Estado =====
const semana = () => { const d = new Date(); const e = new Date(d.getFullYear(), 0, 1); return d.getFullYear() + '-' + Math.ceil(((d - e) / DIA + e.getDay() + 1) / 7); };
const hoy = () => new Date().toDateString();
function semilla() {
  const rk = T.bots(40).map(b => ({ nombre: b.nombre, xp: Math.floor(200 + Math.random() * 7000), sem: Math.floor(Math.random() * 600), copas: Math.floor(Math.random() * 25) }));
  return {
    v: 2, monedas: BIENVENIDA, xp: 0, xpSem: 0, semana: semana(), pj: 0, pg: 0, abandonos: 0, copas: 0, copasGanadas: 0,
    apodo: 'Vos', avatar: '🧉', avatares: ['🧉'], foto: null, racha: 0, ultimoBono: null, salvavidas: null,
    torneos: [], historial: [], ranking: rk, nuevo: true, freeroll: null, compras: 0, mis: null,
    creado: Date.now(), vip: 0, vipDia: null, pagos: [],
  };
}
let E;
try { E = JSON.parse(localStorage.getItem(CLAVE)); } catch { E = null; }
if (!E || E.v !== 2) E = semilla();
const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify(E)); } catch { toast('No se pudo guardar (memoria llena)'); } };
E.compras ??= 0; E.freeroll ??= null; E.creado ??= Date.now(); E.vip ??= 0; E.pagos ??= []; E.foto ??= null;

const MISIONES = [
  { k: 'jugar', txt: 'Jugá 3 partidas', meta: 3, premio: 5 },
  { k: 'ganar', txt: 'Ganá 2 partidas', meta: 2, premio: 10 },
  { k: 'truco', txt: 'Ganá una mano con truco querido', meta: 1, premio: 5 },
];
function misiones() { if (!E.mis || E.mis.dia !== hoy()) E.mis = { dia: hoy(), jugar: 0, ganar: 0, truco: 0, cobradas: [] }; return E.mis; }
function avanceMision(k, n = 1) {
  const m = misiones(); m[k] += n;
  const mi = MISIONES.find(x => x.k === k);
  if (m[k] >= mi.meta && !m.cobradas.includes(k)) { m.cobradas.push(k); setTimeout(() => { toast(`Misión cumplida · +${mi.premio} monedas`); acreditar(mi.premio, 'Misión: ' + mi.txt); }, 1500); }
  guardar();
}
if (E.semana !== semana()) { E.semana = semana(); E.xpSem = 0; E.ranking.forEach(r => (r.sem = Math.floor(Math.random() * 120))); }

function asegurarCopas() {
  for (const p of PLANTILLAS) {
    if (E.torneos.some(t => t.plantilla === p.clave && t.fase === 'inscripcion' && !t.privado)) continue;
    const est = ['Verano', 'Otoño', 'Invierno', 'Primavera'][[0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0][new Date().getMonth()]];
    const t = T.crear({ ...p, nombre: p.clave === 'mundial' ? `${p.nombre} · ${est}` : p.nombre });
    t.plantilla = p.clave; if (p.pozoFijo) t.pozoFijo = p.pozoFijo;
    E.torneos.push(t);
  }
}
asegurarCopas(); guardar();
const torneo = id => E.torneos.find(t => t.id === id);
const nivel = (xp = E.xp) => { let i = 0; NIVELES.forEach(([x], k) => { if (xp >= x) i = k; }); const sig = NIVELES[i + 1]; return { n: i + 1, nombre: NIVELES[i][1], desde: NIVELES[i][0], hasta: sig ? sig[0] : null }; };
const pctNivel = () => { const nv = nivel(); return nv.hasta ? Math.round((E.xp - nv.desde) / (nv.hasta - nv.desde) * 100) : 100; };
const pctAbandono = () => (E.abandonos <= 2 ? 0 : Math.round(E.abandonos / Math.max(1, E.pj) * 100));
const bloqueadoCopas = () => pctAbandono() > 10;
const personajeDe = nombre => { let h = 0; for (const c of nombre) h = (h * 31 + c.charCodeAt(0)) >>> 0; return Object.keys(PERSONAJES)[h % 4]; };
const esVip = () => E.vip > Date.now();

// ===== Caras =====
const avYo = (cls = '') => `<span class="av ${cls} ${esVip() ? 'vip' : ''}">${E.foto ? `<img src="${E.foto}" alt="">` : E.avatar}</span>`;
const cara = (k, chica) => { const p = PERSONAJES[k]; return `<span class="cara ${chica ? 'ch' : ''}" style="--c:${p.color}">${p.ini}</span>`; };

// ===== Monedas =====
function cobrar(n, motivo) {
  if (E.monedas < n) { faltan(n - E.monedas); return false; }
  E.monedas -= n; E.historial.unshift({ f: Date.now(), n: -n, motivo }); guardar(); pintarBarra(); Sonido.efecto('moneda', { vol: .6 }); return true;
}
function acreditar(n, motivo) {
  if (!n) return;
  E.monedas += n; E.historial.unshift({ f: Date.now(), n, motivo }); E.historial = E.historial.slice(0, 50); guardar(); pintarBarra();
  Sonido.efecto('monedas');
  const m = $('.monedas'); m.classList.remove('brilla'); void m.offsetWidth; m.classList.add('brilla');
}
function sumarXP(n) { const antes = nivel().n; E.xp += n; E.xpSem += n; guardar(); if (nivel().n > antes) setTimeout(() => { toast(`¡Subiste a nivel ${nivel().n}: ${nivel().nombre}!`); Sonido.efecto('victoria', { vol: .5 }); }, 600); }

// Voces: "charla" decide cuánto hablan (Valentín: que no hablen tanto). nada = solo cantos; poca = + lo importante.
const charla = () => Sonido.cfg.charla || 'poca';
const relator = (k, importante) => { if (charla() === 'mucha' || (importante && charla() === 'poca')) Sonido.voz('relator', k, { espera: 20000 }); };

function toast(txt) {
  document.querySelectorAll('.toast').forEach(t => t.remove());
  const d = document.createElement('div'); d.className = 'toast'; d.innerHTML = txt; document.body.append(d);
  setTimeout(() => d.remove(), 2600);
}
function pintarBarra() { $('#monedas').innerHTML = mon(E.monedas); $('#yoBtn').innerHTML = avYo(); }
function modal(html, alCerrar) {
  document.querySelectorAll('.modal').forEach(m => m.remove());
  const d = document.createElement('div'); d.className = 'modal';
  d.innerHTML = `<div>${html}</div>`;
  d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-cerrar]')) { d.remove(); alCerrar && alCerrar(); } });
  document.body.append(d); return d;
}

// ===== Bono diario con racha =====
(function () { const ayer = new Date(Date.now() - DIA).toDateString(); if (E.monedas >= TOPE_BONO && E.ultimoBono === ayer && !esVip()) { E.ultimoBono = hoy(); guardar(); } })();
function puedeBono() { return E.ultimoBono !== hoy() && (E.monedas < TOPE_BONO || esVip()); }
function bonoDiario(forzar) {
  if (!puedeBono()) { if (forzar) toast(E.monedas >= TOPE_BONO ? `Con ${TOPE_BONO} monedas o más no hay bono` : 'Ya lo reclamaste hoy, volvé mañana'); return; }
  const ayer = new Date(Date.now() - DIA).toDateString();
  const dia = E.ultimoBono === ayer ? Math.min(E.racha + 1, 7) : 1;
  const x = esVip() ? 2 : 1, total = BONO[dia - 1] * x;
  const m = modal(`<div style="font-size:44px">🎁</div><h2>Bono del día</h2>
    <p class="gris chico">Entrá todos los días seguidos y el bono crece.${esVip() ? ' Sos VIP: bono doble.' : ''}</p>
    <div class="calendario">${BONO.map((b, i) => `<div class="${i + 1 < dia ? 'hecho' : i + 1 === dia ? 'hoy' : ''}"><small>Día ${i + 1}</small><b>${b * x}</b></div>`).join('')}</div>
    <button class="btn amarillo ancho" id="reclamar">Reclamar ${mon(total)}</button>`);
  $('#reclamar', m).onclick = () => {
    E.racha = dia; E.ultimoBono = hoy(); guardar();
    acreditar(total, `Bono diario (día ${dia})${esVip() ? ' · VIP' : ''}`);
    m.remove(); ir();
  };
}

// ===== Router =====
const rutas = { '': inicio, copas: lista, torneos: lista, torneo: verTorneo, jugar: elegirRival, mesa, tienda, crear: crearPrivado, unirse, perfil, ranking };
function ir() {
  const [r, arg, sub] = location.hash.replace(/^#\/?/, '').split('/');
  const sec = ['torneo', 'crear', 'unirse', 'torneos'].includes(r) ? 'copas' : r === 'mesa' ? 'jugar' : r;
  document.querySelectorAll('[data-r]').forEach(a => a.classList.toggle('activo', a.dataset.r === (sec || '')));
  if (P && ctx?.t && !P.fin && r !== 'mesa') {
    const destino = location.hash, t = ctx.t, pts = [...P.pts];
    history.replaceState(null, '', ctx.hash);
    const m = modal(`<h2>¿Te vas de la mesa?</h2><p class="gris">Si te vas, perdés este partido ${pts[0]} a ${t.meta} y te cuenta como abandono.</p>
      <button class="btn amarillo ancho" data-cerrar>Me quedo</button><button class="btn fantasma ancho" id="meVoy">Me voy igual</button>`);
    $('#meVoy', m).onclick = () => { T.cargarMio(t, pts[0], t.meta); E.pj++; E.abandonos++; guardar(); P = null; m.remove(); location.hash = destino; };
    return;
  }
  document.body.classList.toggle('en-mesa', r === 'mesa');
  document.querySelectorAll('.modal').forEach(m => m.remove());
  if (r !== 'mesa') { pararMesa(); Sonido.musica('lobby'); }
  asegurarCopas();
  (rutas[r] || inicio)(arg, sub);
  pintarBarra();
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', ir);
document.addEventListener('click', e => { if (e.target.closest('.btn, .pestañas a, .barra nav a, .tabs button, .segmento button, .opciones button, .rivalcard, .rival-mini, .pack')) Sonido.efecto('clic', { vol: .45 }); });

// ===== Piezas =====
function tarjeta(t, estrella) {
  const pr = T.premios(t);
  const chips = [t.privado ? '<span class="chip violeta">Privado</span>'
    : t.tipo === 'mundial' ? '<span class="chip amarillo">Mundial</span>'
    : t.entrada === 0 ? '<span class="chip verde">Gratis</span>' : ''];
  if (t.fase !== 'inscripcion' && t.fase !== 'fin') chips.push('<span class="chip rojo">● En juego</span>');
  return `<a class="copa ${estrella ? 'estrella' : ''}" href="#/torneo/${t.id}">
    ${chips.join('') ? `<div class="top">${chips.join('')}</div>` : ''}
    <h3>${esc(t.nombre)}</h3>
    <div class="premio"><b>${mon(pr[0])}</b><span class="gris chico">al campeón</span></div>
    <div class="meta"><span class="chip">${t.entrada ? 'Entrada ' + fmt(t.entrada) : 'Entrada gratis'}</span><span class="chip">${t.cupo} jugadores</span><span class="chip">A ${t.meta}</span></div>
    <div class="pie-c">${t.fase === 'inscripcion'
      ? `<div class="barra-prog"><i style="width:${Math.round(t.inscriptos / t.cupo * 100)}%"></i></div><span>${t.inscriptos}/${t.cupo} · ${esc(t.empieza)}</span>`
      : `<span>${T.etapaActual(t)}</span>`}</div>
  </a>`;
}
function cuentaMundial() {
  const d = new Date(), s = new Date(d); s.setDate(d.getDate() + ((6 - d.getDay() + 7) % 7)); s.setHours(18, 0, 0, 0);
  if (s <= d) s.setDate(s.getDate() + 7);
  const h = Math.floor((s - d) / 36e5);
  return `${h >= 24 ? Math.floor(h / 24) + ' d ' : ''}${h % 24} h`;
}
function misionesHTML() {
  const m = misiones();
  return `<div class="lista">${MISIONES.map(mi => { const v = Math.min(m[mi.k], mi.meta), ok = m.cobradas.includes(mi.k);
    return `<div class="mision ${ok ? 'ok' : ''}"><span class="chico" style="font-weight:700">${ok ? '✓ ' : ''}${mi.txt} <span class="gris">${v}/${mi.meta}</span></span>
      <span class="der">${mon(mi.premio)}</span><div class="barra-prog"><i style="width:${v / mi.meta * 100}%"></i></div></div>`; }).join('')}</div>`;
}

// ===== Vistas =====
function inicio() {
  const mundial = E.torneos.find(t => t.plantilla === 'mundial' && t.fase === 'inscripcion');
  const enJuego = E.torneos.filter(t => t.fase !== 'inscripcion' && t.fase !== 'fin');
  const copas = E.torneos.filter(t => t.fase === 'inscripcion' && !t.privado && t.plantilla !== 'mundial');
  const nv = nivel();
  app.innerHTML = `
  <div class="saludo">
    <div class="nv"><b>Hola, ${esc(E.apodo)}</b><div class="gris chico">Nivel ${nv.n} · ${nv.nombre}</div><div class="barra-prog"><i style="width:${pctNivel()}%"></i></div></div>
    ${puedeBono() ? `<button class="bono-chip" id="bono">🎁 Bono</button>` : `<span class="racha">🔥 ${E.racha} día${E.racha === 1 ? '' : 's'}</span>`}
  </div>
  <section class="jugar-ya">
    <div class="cartas"><img src="img/cartas/1e.webp" alt=""><img src="img/cartas/7o.webp" alt=""></div>
    <h1>Truco mano a mano</h1>
    <p>Gratis. Elegí contra quién: cada uno tiene su voz y sus mañas.</p>
    <div class="rivales-fila">${Object.entries(PERSONAJES).map(([k, p]) => `<button class="rival-mini" data-rival="${k}">${cara(k)}<span>${p.nombre.replace(/^(El|La|Don) /, '')}</span></button>`).join('')}</div>
  </section>
  ${enJuego.length ? `<h2>Tus copas en juego</h2><div class="grilla">${enJuego.map(t => tarjeta(t)).join('')}</div>` : ''}
  <h2>Copas <a class="ver" href="#/copas">Ver todas ›</a></h2>
  <div class="scroll-x">${tarjeta(mundial, true)}${copas.map(t => tarjeta(t)).join('')}</div>
  <p class="gris chico" style="margin-top:8px">El Mundial arranca en ${cuentaMundial()}.</p>
  <h2>Misiones de hoy</h2>${misionesHTML()}
  ${pie()}`;
  $('#bono')?.addEventListener('click', () => bonoDiario(true));
  app.querySelectorAll('[data-rival]').forEach(b => b.onclick = () => { location.hash = `#/mesa/rapida/${b.dataset.rival}/15`; });
}

function elegirRival() {
  app.innerHTML = `<h1>Jugar gratis</h1><p class="sub">Mano a mano contra la máquina. Sin monedas. Suma experiencia para el ranking.</p>
  <div class="segmento" id="pts" style="margin-top:16px"><button data-v="15" class="activo">A 15</button><button data-v="30">A 30</button></div>
  <h2>Elegí rival</h2><div class="rivales">${Object.entries(PERSONAJES).map(([k, p]) => `<button class="rivalcard" data-rival="${k}">${cara(k)}<div><b>${p.nombre}</b><div class="gris">${p.frase}</div></div></button>`).join('')}</div>
  <h2>Con amigos</h2>
  <div class="lista">
    <button class="item" id="privada" style="text-align:left;width:100%">🔒 <span><b>Mesa privada</b><br><span class="gris chico">Le pasás el código a un amigo</span></span><span class="der">${mon(COSTO.privado)}</span></button>
    <div class="item gris">👥 Parejas 2 contra 2 y 3 contra 3<span class="der chico">Próximamente</span></div>
  </div>${pie()}`;
  let meta = 15;
  $('#pts').onclick = e => { const b = e.target.closest('button'); if (!b) return; meta = +b.dataset.v; $('#pts').querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b)); };
  app.querySelectorAll('[data-rival]').forEach(b => b.onclick = () => { location.hash = `#/mesa/rapida/${b.dataset.rival}/${meta}`; });
  $('#privada').onclick = () => {
    if (!cobrar(COSTO.privado, 'Mesa privada')) return;
    const cod = Math.random().toString(36).slice(2, 8).toUpperCase();
    modal(`<h2>Mesa privada lista</h2><div class="codigo">${cod}</div>
      <p class="gris chico">Pasale este código a tu amigo. En el prototipo se sienta un bot.</p>
      <a class="btn amarillo" data-cerrar href="#/mesa/rapida/${azar(Object.keys(PERSONAJES))}/${meta}">Sentarme</a>`);
  };
}

function lista() {
  const pub = E.torneos.filter(t => !t.privado && t.fase === 'inscripcion');
  const mias = E.torneos.filter(t => t.fase !== 'inscripcion' && t.fase !== 'fin');
  const priv = E.torneos.filter(t => t.privado && t.fase === 'inscripcion');
  const fin = E.torneos.filter(t => t.fase === 'fin').slice(-6).reverse();
  const mundial = pub.find(t => t.tipo === 'mundial');
  app.innerHTML = `<h1>Copas</h1>
  <p class="sub">Grupos de 4, pasan 2 y después mano a mano hasta la final. Arrancan cuando se llena el cupo.</p>
  ${bloqueadoCopas() ? `<div class="aviso rojo" style="margin-top:12px">Tenés ${pctAbandono()}% de abandonos. Con más de 10% no podés entrar a copas: terminá partidas para bajarlo.</div>` : ''}
  <div class="botonera" style="margin-top:16px"><a class="btn amarillo" href="#/crear">+ Torneo privado</a><a class="btn" href="#/unirse">Tengo un código</a></div>
  ${mias.length ? `<h2>Jugando ahora</h2><div class="grilla">${mias.map(t => tarjeta(t)).join('')}</div>` : ''}
  ${priv.length ? `<h2>Tus privados</h2><div class="grilla">${priv.map(t => tarjeta(t)).join('')}</div>` : ''}
  <h2>Abiertas</h2><div class="grilla">${mundial ? tarjeta(mundial, true) : ''}${pub.filter(t => t !== mundial).map(t => tarjeta(t)).join('')}</div>
  ${fin.length ? `<h2>Terminadas</h2><div class="lista">${fin.map(t => `<a class="item" href="#/torneo/${t.id}">${esc(t.nombre)}<span class="der">${typeof t.puesto === 'number' ? ['🏆 Campeón', '🥈 Segundo', '🥉 Tercero'][t.puesto - 1] || t.puesto + 'º' : esc(t.puesto || '—')}</span></a>`).join('')}</div>` : ''}
  ${pie()}`;
}

const pestaña = {};
function relatar(ev, t) {
  if (!ev) return;
  const mapa = { fecha2: 'r_fecha2', fecha3: 'r_fecha3', '16avos': 'r_16avos', Octavos: 'r_octavos', Cuartos: 'r_cuartos', Semi: 'r_semi', Final: 'r_final' };
  if (ev.afuera) { relator('r_afuera', true); Sonido.efecto('derrota', { vol: .6 }); return; }
  if (ev.evento === 'campeon') { relator('r_campeon', true); Sonido.efecto('hinchada'); return; }
  if (mapa[ev.evento] && !t.eliminado) { relator(mapa[ev.evento], ev.evento === 'Final'); if (ev.evento === 'Final' && t.tercero_activo && T.miPartido(t)?.clave === 'tercero') relator('r_tercero', true); }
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
    const yaFree = t.plantilla === 'free' && E.freeroll === hoy();
    bloque = `<div class="card"><div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:12px">
        <div><div class="gris chico">Premio al campeón</div><div style="font-size:28px;font-weight:900;color:var(--amarillo);display:flex;gap:6px;align-items:center">${mon(pr[0])}</div></div>
        <button class="btn amarillo" id="anotar" ${bloqueadoCopas() || yaFree ? 'disabled' : ''}>${yaFree ? 'Ya jugaste el de hoy' : `Inscribirme · ${t.entrada ? mon(t.entrada) : 'gratis'}`}</button></div>
      <p class="gris chico" style="margin-top:12px">El campeón juega ${T.partidasCampeon(t)} partidos. Una vez adentro, no jugar cuenta como abandono. En el prototipo el cupo se completa con bots.</p></div>
      ${t.codigo ? `<h2>Código para tus amigos</h2><div class="codigo">${t.codigo}</div><p class="gris chico" style="margin-top:8px">Mandalo por WhatsApp: entran desde "Tengo un código".</p>` : ''}`;
  } else if (t.fase === 'fin') {
    const pod = t.podio || [];
    const nom = id => id === T.YO ? E.apodo : T.nombre(t, id);
    bloque = `<div class="campeon"><div class="trofeo">🏆</div><h1>${esc(nom(pod[0]))}</h1><p class="gris">Campeón · ${esc(t.nombre)}</p>
      <p style="margin-top:10px;line-height:1.7">🥈 ${esc(nom(pod[1]))}${pod[2] ? `<br>🥉 ${esc(nom(pod[2]))}` : ''}</p>
      <p style="margin-top:14px;font-weight:800">${t.premio ? `Ganaste ${mon(t.premio)}` : `Tu resultado: ${typeof t.puesto === 'number' ? t.puesto + 'º' : 'afuera en ' + esc(t.puesto || '—')}`}</p></div>`;
  } else if (m) {
    const riv = T.rivalDe(t, m.p), nom = T.nombre(t, riv), k = personajeDe(nom);
    bloque = `<div class="mi-partido"><div class="gris chico">${m.etapa}</div>
      <div class="vs">${avYo()}<b>vs</b>${cara(k, true)}<div style="min-width:0"><b style="display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(nom)}</b><span class="gris chico">Juega como ${PERSONAJES[k].nombre} · ${T.rating(t, riv)}</span></div></div>
      <div class="botonera"><a class="btn amarillo" href="#/mesa/${t.id}">Jugar partido a ${t.meta}</a><button class="btn" id="simMio">Simular</button></div>
      <div class="fila" style="margin-top:12px;justify-content:space-between"><span class="gris chico">"Simular" es solo del prototipo y no suma XP.</span><button class="link rojo" id="abandonar">Abandonar</button></div></div>`;
  } else {
    bloque = `<div class="aviso">${t.eliminado ? `Quedaste afuera en <b>${esc(t.puesto)}</b>. Podés mirar cómo termina.` : 'Tu partido de esta fecha ya está. Faltan los demás.'}
      <div class="botonera" style="margin-top:12px"><button class="btn amarillo" id="avanzar">${t.eliminado ? 'Siguiente ronda' : 'Seguir'}</button>${t.eliminado ? '<button class="btn" id="simTodo">Ver hasta la final</button>' : ''}</div></div>`;
  }

  const tabs = [];
  if (t.formato === 'grupos' && t.grupos.length) tabs.push(['grupos', 'Grupos']);
  if (t.llaves.length || t.fase !== 'inscripcion') tabs.push(['llaves', 'Llaves']);
  tabs.push(['premios', 'Premios']);
  const guardada = pestaña[id];
  const tabSel = tab || (tabs.some(x => x[0] === guardada) ? guardada : (t.fase === 'llaves' || t.fase === 'fin') ? 'llaves' : tabs[0][0]);

  app.innerHTML = `
    <a class="link" href="#/copas">‹ Copas</a>
    <h1 style="margin:8px 0 10px">${esc(t.nombre)}</h1>
    <div class="meta fila" style="gap:6px;flex-wrap:wrap;margin-bottom:12px"><span class="chip">${t.cupo} jugadores</span><span class="chip">A ${t.meta}</span><span class="chip">${t.entrada ? 'Entrada ' + fmt(t.entrada) : 'Gratis'}</span>${t.codigo ? `<span class="chip violeta">${t.codigo}</span>` : ''}</div>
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
    relator('r_inscripto'); relator(t.tipo === 'mundial' ? 'r_mundial' : 'r_copa', true);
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
    const mm = modal(`<h2>¿Abandonar la copa?</h2><p class="gris">Perdés 0 a ${t.meta} los partidos que te quedan y suma a tus abandonos. No se devuelve la entrada.</p>
      <button class="btn amarillo ancho" data-cerrar>Seguir jugando</button><button class="btn fantasma ancho" id="si">Abandonar igual</button>`);
    $('#si', mm).onclick = () => { const n = T.abandonar(t); E.abandonos += n; E.pj += n; guardar(); mm.remove(); toast(`Abandonaste: ${n} partido${n === 1 ? '' : 's'} perdido${n === 1 ? '' : 's'}`); verTorneo(id); };
  });
  $('#avanzar')?.addEventListener('click', () => seguir(t));
  $('#simTodo')?.addEventListener('click', () => { T.simularTodo(t); premiar(t); guardar(); verTorneo(id); });
}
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
  const n = id => (id === T.YO ? esc(E.apodo) : esc(T.nombre(t, id)));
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
  return `<div class="lista">${pr.map((p, i) => `<div class="item"><span>${['🏆 Campeón', '🥈 Subcampeón', '🥉 Tercero'][i]}</span><span class="der">${mon(p)}</span></div>`).join('')}</div>
    <p class="gris chico" style="margin-top:10px">${t.pozoFijo ? 'Premio garantizado por la casa.' : `Pozo = ${t.cupo} × ${fmt(t.entrada)} menos ${Math.round(T.CASA * 100)}% de la casa. Se acredita al terminar la copa.`}</p>`;
}

function crearPrivado() {
  const sel = { cupo: 8, grupos: true, meta: 15, entrada: 0, tercero: false };
  app.innerHTML = `<a class="link" href="#/copas">‹ Copas</a><h1 style="margin-top:8px">Torneo privado</h1><p class="sub">Solo entra quien tenga el código. Crearlo cuesta ${COSTO.privado} monedas.</p>
  <div class="form" style="margin-top:18px">
    <label>Nombre<input id="nom" value="Torneo de los pibes" maxlength="40"></label>
    <label>Jugadores<div class="opciones" data-k="cupo">${[4, 8, 16, 32, 64].map(n => `<button data-v="${n}">${n}</button>`).join('')}</div></label>
    <label>Formato<div class="opciones" data-k="grupos"><button data-v="true">Grupos + llaves</button><button data-v="false">Eliminación directa</button></div></label>
    <label>Partido por el 3er puesto<div class="opciones" data-k="tercero"><button data-v="true">Sí</button><button data-v="false">No</button></div></label>
    <label>Partidos a<div class="opciones" data-k="meta"><button data-v="15">15 puntos</button><button data-v="30">30 puntos</button></div></label>
    <label>Entrada<div class="opciones" data-k="entrada">${[0, 5, 10, 20, 50].map(n => `<button data-v="${n}">${n ? fmt(n) : 'Gratis'}</button>`).join('')}</div></label>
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
  app.innerHTML = `<a class="link" href="#/copas">‹ Copas</a><h1 style="margin-top:8px">Tengo un código</h1><div class="form" style="margin-top:16px">
    <input id="cod" maxlength="6" placeholder="K7TRUQ" style="text-transform:uppercase;font-size:24px;letter-spacing:8px;text-align:center">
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
  app.innerHTML = `<h1>Ranking</h1><p class="sub">${campo === 'sem' ? 'Arranca de cero cada lunes. El top 10 cobra: 1º 100 monedas, 2º 60, 3º 40, del 4º al 10º 15.' : 'Toda la experiencia: ganar 20, perder 5, una copa 100, el Mundial 300.'}</p>
  <div class="tabs"><a class="${campo === 'sem' ? 'activo' : ''}" href="#/ranking/sem">Semanal</a><a class="${campo === 'xp' ? 'activo' : ''}" href="#/ranking/global">Global</a></div>
  <div class="grupo"><table><tr><th>#</th><th>Jugador</th><th>Nivel</th><th>Copas</th><th>XP</th></tr>
  ${mostrar.map(f => {
    const pos = filas.indexOf(f) + 1, nv = nivel(f.xp);
    return `<tr class="${f.yo ? 'yo' : ''}"><td>${pos <= 3 ? ['🥇', '🥈', '🥉'][pos - 1] : pos}</td><td>${esc(f.nombre)}</td><td>${nv.n}</td><td>${f.copas}</td><td><b>${fmt(f[campo])}</b></td></tr>`;
  }).join('')}</table></div>${pie()}`;
}

// ===== Tienda =====
const ofertaDelDia = () => { const d = new Date(); return ['p300', 'p700', 'p1600'][(d.getFullYear() * 400 + d.getMonth() * 31 + d.getDate()) % 3]; };
const hastaMedianoche = () => { const d = new Date(), m = new Date(d); m.setHours(24, 0, 0, 0); return m - d; };
const finArranque = () => E.creado + ARRANQUE.horas * 36e5;
const hayArranque = () => E.compras === 0 && Date.now() < finArranque();
const reloj = ms => { const s = Math.max(0, Math.floor(ms / 1000)); return `${String(Math.floor(s / 3600)).padStart(2, '0')}:${String(Math.floor(s / 60) % 60).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`; };
function monedasDe(id) {
  if (id === 'arranque') return ARRANQUE.m;
  if (id === 'vip') return VIP.entrada;
  const k = PACKS.find(x => x.id === id);
  return k ? Math.round(k.m * (id === ofertaDelDia() ? 1 + OFERTA_EXTRA : 1)) : 0;
}
const precioDe = id => id === 'arranque' ? ARRANQUE.p : id === 'vip' ? VIP.p : PACKS.find(x => x.id === id).p;
function entregar(id) {
  const n = monedasDe(id);
  E.compras++;
  if (id === 'arranque' && !E.avatares.includes(ARRANQUE.avatar)) E.avatares.push(ARRANQUE.avatar);
  if (id === 'vip') { E.vip = Math.max(Date.now(), E.vip) + VIP.dias * DIA; }
  acreditar(n, id === 'vip' ? 'Pase VIP 30 días' : id === 'arranque' ? 'Pack de arranque' : `Pack ${fmt(n)} monedas`);
  relator('r_monedas', true);
  Sonido.efecto('victoria', { vol: .4 });
}
function comprar(id) {
  const n = monedasDe(id), p = precioDe(id);
  const que = id === 'vip' ? `Pase VIP: ${VIP.entrada} monedas ahora + ${VIP.diario} por día + bono doble, 30 días` : `${fmt(n)} monedas${id === 'arranque' ? ' + avatar ' + ARRANQUE.avatar : ''}`;
  const m = modal(`<h2>Confirmar compra</h2><p style="font-size:15px">${que}</p><div class="grande">${pesos(p)}</div>
    <button class="btn amarillo ancho" id="ok">Pagar con Mercado Pago</button><button class="btn fantasma ancho" data-cerrar>Cancelar</button>
    <p class="gris chico">${PAGOS.activo() ? 'Te llevamos a Mercado Pago: tarjeta, dinero en cuenta o efectivo.' : 'Prototipo: el pago es simulado, no se cobra nada.'}</p>`);
  $('#ok', m).onclick = async () => {
    if (PAGOS.activo()) {
      $('#ok', m).disabled = true; $('#ok', m).textContent = 'Abriendo Mercado Pago…';
      try { await PAGOS.pagar(id, E.apodo); } catch (e) { toast(e.message); m.remove(); }
      return;
    }
    m.remove(); entregar(id); ir();
  };
}
// Cuando no alcanza: ofrecer directo el pack que cubre lo que falta (en vez de mandar a la tienda sin más)
function faltan(n) {
  const dest = PACKS.find(x => x.dest);
  const k = monedasDe(dest.id) >= n ? dest : PACKS.find(x => monedasDe(x.id) >= n) || PACKS[PACKS.length - 1];
  const id = hayArranque() && ARRANQUE.m >= n ? 'arranque' : k.id;
  const m = modal(`<div style="font-size:40px">🪙</div><h2>Te faltan ${fmt(n)} monedas</h2>
    <p class="gris">${id === 'arranque' ? 'Tu pack de arranque todavía está disponible:' : 'Con este pack te alcanza:'}</p>
    <div class="card" style="background:var(--panel2)"><b style="font-size:22px">${mon(monedasDe(id))}</b><div class="gris chico">${pesos(precioDe(id))} · te sobran ${fmt(monedasDe(id) - n)} para la próxima</div></div>
    <button class="btn amarillo ancho" id="ya">Comprar</button><a class="btn fantasma ancho" href="#/tienda" data-cerrar>Ver todos los packs</a>
    ${puedeBono() ? '<button class="btn fantasma ancho" id="bonoF">O reclamá el bono del día</button>' : ''}`);
  $('#ya', m).onclick = () => { m.remove(); comprar(id); };
  $('#bonoF', m)?.addEventListener('click', () => { m.remove(); bonoDiario(true); });
}

let relojTienda = null;
function tienda() {
  clearInterval(relojTienda);
  const of = ofertaDelDia();
  const pila = i => '<span class="moneda">$</span>'.repeat(Math.min(i + 2, 6));
  app.innerHTML = `<h1>Tienda</h1>
  <p class="sub">Jugar es gratis. Las monedas son para copas, torneos privados y tu perfil. No se cambian por plata.</p>
  ${hayArranque() ? `<h2>Solo para vos, una vez</h2>
  <button class="arranque" id="arranque" style="width:100%;text-align:left">
    <div><span class="chip rojo">Precio de bienvenida</span><h3 style="margin-top:8px">Pack de arranque</h3><div style="font-size:14px;margin-top:4px">${mon(ARRANQUE.m)} + avatar ${ARRANQUE.avatar} exclusivo</div>
      <div class="reloj" style="margin-top:6px">Termina en <span id="rA">${reloj(finArranque() - Date.now())}</span></div></div>
    <div style="text-align:right"><div class="precio">${pesos(ARRANQUE.p)}</div><div class="reloj">${pesos(Math.round(ARRANQUE.p / ARRANQUE.m))} por moneda</div></div>
  </button>` : ''}
  <h2>Monedas</h2>
  <div class="oferta-dia"><span style="font-size:26px">⏰</span><div style="flex:1"><b>Oferta del día: +30% en el pack de ${fmt(PACKS.find(x => x.id === of).m)}</b>
    <div class="reloj">Se termina en <span id="rO">${reloj(hastaMedianoche())}</span></div></div></div>
  <div class="packs" style="margin-top:18px">${PACKS.map((k, i) => {
    const n = monedasDe(k.id), porMon = k.p / n, rinde = PRECIO_BASE / porMon;
    const cinta = k.id === of ? '<span class="cinta verde">+30% HOY</span>' : k.cinta ? `<span class="cinta">${k.cinta}</span>` : '';
    return `<div class="pack ${k.dest ? 'dest' : ''}" data-comprar="${k.id}">${cinta}
      <div class="pila">${pila(i)}</div>
      <div class="cant">${fmt(n)}<small>monedas${k.id === of ? ` <s>${fmt(k.m)}</s>` : ''}</small></div>
      <div class="antes" style="text-decoration:none">${pesos(Math.round(porMon))} por moneda</div>
      <button class="btn ${k.dest ? 'amarillo' : ''}">${pesos(k.p)}</button>
      <div class="ahorro">${rinde >= 1.2 ? `Rinde ${rinde.toFixed(1).replace('.', ',')}× más` : ''}</div></div>`; }).join('')}</div>
  <p class="gris chico" style="margin-top:10px;text-align:center">Precios finales en pesos, IVA incluido. "Rinde" compara contra el pack de 50.</p>
  <h2>Pase VIP</h2>
  <div class="vip"><div class="fila" style="justify-content:space-between"><b style="font-size:18px">👑 VIP · 30 días</b><span class="chip violeta">${esVip() ? 'Activo hasta ' + new Date(E.vip).toLocaleDateString('es-AR') : pesos(Math.round(VIP.p / (VIP.entrada + VIP.diario * VIP.dias))) + ' por moneda'}</span></div>
    <ul><li>${VIP.entrada} monedas apenas lo comprás</li><li>${VIP.diario} monedas extra cada día que entrás</li><li>Bono diario doble y sin tope de ${TOPE_BONO}</li><li>Marco dorado en tu foto</li></ul>
    <div class="gris chico">Son hasta ${fmt(VIP.entrada + VIP.diario * VIP.dias)} monedas en el mes por ${pesos(VIP.p)}. Pago único: no se renueva solo.</div>
    <button class="btn blanco" data-comprar="vip">${esVip() ? 'Sumar 30 días más' : 'Hacerme VIP'} · ${pesos(VIP.p)}</button></div>
  <div class="pagos-logo">🔒 Pagos con Mercado Pago${PAGOS.activo() ? '' : ' · en el prototipo es simulado'}</div>
  <div class="pagos-logo" style="flex-wrap:wrap;gap:14px"><a class="link" href="#/tienda" id="arrep">Botón de arrepentimiento</a><a class="link" href="#/tienda" id="tyc">Términos y condiciones</a><span>Si sos menor, pedile a un adulto.</span></div>
  <h2>Gratis</h2><div class="lista">
    <div class="item">🎁 Bono diario<span class="gris chico">hasta ${BONO[6]} con racha</span><span class="der"><button class="btn chico" id="bono" ${puedeBono() ? '' : 'disabled'}>${puedeBono() ? 'Reclamar' : E.monedas >= TOPE_BONO && !esVip() ? `Tenés +${TOPE_BONO}` : 'Mañana'}</button></span></div>
    <div class="item">🛟 Salvavidas<span class="gris chico">${SALVAVIDAS} por semana si tenés menos de 10</span><span class="der"><button class="btn chico" id="salva" ${E.monedas < 10 && E.salvavidas !== semana() ? '' : 'disabled'}>Pedir</button></span></div>
    <div class="item">🎯 Misiones de hoy<span class="der">hasta ${mon(MISIONES.reduce((a, m) => a + m.premio, 0))}</span></div>
    <div class="item">🏆 Ganar copas<span class="der gris chico">campeón y subcampeón</span></div></div>
  <h2>Movimientos</h2><div class="lista">${E.historial.length ? E.historial.slice(0, 8).map(h => `<div class="item chico">${esc(h.motivo)}<span class="der" style="color:${h.n > 0 ? '#7fe0ae' : '#ff8a8d'}">${h.n > 0 ? '+' : ''}${fmt(h.n)}</span></div>`).join('') : '<div class="item gris chico">Todavía no hay movimientos.</div>'}</div>${pie()}`;
  app.querySelectorAll('[data-comprar]').forEach(b => b.onclick = () => comprar(b.dataset.comprar));
  $('#arranque')?.addEventListener('click', () => comprar('arranque'));
  $('#arrep').onclick = e => { e.preventDefault(); modal(`<h2>Botón de arrepentimiento</h2><p class="gris">Tenés 10 días corridos desde la compra para arrepentirte (Ley 24.240 y Res. 424/2020), siempre que no hayas usado las monedas. Escribinos y te devolvemos el pago por el mismo medio.</p><p class="gris chico">En el sitio real va un formulario con tu número de compra.</p><button class="btn ancho" data-cerrar>Entendido</button>`); };
  $('#tyc').onclick = e => { e.preventDefault(); modal(`<h2>Términos (resumen)</h2><p class="gris" style="text-align:left;line-height:1.5">• Las monedas son un bien virtual para jugar dentro del sitio: no se cambian por plata ni premios en efectivo.<br>• Los premios de las copas son monedas.<br>• Precios finales en pesos, IVA incluido.<br>• Menores: con autorización de un adulto.</p><p class="gris chico">Texto de ejemplo: revisarlo con un abogado antes de cobrar.</p><button class="btn ancho" data-cerrar>Cerrar</button>`); };
  $('#bono').onclick = () => bonoDiario(true);
  $('#salva').onclick = () => { E.salvavidas = semana(); acreditar(SALVAVIDAS, 'Salvavidas'); tienda(); };
  relojTienda = setInterval(() => {
    if (!$('#rO')) return clearInterval(relojTienda);
    $('#rO').textContent = reloj(hastaMedianoche());
    if ($('#rA')) $('#rA').textContent = reloj(finArranque() - Date.now());
  }, 1000);
}

// ===== Perfil =====
function subirFoto(archivo) {
  if (!archivo || !archivo.type.startsWith('image/')) return toast('Elegí una imagen');
  const img = new Image(), url = URL.createObjectURL(archivo);
  img.onload = () => {
    const L = 192, c = document.createElement('canvas'); c.width = c.height = L;
    const lado = Math.min(img.width, img.height);
    c.getContext('2d').drawImage(img, (img.width - lado) / 2, (img.height - lado) / 2, lado, lado, 0, 0, L, L);
    URL.revokeObjectURL(url);
    const dato = c.toDataURL('image/jpeg', 0.85);
    const m = modal(`<h2>¿Esta es tu foto?</h2><span class="av g" style="margin:0 auto"><img src="${dato}" alt=""></span>
      <p class="gris chico">Se ve en la mesa, en las copas y en el ranking. Cambiarla cuesta ${COSTO.foto} monedas.</p>
      <button class="btn amarillo ancho" id="okF">Usar foto · ${mon(COSTO.foto)}</button><button class="btn fantasma ancho" data-cerrar>Cancelar</button>`);
    $('#okF', m).onclick = () => { if (!cobrar(COSTO.foto, 'Foto de perfil')) return; E.foto = dato; guardar(); m.remove(); toast('¡Foto nueva!'); perfil(); };
  };
  img.onerror = () => toast('No pude abrir esa imagen');
  img.src = url;
}
function perfil() {
  const nv = nivel();
  const mios = E.torneos.filter(t => t.fase !== 'inscripcion').slice(-8).reverse();
  const c = Sonido.cfg;
  app.innerHTML = `<div class="perfil-cab">${avYo('g')}<div style="min-width:0"><h1>${esc(E.apodo)}</h1>
    <div class="gris">Nivel ${nv.n} · ${nv.nombre}${esVip() ? ' · 👑 VIP' : ''}</div><div class="barra-prog" style="margin-top:8px;width:200px;max-width:100%"><i style="width:${pctNivel()}%"></i></div>
    <div class="gris chico" style="margin-top:4px">${fmt(E.xp)} XP${nv.hasta ? ` · faltan ${fmt(nv.hasta - E.xp)}` : ''}</div></div></div>
  <div class="stats">
    <div class="card"><span class="gris chico">Monedas</span><b>${mon(E.monedas)}</b></div>
    <div class="card"><span class="gris chico">Ganados</span><b>${E.pg}/${E.pj}</b></div>
    <div class="card"><span class="gris chico">Copas</span><b>${E.copasGanadas} 🏆</b></div>
    <div class="card"><span class="gris chico">Abandonos</span><b>${pctAbandono()}%</b></div>
  </div>
  <h2>Tu foto</h2>
  <div class="avatares">
    <button class="subir" id="foto">📷<br>Subir<small>${COSTO.foto}</small></button>
    ${E.foto ? `<button data-av="foto" class="${E.foto ? 'activo' : ''}" style="padding:0;overflow:hidden"><img src="${E.foto}" alt="" style="width:100%;height:100%;object-fit:cover"></button>` : ''}
    ${[...new Set([...AVATARES, ...E.avatares])].map(a => `<button data-av="${a}" class="${!E.foto && E.avatar === a ? 'activo' : ''}">${a}${E.avatares.includes(a) ? '' : `<small>${COSTO.avatar}</small>`}</button>`).join('')}
  </div>
  <input type="file" id="archivo" accept="image/*" hidden>
  <div class="form" style="margin-top:16px"><label>Apodo<div class="fila"><input id="apodo" value="${esc(E.apodo)}" maxlength="16" style="flex:1;min-width:0"><button class="btn" id="cambiarApodo">${mon(COSTO.apodo)}</button></div></label></div>
  <h2>Sonido</h2>
  <div class="lista ajustes">
    <label>Música <input type="range" min="0" max="1" step="0.05" value="${c.musica}" data-s="musica"></label>
    <label>Efectos <input type="range" min="0" max="1" step="0.05" value="${c.efectos}" data-s="efectos"></label>
    <label>Voces <input type="range" min="0" max="1" step="0.05" value="${c.voces}" data-s="voces"></label>
    <label>Cuánto hablan <select id="charla">${Object.entries(CHARLA).map(([k, v]) => `<option value="${k}" ${charla() === k ? 'selected' : ''}>${v}</option>`).join('')}</select></label>
    <label>Tu voz al cantar <select id="miVoz">${Object.entries(VOCES_JUGADOR).map(([k, v]) => `<option value="${k}" ${c.miVoz === k ? 'selected' : ''}>${v}</option>`).join('')}</select></label>
    <label>Silenciar todo <input type="checkbox" id="mudo" ${c.mudo ? 'checked' : ''} style="width:22px;height:22px;accent-color:var(--amarillo)"></label>
  </div>
  <h2>Tus copas</h2><div class="lista">${mios.length ? mios.map(t => `<a class="item" href="#/torneo/${t.id}">${esc(t.nombre)}<span class="der">${t.fase === 'fin' ? (typeof t.puesto === 'number' ? t.puesto + 'º' : 'Afuera') : T.etapaActual(t)}</span></a>`).join('') : '<div class="item gris">Todavía no jugaste ninguna.</div>'}</div>
  <div class="botonera" style="margin-top:22px"><a class="btn" href="#/ranking">Ver ranking</a><button class="btn fantasma" id="reset">Reiniciar prototipo</button></div>${pie()}`;
  app.querySelectorAll('[data-s]').forEach(r => r.oninput = () => Sonido.set(r.dataset.s, +r.value));
  $('#miVoz').onchange = e => { Sonido.set('miVoz', e.target.value); if (e.target.value !== 'no') Sonido.voz(e.target.value, 'truco'); };
  $('#charla').onchange = e => Sonido.set('charla', e.target.value);
  $('#mudo').onchange = e => Sonido.set('mudo', e.target.checked);
  $('#foto').onclick = () => $('#archivo').click();
  $('#archivo').onchange = e => subirFoto(e.target.files[0]);
  app.querySelectorAll('[data-av]').forEach(b => b.onclick = () => {
    const a = b.dataset.av;
    if (a === 'foto') return;
    if (!E.avatares.includes(a)) { if (!cobrar(COSTO.avatar, 'Avatar ' + a)) return; E.avatares.push(a); }
    E.avatar = a; E.foto = null; guardar(); perfil();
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
let P = null, timer = null, ctx = null, envAbierto = false;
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
  envAbierto = false;
  Sonido.musica(decisivo ? 'final' : 'mesa');
  app.innerHTML = `<div class="mesa-pag">
    <div class="mesa-top"><a class="icono" href="${t ? '#/torneo/' + t.id : '#/jugar'}" aria-label="Salir">‹</a><span class="etapa">${esc(etapa)} · a ${meta}</span>
      <button class="icono" id="mesaSonido" aria-label="Sonido"><svg><use href="#i-${Sonido.cfg.mudo ? 'mudo' : 'sonido'}"/></svg></button></div>
    <div class="marcador">
      <div class="lado">${avYo('')}<span class="nombre">${esc(E.apodo)}</span></div>
      <div class="fila" style="gap:4px"><span class="pts" id="p0">0</span><span class="medio">–</span><span class="pts" id="p1">0</span></div>
      <div class="lado der">${cara(rivalKey, true)}<span class="nombre">${esc(rival)}</span></div>
    </div>
    <div class="paño" id="paño">
      <div class="mano rival" id="manoRival"></div>
      <div class="centro" id="centro"></div>
      <div class="estado" id="estado"></div>
      <div class="mano mia" id="manoMia"></div>
    </div>
    <div class="acciones" id="acc"></div>
    <details class="registro"><summary>Lo que pasó</summary><div id="log"></div></details>
  </div>`;
  $('#mesaSonido').onclick = () => {
    const c = Sonido.cfg;
    const m = modal(`<h2>Sonido</h2><div class="lista ajustes" style="text-align:left">
      <label>Música <input type="range" min="0" max="1" step="0.05" value="${c.musica}" data-s="musica"></label>
      <label>Efectos <input type="range" min="0" max="1" step="0.05" value="${c.efectos}" data-s="efectos"></label>
      <label>Voces <input type="range" min="0" max="1" step="0.05" value="${c.voces}" data-s="voces"></label>
      <label>Cuánto hablan <select id="charlaM">${Object.entries(CHARLA).map(([k, v]) => `<option value="${k}" ${charla() === k ? 'selected' : ''}>${v}</option>`).join('')}</select></label>
      <label>Silenciar todo <input type="checkbox" id="mudoM" ${c.mudo ? 'checked' : ''} style="width:22px;height:22px;accent-color:var(--amarillo)"></label></div>
      <button class="btn amarillo ancho" data-cerrar>Listo</button>`);
    m.querySelectorAll('[data-s]').forEach(r => r.oninput = () => Sonido.set(r.dataset.s, +r.value));
    $('#charlaM', m).onchange = e => Sonido.set('charla', e.target.value);
    $('#mudoM', m).onchange = e => { Sonido.set('mudo', e.target.checked); $('#mesaSonido').innerHTML = `<svg><use href="#i-${e.target.checked ? 'mudo' : 'sonido'}"/></svg>`; };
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
  paño.append(g); setTimeout(() => g.remove(), 1700);
}
const CANTO_VOZ = { 'ENVIDO!': ['envido', 'envido_b'], 'REAL ENVIDO!': ['real'], 'FALTA ENVIDO!': ['falta'], 'TRUCO!': ['truco', 'truco_b'],
  'RETRUCO!': ['retruco'], 'VALE CUATRO!': ['vale4'], QUIERO: ['quiero', 'quiero_b'], 'NO QUIERO': ['noquiero', 'noquiero_b'], 'ME VOY AL MAZO': ['mazo'] };
const vozDe = j => (j === 1 ? ctx.voz : Sonido.cfg.miVoz === 'no' ? null : Sonido.cfg.miVoz);
// chicanas: con "mucha" bastante seguido; con "poca", de vez en cuando y solo cuando el rival gana algo grande
const chicana = prob => { const p = charla() === 'mucha' ? prob : charla() === 'poca' ? prob * 0.3 : 0; if (Math.random() < p) Sonido.voz(ctx.voz, azar(['chicana1', 'chicana2', 'chicana3', 'chicana4'])); };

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
    // como en la mesa: el mano dice sus tantos; el otro dice los suyos SOLO si le gana. Si no, "son buenas"
    // (decir los tantos perdidos le da información al rival). En empate gana el mano: también "son buenas".
    const mano = P.manoDe, otro = 1 - mano, tm = ev.tantos[mano], to = ev.tantos[otro];
    const otroGana = ev.gana === otro;
    Sonido.voz(vozDe(mano), 'n' + tm, { espera: 8000 });
    Sonido.voz(vozDe(otro), otroGana ? 'n' + to : 'buenas', { espera: 8000 });
    setTimeout(() => globo(mano, String(tm)), 400);
    setTimeout(() => globo(otro, otroGana ? String(to) : 'Son buenas'), 1500);
    setTimeout(() => { $('#estado') && ($('#estado').textContent = `Envido para ${ev.gana ? ctx.rival : 'vos'} con ${ev.tantos[ev.gana]} · +${ev.q}`); }, 20);
    if (ev.gana === 1) chicana(.25);
  }
  if (ev.tipo === 'finmano') {
    render();
    $('#estado').textContent = `${ev.gana ? ctx.rival : 'Vos'} +${ev.p}`;
    const pe = $('#p' + ev.gana); if (pe) { pe.classList.remove('sube'); void pe.offsetWidth; pe.classList.add('sube'); }
    Sonido.efecto('punto', { vol: .5 });
    if (ev.gana === 0 && P.truco.nivel >= 1 && P.bazas.length) avanceMision('truco');
    if (ev.gana === 1 && P.truco.nivel >= 1) chicana(.35);
    if (ev.gana === 0 && P.truco.nivel >= 2 && charla() === 'mucha' && Sonido.cfg.miVoz !== 'no' && Math.random() < .25) Sonido.voz(Sonido.cfg.miVoz, 'mia');
    const yo = P;
    const espera = () => setTimeout(() => {
      if (P !== yo || P.fin) return;
      if (Sonido.hablando()) return espera();
      envAbierto = false;
      P.siguiente(); repartirSonido();
    }, 1700);
    espera();
    return;
  }
  if (ev.tipo === 'fin') setTimeout(() => finPartido(ev.gana), 900);
  render();
}

const ETIQ = { envido: 'Envido', real: 'Real envido', falta: 'Falta envido', quiero: '¡Quiero!', noquiero: 'No quiero', mazo: 'Al mazo' };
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
  const nivelSig = (P.truco.pend ? P.truco.pend.nivel : P.truco.nivel) + 1;
  const NT = ['', 'Truco', 'Retruco', 'Vale cuatro'];
  const b = (o, txt, cls) => `<button class="btn ${cls}" data-o="${o}">${txt}</button>`;
  const env = op.filter(o => ['envido', 'real', 'falta'].includes(o));
  const resto = op.filter(o => o !== 'jugar' && !env.includes(o));
  const bot = [];
  // envido: si te lo cantaron, todo a la vista; si lo vas a cantar vos, un solo botón que despliega las 3 opciones
  if (env.length && (P.env.pend || envAbierto)) bot.push(`<div class="grupo-env">${env.map(o => b(o, ETIQ[o], 'canto')).join('')}</div>`);
  else if (env.length) bot.push(`<button class="btn canto" id="abrirEnv">Envido ▾</button>`);
  for (const o of resto) {
    if (o === 'mazo') continue;
    const txt = o === 'truco' || o === 'subir' ? NT[nivelSig] : ETIQ[o];
    bot.push(b(o, txt, o === 'quiero' ? 'verde' : o === 'noquiero' ? 'rojo' : 'amarillo'));
  }
  if (resto.includes('mazo')) bot.push(b('mazo', 'Al mazo', 'fantasma'));
  const est = $('#estado');
  if (!P.manoTerminada && !P.fin) {
    const quien = P.quienActua();
    if (P.env.pend && quien === 0) est.textContent = `Te cantaron ${P.env.pend.cadena.map(x => ETIQ[x].toLowerCase()).join(' + ')} · tenés ${P.envidoTengo[0]}`;
    else if (P.truco.pend && quien === 0) est.textContent = `Te cantaron ${NT[P.truco.pend.nivel].toLowerCase()}`;
    else if (quien === 0) est.textContent = `Te toca${P.truco.nivel ? ` · en juego: ${NT[P.truco.nivel].toLowerCase()}` : !P.env.hecho ? ` · tenés ${P.envidoTengo[0]} de envido` : ''}`;
    else if (!est.textContent.startsWith('Envido')) est.textContent = `Piensa ${ctx.rival}…`;
  }
  $('#acc').innerHTML = bot.join('');
  $('#acc').querySelectorAll('[data-o]').forEach(x => x.onclick = () => { envAbierto = false; P.accion(0, x.dataset.o); });
  $('#abrirEnv')?.addEventListener('click', () => { envAbierto = true; render(); });
  $('#log').innerHTML = P.log.slice(0, 40).map(esc).join('<br>');
  turnoBot();
}
function turnoBot() {
  if (!P || P.fin || P.manoTerminada || P.quienActua() !== 1 || timer) return;
  const yo = P;
  timer = setTimeout(() => {
    timer = null;
    if (P !== yo || P.fin || P.manoTerminada || P.quienActua() !== 1) return;
    if (Sonido.hablando()) return turnoBot();
    const d = Truco.bot(P, 1, 1, ctx.pj.pers);
    if (d) P.accion(1, d.tipo, d.arg);
  }, 900 + Math.random() * 500);
}

function finPartido(g) {
  if (!P) return;
  const pts = [...P.pts];
  E.pj++; if (g === 0) E.pg++;
  sumarXP(g === 0 ? XP.gana : XP.pierde);
  avanceMision('jugar'); if (g === 0) avanceMision('ganar');
  const t = ctx.t;
  if (t) T.cargarMio(t, pts[0], pts[1]);
  guardar();
  const habla = charla() !== 'nada';
  if (g === 0) { Sonido.efecto('victoria'); Sonido.efecto('aplausos', { demora: .6, vol: .7 }); if (habla) Sonido.voz(ctx.voz, 'pierdo', { espera: 8000 }); }
  else { Sonido.efecto('derrota', { vol: .8 }); if (habla) Sonido.voz(ctx.voz, 'gano', { espera: 8000 }); }
  const d = modal(`<div style="font-size:46px">${g === 0 ? '🏆' : '😤'}</div><div class="grande">${pts[0]} – ${pts[1]}</div>
    <h2>${g === 0 ? '¡Ganaste!' : `Te ganó ${esc(ctx.rival)}`}</h2><p class="gris chico">+${g === 0 ? XP.gana : XP.pierde} XP</p>
    ${g === 0 ? `<a class="btn verde" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(`Le gané ${pts[0]} a ${pts[1]} a ${ctx.rival} en Proyecto Truco 🃏 ¿Te animás?`)}">Compartir por WhatsApp</a>` : ''}
    ${t ? `<button class="btn amarillo" data-cerrar id="volver">Volver a la copa</button>` : `<button class="btn amarillo" data-cerrar id="otra">Revancha</button><a class="btn fantasma" data-cerrar href="#/jugar">Otro rival</a>`}`);
  const rk = ctx.rivalKey;
  d.querySelector('#otra')?.addEventListener('click', () => mesa('rapida', rk));
  d.querySelector('#volver')?.addEventListener('click', () => { location.hash = `#/torneo/${t.id}`; setTimeout(() => seguir(t), 0); });
}

// ===== Arranque =====
const vuelta = PAGOS.vuelta();
ir();
if (vuelta) {
  if (vuelta.estado === 'approved' && vuelta.item && !E.pagos.includes(vuelta.pago)) { E.pagos.push(vuelta.pago); entregar(vuelta.item); toast('¡Pago aprobado! Monedas acreditadas'); ir(); }
  else if (vuelta.estado && vuelta.estado !== 'approved') toast(vuelta.estado === 'pending' || vuelta.estado === 'in_process' ? 'El pago está pendiente: te acreditamos cuando se apruebe' : 'El pago no se completó');
} else if (E.nuevo) {
  E.nuevo = false; guardar();
  const m = modal(`<img src="img/logo.webp" alt="Proyecto Truco" style="width:190px;margin:0 auto">
    <h2>¡Bienvenido!</h2><p class="gris">Te regalamos ${mon(BIENVENIDA)} para tu primera copa. Jugar contra la máquina es gratis.</p>
    <p class="gris chico">🔊 Tiene música y voces. Las ajustás desde tu perfil o el parlante de la mesa.</p>
    <button class="btn amarillo ancho" data-cerrar id="dale">¡Dale!</button>`);
  $('#dale', m).addEventListener('click', () => setTimeout(() => { relator('r_bienvenida', true); bonoDiario(); }, 300));
} else if (esVip() && E.vipDia !== hoy()) {
  E.vipDia = hoy(); guardar(); setTimeout(() => { acreditar(VIP.diario, 'VIP: monedas del día'); toast(`👑 VIP: +${VIP.diario} monedas de hoy`); if (puedeBono()) setTimeout(() => bonoDiario(), 1500); }, 600);
} else if (puedeBono()) setTimeout(() => bonoDiario(), 600);
