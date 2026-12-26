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
  const rk = window.MODO_IA ? [] : T.bots(40).map(b => ({ nombre: b.nombre, xp: Math.floor(200 + Math.random() * 7000), sem: Math.floor(Math.random() * 600), copas: Math.floor(Math.random() * 25) }));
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
  if (window.MODO_IA) return [];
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
if (window.MODO_IA) { E.campeones = []; E.ranking = []; E.avatar = '😎'; }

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
  if (window.MODO_IA) { E.torneos = []; return; }
  for (const p of PLANTILLAS) {
    if (E.torneos.some(t => t.plantilla === p.clave && t.fase === 'inscripcion' && !t.privado)) continue;
    const est = ['Verano', 'Otoño', 'Invierno', 'Primavera'][[0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0][new Date().getMonth()]];
    const t = T.crear({ ...p, nombre: p.clave === 'mundial' ? `${p.nombre} · ${est}` : p.nombre });
    t.plantilla = p.clave; if (p.pozoFijo) t.pozoFijo = p.pozoFijo;
    if (Math.random() < 1 / 20) t.flor = true; // de vez en cuando (1 de cada 20) sale una copa con flor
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
const cara = (k, chica) => { const p = PERSONAJES[k]; return p.foto ? `<span class="cara con-foto ${chica ? 'ch' : ''}" style="--c:${p.color}"><img src="${p.foto}" alt="${p.nombre}"></span>` : `<span class="cara ${chica ? 'ch' : ''}" style="--c:${p.color}">${p.ini}</span>`; };

// ===== Monedas =====
function cobrar(n, motivo) {
  if (E.monedas < n) { faltan(n - E.monedas); return false; }
  E.monedas -= n; E.historial.unshift({ f: Date.now(), n: -n, motivo }); guardar(); pintarBarra(); Sonido.efecto('moneda', { vol: .6 }); return true;
}
function acreditar(n, motivo) {
  if (!n) return;
  E.monedas += n; E.historial.unshift({ f: Date.now(), n, motivo }); E.historial = E.historial.slice(0, 50); guardar(); pintarBarra();
  if (typeof avisar === 'function' && E.buzon) avisar('monedas', `Ganaste ${fmt(n)} monedas`, `${motivo}. Ahora tenés ${fmt(E.monedas)}.`);
  Sonido.efecto('monedas');
  const m = $('.monedas'); m.classList.remove('brilla'); void m.offsetWidth; m.classList.add('brilla');
}
function sumarXP(n) { const antes = nivel().n; E.xp += n; E.xpSem += n; guardar(); if (nivel().n > antes) setTimeout(() => { toast(`¡Subiste a nivel ${nivel().n}: ${nivel().nombre}!`); Sonido.efecto('victoria', { vol: .5 }); if (E.buzon) avisar('sitio', `Subiste a nivel ${nivel().n}`, `Ahora sos ${nivel().nombre}. Seguí jugando online y en copas para subir más.`); }, 600); }

// Voces (pedido 16/12): solo lo del juego, formal. El relator habla únicamente en momentos grandes de las copas.
const relator = (k, importante) => { if (importante) Sonido.voz('relator', k, { espera: 20000 }); };

function toast(txt) {
  document.querySelectorAll('.toast').forEach(t => t.remove());
  const d = document.createElement('div'); d.className = 'toast'; d.innerHTML = txt; document.body.append(d);
  setTimeout(() => d.remove(), 2600);
}
function pintarBarra() { if (window.MODO_IA) return; $('#monedas').innerHTML = mon(E.monedas); $('#yoBtn').innerHTML = avYo(); }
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
  let [r, arg, sub] = location.hash.replace(/^#\/?/, '').split('/');
  if (window.MODO_IA && !IA.rutaOk(r, arg)) { r = ''; if (location.hash && location.hash !== '#/') history.replaceState(null, '', '#/'); }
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
  document.body.classList.toggle('en-leccion', r === 'leccion' && !!window.MODO_IA && (E.leccionPaso || 0) < LECCION.length);
  document.querySelectorAll('.modal, .festejo').forEach(m => m.remove());
  if (r !== 'mesa') { pararMesa(); Sonido.musica('lobby'); }
  asegurarCopas();
  (window.MODO_IA ? (IA.rutas[r] || IA.portada) : (rutas[r] || inicio))(arg, sub);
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
  if (t.flor) chips.push('<span class="chip con-flor">🌸 Con flor</span>');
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
  <a class="modo red-inicio" href="#/red"><span class="icono-g">🌎</span><b>Contra gente de verdad</b><span class="gris chico">Creá una sala, mandá el link y jugás contra un amigo desde su casa.</span></a>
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
    <div><b>⏱ 10, 20 o 30 s por jugada</b><span>Lo elige quien arma la mesa (Jugar ya: ${RELOJ} s). Si se te acaba el tiempo juega la máquina por vos (la carta más baja o "no quiero").</span></div>
    <div><b>🚫 ${DEMORAS_EXPULSION} demoras seguidas = afuera</b><span>Perdés el partido y te cuenta como abandono.</span></div>
    <div><b>🏳️ Abandonar</b><span>Con más de 10% de abandonos no entrás a copas ni desafíos. En 2v2 y 3v3 el castigo es más duro.</span></div>
  </div>`;
}
// Mesas abiertas: gente sentada esperando rival, cada una con sus puntos y su tiempo por jugada (en el sitio real las da el servidor)
let mesasAb = null, mesasHora = 0, mesasInt = null;
function armarMesas() {
  if (mesasAb && Date.now() - mesasHora < 25000) return mesasAb;
  mesasHora = Date.now();
  mesasAb = T.bots(10).map((b, i) => ({ nombre: b.nombre, nv: azar(NIVELES.slice(0, 6))[1], meta: Math.random() < .65 ? 15 : 30, seg: azar([10, 20, 20, 30]), flor: Math.random() < .3, llena: i > 6 && Math.random() < .6 }));
  return mesasAb;
}
function pintarMesas() {
  const g = $('#mesasAb'); if (!g) { clearInterval(mesasInt); mesasInt = null; return; }
  const l = armarMesas();
  g.innerHTML = l.map((m, i) => `<div class="mesa-ab ${m.llena ? 'llena' : ''}">
      <div class="dueño">${fotoDe(m.nombre, 'm')}<span class="quien"><b class="elipsis">${esc(m.nombre)}</b><small>${m.nv}</small></span><span class="sillas" title="Lugares ocupados">${m.llena ? '2/2' : '1/2'}</span></div>
      <div class="datos"><span title="${m.seg} segundos por jugada">⏱ ${m.seg} s</span><span title="Partido a ${m.meta} puntos">🎯 ${m.meta}</span><span title="Mano a mano">👤 1v1</span>${m.flor ? '<span class="con-flor" title="Se juega con flor">🌸 flor</span>' : '<span title="Se juega sin flor">🚫 flor</span>'}</div>
      ${m.llena ? '<span class="btn fantasma-b chico" aria-disabled="true">Jugando</span>' : `<button class="btn verde chico" data-sentar="${i}">Jugar</button>`}
    </div>`).join('');
  $('#cuantas').textContent = `${l.filter(m => !m.llena).length} esperando rival`;
  g.querySelectorAll('[data-sentar]').forEach(x => x.onclick = () => { const m = l[+x.dataset.sentar]; location.hash = `#/mesa/online/${m.meta}/${m.seg}/${encodeURIComponent(m.nombre)}${m.flor ? '/flor' : ''}`; });
}
function crearMesa() {
  const sel = { jug: 2, meta: 15, seg: RELOJ, tipo: 'normal', pie: 'todos', flor: 'no' };
  const m = modal(`<h2>Crear mesa</h2><div class="form" style="text-align:left">
    <label>Jugadores<div class="opciones" data-k="jug"><button data-v="2">1 vs 1</button><button data-v="4">2 vs 2</button><button data-v="6">3 vs 3</button></div></label>
    <label>Puntos<div class="opciones" data-k="meta"><button data-v="15">A 15</button><button data-v="30">A 30</button></div></label>
    <label>Tiempo por jugada<div class="opciones" data-k="seg"><button data-v="10">10 s</button><button data-v="20">20 s</button><button data-v="30">30 s</button></div></label>
    <label>Flor<div class="opciones" data-k="flor"><button data-v="no">Sin flor</button><button data-v="si">Con flor</button></div></label>
    <label id="filaPie">Envido en pareja<div class="opciones" data-k="pie"><button data-v="todos">Cantan todos</button><button data-v="pie">Solo el pie</button></div></label>
    <label>Mesa<div class="opciones" data-k="tipo"><button data-v="normal">Abierta</button><button data-v="privada">Privada, con código</button></div></label>
    <p class="gris chico" id="nota"></p></div>
    <button class="btn amarillo ancho" id="crearYa">Crear mesa</button><button class="btn fantasma ancho" data-cerrar>Cancelar</button>`);
  const pint = () => {
    m.querySelectorAll('.opciones').forEach(o => o.querySelectorAll('button').forEach(b => b.classList.toggle('activo', String(sel[o.dataset.k]) === b.dataset.v)));
    const amigos = sel.jug > 2 || sel.tipo === 'privada';
    $('#filaPie', m).hidden = sel.jug === 2;
    $('#nota', m).textContent = amigos ? 'Las mesas en pareja o privadas se arman con código para tus amigos.' : 'Aparece en la lista y se sienta el primero que la elija.';
    $('#crearYa', m).textContent = amigos ? 'Armar sala con amigos' : 'Crear mesa';
  };
  m.querySelectorAll('.opciones').forEach(o => o.onclick = e => { const b = e.target.closest('button'); if (!b) return; const v = b.dataset.v; sel[o.dataset.k] = isNaN(+v) ? v : +v; pint(); });
  $('#crearYa', m).onclick = () => { m.remove(); E.reglasSala = { pie: sel.pie === 'pie', meta: sel.meta, seg: sel.seg, flor: sel.flor === 'si' }; guardar(); location.hash = sel.jug > 2 || sel.tipo === 'privada' ? '#/amigos' : `#/mesa/online/${sel.meta}/${sel.seg}/nueva${sel.flor === 'si' ? '/flor' : ''}`; };
  pint();
}
function online() {
  app.innerHTML = `<div class="titulo-online"><span class="chip-online"><span class="punto"></span>${fmt(enLinea())} en línea</span><h1>Jugar online</h1>
    <p class="sub">Contra personas, con reloj. Suma al ranking y a las misiones.</p></div>
  <div class="sala-bar"><span class="s-ic">🏠</span><span>Estás en <b>${esc(E.salaLobby)}</b><br><span class="gris chico">${fmt(genteSalas().find(x => x.n === E.salaLobby).gente)} jugando en esta sala</span></span><button class="btn fantasma-b chico" id="cambiarSala">Cambiar de sala</button></div>
  <div class="lobby-tiles">
    <a class="tile jugar" href="#/mesa/online/15"><span class="t-ic">⚡</span><b>Jugar ya</b><small>Te sentamos con el primero libre</small></a>
    <button class="tile crear" id="crearMesa"><span class="t-ic">＋</span><b>Crear mesa</b><small>Elegís puntos y tiempo</small></button>
  </div>
  <h2>Mesas abiertas <span class="gris chico" id="cuantas"></span></h2>
  <div class="mesas-ab" id="mesasAb"></div>
  ${campeonesSemana()}
  <h2>Otros modos</h2>
  <div class="modos">
    <a class="modo grande-m" href="#/mesa/online/15"><span class="icono-g">⚡</span><b>Rápido a 15</b><span class="gris chico">Unos 8 minutos. Gratis.</span></a>
    <a class="modo grande-m" href="#/mesa/online/30"><span class="icono-g">🕰️</span><b>Clásico a 30</b><span class="gris chico">Con malas y buenas. Gratis.</span></a>
    <a class="modo grande-m oro" href="#/desafio"><span class="icono-g">⚔️</span><b>Desafío 1v1</b><span class="gris chico">Apostás monedas, el ganador se lleva el pozo.</span></a>
    <a class="modo grande-m" href="#/amigos"><span class="icono-g">👥</span><b>Con amigos</b><span class="gris chico">1v1, 2v2 o 3v3. Solo con código, nunca al azar.</span></a>
  </div>
  <h2>Reglas de la mesa online</h2>${reglasOnline()}
  <a class="practica-link" href="#/practica"><span class="robot">🤖</span><span><b>¿Querés practicar sin presión?</b><br><span class="gris chico">Contra la máquina, sin reloj, no cuenta para nada.</span></span><span class="der">›</span></a>
  <a class="practica-link" href="#/aprender"><span class="robot">📖</span><span><b>Aprender a jugar</b><br><span class="gris chico">Reglas, valor de las cartas, envido, señas y anotador.</span></span><span class="der">›</span></a>
  ${pie()}`;  $('#crearMesa').onclick = crearMesa; $('#cambiarSala').onclick = cambiarSala;
  pintarMesas();
  clearInterval(mesasInt); mesasInt = setInterval(pintarMesas, 8000);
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
  ${E.reglasSala && !s.invitado ? `<div class="datos-sala"><span>🎯 a ${E.reglasSala.meta}</span><span>⏱ ${E.reglasSala.seg} s</span><span>${E.reglasSala.flor ? '🌸 Con flor' : 'Sin flor'}</span>${n > 1 ? `<span>${E.reglasSala.pie ? 'Solo el pie canta envido' : 'Cantan envido todos'}</span>` : ''}</div>` : ''}
  <div class="botonera" style="margin-top:10px"><a class="btn verde" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(`Vení a jugar truco ${n} contra ${n} en Proyecto Truco. Código ${cod}: ${link}`)}">Mandar por WhatsApp</a></div>
  <div class="mesa-amigos n${n}">
    <div class="paño-mini"></div>
    ${Array.from({ length: sillas }, (_, i) => {
      const equipo = i % 2 === 0 ? 'nos' : 'ellos';
      return `<div class="silla ${equipo} s${i}">${i === 0 ? avYo('m') : '<span class="cara vacia">+</span>'}<small>${i === 0 ? esc(E.apodo) : 'Esperando…'}</small></div>`;
    }).join('')}
  </div>
  <div class="aviso" style="margin-top:14px">${n === 1 ? 'En el prototipo, si tu amigo no entra, podés jugar contra la máquina para probar la mesa.' : n === 2 ? 'En el prototipo tus amigos no entran todavía: podés probar la mesa de a cuatro con máquinas, con señas a tu compañero.' : 'Las partidas de 3v3 necesitan el servidor en vivo: en el prototipo se ve la sala, pero todavía no se pueden jugar.'}</div>
  ${n === 1 ? `<a class="btn amarillo ancho" style="margin-top:12px" href="#/mesa/bot/${azar(Object.keys(PERSONAJES))}/15">Probar la mesa</a>` : n === 2 ? `<a class="btn amarillo ancho" style="margin-top:12px" href="#/mesa/pareja/${E.reglasSala?.meta === 30 ? 30 : 15}${E.reglasSala?.flor ? '/flor' : ''}">Probar la mesa de a cuatro</a>` : ''}
  ${pie()}`;
}

function practica() {
  let meta = 15, flor = !!E.practicaFlor;
  app.innerHTML = `<a class="link" href="#/online">‹ Online</a>
  <div class="titulo-practica"><span class="robot g">🤖</span><div><h1>Práctica contra la máquina</h1><p class="sub">Sin reloj, sin monedas, no cuenta para el ranking ni las misiones.</p></div></div>
  <div class="fila" style="margin-top:16px;gap:10px;flex-wrap:wrap"><div class="segmento" id="pts"><button data-v="15" class="activo">A 15</button><button data-v="30">A 30</button></div>
  <div class="segmento" id="flor"><button data-v="no" class="${flor ? '' : 'activo'}">Sin flor</button><button data-v="si" class="${flor ? 'activo' : ''}">🌸 Con flor</button></div></div>
  <button class="de-a-cuatro" id="deA4"><span class="cuatro-caras">${Object.keys(PERSONAJES).slice(0, 3).map(k => cara(k, true)).join('')}${avYo('xs')}</span><div><b>2 contra 2 <span class="chip violeta">NUEVO</span></b><div class="gris">Vos y una máquina de compañero contra otras dos. Con señas privadas.</div></div><span class="flecha">›</span></button>
  <button class="de-a-cuatro de-a-seis" id="deA6"><span class="cuatro-caras seis">${['tano', 'pepa', 'ramon', 'gringo', 'chueco'].map(k => cara(k, true)).join('')}${avYo('xs')}</span><div><b>3 contra 3 <span class="chip violeta">NUEVO</span></b><div class="gris">Vos y dos máquinas contra otras tres. Redonda y pica pica.</div></div><span class="flecha">›</span></button>
  <h2>Elegí la máquina</h2><div class="rivales">${Object.entries(PERSONAJES).map(([k, p]) => `<button class="rivalcard" data-rival="${k}">${cara(k)}<div><b>${p.nombre} <span class="chip">BOT</span></b><div class="gris">${p.frase}</div></div></button>`).join('')}</div>
  <p class="gris chico" style="margin-top:12px">Llevás ${E.practica.pg} ganados de ${E.practica.pj} en práctica${E.practica4 ? `, ${E.practica4.pg} de ${E.practica4.pj} de a cuatro` : ''}${E.practica6 ? `, ${E.practica6.pg} de ${E.practica6.pj} de a seis` : ''}.</p>${pie()}`;
  $('#pts').onclick = e => { const b = e.target.closest('button'); if (!b) return; meta = +b.dataset.v; $('#pts').querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b)); };
  $('#flor').onclick = e => { const b = e.target.closest('button'); if (!b) return; flor = b.dataset.v === 'si'; E.practicaFlor = flor; guardar(); $('#flor').querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b)); };
  app.querySelectorAll('[data-rival]').forEach(b => b.onclick = () => { location.hash = `#/mesa/bot/${b.dataset.rival}/${meta}${flor ? '/flor' : ''}`; });
  $('#deA4').onclick = () => { location.hash = `#/mesa/pareja/${meta}${flor ? '/flor' : ''}`; };
  $('#deA6').onclick = () => { location.hash = `#/mesa/trio/${meta}${flor ? '/flor' : ''}`; };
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
  ${proximaCopa()}
  <div class="botonera" style="margin-top:16px"><a class="btn amarillo" href="#/crear">+ Torneo privado</a><a class="btn" href="#/unirse">Tengo un código</a></div>
  ${mias.length ? `<h2>Jugando ahora</h2><div class="grilla">${mias.map(t => tarjeta(t)).join('')}</div>` : ''}
  ${priv.length ? `<h2>Tus privados</h2><div class="grilla">${priv.map(t => tarjeta(t)).join('')}</div>` : ''}
  <h2>Abiertas</h2><div class="grilla">${mundial ? tarjeta(mundial, true) : ''}${pub.filter(t => t !== mundial).map(t => tarjeta(t)).join('')}</div>
  ${fin.length ? `<h2>Terminadas</h2><div class="lista">${fin.map(t => `<a class="item" href="#/torneo/${t.id}">${esc(t.nombre)}<span class="der">${typeof t.puesto === 'number' ? ['🏆 Campeón', '🥈 Segundo', '🥉 Tercero'][t.puesto - 1] || t.puesto + 'º' : esc(t.puesto || '—')}</span></a>`).join('')}</div>` : ''}
  ${pie()}`;
}


// ===== Festejos (pedido 18/12): ganar y perder se ven distinto, campeón con tu cara y la copa, y pasar a una fase grande =====
function papelitos(caja, n = 90, colores = ['#ffd21e', '#ff5fa2', '#2ee68a', '#5ab0ff', '#fff']) {
  if (document.body.classList.contains('sin-anim')) return;
  const f = document.createElement('div'); f.className = 'papelitos';
  f.innerHTML = Array.from({ length: n }, () => {
    const x = Math.random() * 100, d = 1.6 + Math.random() * 1.8, r = Math.random() * 720 - 360, w = 6 + Math.random() * 6;
    return `<i style="left:${x}%;width:${w}px;height:${w * 1.6}px;background:${colores[Math.random() * colores.length | 0]};--r:${r}deg;--dx:${Math.random() * 120 - 60}px;animation-duration:${d}s;animation-delay:${Math.random() * .8}s"></i>`;
  }).join('');
  caja.append(f); setTimeout(() => f.remove(), 4200);
}
function festejo(html, cls, ms, extra = '') {
  document.querySelectorAll('.festejo').forEach(x => x.remove());
  const d = document.createElement('div'); d.className = 'festejo ' + cls;
  d.innerHTML = `<div class="rayos"></div><div class="fj-caja">${html}<div class="fj-botones"><button class="btn amarillo fj-ok">Seguir</button>${extra}</div></div>`;
  d.addEventListener('click', e => { if (e.target.closest('.fj-ok, a') || e.target === d) d.remove(); });
  document.body.append(d); papelitos(d, cls === 'fj-campeon' ? 160 : 90);
  if (ms) setTimeout(() => d.remove(), ms);
  return d;
}
const FASES_GRANDES = { Cuartos: 'los cuartos de final', Semi: 'la semifinal', Final: 'la final' };
function festejoFase(evento, t) {
  festejo(`<div class="fj-av">${avYo('g')}</div><small>${esc(t.nombre)}</small><h1>¡Pasaste a ${FASES_GRANDES[evento]}!</h1>
    <p class="gris">${evento === 'Final' ? 'Un partido más y la copa es tuya.' : 'Seguís en carrera.'}</p>`, 'fj-fase' + (evento === 'Final' ? ' fj-final' : ''), 6000);
}
// Campeón (como trucogame): la copa, quién la ganó y la tarjeta de la final. Lo ven todos, no solo el que gana.
function festejoCampeon(t) {
  const c = t.podio && t.podio[0]; if (!c) return;
  const yo = c === T.YO, nom = id => (id === T.YO ? E.apodo : T.nombre(t, id));
  const fin = t.llaves.length ? t.llaves[t.llaves.length - 1][0] : null;
  const lado = (id, r, gana) => `<div class="fj-lado ${gana ? 'gana' : ''}">${id === T.YO ? avYo('m') : fotoDe(nom(id), 'm')}<span>${esc(nom(id))}</span><b>${r}</b></div>`;
  const tarjeta = fin && fin.ra !== null ? `<div class="fj-final">${lado(fin.a, fin.ra, fin.ra > fin.rb)}<span class="fj-vs">VS</span>${lado(fin.b, fin.rb, fin.rb > fin.ra)}</div>` : '';
  festejo(`<div class="fj-copa-av"><div class="fj-copa">🏆</div><div class="fj-av">${yo ? avYo('g') : fotoDe(nom(c), 'g')}</div></div>
    <small>${esc(t.nombre)}</small><h1>¡CAMPEÓN!</h1><p>${yo ? `¡Levantaste la copa!` : `<b>${esc(nom(c))}</b> se quedó con la copa`}</p>
    ${tarjeta}${yo && t.premio ? `<div class="fj-premio">${mon(t.premio)}</div>` : ''}`, 'fj-campeon', 0, '<a class="btn fantasma" href="#/copas">Anotarme en otra</a>');
}
const despuesDeFestejo = fn => { const k = setInterval(() => { if (!document.querySelector('.festejo')) { clearInterval(k); fn(); } }, 300); };

const pestaña = {};
function relatar(ev, t) {
  if (!ev) return;
  const mapa = { fecha2: 'r_fecha2', fecha3: 'r_fecha3', '16avos': 'r_16avos', Octavos: 'r_octavos', Cuartos: 'r_cuartos', Semi: 'r_semi', Final: 'r_final' };
  if (ev.afuera) { relator('r_afuera', true); Sonido.efecto('derrota', { vol: .6 }); return; }
  if (ev.evento === 'campeon') { relator('r_campeon', true); Sonido.efecto('victoria'); festejoCampeon(t); return; }
  if (ev.evento === 'fin') { Sonido.efecto('victoria', { vol: .5 }); festejoCampeon(t); return; }
  if (FASES_GRANDES[ev.evento] && !t.eliminado) { Sonido.efecto('victoria', { vol: .7 }); festejoFase(ev.evento, t); }
  if (mapa[ev.evento] && !t.eliminado) { relator(mapa[ev.evento], ev.evento === 'Final'); if (ev.evento === 'Final' && t.tercero_activo && T.miPartido(t)?.clave === 'tercero') relator('r_tercero', true); }
}

// Sala de espera (como trucogame): la copa arranca cuando se llena el cupo, y se ve cómo van entrando
function salaEspera(t, antes, listo) {
  const ids = [T.YO, ...t.jugadores.filter(j => j.id !== T.YO).map(j => j.id)];
  const nom = id => (id === T.YO ? E.apodo : T.nombre(t, id));
  let n = Math.max(1, Math.min(antes || 1, t.cupo - 1));
  const d = modal(`<div class="sala-esp"><small>${esc(t.nombre)}</small><h2>La copa está por arrancar</h2>
    <p class="gris chico">Se están anotando los jugadores. Arranca apenas se llena el cupo.</p>
    <div class="se-anillo"><b id="seN"></b></div>
    <div class="se-grilla ${t.cupo > 16 ? 'mucha' : ''}" id="seG"></div>
    <button class="btn fantasma ancho" id="seYa">No esperar</button></div>`, null, true);
  const slot = (id, i) => i < n
    ? `<div class="se-slot lleno ${id === T.YO ? 'yo' : ''}">${id === T.YO ? avYo('m') : fotoDe(nom(id), 'm')}<span>${esc(nom(id))}</span></div>`
    : '<div class="se-slot"><i></i></div>';
  const g = $('#seG', d);
  g.innerHTML = ids.map(slot).join('');
  let pintados = n;
  const pintar = () => {
    $('#seN', d).textContent = `${n}/${t.cupo}`;
    d.querySelector('.se-anillo').style.setProperty('--p', n / t.cupo);
    // solo se cambian los lugares nuevos, así la animación de entrada no se repite en todos
    for (; pintados < n; pintados++) {
      const viejo = g.children[pintados]; if (!viejo) break;
      viejo.outerHTML = slot(ids[pintados], pintados);
      const nuevo = g.children[pintados];
      if (g.scrollHeight > g.clientHeight) g.scrollTop = Math.max(0, nuevo.offsetTop - g.clientHeight + nuevo.offsetHeight + 4);
    }
  };
  let fin = false;
  const terminar = () => { if (fin) return; fin = true; clearInterval(k); n = t.cupo; pintar(); setTimeout(() => { if (document.body.contains(d)) { d.remove(); listo(); } }, 900); };
  const paso = Math.max(90, Math.min(420, 5000 / Math.max(1, t.cupo - n)));
  const k = setInterval(() => {
    if (!document.body.contains(d)) { clearInterval(k); return; }
    n++; pintar(); Sonido.efecto('punto', { vol: .25 });
    if (n >= t.cupo) terminar();
  }, paso);
  $('#seYa', d).onclick = terminar;
  pintar();
}

// Aviso antes de tu partido (como trucogame): fase, vos contra tu rival y una barra que se vacía; al terminar entrás a la mesa
let avisoT = null;
function avisoPartido(t) {
  const m = T.miPartido(t);
  if (!m || t.eliminado || location.hash !== '#/torneo/' + t.id) return;
  const riv = T.nombre(t, T.rivalDe(t, m.p)), SEG = 12;
  const d = modal(`<div class="aviso-p"><small>${esc(m.etapa)}</small><h2>Tu partido arranca</h2>
    <div class="ap-vs"><div>${avYo('m')}<b>${esc(E.apodo)}</b></div><span class="vs-b">VS</span><div>${fotoDe(riv, 'm')}<b>${esc(riv)}</b></div></div>
    <div class="ap-barra"><i style="animation-duration:${SEG}s"></i></div>
    <p class="gris chico">Partido a ${t.meta}. Cuando se vacía la barra entrás a la mesa.</p>
    <button class="btn amarillo ancho" id="apYa">Entrar ya</button><button class="btn fantasma ancho" data-cerrar>Ahora no</button></div>`);
  const entrar = () => { clearTimeout(avisoT); d.remove(); location.hash = `#/mesa/${t.id}`; };
  $('#apYa', d).onclick = entrar;
  clearTimeout(avisoT);
  avisoT = setTimeout(() => { if (document.body.contains(d)) entrar(); }, SEG * 1000);
  Sonido.efecto('whoosh', { vol: .5 });
}

let vivoInt = null, volverCopa = null;
const enJuego = t => t.fase === 'grupos' || t.fase === 'llaves';
function miGrupo(t) {
  const g = t.grupos.find(g => g.ids.includes(T.YO)); if (!g) return null;
  const tb = T.tabla(t, g); return { g, tb, pos: tb.findIndex(f => f.id === T.YO) + 1 };
}
function verTorneo(id, tab) {
  const t = torneo(id);
  if (!t) return lista();
  if (volverCopa === id) { volverCopa = null; return seguir(t); }
  if (enJuego(t)) { T.largarFecha(t); if (T.revelar(t)) guardar(); }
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
      <p class="gris chico" style="margin-top:12px">${t.inscriptos}/${t.cupo} anotados. Arranca cuando se llena el cupo. El campeón juega ${T.partidasCampeon(t)} partidos. Una vez adentro, no jugar cuenta como abandono. En el prototipo el cupo se completa con bots.</p></div>
      ${t.codigo ? `<h2>Código para tus amigos</h2><div class="codigo">${t.codigo}</div><p class="gris chico" style="margin-top:8px">Mandalo por WhatsApp: entran desde "Tengo un código".</p>` : ''}`;
  } else if (t.fase === 'fin') {
    const pod = t.podio || [];
    const nom = id => id === T.YO ? E.apodo : T.nombre(t, id);
    bloque = `<div class="campeon"><div class="trofeo">🏆</div><h1>${esc(nom(pod[0]))}</h1><p class="gris">Campeón · ${esc(t.nombre)}</p>
      <p style="margin-top:10px;line-height:1.7">🥈 ${esc(nom(pod[1]))}${pod[2] ? `<br>🥉 ${esc(nom(pod[2]))}` : ''}</p>
      <p style="margin-top:14px;font-weight:800">${t.premio ? `Ganaste ${mon(t.premio)}` : `Tu resultado: ${typeof t.puesto === 'number' ? t.puesto + 'º' : 'afuera en ' + esc(t.puesto || '—')}`}</p>
      <a class="btn amarillo" href="#/copas" style="margin-top:14px">Anotarme en otra copa</a></div>`;
  } else if (m) {
    const riv = T.rivalDe(t, m.p), nom = T.nombre(t, riv), k = personajeDe(nom);
    bloque = `<div class="mi-partido"><div class="gris chico">${m.etapa}</div>
      <div class="vs">${avYo()}<b>vs</b>${cara(k, true)}<div style="min-width:0"><b style="display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(nom)}</b><span class="gris chico">Juega como ${PERSONAJES[k].nombre} · ${T.rating(t, riv)}</span></div></div>
      <div class="botonera"><a class="btn amarillo" href="#/mesa/${t.id}">Jugar partido a ${t.meta}</a><button class="btn" id="simMio">Simular</button></div>
      <div class="fila" style="margin-top:12px;justify-content:space-between"><span class="gris chico">"Simular" es solo del prototipo y no suma XP.</span><button class="link rojo" id="abandonar">Abandonar</button></div></div>`;
  } else if (t.eliminado) {
    bloque = `<div class="aviso">Quedaste afuera en <b>${esc(t.puesto)}</b>. Podés mirar cómo sigue la copa.
      <div class="botonera" style="margin-top:12px"><button class="btn amarillo" id="avanzar">Ver la próxima ronda ya</button><button class="btn" id="simTodo">Ver hasta la final</button></div></div>`;
  } else {
    const mg = t.fase === 'grupos' ? miGrupo(t) : null;
    bloque = `<div class="espera"><div class="esp-reloj"></div><div class="esp-txt"><b>Estás esperando tu próximo partido</b>
      <span class="gris chico">${mg ? `Vas ${mg.pos}º en el Grupo ${mg.g.letra}. ` : 'Seguís en carrera. '}Arranca cuando terminen los demás; mientras tanto mirá cómo van.</span></div>
      <button class="link" id="avanzar">Terminar los demás ya</button></div>`;
  }

  const tabs = [];
  if (enJuego(t)) tabs.push(['partidos', 'Partidos']);
  if (t.formato === 'grupos' && t.grupos.length) tabs.push(['grupos', 'Primera fase']);
  if (t.llaves.length || t.fase !== 'inscripcion') tabs.push(['llaves', t.formato === 'grupos' ? 'Segunda fase' : 'Cuadro']);
  tabs.push(['premios', 'Premios']);
  const guardada = pestaña[id];
  const tabSel = tab || (tabs.some(x => x[0] === guardada) ? guardada : enJuego(t) ? 'partidos' : t.fase === 'fin' ? 'llaves' : tabs[0][0]);

  app.innerHTML = `
    <a class="link" href="#/copas">‹ Copas</a>
    <h1 style="margin:8px 0 10px">${esc(t.nombre)}</h1>
    <div class="meta fila" style="gap:6px;flex-wrap:wrap;margin-bottom:12px"><span class="chip">${t.cupo} jugadores</span><span class="chip">A ${t.meta}</span><span class="chip">${t.entrada ? 'Entrada ' + fmt(t.entrada) : 'Gratis'}</span>${t.flor ? '<span class="chip con-flor">🌸 Con flor</span>' : ''}${t.codigo ? `<span class="chip violeta">${t.codigo}</span>` : ''}</div>
    <div class="fases">${fases.map((f, i) => `<span class="fase ${t.fase === 'fin' || i < iAct ? 'hecha' : i === iAct ? 'actual' : ''}">${f}</span>`).join('')}</div>
    <div style="margin-top:16px">${bloque}</div>
    <div class="tabs">${tabs.map(([k, n]) => `<button data-tab="${k}" class="${k === tabSel ? 'activo' : ''}">${n}</button>`).join('')}</div>
    <div id="cont"></div>${pie()}`;

  const cont = $('#cont');
  let tabAct = tabSel;
  const pintar = (k, clic) => {
    if (clic) pestaña[id] = k;
    tabAct = k;
    app.querySelectorAll('[data-tab]').forEach(b => b.classList.toggle('activo', b.dataset.tab === k));
    cont.innerHTML = k === 'partidos' ? partidos(t) : k === 'grupos' ? grupos(t) : k === 'llaves' ? llaves(t) : premios(t);
  };
  app.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => pintar(b.dataset.tab, true));
  pintar(tabSel);

  $('#anotar')?.addEventListener('click', () => {
    if (t.entrada && !cobrar(t.entrada, `Inscripción ${t.nombre}`)) return;
    if (t.plantilla === 'free') E.freeroll = hoy();
    E.copas++;
    const antes = t.inscriptos;
    T.arrancar(t); guardar(); asegurarCopas();
    relator('r_inscripto'); relator(t.tipo === 'mundial' ? 'r_mundial' : 'r_copa', true);
    salaEspera(t, antes, () => { verTorneo(id); avisoPartido(t); });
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
  $('#avanzar')?.addEventListener('click', () => { T.apurar(t); seguir(t); });
  $('#simTodo')?.addEventListener('click', () => { T.simularTodo(t); premiar(t); guardar(); verTorneo(id); festejoCampeon(t); });

  // En vivo: cada segundo suben los puntajes; cuando terminan todos y no te falta jugar, arranca la próxima fecha o ronda
  clearInterval(vivoInt);
  if (enJuego(t)) {
    const ruta = location.hash;
    vivoInt = setInterval(() => {
      if (location.hash !== ruta || !document.body.contains(cont)) { clearInterval(vivoInt); return; }
      const cambio = T.revelar(t);
      if (cambio) guardar();
      if (!T.miPartido(t) && !T.quedanOtros(t)) { clearInterval(vivoInt); seguir(t); return; }
      if (tabAct === 'partidos') cont.innerHTML = partidos(t);
      else if (cambio && tabAct === 'grupos') cont.innerHTML = grupos(t);
    }, 1000);
  }
}
function seguir(t) {
  if (enJuego(t)) { T.largarFecha(t); T.revelar(t); }
  let ev = null, n = 0;
  while (!T.miPartido(t) && t.fase !== 'fin' && !T.quedanOtros(t) && n++ < 10) {
    const r = T.avanzar(t);
    if (r.error) break;
    ev = r;
    T.largarFecha(t);
    if (r.afuera) break;
  }
  relatar(ev, t); premiar(t); guardar();
  if (location.hash !== '#/torneo/' + t.id) history.replaceState(null, '', '#/torneo/' + t.id);
  verTorneo(t.id);
  if (ev && T.miPartido(t)) despuesDeFestejo(() => avisoPartido(t));
}
function premiar(t) {
  if (t.fase !== 'fin' || t.cobrado) return;
  t.cobrado = true;
  if (t.puesto === 1) { E.copasGanadas++; sumarXP(t.tipo === 'mundial' ? XP.mundial : XP.copa); }
  const c = t.podio && t.podio[0];
  if (c) E.campeones.unshift({ f: Date.now(), nombre: c === T.YO ? E.apodo : T.nombre(t, c), yo: c === T.YO, copa: t.nombre, premio: T.premios(t)[0] });
  if (t.premio) setTimeout(() => acreditar(t.premio, `Premio ${t.nombre}`), 900);
  const quien = c ? (c === T.YO ? 'vos' : T.nombre(t, c)) : '—';
  avisar('copas', t.puesto === 1 ? `¡Campeón de ${t.nombre}!` : `Terminó ${t.nombre}`,
    t.puesto === 1 ? `Ganaste la copa y ${fmt(t.premio || 0)} monedas. ¡Felicitaciones!` : `Tu resultado: ${typeof t.puesto === 'number' ? t.puesto + 'º' : 'afuera en ' + (t.puesto || '—')}. Campeón: ${quien}.`);
}

// Partidos de la fecha o ronda (como trucogame): tarjetas con los dos jugadores, puntaje grande y si se está jugando
function pcard(t, p, etiqueta = '') {
  const mio = p.a === T.YO || p.b === T.YO, hecho = p.ra !== null, vivo = !hecho && !!p.vivo;
  const [ra, rb] = hecho ? [p.ra, p.rb] : vivo ? T.parcial(p) : [null, null];
  const nom = id => (id === T.YO ? E.apodo : T.nombre(t, id));
  const lado = (id, r, gana) => `<div class="pc-lado ${hecho ? (gana ? 'gana' : 'pierde') : ''} ${id === T.YO ? 'yo' : ''}">
    ${id === T.YO ? avYo('m') : fotoDe(nom(id), 'm')}<span class="n">${esc(nom(id))}</span><b class="r">${r ?? '–'}</b><small>${hecho ? (gana ? 'Ganó' : 'Perdió') : '&nbsp;'}</small></div>`;
  const toca = mio && !hecho && !t.eliminado && T.miPartido(t)?.p === p;
  const estado = hecho ? 'Terminado' : vivo ? '<span class="en-vivo">Jugando</span>' : toca ? `<a href="#/mesa/${t.id}">Jugar ahora</a>` : etiqueta || 'Esperando';
  return `<div class="pcard ${mio ? 'mio' : ''} ${vivo ? 'vivo' : ''}">${mio ? '<span class="pc-tu">Tu partido</span>' : ''}
    <div class="pc-cuerpo">${lado(p.a, ra, hecho && p.ra > p.rb)}<span class="pc-vs">VS</span>${lado(p.b, rb, hecho && p.rb > p.ra)}</div>
    <div class="pc-pie">${estado}</div></div>`;
}
function partidos(t) {
  if (t.fase === 'grupos') {
    const todos = t.grupos.length <= 4;
    const caja = (g, tu) => {
      const ps = todos || tu ? g.partidos : g.partidos.filter(p => p.fecha === t.fecha);
      return `<div class="pgrupo"><h4>Grupo ${g.letra}${tu ? ' <span class="chip amarillo">Tu grupo</span>' : ''}</h4>
        <div class="pgrid">${ps.map(p => pcard(t, p, p.fecha !== t.fecha ? 'Fecha ' + p.fecha : '')).join('')}</div></div>`;
    };
    const mios = t.grupos.filter(g => g.ids.includes(T.YO)), otros = t.grupos.filter(g => !g.ids.includes(T.YO));
    return `<p class="gris chico">Fecha ${t.fecha} de 3. Los partidos de todos los grupos se juegan a la vez.</p>${mios.map(g => caja(g, true)).join('')}${otros.map(g => caja(g, false)).join('')}`;
  }
  if (t.fase === 'llaves') {
    const r = t.llaves[t.ronda], esM = p => (p.a === T.YO || p.b === T.YO ? 1 : 0);
    return `<div class="pgrupo"><h4>${T.RONDAS[r.length * 2]}</h4><div class="pgrid">${[...r].sort((x, y) => esM(y) - esM(x)).map(p => pcard(t, p)).join('')}</div></div>
      ${t.tercero ? `<div class="pgrupo"><h4>Tercer puesto</h4><div class="pgrid">${pcard(t, t.tercero)}</div></div>` : ''}`;
  }
  return '';
}

// Primera fase: tablas como trucogame (Pos, ganados, perdidos, jugados, puntos y diferencia), los 2 que pasan resaltados
function grupos(t) {
  const n = id => (id === T.YO ? E.apodo : T.nombre(t, id));
  return `<div class="grupos">${t.grupos.map(g => {
    const tb = T.tabla(t, g), tu = g.ids.includes(T.YO);
    const cerrado = g.partidos.every(p => p.ra !== null);
    return `<div class="grupo ${tu ? 'tuyo' : ''}"><h4>GRUPO ${g.letra}${tu ? ' · TU GRUPO' : ''}</h4><table>
      <tr><th>Pos</th><th>Jugador</th><th>Gan</th><th>Per</th><th>Jug</th><th>Pts</th><th>Dif</th></tr>
      ${tb.map((f, i) => `<tr class="${i < 2 && f.pj ? 'pasa' : ''} ${cerrado && i < 2 ? 'clasif' : ''} ${f.id === T.YO ? 'yo' : ''}"><td>${i + 1}</td><td><span class="jug">${f.id === T.YO ? avYo('xs') : fotoDe(n(f.id))}<span>${esc(n(f.id))}</span></span></td><td>${f.pg}</td><td>${f.pp}</td><td>${f.pj}</td><td><b>${f.pts}</b></td><td>${f.tf - f.tc > 0 ? '+' : ''}${f.tf - f.tc}</td></tr>`).join('')}
    </table></div>`;
  }).join('')}</div><p class="gris chico" style="margin-top:10px">Pasan los 2 primeros de cada grupo. Ganar = 3 puntos. Desempate: el partido entre ellos, después diferencia de tantos.</p>`;
}
// Segunda fase: cuadro simétrico (como trucogame), una mitad a cada lado y la final en el medio
function ladoC(t, id, r, estado) {
  const yo = id === T.YO, nom = yo ? E.apodo : id ? T.nombre(t, id) : null;
  return `<div class="lado-c ${estado} ${yo ? 'yo' : ''}">${nom ? (yo ? avYo('xs') : fotoDe(nom)) : '<span class="cara xs vacia">?</span>'}
    <span class="n">${nom ? esc(nom) : 'A definir'}</span><span class="r">${r ?? ''}</span></div>`;
}
function cruce(t, p, extra = '') {
  const jug = p.ra !== null && p.ra !== undefined;
  const mio = p.a === T.YO || p.b === T.YO;
  const vivo = !jug && p.vivo;
  const [pa, pb] = vivo ? T.parcial(p) : [p.ra, p.rb];
  const e = gana => (jug ? (gana ? 'gana' : 'pierde') : '');
  return `<div class="slot ${mio ? 'mio' : ''} ${vivo ? 'vivo' : ''} ${extra}">${ladoC(t, p.a, jug || vivo ? pa : null, e(p.ra > p.rb))}<span class="slot-vs">VS</span>${ladoC(t, p.b, jug || vivo ? pb : null, e(p.rb > p.ra))}</div>`;
}
function llaves(t) {
  if (!t.llaves.length) {
    const n = t.formato === 'grupos' ? t.cupo / 2 : t.cupo;
    return `<div class="aviso">Las llaves se arman ${t.formato === 'grupos' ? `cuando termina la fase de grupos (1º A vs 2º B, 1º B vs 2º A…). Arranca en <b>${T.RONDAS[n]}</b>` : 'cuando arranca el torneo'}.</div>`;
  }
  const cols = [...t.llaves];
  let n = cols[cols.length - 1].length;
  while (n > 1) { n /= 2; cols.push(Array.from({ length: n }, () => ({ a: null, b: null, ra: null, rb: null }))); }
  const fin = cols[cols.length - 1][0], pre = cols.slice(0, -1);
  const campeon = fin && fin.ra !== null ? (fin.ra > fin.rb ? fin.a : fin.b) : null;
  const nomC = campeon === T.YO ? E.apodo : campeon ? T.nombre(t, campeon) : null;
  const col = (ps, tit, lado) => `<div class="c2-col ${lado}"><h4>${tit}</h4><div class="c2-cruces">${ps.map(p => `<div class="c2-par">${cruce(t, p)}</div>`).join('')}</div></div>`;
  const izq = pre.map(r => col(r.slice(0, r.length / 2), T.CORTO[r.length * 2], 'izq'));
  const der = pre.map(r => col(r.slice(r.length / 2), T.CORTO[r.length * 2], 'der')).reverse();
  const vacio = { a: null, b: null, ra: null, rb: null };
  const centro = `<div class="c2-col centro"><h4>Final</h4><div class="c2-cruces">
    <div class="campeon-slot ${campeon ? 'listo' : ''}"><div class="copa-ic">🏆</div>${campeon ? `${campeon === T.YO ? avYo('m') : fotoDe(nomC, 'm')}<b>${esc(nomC)}</b>` : '<span class="gris chico">Campeón a definir</span>'}</div>
    <div class="c2-par">${cruce(t, fin, 'final')}</div>
    ${t.tercero_activo ? `<h4 class="tercer">Tercer puesto</h4><div class="c2-par">${cruce(t, t.tercero || vacio, 'tercero')}</div>` : ''}</div></div>`;
  return `<div class="cuadro2">${izq.join('')}${centro}${der.join('')}</div>
    <p class="gris chico" style="margin-top:8px">${pre.length > 1 ? 'Deslizá para ver todo el cuadro. ' : ''}${t.formato === 'grupos' ? 'Los dos de un mismo grupo solo se pueden cruzar en la final.' : ''}</p>`;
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
  app.innerHTML = `<h1>Ranking</h1><div class="rk-cab">${cierreDia()}${podioAyer()}</div><p class="sub">${PERIODOS[tab][1]}</p>${tabs}
  ${top.length && top[0].v ? `<div class="podio3">${[1, 0, 2].map(i => top[i] ? `<div class="p${i + 1} ${top[i].yo ? 'yo' : ''}">${top[i].yo ? avYo(i ? 'm' : 'g') : fotoDe(top[i].nombre, i ? 'm' : 'g')}<b class="elipsis">${esc(top[i].nombre)}</b><span class="gris chico">${unidad(top[i].v)}</span><div class="escalon">${i + 1}</div></div>` : '<div></div>').join('')}</div>`
    : `<div class="aviso" style="margin-top:12px">Todavía nadie ganó una copa en este período. ¡Puede ser la tuya!</div>`}
  <div class="podio-lista">${resto.map((f, k) => `<div class="fila-rk ${f.yo ? 'yo' : ''}"><span class="pos">${k + 4}</span>${f.yo ? avYo('xs') : fotoDe(f.nombre)}<span class="n">${esc(f.nombre)}</span><span class="v">${unidad(f.v)}</span></div>`).join('')}
    ${mia >= 25 ? `<div class="fila-rk yo"><span class="pos">${mia + 1}</span>${avYo('xs')}<span class="n">${esc(E.apodo)}</span><span class="v">${unidad(filas[mia].v)}</span></div>` : ''}</div>
  ${ultimos}${pie()}`;
  arrancarCierre();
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
  <h2>Sonido <button class="ver" id="masAjustes" style="background:none">Toda la configuración ›</button></h2>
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
  $('#miVoz').onchange = e => { Sonido.set('miVoz', e.target.value); if (e.target.value !== 'no') Sonido.voz(miVozEn(), 'truco'); };
  $('#mudo').onchange = e => Sonido.set('mudo', e.target.checked);
  $('#masAjustes').onclick = () => configuracion();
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
  return `<p class="pie"><a href="#/aprender" style="color:var(--gris);font-weight:700">Aprender a jugar</a> · <a href="#/aprender/cartas" style="color:var(--gris)">Valor de las cartas</a> · <a href="#/aprender/envido" style="color:var(--gris)">Cómo contar el envido</a> · <a href="#/aprender/anotador" style="color:var(--gris)">Anotador</a> · <a href="#/aprender/preguntas" style="color:var(--gris)">Preguntas frecuentes</a><br>${window.MODO_IA ? `<a href="${window.CANAL}" target="_blank" rel="noopener" style="color:var(--gris);font-weight:700">Proyecto Truco en YouTube</a>` : 'Proyecto Truco · prototipo'}. Cartas: "Baraja española completa" de Basquetteur, Wikimedia Commons (CC BY-SA 3.0).
  Voces generadas con ElevenLabs. Música original de Proyecto Truco, tocada con los instrumentos de MuseScore General (MIT). ${window.MODO_IA ? '' : 'Las monedas no se pueden cambiar por plata.'}</p>`;
}

// ===== Mesa de juego =====
// Modos: 'online' (gente, con reloj), 'desafio' (online con apuesta), 'copa' (partido de una copa, con reloj) y
// 'bot' (práctica, sin reloj, no cuenta). En el prototipo del otro lado juega la máquina haciéndose pasar por una persona.
let P = null, timer = null, ctx = null, envAbierto = false, manoAnimada = null;
const vistas = new Set();
const conReloj = () => ctx && ctx.modo !== 'bot';
function pararMesa() { if (typeof RED !== 'undefined') RED.terminar(); clearTimeout(timer); timer = null; pararReloj(); clearTimeout(buscando); P = null; const a = $('#acc'); if (a) a.innerHTML = ''; }

let buscando = null;
function mesa(arg, sub) {
  const partes = location.hash.replace(/^#\/?/, '').split('/');
  if (window.MODO_IA && (arg === 'pareja' || arg === 'trio')) return; // la abre mesa4.js apenas termina de cargar
  const cfg = { hash: location.hash, apuesta: 0 };
  if (window.MODO_IA && arg === 'bot') { const g = IA.guardado(); if (g && g.cfg.hash === location.hash) return arrancarMesa({ ...g.cfg, sigue: g.P }); }
  if (arg === 'bot') {
    Object.assign(cfg, { modo: 'bot', rivalKey: PERSONAJES[sub] ? sub : (window.MODO_IA ? 'nuevo' : 'tano'), meta: +partes[3] === 30 ? 30 : 15, flor: partes[4] === 'flor', etapa: window.MODO_IA ? 'Mano a mano' : 'Práctica', volver: window.MODO_IA ? '#/' : '#/practica' });
    cfg.rival = PERSONAJES[cfg.rivalKey].nombre;
    return arrancarMesa(cfg);
  }
  if (arg === 'red') { location.replace('#/red' + (sub ? '/' + sub : '')); return; } // se recargó la página en medio: volver a la sala
  if (arg === 'online' || arg === 'desafio') {
    const ap = arg === 'desafio' ? (APUESTAS.includes(+sub) ? +sub : 10) : 0;
    const meta = arg === 'desafio' ? (+partes[3] === 30 ? 30 : 15) : (+sub === 30 ? 30 : 15);
    if (ap && bloqueadoCopas()) { location.hash = '#/desafio'; return; }
    if (ap && E.monedas < ap) { location.hash = '#/desafio'; setTimeout(() => faltan(ap - E.monedas), 50); return; }
    // online: /mesa/online/<puntos>/<segundos>/<dueño de la mesa | nueva>
    const seg = arg === 'online' && [10, 20, 30].includes(+partes[3]) ? +partes[3] : RELOJ;
    const dueño = arg === 'online' && partes[4] && partes[4] !== 'nueva' ? decodeURIComponent(partes[4]) : null;
    const rival = dueño || T.bots(1)[0].nombre;
    Object.assign(cfg, { modo: arg, meta, apuesta: ap, rival, rivalKey: personajeDe(rival), volver: ap ? '#/desafio' : '#/online',
      reloj: seg, sentarse: !!dueño, creada: partes[4] === 'nueva', flor: arg === 'online' && partes[5] === 'flor',
      etapa: ap ? `Desafío por ${ap}` : meta === 30 ? 'Clásico a 30' : 'Rápido a 15' });
    return buscarRival(cfg);
  }
  const t = torneo(arg);
  if (!t) return lista();
  const m = T.miPartido(t);
  if (!m) { location.hash = `#/torneo/${t.id}`; return; }
  const rival = T.nombre(t, T.rivalDe(t, m.p));
  arrancarMesa(Object.assign(cfg, { modo: 'copa', t, rival, rivalKey: personajeDe(rival), meta: t.meta, flor: !!t.flor, etapa: `${t.nombre} · ${m.etapa}`, volver: '#/torneo/' + t.id }));
}

// Buscando rival: radar con tu foto, a los pocos segundos aparece alguien de nivel parecido
function buscarRival(cfg) {
  document.body.classList.add('en-mesa');
  app.innerHTML = '<div class="mesa-pag"></div>';
  let s = 0;
  const m = modal(`<div class="radar">${avYo('g')}<i></i><i></i><i></i></div><h2>${cfg.sentarse ? `Te sentás con ${esc(cfg.rival)}…` : cfg.creada ? 'Mesa creada. Esperando rival…' : 'Buscando rival…'}</h2>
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
  }, cfg.sentarse ? 500 : 2200 + Math.random() * 2600);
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
  ctx = { ...cfg, pj, voz: pj.voz, demoras: 0, charla: [] };
  P = new Truco.Partida({ meta: cfg.meta, nombres: [E.apodo, cfg.rival], flor: !!cfg.flor,
    ...(cfg.diario ? { semilla: cfg.diario.semilla, manos: cfg.diario.manos, topeFalta: 6 } : {}), sigue: cfg.sigue || null,
    ...(cfg.red ? { rng: Truco.semilla(cfg.red.semilla), invertir: !cfg.red.host } : {}) });
  delete ctx.sigue; if (!ctx.hist) ctx.hist = []; // puntos al cierre de cada mano (desafío del día)
  P.on(ev => alEvento(ev));
  if (cfg.red && typeof RED !== 'undefined') RED.enganchar(P, cfg); // contra gente: las jugadas viajan por Internet
  envAbierto = false;
  document.body.classList.add('en-mesa');
  Sonido.musica('mesa'); // misma música de partida también en finales (pistas nuevas de Valentín, 18/12)
  const on = conReloj();
  const caraRival = ctx.modo === 'bot' ? cara(cfg.rivalKey, true) : fotoDe(cfg.rival, 'm');
  app.innerHTML = `<div class="mesa-pag ${on ? 'es-online' : 'es-practica'}">
    <div class="mesa-top"><a class="icono" href="${cfg.volver}" aria-label="Salir">‹</a>
      <span class="modo-chip ${on ? 'on' : 'off'}">${on ? '<span class="punto"></span>EN VIVO' : (window.MODO_IA ? 'CONTRA LA MÁQUINA' : '🤖 PRÁCTICA')}</span>
      <span class="etapa" id="etapa">${esc(cfg.etapa)}${cfg.diario ? '' : ` · a ${cfg.meta}`}${cfg.flor ? ' · con flor' : ''}</span>
      ${on ? `<span class="seg-chip" title="Tiempo por jugada">⏱ ${segJugada()} s</span>` : ''}
      ${cfg.apuesta ? `<span class="pozo-mesa">${mon(premioDesafio(cfg.apuesta))}</span>` : ''}
      <div class="marcador-top" aria-label="Marcador"><span class="mt-yo">${avYo('xs')}</span><b class="pts" id="p0">0</b><span class="mt-meta" id="mtMeta">${cfg.diario ? '' : `a ${cfg.meta}`}</span><b class="pts" id="p1">0</b><span class="mt-el">${ctx.modo === 'bot' ? cara(cfg.rivalKey, true) : fotoDe(cfg.rival, 'xs')}</span></div>
      ${window.MODO_IA ? '<button class="icono ayuda-btn" id="mesaAyuda" aria-label="Ayuda con esta mano" title="Ayuda con esta mano">?</button>' : ''}
      <button class="icono" id="mesaSonido" aria-label="Sonido"><svg><use href="#i-${Sonido.cfg.mudo ? 'mudo' : 'sonido'}"/></svg></button></div>
    <div class="paño" id="paño">
      <div class="tabla" aria-hidden="true"><div class="tapa"></div></div>
      <div class="jugador arriba" id="jug1"><span class="anillo">${caraRival}<span class="es-mano" id="mano1">MANO</span></span><div class="info"><b class="elipsis">${esc(cfg.rival)}${ctx.modo === 'bot' && !window.MODO_IA ? ' <span class="chip">BOT</span>' : ''}</b><span class="chapa" id="chapa1"></span><span class="tanto" id="tanto1"></span></div>
        <div class="marca"><span class="anotador" id="a1"></span></div><div class="reloj-j" id="reloj1"><i></i></div></div>
      <div class="mano rival" id="manoRival"></div>
      <div class="centro" id="centro"></div>
      <div class="mano mia" id="manoMia"></div>
      <div class="jugador abajo" id="jug0"><span class="anillo">${avYo('m')}<span class="es-mano" id="mano0">MANO</span></span><div class="info"><b class="elipsis">${esc(E.apodo)}</b><span class="chapa" id="chapa0"></span><span class="tanto" id="tanto0"></span></div>
        <div class="marca"><span class="anotador" id="a0"></span></div><div class="reloj-j" id="reloj0"><i></i></div></div>
    </div>
    <div class="estado" id="estado"></div>
    <div class="acciones" id="acc"></div>
    <aside class="charla"><h3>La mesa</h3><div id="charlaLista"></div></aside>
  </div>`;
  $('#mesaSonido').onclick = () => configuracion('audio');
  $('#mesaAyuda')?.addEventListener('click', () => IA.ayuda());
  // tocar la mesa cuando terminó la mano = pasar a la que sigue sin esperar
  $('#paño').addEventListener('click', () => { if (P && P.manoTerminada && !P.fin && ctx.modo === 'bot') ctx.saltar = true; });
  if (!cfg.sigue || !P.manoTerminada) repartirSonido();
  globo(null, cfg.sigue ? 'Seguimos donde quedó' : cfg.diario ? 'Desafío del día' : '¡Arranca el partido!');
  charla(null, cfg.diario ? `${cfg.diario.manos} manos con las mismas cartas para todos` : `Partido a ${cfg.meta}${on ? ` · ${segJugada()} s por jugada` : ''}`);
  nuevaManoCharla();
  if (window.MODO_IA) IA.alSentarse(cfg);
  render();
  if (cfg.sigue && P.manoTerminada && !P.fin) { const yo = P; setTimeout(() => { if (P === yo) P.siguiente(); }, 900); }
}
function repartirSonido() {
  Sonido.efecto('mezclar', { vol: .8 });
  for (let i = 0; i < 6; i++) Sonido.efecto('tirar', { vol: .4, demora: 1.1 + i * 0.12, vel: 1.2 });
}

// ===== Reloj (solo online) =====
let relojK = null, relojFin = 0, relojInt = null, relojTic = 0;
function pararReloj() { clearInterval(relojInt); relojInt = null; relojK = null; pintarReloj(null, 0); }
const segJugada = () => (ctx && ctx.reloj) || RELOJ;
function pintarReloj(q, rest) {
  [0, 1].forEach(j => {
    const el = $('#reloj' + j); if (!el) return;
    const pct = j === q ? Math.max(0, rest / (segJugada() * 10)) : 0;
    el.classList.toggle('activo', j === q);
    el.classList.toggle('apurado', j === q && rest < 6000);
    el.firstElementChild.style.width = pct + '%';
    // el mismo tiempo se ve como un anillo que se vacía alrededor de la foto del que juega
    const an = $('#jug' + j); if (an && conReloj()) { an.style.setProperty('--p', pct); an.classList.toggle('apurado', j === q && rest < 6000); }
  });
}
function arrancarReloj() {
  if (!P || !conReloj() || P.fin || P.manoTerminada) return pararReloj();
  const q = P.quienActua(), k = `${P.log.length}-${q}-${P.mesa[0].length}${P.mesa[1].length}`;
  if (k === relojK) return;
  relojK = k; relojFin = Date.now() + segJugada() * 1000; clearInterval(relojInt);
  if (q === 0 && E.aj.vibrar && navigator.vibrate && document.visibilityState === 'visible') try { navigator.vibrate(40); } catch {}
  pintarReloj(q, segJugada() * 1000);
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
  ctx.auto = true; setTimeout(() => { if (ctx) ctx.auto = false; }, 0);
  const op = P.opciones(0);
  for (const k of ['flor', 'tanto', 'mejores', 'buenas', 'noquiero']) if (op.includes(k)) return P.accion(0, k);
  if (op.includes('jugar')) {
    const i = P.cartas[0].reduce((b, c, k, l) => (Truco.jerarquia(c) < Truco.jerarquia(l[b]) ? k : b), 0);
    return P.accion(0, 'jugar', i);
  }
  if (op.includes('mazo')) P.accion(0, 'mazo');
}
// Partido que se corta sin terminar: abandono o expulsión. Cuenta como perdido.
function terminarOnline(g, motivo) {
  if (!P || !ctx) return;
  if (ctx.modo === 'red' && typeof RED !== 'undefined') RED.abandonar();
  const pts = [...P.pts];
  E.pj++; E.abandonos++;
  if (ctx.t) T.cargarMio(ctx.t, pts[0], ctx.t.meta);
  if (ctx.modo === 'desafio') { E.desafios.p++; E.desafios.neto -= ctx.apuesta; }
  E.historial.unshift({ f: Date.now(), n: 0, motivo: `${motivo === 'expulsado' ? 'Expulsado por demora' : 'Abandono'} contra ${ctx.rival}` });
  guardar();
  pararMesa();
}

// giro chiquito y fijo para cada carta tirada (siempre el mismo para la misma carta)
const giro = c => { const h = [...String(c.id)].reduce((x, ch) => (x * 31 + ch.charCodeAt(0)) % 997, 7); return (h % 11) - 5; };
function globo(j, txt) {
  const paño = $('#paño'); if (!paño) return;
  // el canto cruza la mesa de lado a lado en una franja oscura, con el nombre de quien lo dice; uno por vez
  paño.querySelectorAll('.globo').forEach(g => g.remove());
  const g = document.createElement('div'); g.className = 'globo franja ' + (j === null ? 'sistema' : j ? 'arriba' : 'abajo');
  g.innerHTML = `${j === null ? '' : `<small>${j ? esc(ctx.rival) : 'VOS'}</small>`}<span>${esc(txt)}</span>`;
  paño.append(g); setTimeout(() => g.remove(), j === null ? 1500 : 1700);
  // y un globito blanco al lado de la cara de quien lo dijo, como en trucogame
  const jg = j === null ? null : $('#jug' + j);
  if (jg) { jg.querySelector('.dicho')?.remove(); const d = document.createElement('span'); d.className = 'dicho'; d.textContent = txt; jg.append(d); setTimeout(() => d.remove(), 2200); }
}
// Panel "La mesa": cada canto queda anotado con la cara de quien lo dijo, y las novedades de la mano en gris
function charla(j, txt) {
  if (!ctx) return;
  ctx.charla.push({ j, txt });
  const l = $('#charlaLista'); if (!l) return;
  const d = document.createElement('div');
  d.className = 'msj ' + (j === null ? 'sis' : j ? 'el' : 'yo');
  d.innerHTML = j === null ? `<span>${esc(txt)}</span>`
    : `${j ? (ctx.modo === 'bot' ? cara(ctx.rivalKey, true) : fotoDe(ctx.rival, 'xs')) : avYo('xs')}<div><small>${esc(j ? ctx.rival : E.apodo)}</small><b>${esc(txt)}${!j && ctx.auto ? ' <em class="auto">(respuesta automática)</em>' : ''}</b></div>`;
  l.append(d);
  while (l.children.length > 60) l.firstElementChild.remove();
  l.scrollTop = l.scrollHeight;
}
function chapa(j, txt) { const e = $('#chapa' + j); if (!e) return; e.textContent = txt; e.classList.remove('nueva'); void e.offsetWidth; e.classList.add('nueva'); }
function nuevaManoCharla() {
  if (!P) return;
  charla(null, `${P.maxManos ? `Mano ${P.nMano} de ${P.maxManos}` : 'Nueva mano'} · es mano ${P.manoDe ? ctx.rival : 'vos'}`);
  const mt = $('#mtMeta'); if (mt && P.maxManos) mt.textContent = `mano ${P.nMano}/${P.maxManos}`;
  [0, 1].forEach(j => { const e = $('#chapa' + j); if (e) e.textContent = ''; });
}
// Voces formales: solo el canto, sin "papá" ni chicanas (pedido 16/12)
const CANTO_VOZ = { 'ENVIDO!': 'envido', 'REAL ENVIDO!': 'real', 'FALTA ENVIDO!': 'falta', 'TRUCO!': 'truco', 'RETRUCO!': 'retruco',
  'VALE CUATRO!': 'vale4', QUIERO: 'quiero', 'NO QUIERO': 'noquiero', 'ME VOY AL MAZO': 'mazo', 'FLOR!': 'flor', 'CON FLOR!': 'conflor',
  'PRIMERO ENVIDO!': 'envido', 'PRIMERO REAL ENVIDO!': 'real', 'PRIMERO FALTA ENVIDO!': 'falta' };
const vozDe = j => (j === 1 ? ctx.voz : miVozEn([ctx.voz]));
const TEXTO_CANTO = { 'ENVIDO!': 'Envido', 'REAL ENVIDO!': 'Real envido', 'FALTA ENVIDO!': 'Falta envido', 'TRUCO!': 'Truco', 'RETRUCO!': 'Quiero retruco',
  'VALE CUATRO!': 'Quiero vale cuatro', QUIERO: 'Quiero', 'NO QUIERO': 'No quiero', 'ME VOY AL MAZO': 'Me voy al mazo', 'FLOR!': 'Flor', 'CON FLOR!': 'Con flor',
  // contra un truco en la primera: "el envido está primero" ya es cantar envido (18/12)
  'PRIMERO ENVIDO!': 'Pará, el envido está primero', 'PRIMERO REAL ENVIDO!': 'Pará, real envido', 'PRIMERO FALTA ENVIDO!': 'Pará, falta envido' };

// El que ganó el envido muestra sus cartas en la mesa (18/12). Rehecho 23/12 ("la animación del envido en mesa es
// bastante fea"): sin franja negra encima de las cartas. Las que tenía en la mano vuelan a la mesa (las del rival
// se dan vuelta en el aire), las que ya había tirado se levantan de su baza, quedan en abanico de su lado y arriba
// aparece una chapa dorada con los tantos.
function mostrarTantos(mu) {
  const pa = $('#paño'); if (!pa || !mu) return;
  const mano = $(mu.j ? '#manoRival' : '#manoMia');
  const enMano = P.cartas[mu.j].map(c => c.id);
  const desde = {};
  [...mano.querySelectorAll('.carta')].forEach((x, i) => { if (enMano[i] !== undefined) desde[enMano[i]] = { r: x.getBoundingClientRect(), dorso: !!mu.j }; });
  $('#centro').querySelectorAll('.carta[data-id]').forEach(x => {
    if (mu.cartas.some(c => String(c.id) === x.dataset.id)) { desde[x.dataset.id] = { r: x.getBoundingClientRect(), dorso: false }; x.classList.add('del-tanto'); }
  });
  $('#centro').classList.add('con-tanto');
  // la mano ya terminó: la mano del que muestra se vacía y sus cartas del tanto pasan a la mesa
  mano.innerHTML = '';
  pa.querySelector('.tanto-mesa')?.remove();
  const n = mu.cartas.length, quien = mu.j ? esc(ctx.rival) : 'Vos';
  pa.insertAdjacentHTML('beforeend', `<div data-tanto="${mu.tanto}" class="tanto-mesa tm2 ${mu.j ? 't-arriba' : 't-abajo'}">
    <div class="tm-chapa"><b>${mu.tanto}</b><span>${quien}<br>en mesa</span></div>
    <div class="tm-cartas">${mu.cartas.map((c, i) => `<img class="carta" data-id="${c.id}" style="--rot:${(i - (n - 1) / 2) * 9}deg;--alto:${Math.abs(i - (n - 1) / 2) * 7}px" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`).join('')}</div></div>`);
  const tm = pa.querySelector('.tanto-mesa');
  tm.querySelectorAll('.carta').forEach((el, i) => { const d = desde[el.dataset.id]; if (d) volar(el, d.r, { dorso: d.dorso, dur: 560, demora: 120 + i * 140 }); });
  Sonido.efecto('tirar', { vol: .5, demora: .15 });
}

function alEvento(ev) {
  if (!P) return;
  if (ev.tipo === 'mano') nuevaManoCharla();
  if (ev.tipo === 'canto') {
    globo(ev.j, TEXTO_CANTO[ev.txt] || ev.txt);
    charla(ev.j, TEXTO_CANTO[ev.txt] || ev.txt);
    if (/^PRIMERO/.test(ev.txt)) { const e = $('#chapa' + (1 - ev.j)); if (e) e.textContent = ''; } // el truco quedó anulado
    chapa(ev.j, { 'RETRUCO!': 'Retruco', 'VALE CUATRO!': 'Vale cuatro', 'ME VOY AL MAZO': 'Al mazo', 'PRIMERO ENVIDO!': 'Envido', 'PRIMERO REAL ENVIDO!': 'Real envido', 'PRIMERO FALTA ENVIDO!': 'Falta envido' }[ev.txt] || TEXTO_CANTO[ev.txt] || ev.txt);
    if (CANTO_VOZ[ev.txt]) Sonido.voz(vozDe(ev.j), CANTO_VOZ[ev.txt]);
    if (/TRUCO|VALE|FLOR/.test(ev.txt)) Sonido.efecto('canto', { vol: .7 });
  }
  if (ev.tipo === 'jugada') Sonido.efecto(Truco.jerarquia(ev.c) >= 12 ? 'tirar_fuerte' : 'tirar', { vol: .85 });
  if (ev.tipo === 'baza' && ev.gana !== 'p') setTimeout(() => Sonido.efecto(ev.gana === 0 ? 'gana_baza' : 'pierde_baza', { vol: .3 }), 250);
  if (ev.tipo === 'tanto') {
    // cada uno canta sus tantos con su botón: "27", "30 son mejores" o "son buenas" (nunca los que perdió)
    const tx = ev.dice === 'n' ? `Tengo ${ev.n}` : ev.dice === 'm' ? `${ev.n} son mejores` : 'Son buenas';
    Sonido.voz(vozDe(ev.j), ev.dice === 'buenas' ? 'buenas' : (ev.dice === 'n' ? 't' : 'm') + ev.n, { espera: 8000 });
    globo(ev.j, tx); charla(ev.j, tx);
    const e = $('#tanto' + ev.j); if (e) e.textContent = ev.dice === 'n' ? `${ev.n} de envido` : tx;
  }
  if (ev.tipo === 'flor') {
    const tx = `Flor para ${ev.gana ? ctx.rival : 'vos'} · +${ev.p}`;
    charla(null, ev.ambas ? `Las dos con flor: ${ev.tantos[0]} contra ${ev.tantos[1]}` : tx); if (ev.ambas) charla(null, tx);
    setTimeout(() => { $('#estado') && ($('#estado').textContent = tx); }, 20);
    const e = $('#tanto' + ev.gana); if (e) e.textContent = `Flor de ${ev.tantos[ev.gana]}`;
  }
  if (ev.tipo === 'envido') charla(null, `Envido para ${ev.gana ? ctx.rival : 'vos'} · +${ev.q}`);
  if (ev.tipo === 'envido') setTimeout(() => { $('#estado') && ($('#estado').textContent = `Envido para ${ev.gana ? ctx.rival : 'vos'} · +${ev.q}`); }, 20);
  if (ev.tipo === 'finmano') {
    render();
    pararReloj();
    $('#estado').textContent = `${ev.gana ? ctx.rival : 'Vos'} +${ev.p}${ctx.modo === 'bot' ? ' · tocá la mesa y seguimos' : ''}`;
    charla(null, `Mano para ${ev.gana ? ctx.rival : 'vos'} · +${ev.p}`);
    // el motor suma los puntos justo después de avisar: se actualiza el tanteador en cuanto los suma
    setTimeout(() => { if (P && $('#p0')) [0, 1].forEach(j => { $('#p' + j).textContent = P.pts[j]; $('#a' + j).innerHTML = anotador(P.pts[j], P.maxManos ? 30 : P.meta); }); }, 0);
    const pe = $('#p' + ev.gana); if (pe) { pe.classList.remove('sube'); void pe.offsetWidth; pe.classList.add('sube'); }
    Sonido.efecto('punto', { vol: .5 });
    if (ev.muestra) setTimeout(() => mostrarTantos(ev.muestra), 500);
    if (ev.gana === 0 && P.truco.nivel >= 1 && P.bazas.length && ctx.modo !== 'bot') avanceMision('truco');
    const yo = P, desde = Date.now(), minimo = ev.muestra ? 3600 : 2400; // que se vean las cartas de la última baza
    const espera = () => setTimeout(() => {
      if (P !== yo || P.fin) return;
      if (!(ctx.saltar && Date.now() - desde > 500) && (Sonido.hablando() || Date.now() - desde < minimo)) return espera();
      ctx.saltar = false; envAbierto = false;
      ['#tanto0', '#tanto1'].forEach(s => { const e = $(s); if (e) e.textContent = ''; });
      P.siguiente(); repartirSonido();
    }, ctx.modo === 'bot' ? 200 : 400);
    espera();
    if (window.MODO_IA) { setTimeout(() => { if (P === yo) ctx.hist.push([...P.pts]); }, 0); IA.evento(ev); }
    return;
  }
  if (window.MODO_IA) IA.evento(ev);
  if (ev.tipo === 'fin') {
    // si el partido se define con los tantos, el que ganó también los muestra
    if (window.MODO_IA && P.env.dichos && !P.manoTerminada) { const w = P.env.dichos.gana; setTimeout(() => { if (P) mostrarTantos({ j: w, cartas: Truco.cartasDelTanto(P.inicial[w]), tanto: P.envidoTengo[w] }); }, 450); } charla(null, ev.gana === null ? 'Terminó empatado' : `${ctx.diario ? 'Fin del desafío' : 'Fin del partido'}: ${ev.gana ? `ganó ${ctx.rival}` : 'ganaste vos'}`); pararReloj(); { const yo = P; setTimeout(() => { if (P === yo) finPartido(ev.gana); }, window.MODO_IA ? (ctx.diario ? 700 : 2600) : 1400); } }
  render();
}

// Vuelo de una carta: arranca donde estaba (rect "desde") y aterriza en su lugar actual, con un arco, un giro y la
// sombra que se achica al apoyarse. Con dorso: sale boca abajo y se da vuelta a mitad de camino.
const VUELO = 460, vuelos = {};
function volar(el, desde, { dorso = false, dur = VUELO, demora = 0, giro, ya = 0 } = {}) {
  if (document.body.classList.contains('sin-anim') || !el.animate) return null;
  const a = el.getBoundingClientRect(); if (!a.width || !desde.width) return null;
  // una imagen que todavía no cargó mide 0 de alto: se usa la proporción de la carta
  const alto = r => r.height || r.width * 1.54;
  const dx = desde.left + desde.width / 2 - (a.left + a.width / 2), dy = desde.top + alto(desde) / 2 - (a.top + alto(a) / 2);
  const s = desde.width / a.width, g = giro ?? (dx > 0 ? 14 : -14);
  el.style.animation = 'none';
  const sombra = '0 22px 26px rgba(0,0,0,.45)';
  const ry = v => dorso ? ` rotateY(${v}deg)` : '';
  const kf = [
    { transform: `translate(${dx}px,${dy}px) rotate(${g * .4}deg) scale(${s})${ry(0)}`, boxShadow: sombra, offset: 0 },
    { transform: `translate(${dx * .45}px,${dy * .45 - 26}px) rotate(${-g * .6}deg) scale(${(s + 1.18) / 2})${ry(90)}`, boxShadow: sombra, offset: .5 },
    { transform: `translate(0px,-3px) rotate(${g * .08}deg) scale(1.04)${ry(0)}`, offset: .82 },
    { transform: `translate(0px,0px) rotate(0deg) scale(1)${ry(0)}` }];
  const real = el.getAttribute('src');
  const vuelta = demora - ya + dur * .5;
  if (dorso && vuelta > 0) { el.src = DORSO; setTimeout(() => { el.src = real; }, vuelta); }
  const an = el.animate(kf, { duration: dur, delay: demora - ya, easing: 'cubic-bezier(.25,.8,.3,1)', fill: 'backwards' });
  el.style.position = 'relative'; el.style.zIndex = 40; // que vuele por encima de las otras cartas
  an.onfinish = an.oncancel = () => { el.style.animation = ''; el.style.zIndex = ''; el.style.position = ''; };
  return an;
}

const ETIQ = { envido: 'Envido', real: 'Real envido', falta: 'Falta envido', quiero: 'Quiero', noquiero: 'No quiero', mazo: 'Al mazo' };
function render() {
  if (!P || !$('#paño')) return;
  [0, 1].forEach(j => { $('#p' + j).textContent = P.pts[j]; $('#a' + j).innerHTML = anotador(P.pts[j], P.maxManos ? 30 : P.meta); });
  const reparte = manoAnimada !== P.inicial; manoAnimada = P.inicial;
  const anim = i => (reparte ? ` reparte" style="animation-delay:${.15 + i * .1}s` : '');
  // dónde estaban las cartas en la mano antes de redibujar: la que se tira sale volando desde ahí (pedido 23/12)
  const antes = { mia: {}, rival: [...document.querySelectorAll('#manoRival .carta')].map(x => x.getBoundingClientRect()) };
  document.querySelectorAll('#manoMia .carta[data-id]').forEach(x => antes.mia[x.dataset.id] = x.getBoundingClientRect());
  ['#manoRival', '#manoMia'].forEach(s => $(s).classList.remove('mostrando')); $('#centro').classList.remove('con-tanto');
  if (!P.manoTerminada) $('#paño .tanto-mesa')?.remove();
  $('#manoRival').innerHTML = P.cartas[1].map((_, i) => `<img class="carta${anim(i * 2)}" src="${DORSO}" alt="">`).join('');
  const puede = P.opciones(0).includes('jugar');
  const mm = $('#manoMia');
  mm.classList.toggle('puede', puede);
  mm.innerHTML = P.cartas[0].map((c, i) => `<img class="carta${anim(i * 2 + 1)}" data-i="${i}" data-id="${c.id}" src="${carta(c)}" alt="${Truco.nombreCarta(c)}"${puede ? ` role="button" tabindex="0" aria-label="Tirar el ${Truco.nombreCarta(c)}"` : ''}>`).join('');
  mm.querySelectorAll('.carta').forEach(im => im.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); im.click(); } });
  mm.querySelectorAll('.carta').forEach(im => im.onclick = () => { if (P.opciones(0).includes('jugar')) { ctx.demoras = 0; P.accion(0, 'jugar', +im.dataset.i); } });
  if (!P.mesa[0].length && !P.mesa[1].length) vistas.clear();
  $('#centro').innerHTML = [0, 1, 2].map(k => {
    const a = P.mesa[1][k], b = P.mesa[0][k], r = P.bazas[k];
    const im = (c, gano, de, x = '') => c ? `<img class="carta ${vistas.has(c.id) ? '' : 'tirada ' + de} ${gano ? 'gano' : ''}${x}" data-id="${c.id}" style="--g:${giro(c)}deg" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">` : '<div class="vacia"></div>';
    const pe = (c, j) => r !== undefined && r !== 'p' && r !== j ? ' perdio' : '';
    return `<div class="baza${r === 1 ? ' arriba-gana' : ''}">${im(a, r === 1, 'de-arriba', pe(a, 1))}<div class="res">${r === undefined ? '' : r === 'p' ? 'parda' : r === 0 ? 'tuya' : 'suya'}</div>${im(b, r === 0, 'de-abajo', pe(b, 0))}</div>`;
  }).join('');
  // la carta nueva vuela desde la mano de quien la tiró hasta su lugar en la mesa (la del rival se da vuelta en el aire)
  // Ojo: render() corre varias veces seguidas tras una jugada y rehace la mesa; el vuelo se guarda y se retoma
  // donde iba (por eso antes la animación de tirar no se veía nunca).
  $('#centro').querySelectorAll('.carta[data-id]').forEach(el => {
    const id = el.dataset.id;
    if (el.classList.contains('tirada') && !vuelos[id]) {
      const mia = el.classList.contains('de-abajo');
      const r = mia ? antes.mia[id] : antes.rival[Math.floor(antes.rival.length / 2)];
      if (r) vuelos[id] = { r, dorso: !mia, t0: performance.now() };
    }
    const v = vuelos[id]; if (!v) return;
    const ya = performance.now() - v.t0;
    if (ya < VUELO) volar(el, v.r, { dorso: v.dorso, ya }); else delete vuelos[id];
  });
  [...P.mesa[0], ...P.mesa[1]].forEach(c => vistas.add(c.id));

  // Botones en tres columnas fijas: Quiero a la izquierda, cantos (envido, truco, retruco, vale cuatro) en el medio,
  // No quiero / Al mazo SIEMPRE a la derecha de todo.
  const op = P.opciones(0);
  const nivelSig = (P.truco.pend ? P.truco.pend.nivel : P.truco.nivel) + 1;
  const NT = ['', 'Truco', 'Retruco', 'Vale cuatro'];
  const b = (o, txt, cls) => `<button class="btn ${cls}" data-o="${o}">${txt}</button>`;
  const env = op.filter(o => ['envido', 'real', 'falta'].includes(o));
  const medio = [];
  // un solo botón Envido: al apretarlo saltan envido, real envido y falta envido (pedido 18/12)
  if (!env.length) envAbierto = false;
  // botonera como trucogame (18/12): pastillas en una fila, solo lo que se puede; envido, real y falta sueltos
  // Respondiendo (hay Quiero): todos los botones a la vista, como en trucogame (Valentín 26/12: nada de "Subir").
  // Orden: Quiero a la izquierda, los cantos al medio y No quiero siempre a la derecha.
  const junta = env.length && op.includes('quiero');
  const etEnv = o => P.truco.pend && o === 'envido' ? 'El envido está primero' : ETIQ[o];
  const fila = junta ? [] : env.map(o => b(o, etEnv(o), 'canto'));
  if (op.includes('quiero')) fila.push(b('quiero', 'Quiero', 'verde'));
  if (junta) env.forEach(o => fila.push(b(o, etEnv(o), 'canto')));
  if (!op.includes('quiero') && op.includes('mejores')) fila.push(b('mejores', `${P.envidoTengo[0]} son mejores`, 'verde'));
  if (op.includes('flor')) fila.push(b('flor', 'Flor', 'amarillo flor-btn'));
  if (op.includes('truco') || op.includes('subir')) fila.push(b(op.includes('subir') ? 'subir' : 'truco', NT[nivelSig], 'amarillo'));
  if (op.includes('tanto')) fila.push(b('tanto', `Tengo ${P.envidoTengo[0]}`, 'amarillo'));
  const soloBuenas = op.length === 1 && op[0] === 'buenas'; // perdiste el envido: se dice solo, sin botón
  if (op.includes('noquiero')) fila.push(b('noquiero', 'No quiero', 'rojo'));
  else if (op.includes('buenas') && !soloBuenas) fila.push(b('buenas', 'Son buenas', 'canto'));
  else if (op.includes('mazo')) fila.push(b('mazo', 'Al mazo', 'rojo mazo'));
  $('#acc').classList.add('pills'); $('#acc').classList.toggle('muchas', fila.length >= 5);
  $('#acc').innerHTML = fila.length ? `<div class="fila-pill${junta ? ' junta' : ''}">${fila.join('')}</div>` : '';
  $('#acc').querySelectorAll('[data-o]').forEach(x => x.onclick = () => { envAbierto = false; ctx.demoras = 0; P.accion(0, x.dataset.o); });
  // si perdiste el envido no hay nada que elegir: se dice "son buenas" solo
  if (op.length === 1 && op[0] === 'buenas') { const yo = P; setTimeout(() => { if (P === yo && P.opciones(0).join() === 'buenas') { ctx.auto = true; P.accion(0, 'buenas'); ctx.auto = false; } }, 900); }

  const est = $('#estado');
  if (!P.manoTerminada && !P.fin) {
    const quien = P.quienActua();
    if (P.env.canto && quien === 0) est.textContent = P.env.canto.fase === 'mano' ? `Quisieron. Cantá tus tantos: tenés ${P.envidoTengo[0]}` : `${ctx.rival} dijo ${P.envidoTengo[1]} · vos tenés ${P.envidoTengo[0]}`;
    else if (P.env.pend && quien === 0) est.textContent = `Te cantaron ${P.env.pend.cadena.map(x => ETIQ[x].toLowerCase()).join(' + ')} · tenés ${P.envidoTengo[0]}`;
    else if (P.truco.pend && quien === 0) est.textContent = `Te cantaron ${NT[P.truco.pend.nivel].toLowerCase()}`;
    else if (quien === 0 && P.opciones(0).includes('flor')) est.textContent = `¡Tenés flor de ${P.florTengo[0]}! Cantala antes de tirar`;
    else if (quien === 0) est.textContent = `Te toca${P.truco.nivel ? ` · en juego: ${NT[P.truco.nivel].toLowerCase()}` : !P.env.hecho ? ` · tenés ${P.envidoTengo[0]} de envido` : ''}`;
    else if (!est.textContent.startsWith('Envido')) est.textContent = `${ctx.modo === 'bot' ? 'Piensa' : 'Juega'} ${ctx.rival}…`;
  }
  const q = P.manoTerminada || P.fin ? null : P.quienActua();
  [0, 1].forEach(j => {
    $('#mano' + j)?.classList.toggle('si', P.manoDe === j);
    const jg = $('#jug' + j); if (!jg) return;
    jg.classList.toggle('turno', q === j);
    if (!conReloj()) jg.style.setProperty('--p', q === j ? 100 : 0); // en práctica el anillo solo marca de quién es el turno
  });
  arrancarReloj();
  if (window.MODO_IA) IA.guardarPartido();
  turnoBot();
}
function turnoBot() {
  if (ctx && ctx.modo === 'red') return; // juega la otra persona desde su casa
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

// Fin de partido en copa (como trucogame): cómo quedás en la copa y un comentario de cómo jugaste. Textos propios.
const COMENTA = {
  paliza: ['Paliza: no le diste ni un respiro.', 'Lo pasaste por arriba de punta a punta.', 'Manejaste la mesa de principio a fin.'],
  bien: ['Partido sólido: supiste cuándo apretar.', 'Bien jugado, no regalaste nada.', 'Buena lectura de las manos, así se gana.'],
  justo: ['Lo sacaste con lo justo: sangre fría al final.', 'Sufrido, pero adentro.', 'Se definió al final y estuviste firme.'],
  cerca: ['Se escapó por una mano.', 'Estuvo ahí: faltó un poco de suerte.', 'Partido parejo hasta el final.'],
  mal: ['No fue tu día: se vuelve más fuerte.', 'El rival estuvo fino esta vez.', 'Para revisar los cantos y volver.'],
};
const alAzar = a => a[Math.random() * a.length | 0];
function textoCopa(t, gane, pts) {
  const d = Math.abs(pts[0] - pts[1]);
  const com = alAzar(gane ? (d >= 8 ? COMENTA.paliza : d >= 3 ? COMENTA.bien : COMENTA.justo) : (d < 3 ? COMENTA.cerca : COMENTA.mal));
  let fase = '';
  if (t.fase === 'grupos') {
    const mg = miGrupo(t); if (!mg) return { fase, com };
    const p = mg.tb[mg.pos - 1].pts, quedan = 3 - t.fecha;
    if (quedan > 0) fase = `Vas ${mg.pos}º en el Grupo ${mg.g.letra} con ${p} punto${p === 1 ? '' : 's'}. Queda${quedan === 1 ? '' : 'n'} ${quedan} fecha${quedan === 1 ? '' : 's'}.`;
    else if (mg.g.partidos.some(x => x.ra === null)) fase = `Vas ${mg.pos}º en el Grupo ${mg.g.letra}. Falta que termine el otro partido del grupo para saber si pasás.`;
    else fase = mg.pos <= 2 ? `Terminaste ${mg.pos}º en el Grupo ${mg.g.letra}: pasás a la segunda fase.` : `Terminaste ${mg.pos}º en el Grupo ${mg.g.letra}: quedaste afuera.`;
  } else if (t.fase === 'llaves') {
    const r = t.llaves[t.ronda], L = r.length;
    if (!r.some(p => p.a === T.YO || p.b === T.YO)) fase = gane ? 'Te quedaste con el tercer puesto.' : 'Terminaste cuarto.';
    else if (L === 1) fase = gane ? 'Ganaste la final: la copa es tuya.' : 'Perdiste la final: sos subcampeón.';
    else if (gane) fase = `Pasaste a ${L === 2 ? 'la final' : L === 4 ? 'la semifinal' : T.RONDAS[L].toLowerCase()}.`;
    else fase = L === 2 && t.tercero_activo ? 'Te queda el partido por el tercer puesto.' : `Quedaste afuera en ${T.RONDAS[L * 2].toLowerCase()}.`;
  }
  return { fase, com };
}
function finPartido(g) {
  if (!P || !ctx) return;
  if (window.MODO_IA) return IA.finPartido(g);
  const pts = [...P.pts], c = ctx, gane = g === 0;
  let extra = '';
  if (c.modo === 'bot') { E.practica.pj++; if (gane) E.practica.pg++; extra = 'Práctica: no suma al ranking';
    if (window.MODO_IA) { const r = (E.ia ||= {})[c.rivalKey] ||= { pj: 0, pg: 0 }; r.pj++; if (gane) r.pg++; extra = `Contra ${PERSONAJES[c.rivalKey].nombre}: ganaste ${r.pg} de ${r.pj}`; } }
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
  const tc = c.t ? textoCopa(c.t, gane, pts) : null;
  if (c.modo !== 'bot') avisar('partidas', `${gane ? 'Ganaste' : 'Perdiste'} ${pts[0]} a ${pts[1]} contra ${c.rival}`, `${c.etapa}. ${extra}.`);
  P = null; pararReloj();
  if (gane) { Sonido.efecto('victoria'); }
  else Sonido.efecto('derrota', { vol: .8 });
  const rivalCara = c.modo === 'bot' ? cara(c.rivalKey) : fotoDe(c.rival, 'g');
  const botones = c.t ? `<button class="btn amarillo ancho" data-cerrar id="volver">Volver a la copa</button>`
    : c.modo === 'bot' ? `<button class="btn amarillo ancho" data-cerrar id="otra">Revancha</button><a class="btn fantasma ancho" data-cerrar href="${window.MODO_IA ? '#/' : '#/practica'}">${window.MODO_IA ? 'Cambiar de rival' : 'Otra máquina'}</a>`
    : c.modo === 'red' ? `<a class="btn amarillo ancho" data-cerrar href="#/red">Jugar otra</a><a class="btn fantasma ancho" data-cerrar href="#/">Volver al inicio</a>`
    : c.modo === 'desafio' ? `<a class="btn amarillo ancho" data-cerrar href="#/desafio">Otro desafío</a><a class="btn fantasma ancho" data-cerrar href="#/online">Volver</a>`
    : `<button class="btn amarillo ancho" data-cerrar id="revancha">Pedir revancha</button><button class="btn fantasma ancho" data-cerrar id="otraOn">Buscar otro rival</button><a class="btn fantasma ancho" data-cerrar href="#/online">Volver</a>`;
  const d = modal(`<div class="res-cab ${gane ? 'gane' : ''}"><div class="jug-r">${avYo('g')}<small>${esc(E.apodo)}</small></div>
      <div class="marc-g">${pts[0]}<span>–</span>${pts[1]}</div><div class="jug-r">${rivalCara}<small class="elipsis">${esc(c.rival)}</small></div></div>
    <div class="fin-tit ${gane ? 'victoria' : 'derrota'}"><b>${gane ? '¡Victoria!' : 'Derrota'}</b><span>${gane ? `Le ganaste a ${esc(c.rival)}` : `Perdiste con ${esc(c.rival)}`}</span></div>
    ${tc ? `<div class="fin-copa"><b>${esc(tc.fase)}</b><p>${esc(tc.com)}</p></div>` : ''}
    <p class="gris chico">${gane || tc ? '' : 'La próxima es tuya. '}${extra}</p>
    ${gane && c.modo !== 'bot' ? `<a class="btn verde ancho" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(`Le gané ${pts[0]} a ${pts[1]} a ${c.rival} en Proyecto Truco 🃏 ¿Te animás?`)}">Compartir por WhatsApp</a>` : ''}
    ${botones}`, null, true);
  d.classList.add(gane ? 'fin-gane' : 'fin-perdi');
  if (gane) papelitos(document.body);
  d.querySelector('#otra')?.addEventListener('click', () => arrancarMesa({ ...c }));
  d.querySelector('#otraOn')?.addEventListener('click', () => mesa('online', String(c.meta)));
  d.querySelector('#revancha')?.addEventListener('click', () => pedirRevancha(c));
  d.querySelector('#volver')?.addEventListener('click', () => { volverCopa = c.t.id; location.hash = `#/torneo/${c.t.id}`; });
}

// ===== Configuración (engranaje de arriba): apariencia, sonido, accesibilidad y avisos =====
E.aj = Object.assign({ tema: 'clasico', mesa3d: true, anim: true, letra: 'normal', botones: 'normal', vibrar: true, atajos: true }, E.aj || {});
const TEMAS = { clasico: 'Clásico', fiestas: 'Fiestas', noche: 'Noche azul' };
function aplicarAjustes() {
  const b = document.body, a = E.aj;
  Object.keys(TEMAS).forEach(t => b.classList.toggle('tema-' + t, a.tema === t && t !== 'clasico'));
  b.classList.toggle('plana', !a.mesa3d);
  b.classList.toggle('sin-anim', !a.anim);
  b.classList.toggle('letra-grande', a.letra === 'grande');
  b.classList.toggle('letra-mas', a.letra === 'mas');
  b.classList.toggle('botones-grandes', a.botones === 'grandes');
}
function configuracion(abrir = 'apariencia') {
  const a = E.aj, c = Sonido.cfg;
  const sw = (id, on) => `<input type="checkbox" class="sw" id="${id}" ${on ? 'checked' : ''}>`;
  const op = (k, lista) => `<div class="opciones" data-aj="${k}">${Object.entries(lista).map(([v, n]) => `<button data-v="${v}" class="${a[k] === v ? 'activo' : ''}">${n}</button>`).join('')}</div>`;
  const sec = (k, ic, tit, html) => `<details class="acordeon" data-sec="${k}" ${abrir === k ? 'open' : ''}><summary><span>${ic}</span>${tit}</summary><div class="lista ajustes">${html}</div></details>`;
  const m = modal(`<h2>Configuración</h2><div class="cfg">
    ${sec('apariencia', '🎨', 'Apariencia', `
      <label class="col">Tema ${op('tema', TEMAS)}</label>
      <label>Mesa en 3D <span class="gris chico">${a.mesa3d ? 'mesa redonda de madera' : 'paño plano'}</span>${sw('cMesa3d', a.mesa3d)}</label>`)}
    ${sec('audio', '🔊', 'Sonido', `
      <label>Música <input type="range" min="0" max="1" step="0.05" value="${c.musica}" data-s="musica"></label>
      <label>Efectos <input type="range" min="0" max="1" step="0.05" value="${c.efectos}" data-s="efectos"></label>
      <label>Voces <input type="range" min="0" max="1" step="0.05" value="${c.voces}" data-s="voces"></label>
      <label>Tu voz al cantar <select id="cMiVoz">${Object.entries(VOCES_JUGADOR).map(([k, v]) => `<option value="${k}" ${c.miVoz === k ? 'selected' : ''}>${v}</option>`).join('')}</select></label>
      <label>Silenciar todo ${sw('cMudo', c.mudo)}</label>`)}
    ${sec('acceso', '👁️', 'Accesibilidad', `
      <label>Animaciones ${sw('cAnim', a.anim)}</label>
      <label class="col">Tamaño de letra ${op('letra', { normal: 'Normal', grande: 'Grande', mas: 'Más grande' })}</label>
      <label class="col">Botones de la mesa ${op('botones', { normal: 'Normales', grandes: 'Grandes' })}</label>`)}
    ${sec('avisos', window.MODO_IA ? '💬' : '🔔', window.MODO_IA ? 'Chicanas y atajos' : 'Avisos y atajos', `
      ${window.MODO_IA ? `<label>Chicanas del rival <span class="gris chico">frases en el globito</span>${sw('cChicanas', a.chicanas !== false)}</label>` : ''}
      <label${window.MODO_IA ? ' hidden' : ''}>Vibrar cuando te toca <span class="gris chico">en el celu, partidas online</span>${sw('cVibrar', a.vibrar)}</label>
      <label>Atajos de teclado ${sw('cAtajos', a.atajos)}</label>
      <div class="atajos gris chico"><b>1 2 3</b> tirar carta · <b>T</b> truco / retruco · <b>E</b> envido · <b>R</b> real · <b>F</b> falta · <b>Q</b> quiero · <b>N</b> no quiero · <b>M</b> al mazo</div>`)}
    </div><button class="btn amarillo ancho" data-cerrar>Listo</button>`);
  m.querySelectorAll('details').forEach(d => d.addEventListener('toggle', () => { if (d.open) m.querySelectorAll('details').forEach(x => x !== d && (x.open = false)); }));
  m.querySelectorAll('[data-aj]').forEach(o => o.onclick = e => {
    const b = e.target.closest('button'); if (!b) return;
    a[o.dataset.aj] = b.dataset.v; guardar(); aplicarAjustes();
    o.querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b));
  });
  m.querySelectorAll('[data-s]').forEach(r => r.oninput = () => Sonido.set(r.dataset.s, +r.value));
  $('#cMiVoz', m).onchange = e => { Sonido.set('miVoz', e.target.value); if (e.target.value !== 'no') Sonido.voz(miVozEn(), 'truco'); };
  $('#cMudo', m).onchange = e => { Sonido.set('mudo', e.target.checked); const s = $('#mesaSonido'); if (s) s.innerHTML = `<svg><use href="#i-${e.target.checked ? 'mudo' : 'sonido'}"/></svg>`; };
  const tg = (id, k, txt) => { $('#' + id, m).onchange = e => { a[k] = e.target.checked; guardar(); aplicarAjustes(); if (txt) txt(e.target); }; };
  tg('cMesa3d', 'mesa3d', el => { el.previousElementSibling.textContent = el.checked ? 'mesa redonda de madera' : 'paño plano'; });
  tg('cAnim', 'anim'); if ($('#cChicanas', m)) tg('cChicanas', 'chicanas'); tg('cVibrar', 'vibrar'); tg('cAtajos', 'atajos');
}
document.getElementById('cfgBtn')?.addEventListener('click', () => configuracion());

// el menú de envido se cierra al tocar cualquier otro lado
document.addEventListener('click', e => { if (envAbierto && P && $('#acc') && !e.target.closest('.env-pop')) { envAbierto = false; render(); } });
// Atajos de teclado en la mesa (compu): 1-2-3 tiran carta, letras para los cantos
document.addEventListener('keydown', e => {
  if (!E.aj.atajos || !P || !$('#paño') || e.ctrlKey || e.metaKey || e.altKey || e.target.closest('input,select,textarea') || $('.modal')) return;
  const k = e.key.toLowerCase(), acc = $('#acc');
  const pulsar = sel => { const x = acc && acc.querySelector(sel); if (x) { x.click(); e.preventDefault(); return true; } return false; };
  if (['1', '2', '3'].includes(k)) { const c = $('#manoMia').querySelectorAll('.carta')[+k - 1]; if (c) { c.click(); e.preventDefault(); } return; }
  const directo = o => { if (!P.opciones(0).includes(o)) return false; envAbierto = false; ctx.demoras = 0; P.accion(0, o); e.preventDefault(); return true; };
  ({ t: () => pulsar('[data-o="truco"]') || pulsar('[data-o="subir"]'), e: () => pulsar('[data-o="envido"]') || directo('envido'),
    r: () => pulsar('[data-o="real"]') || directo('real'), f: () => pulsar('[data-o="falta"]') || directo('falta'), q: () => pulsar('[data-o="quiero"]') || pulsar('[data-o="mejores"]') || pulsar('[data-o="tanto"]'),
    n: () => pulsar('[data-o="noquiero"]') || pulsar('[data-o="buenas"]'), m: () => pulsar('[data-o="mazo"]') })[k]?.();
});

// ===== Salas del lobby: la gente online está repartida en salas; cada una tiene sus mesas abiertas =====
const SALAS = ['El Fogón', 'La Pulpería', 'El Almacén', 'Club del Barrio', 'La Cantina', 'La Peña', 'El Bodegón', 'Rancho Grande'];
E.salaLobby = SALAS.includes(E.salaLobby) ? E.salaLobby : SALAS[0];
function genteSalas() {
  // reparto que cambia de a poco con la hora (en el sitio real lo da el servidor)
  const tot = enLinea(), h = new Date().getHours(), m = Math.floor(new Date().getMinutes() / 10);
  const pesos = SALAS.map((_, i) => 1 + ((i * 37 + h * 11 + m * 5) % 9) / 6 + (i < 3 ? 1.2 : 0));
  const s = pesos.reduce((x, y) => x + y, 0);
  return SALAS.map((n, i) => ({ n, gente: Math.round(tot * pesos[i] / s) }));
}
function cambiarSala() {
  const l = genteSalas();
  const m = modal(`<h2>Cambiar de sala</h2><p class="gris chico">${fmt(enLinea())} jugando en ${SALAS.length} salas. Cada sala tiene sus propias mesas.</p>
    <div class="salas">${l.map(s => `<div class="sala-f ${s.n === E.salaLobby ? 'aca' : ''}"><span class="s-ic">🏠</span><span><b>${esc(s.n)}</b><br><span class="gris chico"><span class="punto"></span>${fmt(s.gente)} jugando</span></span>
      ${s.n === E.salaLobby ? '<span class="aca-chip">Estás acá</span>' : `<button class="btn verde chico" data-sala-l="${esc(s.n)}">Entrar</button>`}</div>`).join('')}</div>
    <button class="btn fantasma ancho" data-cerrar>Cerrar</button>`);
  m.querySelectorAll('[data-sala-l]').forEach(b => b.onclick = () => { E.salaLobby = b.dataset.salaL; guardar(); mesasAb = null; m.remove(); toast(`Entraste a ${esc(E.salaLobby)}`); online(); });
}
function campeonesSemana() {
  const desde = Date.now() - 7 * DIA, cuenta = {};
  E.campeones.filter(c => c.f >= desde).forEach(c => { const x = cuenta[c.nombre] ||= { nombre: c.nombre, v: 0, yo: c.yo }; x.v++; });
  const top = Object.values(cuenta).sort((a, b) => b.v - a.v).slice(0, 3);
  if (!top.length) return '';
  return `<a class="campeones" href="#/ranking/semana"><div class="c-tit"><b>Campeones de la semana</b><span class="gris chico">¿Querés estar acá? Ganá una copa ›</span></div>
    <div class="c-top">${top.map((f, i) => `<div class="c-j">${f.yo ? avYo('m') : fotoDe(f.nombre, 'm')}<span class="med">${['🥇', '🥈', '🥉'][i]}</span><b class="elipsis">${esc(f.nombre)}</b><span class="gris chico">${f.v} copa${f.v === 1 ? '' : 's'}</span></div>`).join('')}</div></a>`;
}

// ===== Aprender: reglas, valor de las cartas, envido, señas y anotador =====
const SEÑAS = [
  ['Ancho de espada', 'Levantar las dos cejas.'], ['Ancho de basto', 'Guiñar un ojo.'],
  ['Siete de espada', 'Torcer la boca para un costado.'], ['Siete de oro', 'Torcer la boca para el otro costado.'],
  ['Un tres', 'Morderse el labio de abajo.'], ['Un dos', 'Fruncir los labios, como tirando un beso.'],
  ['Ancho falso (oro o copa)', 'Abrir un poco la boca.'], ['Nada que sirva', 'Cerrar los ojos un momento.'],
  ['Tengo envido', 'Inclinar la cabeza para un costado.'], ['Tengo flor', 'Inflar los cachetes.'],
];
function aprender(tab = 'reglas') {
  const TABS = { reglas: 'Cómo se juega', cartas: 'Valor de las cartas', envido: 'El envido', senas: 'Señas', anotador: 'Anotador', preguntas: 'Preguntas' };
  if (!TABS[tab]) tab = 'reglas';
  const tabs = `<div class="tabs tabs-scroll">${Object.entries(TABS).map(([k, n]) => `<a class="${k === tab ? 'activo' : ''}" href="#/aprender/${k}">${n}</a>`).join('')}</div>`;
  const C = (n, p) => `<img class="carta-ap" src="${carta({ n, p })}" alt="${Truco.nombreCarta({ n, p })}">`;
  let cuerpo = '';
  if (tab === 'reglas') cuerpo = `<div class="reglas aprender">
    <div><b>El objetivo</b><span>Llegar primero a 15 o a 30 puntos. A 30, los primeros 15 son "las malas" y los otros 15 "las buenas".</span></div>
    <div><b>La mano</b><span>Se reparten 3 cartas a cada uno y se juegan hasta 3 rondas (bazas). Gana la mano el que gana 2 bazas. Si una baza sale parda (empate), define la siguiente; si empatan la primera, gana el que gane la segunda.</span></div>
    <div><b>Quién es mano</b><span>Va rotando. El mano tira primero y, si todo queda empatado, gana él.</span></div>
    <div><b>Truco</b><span>En cualquier momento podés cantar truco: si te lo quieren, la mano vale 2 puntos. Después se puede subir a retruco (3) y vale cuatro (4). Si no te lo quieren, ganás lo que valía antes.</span></div>
    <div><b>Envido</b><span>Solo en la primera baza, antes de tirar tu carta. Se apuesta a quién tiene más tantos: envido (2), real envido (3) y falta envido (lo que le falta al que va ganando). Mirá la pestaña "El envido".</span></div>
    <div><b>Irse al mazo</b><span>Si ves que perdés, te vas al mazo y el rival se lleva lo que estaba en juego. Si te vas en la primera, sin tirar y con el envido sin cantar, el rival suma 1 más.</span></div>
    <div><b>Flor</b><span>En las mesas "con flor", si tenés tres cartas del mismo palo la cantás antes de tirar tu primera carta y vale 3. Tapa al envido. Si los dos tienen flor, gana la más alta (20 más las tres cartas) y vale 6. ${window.MODO_IA ? 'La elegís en la portada, antes de jugar.' : 'La elegís al crear mesa o en Práctica.'}</span></div>
  </div><a class="btn amarillo ancho" style="margin-top:16px" href="${window.MODO_IA ? '#/' : '#/practica'}">${window.MODO_IA ? 'A jugar' : 'Practicar contra la máquina'}</a>`;
  if (tab === 'cartas') {
    const filas = [['Las bravas', [[1, 'e'], [1, 'b'], [7, 'e'], [7, 'o']], 'De mayor a menor: ancho de espada, ancho de basto, siete de espada y siete de oro.'],
      ['Los treses', [[3, 'e'], [3, 'b'], [3, 'o'], [3, 'c']], 'Valen todos igual.'], ['Los dos', [[2, 'e'], [2, 'b'], [2, 'o'], [2, 'c']], ''],
      ['Anchos falsos', [[1, 'o'], [1, 'c']], 'El as de oro y el de copa.'], ['Las figuras', [[12, 'e'], [11, 'b'], [10, 'o']], 'Rey (12), caballo (11) y sota (10), en ese orden.'],
      ['Sietes falsos', [[7, 'b'], [7, 'c']], 'Siete de basto y de copa.'], ['Las bajas', [[6, 'o'], [5, 'c'], [4, 'b']], '6, 5 y 4: el 4 es la carta más baja del mazo.']];
    cuerpo = `<p class="gris">De la más alta a la más baja. Las del mismo escalón empatan (parda).</p><div class="escalones">${filas.map(([t, cs, d], i) => `<div class="escalon-c"><span class="pos">${i + 1}</span><div class="cs">${cs.map(([n, p]) => C(n, p)).join('')}</div><div><b>${t}</b>${d ? `<br><span class="gris chico">${d}</span>` : ''}</div></div>`).join('')}</div>`;
  }
  if (tab === 'envido') cuerpo = `<div class="reglas aprender">
    <div><b>Dos del mismo palo</b><span>Sumás sus números y le agregás 20. Las figuras (10, 11 y 12) valen 0. Ejemplo: 6 y 5 de espada = 31.</span></div>
    <div><b>Las tres del mismo palo</b><span>Sin flor, contás las dos más altas para el envido. En mesas con flor, es flor: 20 más las tres.</span></div>
    <div><b>Todas de distinto palo</b><span>Vale tu carta más alta (sin contar figuras). Ejemplo: 7, 4 y rey de distinto palo = 7.</span></div>
    <div><b>El máximo</b><span>33: siete y seis del mismo palo.</span></div>
    <div><b>Quién canta primero</b><span>Si quieren el envido, el mano dice sus tantos. El otro dice los suyos si son mejores, o "son buenas". Si empatan, gana el mano.</span></div>
  </div>
  <h2>Practicá: ¿cuántos tenés?</h2><div class="card centro-txt envido-quiz"><div class="cs" id="qCartas"></div><div class="opciones centradas" id="qOps"></div><p class="chico" id="qRes"></p>
  <button class="btn fantasma" id="qOtra">Otra mano</button></div>`;
  if (tab === 'senas') cuerpo = `<p class="gris">En el 2 contra 2 y el 3 contra 3 se juega con señas para avisarle al compañero qué tenés. Estas son las más comunes, pero cada mesa puede tener las suyas: se arreglan antes de empezar.</p>
    <div class="lista">${SEÑAS.map(([c, s]) => `<div class="item"><b style="min-width:150px">${c}</b><span class="gris">${s}</span></div>`).join('')}</div>
    <p class="gris chico" style="margin-top:10px">Ojo: si el rival te ve la seña, también sabe lo que tenés. Por eso se hacen rápido y cuando no miran.</p>`;
  if (tab === 'anotador') {
    E.anot ||= { a: 0, b: 0, meta: 30 }; const an = E.anot;
    cuerpo = `<p class="gris">Para jugar con cartas de verdad: anotá los tantos como en el papel, de a cuadraditos de 5.</p>
    <div class="segmento" id="anMeta" style="margin-top:12px"><button data-v="15" class="${an.meta === 15 ? 'activo' : ''}">A 15</button><button data-v="30" class="${an.meta === 30 ? 'activo' : ''}">A 30</button></div>
    <div class="anot-papel">${['a', 'b'].map((k, i) => `<div class="anot-col"><b>${i ? 'Ellos' : 'Nosotros'}</b><div class="anot-n">${an[k]}</div><div class="anotador grande">${anotador(an[k], an.meta)}</div>
      <div class="anot-btns"><button class="btn fantasma" data-an="${k}" data-d="-1">−1</button><button class="btn amarillo" data-an="${k}" data-d="1">+1</button></div></div>`).join('')}</div>
    ${an.a >= an.meta || an.b >= an.meta ? `<div class="aviso" style="margin-top:12px">¡Ganaron ${an.a >= an.meta ? 'Nosotros' : 'Ellos'}!</div>` : ''}
    <button class="btn fantasma ancho" id="anCero" style="margin-top:14px">Empezar de cero</button>`;
  }
  if (tab === 'preguntas') cuerpo = `<div class="faq">${(window.MODO_IA ? IA.PREGUNTAS : PREGUNTAS).map(([q, a]) => `<details class="acordeon"><summary>${q}</summary><p>${a}</p></details>`).join('')}</div>
    ${window.MODO_IA ? '' : `<h2>Normas de la mesa</h2><ul class="normas">${NORMAS.map(n => `<li>${n}</li>`).join('')}</ul>`}`;
  app.innerHTML = `<h1>Aprender a jugar</h1><p class="sub">Todo lo que necesitás para sentarte a una mesa.</p>${window.MODO_IA ? `<a class="lec-link" href="#/leccion"><img src="${caraDe('nuevo')}" alt="" width="44" height="44"><div><b>¿Nunca jugaste?</b><span>Hacé tu primera mano, paso a paso</span></div><i aria-hidden="true">›</i></a>` : ''}${tabs}<div class="aprender-cuerpo">${cuerpo}</div>${pie()}`;
  if (tab === 'envido') {
    const mazo = []; ['e', 'b', 'o', 'c'].forEach(p => [1, 2, 3, 4, 5, 6, 7, 10, 11, 12].forEach(n => mazo.push({ n, p })));
    const nueva = () => {
      const m = [...mazo].sort(() => Math.random() - .5).slice(0, 3), ok = Truco.envido(m);
      const ops = new Set([ok]); while (ops.size < 4) { const x = Math.random() < .5 ? ok + azar([-7, -5, -3, -2, -1, 1, 2, 3, 5]) : azar([7, 20, 24, 27, 29, 31, 33]); if (x >= 0 && x <= 33 && (x <= 7 || x >= 20)) ops.add(x); }
      $('#qCartas').innerHTML = m.map(c => `<img class="carta-ap" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`).join('');
      $('#qRes').textContent = '';
      $('#qOps').innerHTML = [...ops].sort((x, y) => x - y).map(v => `<button data-v="${v}">${v}</button>`).join('');
      $('#qOps').onclick = e => { const b = e.target.closest('button'); if (!b) return; const bien = +b.dataset.v === ok;
        $('#qOps').querySelectorAll('button').forEach(x => { x.disabled = true; x.classList.toggle('activo', +x.dataset.v === ok); });
        $('#qRes').innerHTML = bien ? '<b style="color:var(--verde)">¡Bien! Son ' + ok + '.</b>' : `<b style="color:var(--rojo)">No: tenés ${ok}.</b>`; Sonido.efecto(bien ? 'canto' : 'clic', { vol: .5 }); };
    };
    $('#qOtra').onclick = nueva; nueva();
  }
  if (tab === 'anotador') {
    app.querySelectorAll('[data-an]').forEach(b => b.onclick = () => { const k = b.dataset.an; E.anot[k] = Math.max(0, Math.min(E.anot.meta, E.anot[k] + +b.dataset.d)); guardar(); aprender('anotador'); });
    $('#anMeta').onclick = e => { const b = e.target.closest('button'); if (!b) return; E.anot.meta = +b.dataset.v; E.anot.a = Math.min(E.anot.a, E.anot.meta); E.anot.b = Math.min(E.anot.b, E.anot.meta); guardar(); aprender('anotador'); };
    $('#anCero').onclick = () => { E.anot.a = 0; E.anot.b = 0; guardar(); aprender('anotador'); };
  }
}
rutas.aprender = aprender;

// Revancha online: le pedís al mismo rival otro partido con las mismas reglas; puede decir que no
function pedirRevancha(c) {
  const m = modal(`<div class="radar">${fotoDe(c.rival, 'g')}<i></i><i></i></div><h2>Le pediste la revancha a ${esc(c.rival)}…</h2><p class="gris" id="revTxt">Esperando que acepte</p>
    <button class="btn fantasma ancho" id="revNo">Cancelar</button>`, null, true);
  const t = setTimeout(() => {
    if (Math.random() < .72) { $('#revTxt', m).textContent = '¡Aceptó! Se reparte de nuevo.'; Sonido.efecto('canto', { vol: .6 }); setTimeout(() => { m.remove(); arrancarMesa({ ...c, sentarse: false, creada: false }); }, 1200); }
    else { m.remove(); toast(`${esc(c.rival)} no quiso la revancha`); location.hash = '#/online'; }
  }, 1800 + Math.random() * 2200);
  $('#revNo', m).onclick = () => { clearTimeout(t); m.remove(); location.hash = '#/online'; };
}
aplicarAjustes();

// ===== Ronda 6: bandeja de mensajes, música en la barra, ranking del día, próxima copa, preguntas =====

// --- Bandeja de mensajes: avisos del sitio (monedas, copas, partidas). Se guardan los últimos 60. ---
E.buzon ??= [{ id: 1, f: Date.now(), tipo: 'sitio', tit: '¡Bienvenido a Proyecto Truco!', txt: 'Acá te llegan los avisos: monedas que ganás, cómo te fue en las copas y en tus partidas. Tocá un mensaje para leerlo entero.', leido: false }];
const BUZON_TABS = { todos: 'Todos', monedas: 'Monedas', copas: 'Copas', partidas: 'Partidas' };
const ICONO_MSJ = { monedas: '🪙', copas: '🏆', partidas: '🃏', sitio: '📣' };
function avisar(tipo, tit, txt) {
  E.buzon ||= [];
  const id = (E.buzon[0]?.id || 0) + 1;
  E.buzon.unshift({ id, f: Date.now(), tipo, tit, txt, leido: false });
  E.buzon = E.buzon.slice(0, 60); guardar(); pintarSobre();
}
const sinLeer = () => (E.buzon || []).filter(m => !m.leido).length;
function pintarSobre() {
  const b = $('#buzonBtn'); if (!b) return;
  const n = sinLeer();
  b.querySelector('.badge')?.remove();
  if (n) b.insertAdjacentHTML('beforeend', `<span class="badge">${n > 99 ? '99+' : n}</span>`);
  b.setAttribute('aria-label', n ? `Mensajes, ${n} sin leer` : 'Mensajes');
}
function mensajes(tab = 'todos', idSel) {
  E.buzon ||= [];
  if (!BUZON_TABS[tab]) tab = 'todos';
  const lista = E.buzon.filter(m => tab === 'todos' || m.tipo === tab);
  const sel = E.buzon.find(m => m.id === +idSel);
  if (sel && !sel.leido) { sel.leido = true; guardar(); pintarSobre(); }
  const cuenta = k => { const n = E.buzon.filter(m => (k === 'todos' || m.tipo === k) && !m.leido).length; return n ? ` <span class="n">${n}</span>` : ''; };
  const fecha = f => new Date(f).toLocaleString('es-AR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
  app.innerHTML = `<div class="buzon ${sel ? 'con-sel' : ''}">
    <div class="buzon-lista">
      <h1 style="margin:0">Mensajes</h1>
      <div class="buzon-acc"><button class="link" id="leerTodo" ${sinLeer() ? '' : 'disabled'}>Marcar todo leído</button><button class="link" id="borrarLeidos">Borrar leídos</button></div>
      <div class="tabs tabs-scroll">${Object.entries(BUZON_TABS).map(([k, n]) => `<a class="${k === tab ? 'activo' : ''}" href="#/mensajes/${k}">${n}${cuenta(k)}</a>`).join('')}</div>
      <div class="msjs">${lista.length ? lista.map(m => `<a class="msj-it ${m.leido ? '' : 'nuevo'} ${sel && sel.id === m.id ? 'sel' : ''}" href="#/mensajes/${tab}/${m.id}">
          <span class="ic">${ICONO_MSJ[m.tipo] || '📣'}</span><span class="tx"><b class="elipsis">${esc(m.tit)}</b><span class="gris chico elipsis">${esc(m.txt)}</span></span><span class="gris chico">${hace(m.f)}</span></a>`).join('')
        : '<div class="vacio-msj">No hay mensajes acá todavía.</div>'}</div>
    </div>
    <div class="buzon-ver">${sel ? `<a class="link solo-celu" href="#/mensajes/${tab}">‹ Mensajes</a>
        <div class="ic-g">${ICONO_MSJ[sel.tipo] || '📣'}</div><h2>${esc(sel.tit)}</h2><p class="gris chico">${fecha(sel.f)}</p><p class="cuerpo-msj">${esc(sel.txt)}</p>
        <button class="btn fantasma chico" id="borrarMsj">Borrar este mensaje</button>`
      : `<div class="ic-g">✉️</div><h2>Tus mensajes</h2><p class="gris">Elegí uno de la lista para leerlo.</p>`}</div>
  </div>${pie()}`;
  $('#leerTodo').onclick = () => { E.buzon.forEach(m => m.leido = true); guardar(); pintarSobre(); mensajes(tab, idSel); };
  $('#borrarLeidos').onclick = () => { const n = E.buzon.filter(m => m.leido).length; E.buzon = E.buzon.filter(m => !m.leido); guardar(); toast(n ? `Borraste ${n} mensaje${n === 1 ? '' : 's'}` : 'No hay mensajes leídos'); location.hash = '#/mensajes/' + tab; mensajes(tab); };
  $('#borrarMsj')?.addEventListener('click', () => { E.buzon = E.buzon.filter(m => m.id !== sel.id); guardar(); location.hash = '#/mensajes/' + tab; });
}
rutas.mensajes = mensajes;

// --- Música on/off desde la barra (los efectos y las voces siguen) ---
function pintarMusica() {
  const b = $('#musicaBtn'); if (!b) return;
  const off = Sonido.cfg.musica === 0 || Sonido.cfg.mudo;
  b.classList.toggle('apagado', off); b.title = off ? 'Prender la música' : 'Apagar la música';
  b.setAttribute('aria-label', b.title);
}
document.getElementById('musicaBtn')?.addEventListener('click', () => {
  const c = Sonido.cfg;
  if (c.mudo) { Sonido.set('mudo', false); if (c.musica === 0) Sonido.set('musica', c.musicaAntes || .3); }
  else if (c.musica > 0) { Sonido.set('musicaAntes', c.musica); Sonido.set('musica', 0); }
  else Sonido.set('musica', c.musicaAntes || .3);
  pintarMusica(); toast(Sonido.cfg.musica ? '♪ Música prendida' : 'Música apagada');
});
Sonido.alCambiar(() => pintarMusica());

// --- Ranking: cuenta regresiva al cierre del día y podio de ayer ---
function podioAyer() {
  const d = new Date(); d.setHours(0, 0, 0, 0);
  const hasta = d.getTime(), desde = hasta - DIA, cuenta = {};
  E.campeones.filter(c => c.f >= desde && c.f < hasta).forEach(c => { const x = cuenta[c.nombre] ||= { nombre: c.nombre, v: 0, yo: c.yo }; x.v++; });
  const top = Object.values(cuenta).sort((a, b) => b.v - a.v).slice(0, 3);
  if (!top.length) return '';
  return `<div class="podio-ayer"><h3>Podio de ayer</h3><div class="pa">${[1, 0, 2].map(i => top[i] ? `<div class="pa${i + 1}"><span class="pos">${i + 1}</span>${top[i].yo ? avYo(i ? 'm' : 'g') : fotoDe(top[i].nombre, i ? 'm' : 'g')}<b class="elipsis">${esc(top[i].nombre)}</b><span class="gris chico">🏆 ${top[i].v}</span></div>` : '<div></div>').join('')}</div></div>`;
}
function cierreDia() {
  return `<div class="cierre-dia"><span class="gris chico">EL RANKING DEL DÍA CIERRA EN</span><div class="reloj-g" id="cierreReloj"></div><div class="barra-dia"><i id="cierreBarra"></i></div></div>`;
}
let cierreInt = null;
function arrancarCierre() {
  clearInterval(cierreInt);
  const tic = () => {
    const r = $('#cierreReloj'); if (!r) { clearInterval(cierreInt); cierreInt = null; return; }
    const ms = hastaMedianoche(), s = Math.floor(ms / 1000);
    const p = [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60].map(x => String(x).padStart(2, '0'));
    r.innerHTML = p.map((x, i) => `<span><b>${x}</b><small>${['HS', 'MIN', 'SEG'][i]}</small></span>`).join('<i>:</i>');
    $('#cierreBarra').style.width = (100 - ms / DIA * 100).toFixed(1) + '%';
  };
  tic(); cierreInt = setInterval(tic, 1000);
}

// --- Copas: la próxima en llenarse, con cuánta gente hay jugando ---
function proximaCopa() {
  const pub = E.torneos.filter(t => !t.privado && t.fase === 'inscripcion' && t.tipo !== 'mundial');
  if (!pub.length) return '';
  const t = pub.slice().sort((a, b) => b.inscriptos / b.cupo - a.inscriptos / a.cupo)[0];
  const enJuego = E.torneos.filter(x => x.fase !== 'inscripcion' && x.fase !== 'fin').length;
  const base = 120 + hashN(new Date().toDateString() + new Date().getHours()) % 140;
  const jugando = base + pub.reduce((s, x) => s + x.inscriptos, 0);
  const copasVivas = 6 + hashN(String(new Date().getHours())) % 12 + enJuego;
  const pr = T.premios(t);
  return `<div class="prox-copa">
    <div class="pc-izq"><span class="chip verde">Inscripciones abiertas</span>${t.flor ? ' <span class="chip con-flor">🌸 Con flor</span>' : ''}<h2>Próxima: ${esc(t.nombre)}</h2>
      <div class="pc-datos"><div><small>Premio</small><b>${mon(pr[0])}</b></div><div><small>Anotados</small><b>${t.inscriptos}/${t.cupo}</b></div><div><small>Entrada</small><b>${t.entrada ? mon(t.entrada) : 'Gratis'}</b></div></div>
      <div class="barra-prog"><i style="width:${Math.round(t.inscriptos / t.cupo * 100)}%"></i></div>
      <a class="btn amarillo" href="#/torneo/${t.id}">Entrar ahora${t.entrada ? ' · ' + mon(t.entrada) : ''}</a></div>
    <div class="pc-trofeo" aria-hidden="true">🏆</div>
  </div>
  <div class="pc-stats"><div><b>${jugando}</b><span>jugadores en copas</span></div><div><b>${copasVivas}</b><span>copas en juego</span></div></div>`;
}

// --- Preguntas frecuentes y normas de la mesa (pestaña de Aprender) ---
const PREGUNTAS = [
  ['¿Tengo que registrarme?', 'No. Entrás y jugás. Tu progreso queda guardado en este navegador.'],
  ['¿Qué pasa si me voy de una partida?', 'Perdés ese partido y te cuenta como abandono. Con más de 10% de abandonos no podés entrar a copas ni desafíos.'],
  ['¿Cómo consigo monedas?', 'Con el bono diario (crece si entrás días seguidos), las misiones, ganando copas y desafíos, o comprándolas en la Tienda.'],
  ['¿Las monedas se cambian por plata?', 'No. Sirven solo dentro del sitio: copas, desafíos, mesas privadas y para personalizar tu perfil.'],
  ['¿Se juega con flor?', 'Vos elegís: al crear una mesa o en Práctica marcás "Con flor". Las mesas abiertas muestran 🌸 si se juegan con flor.'],
  ['¿Cómo juego con mis amigos?', 'En Jugar online tocá "Crear mesa" y elegí "Privada, con código". Les pasás el código por WhatsApp.'],
  ['¿Puedo usar el teclado?', 'Sí, en compu: 1, 2 y 3 tiran tus cartas, T truco, E envido, Q quiero, N no quiero y M al mazo. Se prende y apaga en el engranaje.'],
  ['¿Cómo apago la música?', 'Con la notita de la barra de arriba. Los cantos y los efectos siguen sonando.'],
];
const NORMAS = ['Jugá cada partida hasta el final: irse en el medio le arruina el partido al otro.', 'Nada de insultos ni discriminación en la mesa.', 'Las señas son parte del juego, pero no se arreglan partidas con nadie.', 'Una cuenta por persona.'];

// ===== Arranque =====
const vuelta = PAGOS.vuelta();
ir(); pintarSobre(); pintarMusica();
if (vuelta) {
  if (['approved', 'authorized'].includes(vuelta.estado) && vuelta.item && !E.pagos.includes(vuelta.pago)) { E.pagos.push(vuelta.pago); entregar(vuelta.item); toast('¡Pago aprobado! Monedas acreditadas'); ir(); }
  else if (vuelta.estado && vuelta.estado !== 'approved') toast(vuelta.estado === 'pending' || vuelta.estado === 'in_process' ? 'El pago está pendiente: te acreditamos cuando se apruebe' : 'El pago no se completó');
} else if (window.MODO_IA) {
  // Jugale a la IA: sin bienvenida con monedas ni bono diario
} else if (E.nuevo) {
  E.nuevo = false; guardar();
  const m = modal(`<img src="img/logo.webp" alt="Proyecto Truco" style="width:190px;margin:0 auto">
    <h2>¡Bienvenido!</h2><p class="gris">Te regalamos ${mon(BIENVENIDA)} para tu primera copa. Jugar online es gratis.</p>
    <p class="gris chico">🔊 Tiene música de acordeón y voces. Las ajustás desde el engranaje de arriba o el parlante de la mesa.</p>
    <button class="btn amarillo ancho" data-cerrar id="dale">¡Dale!</button>`);
  $('#dale', m).addEventListener('click', () => setTimeout(() => { relator('r_bienvenida', true); bonoDiario(); }, 300));
} else if (E.vipSub?.activa && Date.now() > E.vipSub.proximo) {
  // renovación mensual (en el sitio real la cobra Mercado Pago y avisa por webhook; acá se simula)
  E.vip = E.vipSub.proximo + VIP.dias * DIA; E.vipSub.proximo = E.vip; guardar();
  setTimeout(() => { acreditar(VIP.entrada, 'VIP: renovación del mes'); toast(`👑 Se renovó tu VIP: +${VIP.entrada} monedas`); }, 600);
} else if (esVip() && E.vipDia !== hoy()) {
  E.vipDia = hoy(); guardar(); setTimeout(() => { acreditar(VIP.diario, 'VIP: monedas del día'); toast(`👑 VIP: +${VIP.diario} monedas de hoy`); if (puedeBono()) setTimeout(() => bonoDiario(), 1500); }, 600);
} else if (puedeBono()) setTimeout(() => bonoDiario(), 600);
