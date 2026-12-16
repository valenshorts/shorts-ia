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
const MON = '<i class="moneda" aria-hidden="true"></i>';
const mon = n => `<span class="mon">${MON}<b>${fmt(n)}</b></span>`;
const pesos = n => '$ ' + fmt(n);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const azar = l => l[Math.floor(Math.random() * l.length)];
const DIA = 864e5;

// ===== Economía =====
const COSTO = { privado: 2, sala: 2, avatar: 30, foto: 50, apodo: 100 };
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
// VIP = suscripción mensual (Mercado Pago preapproval): se cobra sola cada mes y se cancela cuando quieras
const VIP = { id: 'vip', p: 4900, dias: 30, entrada: 100, diario: 15 };
const OFERTA_EXTRA = 0.3;                         // oferta del día: +30% de monedas en un pack que rota

// ===== Online: reloj, desafíos y castigos =====
const RELOJ = 20;                 // segundos por jugada en partidas online
const DEMORAS_EXPULSION = 2;      // dos demoras seguidas en el mismo partido = expulsado (pierde y cuenta abandono)
const BLOQUEO_PAREJAS = [[2, 1], [3, 7], [5, 30]]; // abandonos en 2v2/3v3 → días sin poder jugar en pareja
const APUESTAS = [5, 10, 25, 50, 100];
const CASA_DESAFIO = 0.10;        // la casa se queda el 10% del pozo de un desafío
const premioDesafio = a => Math.floor(a * 2 * (1 - CASA_DESAFIO));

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
    creado: Date.now(), vip: 0, vipDia: null, pagos: [], vipSub: null,
    campeones: semillaCampeones(), expulsiones: 0, abandParejas: 0, bloqueoParejas: 0,
    desafios: { g: 0, p: 0, neto: 0 }, practica: { pj: 0, pg: 0 },
  };
}
// Campeones de copas de los últimos 120 días (en el sitio real salen del servidor). Pocos nombres ganan mucho, como pasa de verdad.
function semillaCampeones() {
  const pool = T.bots(70).map(b => b.nombre), out = [], ahora = Date.now();
  const copas = ['Copa Rápida', 'Copa Clásica', 'Copa Grande', 'Copa Nocturna a 30', 'Freeroll del día'];
  for (let d = 0; d < 120; d++) for (let k = 0; k < 6; k++) {
    const i = Math.floor(Math.pow(Math.random(), 2.2) * pool.length);
    const copa = d % 7 === 2 && k === 0 ? 'Mundial de Truco' : azar(copas);
    out.push({ f: ahora - d * DIA - Math.random() * DIA * .9, nombre: pool[i], copa, premio: copa.startsWith('Mundial') ? 2816 : 50 + Math.floor(Math.random() * 400) });
  }
  return out.sort((x, y) => y.f - x.f);
}
let E;
try { E = JSON.parse(localStorage.getItem(CLAVE)); } catch { E = null; }
if (!E || E.v !== 2) E = semilla();
const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify(E)); } catch { toast('No se pudo guardar (memoria llena)'); } };
E.compras ??= 0; E.freeroll ??= null; E.creado ??= Date.now(); E.vip ??= 0; E.pagos ??= []; E.foto ??= null;
E.campeones ??= semillaCampeones(); E.expulsiones ??= 0; E.abandParejas ??= 0; E.bloqueoParejas ??= 0; E.vipSub ??= null;
E.desafios ??= { g: 0, p: 0, neto: 0 }; E.practica ??= { pj: 0, pg: 0 };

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
const parejasBloqueadas = () => E.bloqueoParejas > Date.now();
function castigoParejas() {
  E.abandParejas++;
  const regla = [...BLOQUEO_PAREJAS].reverse().find(([n]) => E.abandParejas >= n);
  if (regla) E.bloqueoParejas = Date.now() + regla[1] * DIA;
  guardar(); return regla ? regla[1] : 0;
}

// ===== Caras =====
const avYo = (cls = '') => `<span class="av ${cls} ${esVip() ? 'vip' : ''}">${E.foto ? `<img src="${E.foto}" alt="">` : E.avatar}</span>`;
const COLORES = ['#e5484d', '#a46bff', '#3d7bff', '#22a061', '#f08c00', '#0fa3b1', '#d6409f', '#8d6e63'];
const hashN = s => { let h = 0; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
// foto de un jugador cualquiera: la tuya si sos vos, si no un círculo con su inicial y un color que siempre es el mismo
const fotoDe = (nombre, cls = 'xs') => nombre === E.apodo || nombre === T.YO ? avYo(cls) : `<span class="cara ${cls}" style="--c:${COLORES[hashN(nombre) % COLORES.length]}">${esc(String(nombre)[0] || '?').toUpperCase()}</span>`;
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

// Voces (pedido 16/12): solo lo del juego, formal. El relator habla únicamente en momentos grandes de las copas.
const relator = (k, importante) => { if (importante) Sonido.voz('relator', k, { espera: 20000 }); };

function toast(txt) {
  document.querySelectorAll('.toast').forEach(t => t.remove());
  const d = document.createElement('div'); d.className = 'toast'; d.innerHTML = txt; document.body.append(d);
  setTimeout(() => d.remove(), 2600);
}
function pintarBarra() { $('#monedas').innerHTML = mon(E.monedas); $('#yoBtn').innerHTML = avYo(); }
// fijo = no se cierra tocando afuera (búsqueda de rival, expulsión, fin de partido)
function modal(html, alCerrar, fijo) {
  document.querySelectorAll('.modal').forEach(m => m.remove());
  const d = document.createElement('div'); d.className = 'modal' + (fijo ? ' fijo' : '');
  d.innerHTML = `<div>${html}</div>`;
  d.addEventListener('click', e => { if ((e.target === d && !fijo) || e.target.closest('[data-cerrar]')) { d.remove(); alCerrar && alCerrar(); } });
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
const rutas = { '': inicio, online, jugar: online, desafio, amigos, sala, practica, copas: lista, torneos: lista, torneo: verTorneo, mesa, tienda, crear: crearPrivado, unirse, perfil, ranking };
function ir() {
  const [r, arg, sub] = location.hash.replace(/^#\/?/, '').split('/');
  const sec = ['torneo', 'crear', 'unirse', 'torneos'].includes(r) ? 'copas' : ['mesa', 'jugar', 'desafio', 'amigos', 'sala', 'practica'].includes(r) ? 'online' : r;
  document.querySelectorAll('[data-r]').forEach(a => a.classList.toggle('activo', a.dataset.r === (sec || '')));
  // salir de una partida con gente (online, desafío o copa) = abandono. En práctica no pasa nada.
  if (P && ctx && ctx.modo !== 'bot' && !P.fin && r !== 'mesa') {
    const destino = location.hash, pts = [...P.pts];
    history.replaceState(null, '', ctx.hash);
    const m = modal(`<h2>¿Te vas de la mesa?</h2><p class="gris">Perdés este partido ${pts[0]} a ${P.meta}${ctx.modo === 'desafio' ? ` y las ${ctx.apuesta} monedas apostadas` : ''}, y te cuenta como abandono.</p>
      <button class="btn amarillo ancho" data-cerrar>Me quedo</button><button class="btn fantasma ancho" id="meVoy">Me voy igual</button>`);
    $('#meVoy', m).onclick = () => { m.remove(); terminarOnline(1, 'abandono'); location.hash = destino; };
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
document.addEventListener('click', e => { if (e.target.closest('.btn, .pestañas a, .barra nav a, .tabs button, .tabs a, .segmento button, .opciones button, .rivalcard, .modo, .apuesta, .pack')) Sonido.efecto('clic', { vol: .45 }); });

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
// El foco es jugar ONLINE contra gente. La práctica contra la máquina existe, pero va aparte y se ve distinta.
const enLinea = () => 1800 + (new Date().getHours() * 97 + new Date().getMinutes() * 7) % 900; // en el sitio real lo da el servidor
function inicio() {
  const mundial = E.torneos.find(t => t.plantilla === 'mundial' && t.fase === 'inscripcion');
  const free = E.torneos.find(t => t.plantilla === 'free' && t.fase === 'inscripcion');
  const enJuego = E.torneos.filter(t => t.fase !== 'inscripcion' && t.fase !== 'fin');
  const nv = nivel();
  app.innerHTML = `
  <div class="saludo">
    ${avYo('m')}
    <div class="nv"><b>Hola, ${esc(E.apodo)}</b><div class="gris chico">Nivel ${nv.n} · ${nv.nombre}</div><div class="barra-prog"><i style="width:${pctNivel()}%"></i></div></div>
    ${puedeBono() ? `<button class="bono-chip" id="bono">🎁 Bono</button>` : `<span class="racha">🔥 ${E.racha} día${E.racha === 1 ? '' : 's'}</span>`}
  </div>
  <section class="online-hero">
    <div class="chip-online"><span class="punto"></span>${fmt(enLinea())} jugando ahora</div>
    <h1>Jugá truco contra gente de verdad</h1>
    <p>Mano a mano online, con reloj de ${RELOJ} segundos por jugada. Gratis.</p>
    <div class="cartas"><img src="img/cartas/1e.webp" alt=""><img src="img/cartas/7o.webp" alt=""><img src="img/cartas/1b.webp" alt=""></div>
    <a class="btn amarillo grande" href="#/mesa/online/15">Buscar rival</a>
    <div class="sub-acc"><a href="#/mesa/online/30">Partido a 30</a><span>·</span><a href="#/online">Más modos</a></div>
  </section>
  <div class="dos">
    <a class="modo oro" href="#/desafio"><span class="icono-g">⚔️</span><b>Desafío por monedas</b><span class="gris chico">1 contra 1. El que gana se lleva el pozo.</span></a>
    <a class="modo" href="#/amigos"><span class="icono-g">👥</span><b>Con amigos</b><span class="gris chico">Salas privadas 1v1, 2v2 y 3v3 con código.</span></a>
  </div>
  ${enJuego.length ? `<h2>Tus copas en juego</h2><div class="grilla">${enJuego.map(t => tarjeta(t)).join('')}</div>` : ''}
  <h2>Copas <a class="ver" href="#/copas">Ver todas ›</a></h2>
  <div class="scroll-x">${mundial ? tarjeta(mundial, true) : ''}${free ? tarjeta(free) : ''}${E.torneos.filter(t => t.fase === 'inscripcion' && !t.privado && !['mundial', 'free'].includes(t.plantilla)).map(t => tarjeta(t)).join('')}</div>
  <p class="gris chico" style="margin-top:8px">El Mundial arranca en ${cuentaMundial()}.</p>
  <h2>Misiones de hoy</h2>${misionesHTML()}
  <a class="practica-link" href="#/practica"><span class="robot">🤖</span><span><b>Práctica contra la máquina</b><br><span class="gris chico">Sin reloj y sin ranking. Para aprender o probar jugadas.</span></span><span class="der">›</span></a>
  ${pie()}`;
  $('#bono')?.addEventListener('click', () => bonoDiario(true));
}

function reglasOnline() {
  return `<div class="reglas">
    <div><b>⏱ ${RELOJ} s por jugada</b><span>Si se te acaba el tiempo juega la máquina por vos (la carta más baja o "no quiero").</span></div>
    <div><b>🚫 ${DEMORAS_EXPULSION} demoras seguidas = afuera</b><span>Perdés el partido y te cuenta como abandono.</span></div>
    <div><b>🏳️ Abandonar</b><span>Con más de 10% de abandonos no entrás a copas ni desafíos. En 2v2 y 3v3 el castigo es más duro.</span></div>
  </div>`;
}
function online() {
  app.innerHTML = `<div class="titulo-online"><span class="chip-online"><span class="punto"></span>${fmt(enLinea())} en línea</span><h1>Jugar online</h1>
    <p class="sub">Contra personas, con reloj. Suma al ranking y a las misiones.</p></div>
  <div class="modos">
    <a class="modo grande-m" href="#/mesa/online/15"><span class="icono-g">⚡</span><b>Rápido a 15</b><span class="gris chico">Unos 8 minutos. Gratis.</span></a>
    <a class="modo grande-m" href="#/mesa/online/30"><span class="icono-g">🕰️</span><b>Clásico a 30</b><span class="gris chico">Con malas y buenas. Gratis.</span></a>
    <a class="modo grande-m oro" href="#/desafio"><span class="icono-g">⚔️</span><b>Desafío 1v1</b><span class="gris chico">Apostás monedas, el ganador se lleva el pozo.</span></a>
    <a class="modo grande-m" href="#/amigos"><span class="icono-g">👥</span><b>Con amigos</b><span class="gris chico">1v1, 2v2 o 3v3. Solo con código, nunca al azar.</span></a>
  </div>
  <h2>Reglas de la mesa online</h2>${reglasOnline()}
  <a class="practica-link" href="#/practica"><span class="robot">🤖</span><span><b>¿Querés practicar sin presión?</b><br><span class="gris chico">Contra la máquina, sin reloj, no cuenta para nada.</span></span><span class="der">›</span></a>
  ${pie()}`;
}

function desafio() {
  let a = 10, meta = 15;
  const pint = () => {
    app.querySelectorAll('[data-a]').forEach(b => b.classList.toggle('activo', +b.dataset.a === a));
    app.querySelectorAll('[data-m]').forEach(b => b.classList.toggle('activo', +b.dataset.m === meta));
    $('#pozo').innerHTML = mon(premioDesafio(a));
    $('#ir').innerHTML = `Buscar rival · apostar ${mon(a)}`;
  };
  app.innerHTML = `<a class="link" href="#/online">‹ Online</a>
  <div class="titulo-online"><h1>Desafío por monedas</h1><p class="sub">Mano a mano contra una persona que apuesta lo mismo que vos. El que gana se lleva el pozo.</p></div>
  <h2>¿Cuánto apostás?</h2>
  <div class="apuestas">${APUESTAS.map(x => `<button class="apuesta" data-a="${x}">${mon(x)}</button>`).join('')}</div>
  <div class="segmento" style="margin-top:14px"><button data-m="15">A 15</button><button data-m="30">A 30</button></div>
  <div class="card centro-txt" style="margin-top:16px"><div class="gris chico">Si ganás te llevás</div><div class="grande-num" id="pozo"></div>
    <div class="gris chico">Pozo de las dos apuestas menos ${Math.round(CASA_DESAFIO * 100)}% de la casa</div></div>
  <button class="btn amarillo ancho grande" id="ir" style="margin-top:14px" ${bloqueadoCopas() ? 'disabled' : ''}></button>
  ${bloqueadoCopas() ? `<div class="aviso rojo" style="margin-top:12px">Tenés ${pctAbandono()}% de abandonos: no podés jugar desafíos hasta bajarlo.</div>` : ''}
  <p class="gris chico" style="margin-top:12px">Tu historial: ${E.desafios.g} ganados, ${E.desafios.p} perdidos (${E.desafios.neto >= 0 ? '+' : ''}${fmt(E.desafios.neto)} monedas).</p>
  <h2>Reglas</h2>${reglasOnline()}${pie()}`;
  app.querySelectorAll('[data-a]').forEach(b => b.onclick = () => { a = +b.dataset.a; pint(); });
  app.querySelectorAll('[data-m]').forEach(b => b.onclick = () => { meta = +b.dataset.m; pint(); });
  $('#ir').onclick = () => { if (E.monedas < a) return faltan(a - E.monedas); location.hash = `#/mesa/desafio/${a}/${meta}`; };
  pint();
}

function amigos() {
  const bloq = parejasBloqueadas();
  app.innerHTML = `<a class="link" href="#/online">‹ Online</a>
  <div class="titulo-online"><h1>Con amigos</h1><p class="sub">Armás una sala, pasás el código y entran solo tus amigos. Las parejas nunca se arman al azar.</p></div>
  <div class="modos">
    <button class="modo grande-m" data-sala="1"><span class="icono-g">🂠</span><b>1 contra 1</b><span class="gris chico">Mano a mano con un amigo.</span></button>
    <button class="modo grande-m ${bloq ? 'apagado' : ''}" data-sala="2"><span class="icono-g">👥</span><b>2 contra 2</b><span class="gris chico">Parejas: 4 amigos en la mesa.</span></button>
    <button class="modo grande-m ${bloq ? 'apagado' : ''}" data-sala="3"><span class="icono-g">👥👤</span><b>3 contra 3</b><span class="gris chico">De a 6, con pica-pica.</span></button>
  </div>
  ${bloq ? `<div class="aviso rojo" style="margin-top:12px">Por abandonar partidas en pareja no podés jugar 2v2 ni 3v3 hasta el ${new Date(E.bloqueoParejas).toLocaleDateString('es-AR')}.</div>` : ''}
  <div class="form" style="margin-top:18px"><label>¿Te pasaron un código?<div class="fila"><input id="cod" maxlength="6" placeholder="K7TRUQ" style="flex:1;min-width:0;text-transform:uppercase;letter-spacing:4px"><button class="btn" id="entrar">Entrar</button></div></label></div>
  <h2>Abandonar en pareja se castiga fuerte</h2>
  <div class="reglas">
    <div><b>1er abandono</b><span>Aviso y te cuenta como abandono.</span></div>
    ${BLOQUEO_PAREJAS.map(([n, d]) => `<div><b>${n} abandonos</b><span>${d === 1 ? '1 día' : d + ' días'} sin poder jugar 2v2 ni 3v3.</span></div>`).join('')}
    <div><b>Por qué</b><span>Si te vas, dejás a tu compañero solo y le arruinás el partido a otros 3 o 5.</span></div>
  </div>${pie()}`;
  app.querySelectorAll('[data-sala]').forEach(b => b.onclick = () => {
    const n = +b.dataset.sala;
    if (n > 1 && bloq) return toast('Estás bloqueado para jugar en pareja');
    if (!cobrar(COSTO.sala, 'Sala con amigos')) return;
    const cod = Math.random().toString(36).slice(2, 8).toUpperCase();
    E.sala = { n, cod, f: Date.now() }; guardar(); location.hash = `#/sala/${cod}`;
  });
  $('#entrar').onclick = () => {
    const c = $('#cod').value.trim().toUpperCase().replace(/[^A-Z0-9]/g, '');
    if (c.length < 4) return toast('Poné el código completo');
    E.sala = { n: 1, cod: c, f: Date.now(), invitado: true }; guardar(); location.hash = `#/sala/${c}`;
  };
}

function sala(cod) {
  const s = E.sala && E.sala.cod === cod ? E.sala : { n: 1, cod };
  const n = s.n, sillas = n * 2;
  const link = `${location.origin}${location.pathname}#/sala/${cod}`;
  app.innerHTML = `<a class="link" href="#/amigos">‹ Con amigos</a>
  <div class="titulo-online"><h1>Sala ${n} contra ${n}</h1><p class="sub">Pasale el código a ${sillas - 1 === 1 ? 'tu amigo' : `tus ${sillas - 1} amigos`}. ${n > 1 ? 'Elegí con quién vas de pareja.' : ''}</p></div>
  <div class="codigo">${esc(cod)}</div>
  <div class="botonera" style="margin-top:10px"><a class="btn verde" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(`Vení a jugar truco ${n} contra ${n} en Proyecto Truco. Código ${cod}: ${link}`)}">Mandar por WhatsApp</a></div>
  <div class="mesa-amigos n${n}">
    <div class="paño-mini"></div>
    ${Array.from({ length: sillas }, (_, i) => {
      const equipo = i % 2 === 0 ? 'nos' : 'ellos';
      return `<div class="silla ${equipo} s${i}">${i === 0 ? avYo('m') : '<span class="cara vacia">+</span>'}<small>${i === 0 ? esc(E.apodo) : 'Esperando…'}</small></div>`;
    }).join('')}
  </div>
  <div class="aviso" style="margin-top:14px">${n === 1 ? 'En el prototipo, si tu amigo no entra, podés jugar contra la máquina para probar la mesa.' : 'Las partidas de 2v2 y 3v3 necesitan el servidor en vivo: en el prototipo se ve la sala, pero todavía no se pueden jugar.'}</div>
  ${n === 1 ? `<a class="btn amarillo ancho" style="margin-top:12px" href="#/mesa/bot/${azar(Object.keys(PERSONAJES))}/15">Probar la mesa</a>` : ''}
  ${pie()}`;
}

function practica() {
  let meta = 15;
  app.innerHTML = `<a class="link" href="#/online">‹ Online</a>
  <div class="titulo-practica"><span class="robot g">🤖</span><div><h1>Práctica contra la máquina</h1><p class="sub">Sin reloj, sin monedas, no cuenta para el ranking ni las misiones.</p></div></div>
  <div class="segmento" id="pts" style="margin-top:16px"><button data-v="15" class="activo">A 15</button><button data-v="30">A 30</button></div>
  <h2>Elegí la máquina</h2><div class="rivales">${Object.entries(PERSONAJES).map(([k, p]) => `<button class="rivalcard" data-rival="${k}">${cara(k)}<div><b>${p.nombre} <span class="chip">BOT</span></b><div class="gris">${p.frase}</div></div></button>`).join('')}</div>
  <p class="gris chico" style="margin-top:12px">Llevás ${E.practica.pg} ganados de ${E.practica.pj} en práctica.</p>${pie()}`;
  $('#pts').onclick = e => { const b = e.target.closest('button'); if (!b) return; meta = +b.dataset.v; $('#pts').querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b)); };
  app.querySelectorAll('[data-rival]').forEach(b => b.onclick = () => { location.hash = `#/mesa/bot/${b.dataset.rival}/${meta}`; });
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
  const c = t.podio && t.podio[0];
  if (c) E.campeones.unshift({ f: Date.now(), nombre: c === T.YO ? E.apodo : T.nombre(t, c), yo: c === T.YO, copa: t.nombre, premio: T.premios(t)[0] });
  if (t.premio) setTimeout(() => acreditar(t.premio, `Premio ${t.nombre}`), 900);
}

function grupos(t) {
  const n = id => (id === T.YO ? E.apodo : T.nombre(t, id));
  return `<div class="grupos">${t.grupos.map(g => {
    const tb = T.tabla(t, g);
    return `<div class="grupo"><h4>GRUPO ${g.letra}</h4><table>
      <tr><th>#</th><th>Jugador</th><th>PJ</th><th>PG</th><th>Dif</th><th>Pts</th></tr>
      ${tb.map((f, i) => `<tr class="${i < 2 && f.pj ? 'pasa' : ''} ${f.id === T.YO ? 'yo' : ''}"><td>${i + 1}</td><td><span class="jug">${f.id === T.YO ? avYo('xs') : fotoDe(n(f.id))}<span>${esc(n(f.id))}</span></span></td><td>${f.pj}</td><td>${f.pg}</td><td>${f.tf - f.tc > 0 ? '+' : ''}${f.tf - f.tc}</td><td><b>${f.pts}</b></td></tr>`).join('')}
    </table></div>`;
  }).join('')}</div><p class="gris chico" style="margin-top:10px">Pasan los 2 primeros. Ganar = 3 puntos. Desempate: el partido entre ellos, después diferencia de tantos.</p>`;
}
// Llaves estilo cuadro de Mundial: foto, nombre y resultado de cada uno, líneas que unen los cruces y el campeón al final
function ladoC(t, id, r, estado) {
  const yo = id === T.YO, nom = yo ? E.apodo : id ? T.nombre(t, id) : null;
  return `<div class="lado-c ${estado} ${yo ? 'yo' : ''}">${nom ? (yo ? avYo('xs') : fotoDe(nom)) : '<span class="cara xs vacia"></span>'}
    <span class="n">${nom ? esc(nom) : 'A definir'}</span><span class="r">${r ?? ''}</span></div>`;
}
function cruce(t, p, extra = '') {
  const jug = p.ra !== null && p.ra !== undefined;
  const mio = p.a === T.YO || p.b === T.YO;
  const e = gana => (jug ? (gana ? 'gana' : 'pierde') : '');
  return `<div class="slot ${mio ? 'mio' : ''} ${extra}">${ladoC(t, p.a, jug ? p.ra : null, e(p.ra > p.rb))}${ladoC(t, p.b, jug ? p.rb : null, e(p.rb > p.ra))}</div>`;
}
function llaves(t) {
  if (!t.llaves.length) {
    const n = t.formato === 'grupos' ? t.cupo / 2 : t.cupo;
    return `<div class="aviso">Las llaves se arman ${t.formato === 'grupos' ? `cuando termina la fase de grupos (1º A vs 2º B, 1º B vs 2º A…). Arranca en <b>${T.RONDAS[n]}</b>` : 'cuando arranca el torneo'}.</div>`;
  }
  const cols = [...t.llaves];
  let n = cols[cols.length - 1].length;
  while (n > 1) { n /= 2; cols.push(Array.from({ length: n }, () => ({ a: null, b: null, ra: null, rb: null }))); }
  const fin = cols[cols.length - 1][0];
  const campeon = fin && fin.ra !== null ? (fin.ra > fin.rb ? fin.a : fin.b) : null;
  const nomC = campeon === T.YO ? E.apodo : campeon ? T.nombre(t, campeon) : null;
  const col = (r, i) => {
    const duos = r.length === 1 ? [r] : Array.from({ length: r.length / 2 }, (_, k) => [r[2 * k], r[2 * k + 1]]);
    return `<div class="ronda ${i < cols.length - 1 ? 'con-linea' : 'ultima'} ${i > 0 ? 'con-entrada' : ''}"><h4>${T.CORTO[r.length * 2]}</h4>
      <div class="cruces">${duos.map(d => `<div class="duo ${d.length === 1 ? 'solo' : ''}">${d.map(p => `<div class="par">${cruce(t, p)}</div>`).join('')}</div>`).join('')}</div></div>`;
  };
  return `<div class="cuadro">${cols.map(col).join('')}
    <div class="ronda campeon-col"><h4>Campeón</h4><div class="cruces"><div class="campeon-slot ${campeon ? 'listo' : ''}">
      <div class="copa-ic">🏆</div>${campeon ? `${campeon === T.YO ? avYo('m') : fotoDe(nomC, 'm')}<b>${esc(nomC)}</b>` : '<span class="gris chico">A definir</span>'}</div></div></div>
  </div>
  ${t.tercero_activo ? `<h4 class="tercer">Tercer puesto</h4><div style="max-width:240px">${cruce(t, t.tercero || { a: null, b: null, ra: null, rb: null }, 'tercero')}</div>` : ''}
  <p class="gris chico" style="margin-top:8px">Deslizá para ver todo el cuadro.</p>`;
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

// Ranking de campeones (pedido 16/12): quién ganó más copas hoy, esta semana, este mes y en total. Más el de experiencia.
const PERIODOS = { dia: ['Hoy', 'Copas ganadas hoy.'], semana: ['Semana', 'Copas ganadas desde el lunes. El top 3 cobra el lunes: 150, 80 y 40 monedas.'],
  mes: ['Mes', 'Copas ganadas este mes. El campeón del mes se lleva 500 monedas y el marco dorado.'], global: ['Global', 'Todas las copas desde que existe el sitio.'], xp: ['XP', 'Experiencia: ganar 20, perder 5, una copa 100, el Mundial 300.'] };
function desdePeriodo(k) {
  const d = new Date(); d.setHours(0, 0, 0, 0);
  if (k === 'dia') return +d;
  if (k === 'semana') { d.setDate(d.getDate() - ((d.getDay() + 6) % 7)); return +d; }
  if (k === 'mes') { d.setDate(1); return +d; }
  return 0;
}
function ranking(tab = 'semana') {
  if (!PERIODOS[tab]) tab = 'semana';
  const tabs = `<div class="tabs">${Object.entries(PERIODOS).map(([k, [n]]) => `<a class="${k === tab ? 'activo' : ''}" href="#/ranking/${k}">${n}</a>`).join('')}</div>`;
  let filas;
  if (tab === 'xp') {
    filas = [...E.ranking.map(r => ({ nombre: r.nombre, v: r.xp, yo: false })), { nombre: E.apodo, v: E.xp, yo: true }];
  } else {
    const desde = desdePeriodo(tab), cuenta = {};
    E.campeones.filter(c => c.f >= desde).forEach(c => { const x = cuenta[c.nombre] ||= { nombre: c.nombre, v: 0, premio: 0, yo: c.yo }; x.v++; x.premio += c.premio; });
    filas = Object.values(cuenta);
    if (!filas.some(f => f.yo)) filas.push({ nombre: E.apodo, v: 0, premio: 0, yo: true });
  }
  filas.sort((a, b) => b.v - a.v || (b.premio || 0) - (a.premio || 0));
  const top = filas.slice(0, 3), resto = filas.slice(3, 25), mia = filas.findIndex(f => f.yo);
  const unidad = v => tab === 'xp' ? `${fmt(v)} XP` : `${v} copa${v === 1 ? '' : 's'}`;
  const ultimos = tab === 'xp' ? '' : `<h2>Últimos campeones</h2><div class="lista">${E.campeones.slice(0, 8).map(c => `<div class="item">${c.yo ? avYo('xs') : fotoDe(c.nombre)}<span style="min-width:0"><b>${esc(c.nombre)}</b><br><span class="gris chico">${esc(c.copa)} · ${hace(c.f)}</span></span><span class="der">${mon(c.premio)}</span></div>`).join('')}</div>`;
  app.innerHTML = `<h1>Ranking</h1><p class="sub">${PERIODOS[tab][1]}</p>${tabs}
  ${top.length && top[0].v ? `<div class="podio3">${[1, 0, 2].map(i => top[i] ? `<div class="p${i + 1} ${top[i].yo ? 'yo' : ''}">${top[i].yo ? avYo(i ? 'm' : 'g') : fotoDe(top[i].nombre, i ? 'm' : 'g')}<b class="elipsis">${esc(top[i].nombre)}</b><span class="gris chico">${unidad(top[i].v)}</span><div class="escalon">${i + 1}</div></div>` : '<div></div>').join('')}</div>`
    : `<div class="aviso" style="margin-top:12px">Todavía nadie ganó una copa en este período. ¡Puede ser la tuya!</div>`}
  <div class="podio-lista">${resto.map((f, k) => `<div class="fila-rk ${f.yo ? 'yo' : ''}"><span class="pos">${k + 4}</span>${f.yo ? avYo('xs') : fotoDe(f.nombre)}<span class="n">${esc(f.nombre)}</span><span class="v">${unidad(f.v)}</span></div>`).join('')}
    ${mia >= 25 ? `<div class="fila-rk yo"><span class="pos">${mia + 1}</span>${avYo('xs')}<span class="n">${esc(E.apodo)}</span><span class="v">${unidad(filas[mia].v)}</span></div>` : ''}</div>
  ${ultimos}${pie()}`;
}
const hace = f => { const m = Math.floor((Date.now() - f) / 6e4); return m < 60 ? `hace ${Math.max(1, m)} min` : m < 1440 ? `hace ${Math.floor(m / 60)} h` : `hace ${Math.floor(m / 1440)} d`; };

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
  if (id === 'vip') { E.vip = Math.max(Date.now(), E.vip) + VIP.dias * DIA; E.vipSub = { activa: true, desde: Date.now(), proximo: E.vip }; }
  acreditar(n, id === 'vip' ? 'Suscripción VIP' : id === 'arranque' ? 'Pack de arranque' : `Pack ${fmt(n)} monedas`);
  relator('r_monedas', true);
  Sonido.efecto('victoria', { vol: .4 });
}
function comprar(id) {
  const n = monedasDe(id), p = precioDe(id);
  const que = id === 'vip' ? `Suscripción VIP: ${VIP.entrada} monedas ahora + ${VIP.diario} por día + bono doble. Se renueva sola cada mes; la cancelás cuando quieras.` : `${fmt(n)} monedas${id === 'arranque' ? ' + avatar ' + ARRANQUE.avatar : ''}`;
  const m = modal(`<h2>${id === 'vip' ? 'Suscribirme a VIP' : 'Confirmar compra'}</h2><p style="font-size:15px">${que}</p><div class="grande">${pesos(p)}${id === 'vip' ? '<small class="gris" style="font-size:16px"> /mes</small>' : ''}</div>
    <button class="btn amarillo ancho" id="ok">Pagar con Mercado Pago</button><button class="btn fantasma ancho" data-cerrar>Cancelar</button>
    <p class="gris chico">${PAGOS.activo() ? 'Te llevamos a Mercado Pago: tarjeta, dinero en cuenta o efectivo.' : 'Prototipo: el pago es simulado, no se cobra nada.'}</p>`);
  $('#ok', m).onclick = async () => {
    if (PAGOS.activo()) {
      $('#ok', m).disabled = true; $('#ok', m).textContent = 'Abriendo Mercado Pago…';
      try { await (id === 'vip' ? PAGOS.suscribir(E.apodo) : PAGOS.pagar(id, E.apodo)); } catch (e) { toast(e.message); m.remove(); }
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
  const pila = i => MON.repeat(Math.min(i + 2, 6));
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
  <h2>VIP mensual</h2>
  <div class="vip"><div class="fila" style="justify-content:space-between;flex-wrap:wrap"><b style="font-size:18px">👑 Suscripción VIP</b><span class="chip violeta">${esVip() ? (E.vipSub?.activa ? 'Se renueva el ' + new Date(E.vipSub.proximo).toLocaleDateString('es-AR') : 'Activo hasta ' + new Date(E.vip).toLocaleDateString('es-AR')) : pesos(VIP.p) + ' por mes'}</span></div>
    <ul><li>${VIP.entrada} monedas cada mes, apenas se cobra</li><li>${VIP.diario} monedas extra cada día que entrás</li><li>Bono diario doble y sin tope de ${TOPE_BONO}</li><li>Marco dorado en tu foto y en las llaves</li></ul>
    <div class="gris chico">Son hasta ${fmt(VIP.entrada + VIP.diario * VIP.dias)} monedas por mes. Se cobra sola cada mes con Mercado Pago y la cancelás cuando quieras, sin llamar a nadie.</div>
    ${E.vipSub?.activa ? '<button class="btn fantasma" id="cancelarVip">Cancelar suscripción</button>' : `<button class="btn blanco" data-comprar="vip">Suscribirme · ${pesos(VIP.p)}/mes</button>`}</div>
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
  $('#cancelarVip')?.addEventListener('click', () => {
    const m = modal(`<h2>¿Cancelar VIP?</h2><p class="gris">No se te cobra más. Seguís siendo VIP hasta el ${new Date(E.vip).toLocaleDateString('es-AR')}.</p>
      <button class="btn amarillo ancho" data-cerrar>Seguir con VIP</button><button class="btn fantasma ancho" id="siC">Cancelar</button>`);
    $('#siC', m).onclick = () => { E.vipSub.activa = false; guardar(); m.remove(); toast('Suscripción cancelada'); tienda(); };
  });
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
    <div class="card"><span class="gris chico">Ganados online</span><b>${E.pg}/${E.pj}</b></div>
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
    <label>Tu voz al cantar <select id="miVoz">${Object.entries(VOCES_JUGADOR).map(([k, v]) => `<option value="${k}" ${c.miVoz === k ? 'selected' : ''}>${v}</option>`).join('')}</select></label>
    <label>Silenciar todo <input type="checkbox" id="mudo" ${c.mudo ? 'checked' : ''} style="width:22px;height:22px;accent-color:var(--amarillo)"></label>
  </div>
  ${E.expulsiones || E.abandParejas ? `<p class="gris chico" style="margin-top:10px">Expulsiones por demora: ${E.expulsiones} · Abandonos en pareja: ${E.abandParejas}</p>` : ''}
  <h2>Tus copas</h2><div class="lista">${mios.length ? mios.map(t => `<a class="item" href="#/torneo/${t.id}">${esc(t.nombre)}<span class="der">${t.fase === 'fin' ? (typeof t.puesto === 'number' ? t.puesto + 'º' : 'Afuera') : T.etapaActual(t)}</span></a>`).join('') : '<div class="item gris">Todavía no jugaste ninguna.</div>'}</div>
  <div class="botonera" style="margin-top:22px"><a class="btn" href="#/ranking">Ver ranking</a><button class="btn fantasma" id="reset">Reiniciar prototipo</button></div>${pie()}`;
  app.querySelectorAll('[data-s]').forEach(r => r.oninput = () => Sonido.set(r.dataset.s, +r.value));
  $('#miVoz').onchange = e => { Sonido.set('miVoz', e.target.value); if (e.target.value !== 'no') Sonido.voz(e.target.value, 'truco'); };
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
  Voces generadas con ElevenLabs. Música original de Proyecto Truco, tocada con los instrumentos de MuseScore General (MIT). Las monedas no se pueden cambiar por plata.</p>`;
}

// ===== Mesa de juego =====
// Modos: 'online' (gente, con reloj), 'desafio' (online con apuesta), 'copa' (partido de una copa, con reloj) y
// 'bot' (práctica, sin reloj, no cuenta). En el prototipo del otro lado juega la máquina haciéndose pasar por una persona.
let P = null, timer = null, ctx = null, envAbierto = false, manoAnimada = null;
const vistas = new Set();
const conReloj = () => ctx && ctx.modo !== 'bot';
function pararMesa() { clearTimeout(timer); timer = null; pararReloj(); clearTimeout(buscando); P = null; const a = $('#acc'); if (a) a.innerHTML = ''; }

let buscando = null;
function mesa(arg, sub) {
  const partes = location.hash.replace(/^#\/?/, '').split('/');
  const cfg = { hash: location.hash, apuesta: 0 };
  if (arg === 'bot') {
    Object.assign(cfg, { modo: 'bot', rivalKey: PERSONAJES[sub] ? sub : 'tano', meta: +partes[3] === 30 ? 30 : 15, etapa: 'Práctica', volver: '#/practica' });
    cfg.rival = PERSONAJES[cfg.rivalKey].nombre;
    return arrancarMesa(cfg);
  }
  if (arg === 'online' || arg === 'desafio') {
    const ap = arg === 'desafio' ? (APUESTAS.includes(+sub) ? +sub : 10) : 0;
    const meta = arg === 'desafio' ? (+partes[3] === 30 ? 30 : 15) : (+sub === 30 ? 30 : 15);
    if (ap && bloqueadoCopas()) { location.hash = '#/desafio'; return; }
    if (ap && E.monedas < ap) { location.hash = '#/desafio'; setTimeout(() => faltan(ap - E.monedas), 50); return; }
    const rival = T.bots(1)[0].nombre;
    Object.assign(cfg, { modo: arg, meta, apuesta: ap, rival, rivalKey: personajeDe(rival), volver: ap ? '#/desafio' : '#/online',
      etapa: ap ? `Desafío por ${ap}` : meta === 30 ? 'Clásico a 30' : 'Rápido a 15' });
    return buscarRival(cfg);
  }
  const t = torneo(arg);
  if (!t) return lista();
  const m = T.miPartido(t);
  if (!m) { location.hash = `#/torneo/${t.id}`; return; }
  const rival = T.nombre(t, T.rivalDe(t, m.p));
  arrancarMesa(Object.assign(cfg, { modo: 'copa', t, rival, rivalKey: personajeDe(rival), meta: t.meta, etapa: `${t.nombre} · ${m.etapa}`, volver: '#/torneo/' + t.id }));
}

// Buscando rival: radar con tu foto, a los pocos segundos aparece alguien de nivel parecido
function buscarRival(cfg) {
  document.body.classList.add('en-mesa');
  app.innerHTML = '<div class="mesa-pag"></div>';
  let s = 0;
  const m = modal(`<div class="radar">${avYo('g')}<i></i><i></i><i></i></div><h2>Buscando rival…</h2>
    <p class="gris" id="seg">0:00 · ${esc(cfg.etapa)}</p>${cfg.apuesta ? `<p class="chico">Pozo: ${mon(premioDesafio(cfg.apuesta))}</p>` : ''}
    <button class="btn fantasma ancho" id="cancelar">Cancelar</button>`, null, true);
  const tic = setInterval(() => { s++; const e = $('#seg', m); if (e) e.textContent = `0:${String(s).padStart(2, '0')} · ${cfg.etapa}`; else clearInterval(tic); }, 1000);
  $('#cancelar', m).onclick = () => { clearInterval(tic); clearTimeout(buscando); m.remove(); location.hash = cfg.volver; };
  Sonido.musica('lobby');
  buscando = setTimeout(() => {
    clearInterval(tic);
    const nv = Math.max(1, nivel().n + Math.round(Math.random() * 2 - 1));
    $('div', m).innerHTML = `<h2>¡Rival encontrado!</h2><div class="vs-enc">${avYo('g')}<span class="vs-x">VS</span>${fotoDe(cfg.rival, 'g')}</div>
      <p><b>${esc(E.apodo)}</b> contra <b>${esc(cfg.rival)}</b></p><p class="gris chico">Nivel ${nv} · ${cfg.etapa}${cfg.apuesta ? ` · apuestan ${cfg.apuesta} cada uno` : ''}</p>`;
    Sonido.efecto('canto', { vol: .6 });
    buscando = setTimeout(() => {
      m.remove();
      if (cfg.apuesta && !cobrar(cfg.apuesta, `Desafío contra ${cfg.rival}`)) { location.hash = '#/desafio'; return; }
      arrancarMesa(cfg);
    }, 1800);
  }, 2200 + Math.random() * 2600);
}

function anotador(n, meta) {
  // los tantos en la mesa como en el anotador de papel: cuadraditos de 5 con la diagonal (a 30: malas y buenas)
  const grupos = meta / 5, out = [];
  for (let g = 0; g < grupos; g++) {
    const v = Math.max(0, Math.min(5, n - g * 5));
    out.push(`<svg class="cuadrito ${meta === 30 && g === 3 ? 'buenas' : ''}" viewBox="0 0 20 20"><rect x="3" y="3" width="14" height="14" rx="1"/>${v >= 1 ? '<path d="M3 3v14"/>' : ''}${v >= 2 ? '<path d="M3 3h14"/>' : ''}${v >= 3 ? '<path d="M17 3v14"/>' : ''}${v >= 4 ? '<path d="M3 17h14"/>' : ''}${v >= 5 ? '<path d="M3 17 17 3"/>' : ''}</svg>`);
  }
  return out.join('');
}

function arrancarMesa(cfg) {
  const pj = PERSONAJES[cfg.rivalKey];
  const decisivo = cfg.t && /Final|Semi|Tercer/.test(cfg.etapa);
  ctx = { ...cfg, pj, voz: pj.voz, demoras: 0 };
  P = new Truco.Partida({ meta: cfg.meta, nombres: [E.apodo, cfg.rival] });
  P.on(ev => alEvento(ev));
  envAbierto = false;
  document.body.classList.add('en-mesa');
  Sonido.musica(decisivo ? 'final' : 'mesa');
  const on = conReloj();
  const caraRival = ctx.modo === 'bot' ? cara(cfg.rivalKey, true) : fotoDe(cfg.rival, 'm');
  app.innerHTML = `<div class="mesa-pag ${on ? 'es-online' : 'es-practica'}">
    <div class="mesa-top"><a class="icono" href="${cfg.volver}" aria-label="Salir">‹</a>
      <span class="modo-chip ${on ? 'on' : 'off'}">${on ? '<span class="punto"></span>EN VIVO' : '🤖 PRÁCTICA'}</span>
      <span class="etapa">${esc(cfg.etapa)} · a ${cfg.meta}</span>
      ${cfg.apuesta ? `<span class="pozo-mesa">${mon(premioDesafio(cfg.apuesta))}</span>` : ''}
      <button class="icono" id="mesaSonido" aria-label="Sonido"><svg><use href="#i-${Sonido.cfg.mudo ? 'mudo' : 'sonido'}"/></svg></button></div>
    <div class="paño" id="paño">
      <div class="jugador arriba">${caraRival}<div class="info"><b class="elipsis">${esc(cfg.rival)}${ctx.modo === 'bot' ? ' <span class="chip">BOT</span>' : ''}</b><span class="tanto" id="tanto1"></span></div>
        <div class="marca"><small>PUNTOS</small><span class="pts" id="p1">0</span><span class="anotador" id="a1"></span></div><div class="reloj-j" id="reloj1"><i></i></div></div>
      <div class="mano rival" id="manoRival"></div>
      <div class="centro" id="centro"></div>
      <div class="mano mia" id="manoMia"></div>
      <div class="jugador abajo">${avYo('m')}<div class="info"><b class="elipsis">${esc(E.apodo)}</b><span class="tanto" id="tanto0"></span></div>
        <div class="marca"><small>PUNTOS</small><span class="pts" id="p0">0</span><span class="anotador" id="a0"></span></div><div class="reloj-j" id="reloj0"><i></i></div></div>
    </div>
    <div class="estado" id="estado"></div>
    <div class="acciones" id="acc"></div>
    <details class="registro"><summary>Lo que pasó</summary><div id="log"></div></details>
  </div>`;
  $('#mesaSonido').onclick = () => {
    const c = Sonido.cfg;
    const m = modal(`<h2>Sonido</h2><div class="lista ajustes" style="text-align:left">
      <label>Música <input type="range" min="0" max="1" step="0.05" value="${c.musica}" data-s="musica"></label>
      <label>Efectos <input type="range" min="0" max="1" step="0.05" value="${c.efectos}" data-s="efectos"></label>
      <label>Voces <input type="range" min="0" max="1" step="0.05" value="${c.voces}" data-s="voces"></label>
      <label>Silenciar todo <input type="checkbox" id="mudoM" ${c.mudo ? 'checked' : ''} style="width:22px;height:22px;accent-color:var(--amarillo)"></label></div>
      <button class="btn amarillo ancho" data-cerrar>Listo</button>`);
    m.querySelectorAll('[data-s]').forEach(r => r.oninput = () => Sonido.set(r.dataset.s, +r.value));
    $('#mudoM', m).onchange = e => { Sonido.set('mudo', e.target.checked); $('#mesaSonido').innerHTML = `<svg><use href="#i-${e.target.checked ? 'mudo' : 'sonido'}"/></svg>`; };
  };
  repartirSonido();
  render();
}
function repartirSonido() {
  Sonido.efecto('mezclar', { vol: .8 });
  for (let i = 0; i < 6; i++) Sonido.efecto('tirar', { vol: .4, demora: 1.1 + i * 0.12, vel: 1.2 });
}

// ===== Reloj (solo online) =====
let relojK = null, relojFin = 0, relojInt = null, relojTic = 0;
function pararReloj() { clearInterval(relojInt); relojInt = null; relojK = null; pintarReloj(null, 0); }
function pintarReloj(q, rest) {
  [0, 1].forEach(j => {
    const el = $('#reloj' + j); if (!el) return;
    el.classList.toggle('activo', j === q);
    el.classList.toggle('apurado', j === q && rest < 6000);
    el.firstElementChild.style.width = j === q ? Math.max(0, rest / (RELOJ * 10)) + '%' : '0%';
  });
}
function arrancarReloj() {
  if (!P || !conReloj() || P.fin || P.manoTerminada) return pararReloj();
  const q = P.quienActua(), k = `${P.log.length}-${q}-${P.mesa[0].length}${P.mesa[1].length}`;
  if (k === relojK) return;
  relojK = k; relojFin = Date.now() + RELOJ * 1000; clearInterval(relojInt);
  pintarReloj(q, RELOJ * 1000);
  relojInt = setInterval(() => {
    const rest = relojFin - Date.now();
    pintarReloj(q, rest);
    if (q === 0 && rest < 5000 && Math.ceil(rest / 1000) !== relojTic) { relojTic = Math.ceil(rest / 1000); Sonido.efecto('clic', { vol: .35, vel: 1.6 }); }
    if (rest <= 0) { clearInterval(relojInt); relojInt = null; if (q === 0) demora(); }
  }, 200);
}
// Se te acabó el tiempo: juega la máquina por vos lo más conservador. Dos seguidas en el mismo partido = expulsado.
function demora() {
  if (!P || P.fin || P.quienActua() !== 0) return;
  ctx.demoras++;
  if (ctx.demoras >= DEMORAS_EXPULSION) {
    E.expulsiones++; guardar();
    terminarOnline(1, 'expulsado');
    modal(`<div style="font-size:44px">⏱️</div><h2>Te expulsaron por demora</h2>
      <p class="gris">Se te acabó el tiempo ${DEMORAS_EXPULSION} veces seguidas. Perdiste el partido y te cuenta como abandono.</p>
      <a class="btn amarillo ancho" data-cerrar href="${ctx.volver}">Entendido</a>`, null, true);
    return;
  }
  toast(`⏱️ Se te acabó el tiempo (${ctx.demoras}/${DEMORAS_EXPULSION}). Otra seguida y quedás afuera.`);
  const op = P.opciones(0);
  for (const k of ['tanto', 'mejores', 'buenas', 'noquiero']) if (op.includes(k)) return P.accion(0, k);
  if (op.includes('jugar')) {
    const i = P.cartas[0].reduce((b, c, k, l) => (Truco.jerarquia(c) < Truco.jerarquia(l[b]) ? k : b), 0);
    return P.accion(0, 'jugar', i);
  }
  if (op.includes('mazo')) P.accion(0, 'mazo');
}
// Partido que se corta sin terminar: abandono o expulsión. Cuenta como perdido.
function terminarOnline(g, motivo) {
  if (!P || !ctx) return;
  const pts = [...P.pts];
  E.pj++; E.abandonos++;
  if (ctx.t) T.cargarMio(ctx.t, pts[0], ctx.t.meta);
  if (ctx.modo === 'desafio') { E.desafios.p++; E.desafios.neto -= ctx.apuesta; }
  E.historial.unshift({ f: Date.now(), n: 0, motivo: `${motivo === 'expulsado' ? 'Expulsado por demora' : 'Abandono'} contra ${ctx.rival}` });
  guardar();
  pararMesa();
}

function globo(j, txt) {
  const paño = $('#paño'); if (!paño) return;
  paño.querySelectorAll('.globo.' + (j ? 'arriba' : 'abajo')).forEach(g => g.remove());
  const g = document.createElement('div'); g.className = 'globo ' + (j ? 'arriba' : 'abajo'); g.textContent = txt;
  paño.append(g); setTimeout(() => g.remove(), 1700);
}
// Voces formales: solo el canto, sin "papá" ni chicanas (pedido 16/12)
const CANTO_VOZ = { 'ENVIDO!': 'envido', 'REAL ENVIDO!': 'real', 'FALTA ENVIDO!': 'falta', 'TRUCO!': 'truco', 'RETRUCO!': 'retruco',
  'VALE CUATRO!': 'vale4', QUIERO: 'quiero', 'NO QUIERO': 'noquiero', 'ME VOY AL MAZO': 'mazo' };
const vozDe = j => (j === 1 ? ctx.voz : Sonido.cfg.miVoz === 'no' ? null : Sonido.cfg.miVoz);
const TEXTO_CANTO = { 'ENVIDO!': 'Envido', 'REAL ENVIDO!': 'Real envido', 'FALTA ENVIDO!': 'Falta envido', 'TRUCO!': 'Truco', 'RETRUCO!': 'Quiero retruco',
  'VALE CUATRO!': 'Quiero vale cuatro', QUIERO: 'Quiero', 'NO QUIERO': 'No quiero', 'ME VOY AL MAZO': 'Me voy al mazo' };

// El que ganó el envido muestra sus cartas EN LA MESA, donde tiene su mano (como se hace de verdad), dadas vuelta con un giro
function mostrarTantos(mu) {
  const zona = $(mu && mu.j ? '#manoRival' : '#manoMia'); if (!zona || !mu) return;
  zona.classList.add('mostrando');
  zona.innerHTML = mu.cartas.map((c, i) => `<img class="carta gira" style="animation-delay:${i * .12}s" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`).join('')
    + `<span class="cartel-tanto">${mu.tanto} DE ENVIDO</span>`;
}

function alEvento(ev) {
  if (!P) return;
  if (ev.tipo === 'canto') {
    globo(ev.j, TEXTO_CANTO[ev.txt] || ev.txt);
    if (CANTO_VOZ[ev.txt]) Sonido.voz(vozDe(ev.j), CANTO_VOZ[ev.txt]);
    if (/TRUCO|VALE/.test(ev.txt)) Sonido.efecto('canto', { vol: .7 });
  }
  if (ev.tipo === 'jugada') Sonido.efecto(Truco.jerarquia(ev.c) >= 12 ? 'tirar_fuerte' : 'tirar', { vol: .85 });
  if (ev.tipo === 'baza' && ev.gana !== 'p') setTimeout(() => Sonido.efecto(ev.gana === 0 ? 'gana_baza' : 'pierde_baza', { vol: .3 }), 250);
  if (ev.tipo === 'tanto') {
    // cada uno canta sus tantos con su botón: "27", "30 son mejores" o "son buenas" (nunca los que perdió)
    const tx = ev.dice === 'n' ? `Tengo ${ev.n}` : ev.dice === 'm' ? `${ev.n} son mejores` : 'Son buenas';
    Sonido.voz(vozDe(ev.j), ev.dice === 'buenas' ? 'buenas' : (ev.dice === 'n' ? 't' : 'm') + ev.n, { espera: 8000 });
    globo(ev.j, tx);
    const e = $('#tanto' + ev.j); if (e) e.textContent = ev.dice === 'n' ? `${ev.n} de envido` : tx;
  }
  if (ev.tipo === 'envido') setTimeout(() => { $('#estado') && ($('#estado').textContent = `Envido para ${ev.gana ? ctx.rival : 'vos'} · +${ev.q}`); }, 20);
  if (ev.tipo === 'finmano') {
    render();
    pararReloj();
    $('#estado').textContent = `${ev.gana ? ctx.rival : 'Vos'} +${ev.p}`;
    const pe = $('#p' + ev.gana); if (pe) { pe.classList.remove('sube'); void pe.offsetWidth; pe.classList.add('sube'); }
    Sonido.efecto('punto', { vol: .5 });
    if (ev.muestra) setTimeout(() => mostrarTantos(ev.muestra), 500);
    if (ev.gana === 0 && P.truco.nivel >= 1 && P.bazas.length && ctx.modo !== 'bot') avanceMision('truco');
    const yo = P, desde = Date.now(), minimo = ev.muestra ? 3600 : 2400; // que se vean las cartas de la última baza
    const espera = () => setTimeout(() => {
      if (P !== yo || P.fin) return;
      if (Sonido.hablando() || Date.now() - desde < minimo) return espera();
      envAbierto = false;
      ['#tanto0', '#tanto1'].forEach(s => { const e = $(s); if (e) e.textContent = ''; });
      P.siguiente(); repartirSonido();
    }, 400);
    espera();
    return;
  }
  if (ev.tipo === 'fin') { pararReloj(); setTimeout(() => finPartido(ev.gana), 1400); }
  render();
}

const ETIQ = { envido: 'Envido', real: 'Real envido', falta: 'Falta envido', quiero: 'Quiero', noquiero: 'No quiero', mazo: 'Al mazo' };
function render() {
  if (!P || !$('#paño')) return;
  [0, 1].forEach(j => { $('#p' + j).textContent = P.pts[j]; $('#a' + j).innerHTML = anotador(P.pts[j], P.meta); });
  const reparte = manoAnimada !== P.inicial; manoAnimada = P.inicial;
  const anim = i => (reparte ? ` reparte" style="animation-delay:${.15 + i * .1}s` : '');
  ['#manoRival', '#manoMia'].forEach(s => $(s).classList.remove('mostrando'));
  $('#manoRival').innerHTML = P.cartas[1].map((_, i) => `<img class="carta${anim(i * 2)}" src="${DORSO}" alt="">`).join('');
  const puede = P.opciones(0).includes('jugar');
  const mm = $('#manoMia');
  mm.classList.toggle('puede', puede);
  mm.innerHTML = P.cartas[0].map((c, i) => `<img class="carta${anim(i * 2 + 1)}" data-i="${i}" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`).join('');
  mm.querySelectorAll('.carta').forEach(im => im.onclick = () => { if (P.opciones(0).includes('jugar')) { ctx.demoras = 0; P.accion(0, 'jugar', +im.dataset.i); } });
  if (!P.mesa[0].length && !P.mesa[1].length) vistas.clear();
  $('#centro').innerHTML = [0, 1, 2].map(k => {
    const a = P.mesa[1][k], b = P.mesa[0][k], r = P.bazas[k];
    const im = (c, gano, de) => c ? `<img class="carta ${vistas.has(c.id) ? '' : 'tirada ' + de} ${gano ? 'gano' : ''}" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">` : '<div class="vacia"></div>';
    return `<div class="baza">${im(a, r === 1, 'de-arriba')}<div class="res">${r === undefined ? '' : r === 'p' ? 'parda' : r === 0 ? 'tuya' : 'suya'}</div>${im(b, r === 0, 'de-abajo')}</div>`;
  }).join('');
  [...P.mesa[0], ...P.mesa[1]].forEach(c => vistas.add(c.id));

  // Botones en tres columnas fijas: Quiero a la izquierda, cantos (envido, truco, retruco, vale cuatro) en el medio,
  // No quiero / Al mazo SIEMPRE a la derecha de todo.
  const op = P.opciones(0);
  const nivelSig = (P.truco.pend ? P.truco.pend.nivel : P.truco.nivel) + 1;
  const NT = ['', 'Truco', 'Retruco', 'Vale cuatro'];
  const b = (o, txt, cls) => `<button class="btn ${cls}" data-o="${o}">${txt}</button>`;
  const env = op.filter(o => ['envido', 'real', 'falta'].includes(o));
  const medio = [];
  // las opciones de envido desplegadas van en su propia fila arriba, así nunca se pisan con Quiero / No quiero
  const filaEnv = env.length && (P.env.pend || P.truco.pend || envAbierto) ? `<div class="fila-env">${env.map(o => b(o, ETIQ[o], 'canto')).join('')}</div>` : '';
  if (env.length && !filaEnv) medio.push(`<button class="btn canto" id="abrirEnv">${P.truco.pend ? 'Envido primero ▾' : 'Envido ▾'}</button>`);
  if (op.includes('truco') || op.includes('subir')) medio.push(b(op.includes('subir') ? 'subir' : 'truco', NT[nivelSig], 'amarillo'));
  if (op.includes('tanto')) medio.push(b('tanto', `Tengo ${P.envidoTengo[0]}`, 'amarillo'));
  const izq = op.includes('quiero') ? b('quiero', 'Quiero', 'verde') : op.includes('mejores') ? b('mejores', `${P.envidoTengo[0]} son mejores`, 'verde') : '';
  const soloBuenas = op.length === 1 && op[0] === 'buenas'; // perdiste el envido: se dice solo, sin botón
  const der = op.includes('noquiero') ? b('noquiero', 'No quiero', 'rojo') : op.includes('buenas') && !soloBuenas ? b('buenas', 'Son buenas', 'canto') : op.includes('mazo') ? b('mazo', 'Al mazo', 'fantasma-b') : '';
  $('#acc').innerHTML = filaEnv + (izq || medio.length || der ? `<div class="g izq">${izq}</div><div class="g medio">${medio.join('')}</div><div class="g der">${der}</div>` : '');
  $('#acc').querySelectorAll('[data-o]').forEach(x => x.onclick = () => { envAbierto = false; ctx.demoras = 0; P.accion(0, x.dataset.o); });
  $('#abrirEnv')?.addEventListener('click', () => { envAbierto = true; render(); });
  // si perdiste el envido no hay nada que elegir: se dice "son buenas" solo
  if (op.length === 1 && op[0] === 'buenas') { const yo = P; setTimeout(() => { if (P === yo && P.opciones(0).join() === 'buenas') P.accion(0, 'buenas'); }, 900); }

  const est = $('#estado');
  if (!P.manoTerminada && !P.fin) {
    const quien = P.quienActua();
    if (P.env.canto && quien === 0) est.textContent = P.env.canto.fase === 'mano' ? `Quisieron. Cantá tus tantos: tenés ${P.envidoTengo[0]}` : `${ctx.rival} dijo ${P.envidoTengo[1]} · vos tenés ${P.envidoTengo[0]}`;
    else if (P.env.pend && quien === 0) est.textContent = `Te cantaron ${P.env.pend.cadena.map(x => ETIQ[x].toLowerCase()).join(' + ')} · tenés ${P.envidoTengo[0]}`;
    else if (P.truco.pend && quien === 0) est.textContent = `Te cantaron ${NT[P.truco.pend.nivel].toLowerCase()}`;
    else if (quien === 0) est.textContent = `Te toca${P.truco.nivel ? ` · en juego: ${NT[P.truco.nivel].toLowerCase()}` : !P.env.hecho ? ` · tenés ${P.envidoTengo[0]} de envido` : ''}`;
    else if (!est.textContent.startsWith('Envido')) est.textContent = `${ctx.modo === 'bot' ? 'Piensa' : 'Juega'} ${ctx.rival}…`;
  }
  $('#log').innerHTML = P.log.slice(0, 40).map(esc).join('<br>');
  arrancarReloj();
  turnoBot();
}
function turnoBot() {
  if (!P || P.fin || P.manoTerminada || P.quienActua() !== 1 || timer) return;
  const yo = P;
  // online el rival "piensa" como una persona (1 a 4 s); en práctica, rápido
  const pausa = ctx.modo === 'bot' ? 900 + Math.random() * 500 : 1200 + Math.random() * 3200;
  timer = setTimeout(() => {
    timer = null;
    if (P !== yo || P.fin || P.manoTerminada || P.quienActua() !== 1) return;
    if (Sonido.hablando()) return turnoBot();
    const d = Truco.bot(P, 1, 1, ctx.pj.pers);
    if (d) P.accion(1, d.tipo, d.arg);
  }, pausa);
}

function finPartido(g) {
  if (!P || !ctx) return;
  const pts = [...P.pts], c = ctx, gane = g === 0;
  let extra = '';
  if (c.modo === 'bot') { E.practica.pj++; if (gane) E.practica.pg++; extra = 'Práctica: no suma al ranking'; }
  else {
    E.pj++; if (gane) E.pg++;
    sumarXP(gane ? XP.gana : XP.pierde);
    avanceMision('jugar'); if (gane) avanceMision('ganar');
    extra = `+${gane ? XP.gana : XP.pierde} XP`;
    if (c.t) T.cargarMio(c.t, pts[0], pts[1]);
    if (c.modo === 'desafio') {
      const pr = premioDesafio(c.apuesta);
      if (gane) { E.desafios.g++; E.desafios.neto += pr - c.apuesta; setTimeout(() => acreditar(pr, `Desafío ganado a ${c.rival}`), 700); extra += ` · ganaste ${fmt(pr)} monedas`; }
      else { E.desafios.p++; E.desafios.neto -= c.apuesta; extra += ` · perdiste ${fmt(c.apuesta)} monedas`; }
    }
  }
  guardar();
  P = null; pararReloj();
  if (gane) { Sonido.efecto('victoria'); Sonido.efecto('aplausos', { demora: .6, vol: .7 }); }
  else Sonido.efecto('derrota', { vol: .8 });
  const rivalCara = c.modo === 'bot' ? cara(c.rivalKey) : fotoDe(c.rival, 'g');
  const botones = c.t ? `<button class="btn amarillo ancho" data-cerrar id="volver">Volver a la copa</button>`
    : c.modo === 'bot' ? `<button class="btn amarillo ancho" data-cerrar id="otra">Revancha</button><a class="btn fantasma ancho" data-cerrar href="#/practica">Otra máquina</a>`
    : c.modo === 'desafio' ? `<a class="btn amarillo ancho" data-cerrar href="#/desafio">Otro desafío</a><a class="btn fantasma ancho" data-cerrar href="#/online">Volver</a>`
    : `<button class="btn amarillo ancho" data-cerrar id="otraOn">Buscar otro rival</button><a class="btn fantasma ancho" data-cerrar href="#/online">Volver</a>`;
  const d = modal(`<div class="res-cab ${gane ? 'gane' : ''}"><div class="jug-r">${avYo('g')}<small>${esc(E.apodo)}</small></div>
      <div class="marc-g">${pts[0]}<span>–</span>${pts[1]}</div><div class="jug-r">${rivalCara}<small class="elipsis">${esc(c.rival)}</small></div></div>
    <h2>${gane ? '¡Ganaste!' : `Ganó ${esc(c.rival)}`}</h2><p class="gris chico">${extra}</p>
    ${gane && c.modo !== 'bot' ? `<a class="btn verde ancho" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(`Le gané ${pts[0]} a ${pts[1]} a ${c.rival} en Proyecto Truco 🃏 ¿Te animás?`)}">Compartir por WhatsApp</a>` : ''}
    ${botones}`, null, true);
  d.querySelector('#otra')?.addEventListener('click', () => arrancarMesa({ ...c }));
  d.querySelector('#otraOn')?.addEventListener('click', () => mesa('online', String(c.meta)));
  d.querySelector('#volver')?.addEventListener('click', () => { location.hash = `#/torneo/${c.t.id}`; setTimeout(() => seguir(c.t), 0); });
}

// ===== Arranque =====
const vuelta = PAGOS.vuelta();
ir();
if (vuelta) {
  if (['approved', 'authorized'].includes(vuelta.estado) && vuelta.item && !E.pagos.includes(vuelta.pago)) { E.pagos.push(vuelta.pago); entregar(vuelta.item); toast('¡Pago aprobado! Monedas acreditadas'); ir(); }
  else if (vuelta.estado && vuelta.estado !== 'approved') toast(vuelta.estado === 'pending' || vuelta.estado === 'in_process' ? 'El pago está pendiente: te acreditamos cuando se apruebe' : 'El pago no se completó');
} else if (E.nuevo) {
  E.nuevo = false; guardar();
  const m = modal(`<img src="img/logo.webp" alt="Proyecto Truco" style="width:190px;margin:0 auto">
    <h2>¡Bienvenido!</h2><p class="gris">Te regalamos ${mon(BIENVENIDA)} para tu primera copa. Jugar online es gratis.</p>
    <p class="gris chico">🔊 Tiene música de acordeón y voces. Las ajustás desde tu perfil o el parlante de la mesa.</p>
    <button class="btn amarillo ancho" data-cerrar id="dale">¡Dale!</button>`);
  $('#dale', m).addEventListener('click', () => setTimeout(() => { relator('r_bienvenida', true); bonoDiario(); }, 300));
} else if (E.vipSub?.activa && Date.now() > E.vipSub.proximo) {
  // renovación mensual (en el sitio real la cobra Mercado Pago y avisa por webhook; acá se simula)
  E.vip = E.vipSub.proximo + VIP.dias * DIA; E.vipSub.proximo = E.vip; guardar();
  setTimeout(() => { acreditar(VIP.entrada, 'VIP: renovación del mes'); toast(`👑 Se renovó tu VIP: +${VIP.entrada} monedas`); }, 600);
} else if (esVip() && E.vipDia !== hoy()) {
  E.vipDia = hoy(); guardar(); setTimeout(() => { acreditar(VIP.diario, 'VIP: monedas del día'); toast(`👑 VIP: +${VIP.diario} monedas de hoy`); if (puedeBono()) setTimeout(() => bonoDiario(), 1500); }, 600);
} else if (puedeBono()) setTimeout(() => bonoDiario(), 600);
