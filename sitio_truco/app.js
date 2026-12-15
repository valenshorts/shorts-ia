// Proyecto Truco — prototipo (todo corre en el navegador, sin servidor; se guarda en localStorage)
const $ = (s, el = document) => el.querySelector(s);
const app = $('#app');
const T = Torneos;
const CLAVE = 'proyecto_truco_v1';
const carta = c => `img/cartas/${c.n}${c.p}.webp`;
const DORSO = 'img/cartas/dorso.webp';
const fmt = n => n.toLocaleString('es-AR');
const mon = n => `<span class="moneda">$</span> ${fmt(n)}`;

// ===== Estado =====
function semilla() {
  const L = [
    T.crear({ nombre: 'Mundial de Truco · Edición Verano', tipo: 'mundial', formato: 'grupos', cupo: 64, entrada: 200, empieza: 'Sáb 20/12 · 18:00' }),
    T.crear({ nombre: 'Copa Relámpago', tipo: 'copa', formato: 'llaves', cupo: 16, entrada: 50, empieza: 'Hoy · cada 30 min' }),
    T.crear({ nombre: 'Copa del Barrio', tipo: 'copa', formato: 'llaves', cupo: 8, entrada: 20, empieza: 'Arranca al llenarse' }),
    T.crear({ nombre: 'Nocturno a 30', tipo: 'copa', formato: 'llaves', cupo: 32, entrada: 100, meta: 30, empieza: 'Hoy · 23:00' }),
    T.crear({ nombre: 'Liga de 16 con grupos', tipo: 'copa', formato: 'grupos', cupo: 16, entrada: 80, empieza: 'Vie 19/12 · 21:00' }),
    T.crear({ nombre: 'Freeroll del domingo', tipo: 'gratis', formato: 'llaves', cupo: 16, entrada: 0, empieza: 'Dom 21/12 · 17:00' }),
  ];
  L[5].pozoFijo = 1000;
  return { monedas: 500, pj: 0, pg: 0, torneosJugados: 0, ganadas: 0, torneos: L, compras: [] };
}
let E;
try { E = JSON.parse(localStorage.getItem(CLAVE)) || semilla(); } catch { E = semilla(); }
const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify(E)); } catch {} };
const pozo = t => t.pozoFijo || T.pozo(t);
const torneo = id => E.torneos.find(t => t.id === id);

function toast(txt) {
  const d = document.createElement('div'); d.className = 'toast'; d.innerHTML = txt; document.body.append(d);
  setTimeout(() => d.remove(), 2200);
}
function pintarMonedas() { $('#monedas').innerHTML = mon(E.monedas); }

// ===== Router =====
const rutas = {
  '': inicio, torneos: lista, torneo: verTorneo, mesa: mesa, tienda: tienda, crear: crearPrivado, unirse: unirse, perfil: perfil,
};
function ir() {
  const [r, arg, sub] = location.hash.replace(/^#\/?/, '').split('/');
  document.querySelectorAll('[data-r]').forEach(a => a.classList.toggle('activo', a.dataset.r === (r || '')));
  if (r !== 'mesa') pararMesa();
  (rutas[r] || inicio)(arg, sub);
  pintarMonedas();
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', ir);

// ===== Vistas =====
function tarjeta(t, destacado) {
  const lleno = Math.round(t.inscriptos / t.cupo * 100);
  const et = t.privado ? '<span class="etiqueta privado">Privado</span>'
    : t.tipo === 'mundial' ? '<span class="etiqueta mundial">🏆 Mundial</span>'
    : t.entrada === 0 ? '<span class="etiqueta">Gratis</span>' : '<span class="etiqueta">Copa</span>';
  const vivo = t.fase !== 'inscripcion' && t.fase !== 'fin' ? '<span class="etiqueta vivo">● En juego</span>' : '';
  return `<a class="torneo ${destacado ? 'destacado' : ''}" href="#/torneo/${t.id}">
    <div class="botonera">${et}${vivo}</div>
    <h3>${t.nombre}</h3>
    <div class="pozo">${mon(pozo(t))}<span class="gris chico" style="font-weight:600">&nbsp;en premios</span></div>
    <div class="datos"><span><b>${t.cupo}</b> jugadores</span><span>Entrada <b>${t.entrada ? fmt(t.entrada) : 'gratis'}</b></span><span>A <b>${t.meta}</b></span>
      <span>${t.formato === 'grupos' ? 'Grupos + llaves' : 'Eliminación directa'}</span></div>
    ${destacado ? `<div class="fases">${T.etapas(t).map(e => `<span class="fase">${e}</span>`).join('')}</div>` : ''}
    <div class="barra-cupo"><i style="width:${lleno}%"></i></div>
    <div class="gris chico">${t.fase === 'inscripcion' ? `${t.inscriptos}/${t.cupo} anotados · ${t.empieza}` : T.etapaActual(t)}</div>
  </a>`;
}

function inicio() {
  const mundial = E.torneos.find(t => t.tipo === 'mundial');
  const otros = E.torneos.filter(t => t !== mundial && !t.privado).slice(0, 4);
  app.innerHTML = `
  <section class="hero">
    <h1>Truco online con <span>torneos de verdad</span>.</h1>
    <p>Mundiales con fase de grupos, 16avos, octavos, cuartos, semi, final y tercer puesto. Copas rápidas, torneos privados con tus amigos y partidas al toque.</p>
    <div class="botonera">
      <a class="btn amarillo" href="#/mesa/rapida">▶ Jugar ahora</a>
      <a class="btn" href="#/torneo/${mundial.id}">Ver el Mundial</a>
    </div>
    <div class="cartas-hero"><img src="img/cartas/1e.webp" alt=""><img src="img/cartas/1b.webp" alt=""><img src="img/cartas/7e.webp" alt=""></div>
  </section>
  <h2>Torneo estrella</h2>
  <div class="grilla">${tarjeta(mundial, true)}</div>
  <h2>Copas que arrancan pronto</h2>
  <div class="grilla">${otros.map(t => tarjeta(t)).join('')}</div>
  <h2>Con amigos</h2>
  <div class="grilla">
    <a class="torneo" href="#/crear"><span class="etiqueta privado">Privado</span><h3>Armá tu torneo</h3><p class="gris chico">Elegís cupo, formato, puntos y entrada. Te damos un código para pasar por WhatsApp.</p><span class="btn">Crear torneo</span></a>
    <a class="torneo" href="#/unirse"><span class="etiqueta privado">Código</span><h3>Entrar con código</h3><p class="gris chico">¿Te pasaron un código de 6 letras? Metelo acá y entrás directo.</p><span class="btn">Tengo un código</span></a>
  </div>
  ${pie()}`;
}

function lista() {
  const pub = E.torneos.filter(t => !t.privado), priv = E.torneos.filter(t => t.privado);
  app.innerHTML = `<h1>Torneos</h1>
  <p class="gris" style="margin-top:6px">Entrada en monedas. El pozo es el 90% de lo que se juntó: 50% al campeón, 25% al segundo, 15% al tercero y 10% al cuarto.</p>
  <div class="botonera" style="margin-top:14px"><a class="btn amarillo" href="#/crear">+ Crear privado</a><a class="btn" href="#/unirse">Entrar con código</a></div>
  ${priv.length ? `<h2>Tus privados</h2><div class="grilla">${priv.map(t => tarjeta(t)).join('')}</div>` : ''}
  <h2>Abiertos</h2><div class="grilla">${pub.map(t => tarjeta(t, false)).join('')}</div>${pie()}`;
}

let pestaña = null;
function verTorneo(id, tab) {
  const t = torneo(id);
  if (!t) return lista();
  const fases = T.etapas(t), act = T.etapaActual(t);
  const iAct = fases.indexOf(act);
  const m = T.miPartido(t);
  let bloque = '';
  if (t.fase === 'inscripcion') {
    bloque = `<div class="aviso">Inscribite y el torneo arranca cuando se llena el cupo. <b>En el prototipo se llena al toque con bots</b> para que lo puedas probar entero.</div>
      <div class="botonera" style="margin-top:12px"><button class="btn amarillo" id="anotar">Inscribirme · ${t.entrada ? mon(t.entrada) : 'gratis'}</button></div>
      ${t.codigo ? `<h2>Código para tus amigos</h2><div class="codigo">${t.codigo}</div><p class="gris chico" style="margin-top:8px">Pasalo por WhatsApp: entran desde "Entrar con código".</p>` : ''}`;
  } else if (t.fase === 'fin') {
    const pod = t.podio || [];
    bloque = `<div class="campeon"><div class="copa">🏆</div><h1>${T.nombre(t, pod[0])}</h1><p class="gris">Campeón del ${t.nombre}</p>
      <p style="margin-top:10px;line-height:1.7">🥈 ${T.nombre(t, pod[1])}<br>🥉 ${T.nombre(t, pod[2])}<br>4º ${T.nombre(t, pod[3])}</p>
      <p style="margin-top:14px;font-weight:800">${t.premio ? `Ganaste ${mon(t.premio)}` : `Tu resultado: ${typeof t.puesto === 'number' ? t.puesto + 'º' : 'eliminado en ' + (t.puesto || '—')}`}</p></div>`;
  } else if (m) {
    const riv = T.rivalDe(t, m.p);
    bloque = `<div class="aviso"><div class="gris chico">${m.etapa}</div>
      <h3 style="margin:4px 0 10px">Tu partido: Vos vs ${T.nombre(t, riv)} <span class="gris chico">(rating ${T.rating(t, riv)})</span></h3>
      <div class="botonera"><a class="btn amarillo" href="#/mesa/${t.id}">▶ Jugar partido a ${t.meta}</a><button class="btn" id="simMio">Simular mi partido</button></div></div>`;
  } else {
    bloque = `<div class="aviso">${t.eliminado ? `Quedaste afuera en <b>${t.puesto}</b>. Podés seguir mirando cómo termina.` : 'Tu partido de esta fecha ya está. Esperando que terminen los demás.'}
      <div class="botonera" style="margin-top:10px"><button class="btn amarillo" id="avanzar">Avanzar ${t.fase === 'grupos' ? 'fecha' : 'ronda'}</button>${t.eliminado ? '<button class="btn" id="simTodo">Ver hasta la final</button>' : ''}</div></div>`;
  }

  const tabs = [];
  if (t.formato === 'grupos' && t.grupos.length) tabs.push(['grupos', 'Grupos']);
  if (t.llaves.length || t.fase !== 'inscripcion') tabs.push(['llaves', 'Llaves']);
  tabs.push(['premios', 'Premios']);
  const guardada = pestaña?.[id];
  const tabSel = tab || (tabs.some(x => x[0] === guardada) ? guardada : (t.fase === 'llaves' || t.fase === 'fin') ? 'llaves' : tabs[0][0]);

  app.innerHTML = `
    <a class="gris chico" href="#/torneos">← Torneos</a>
    <h1 style="margin-top:8px">${t.nombre}</h1>
    <div class="datos gris chico" style="display:flex;gap:14px;flex-wrap:wrap;margin:8px 0 12px">
      <span>${t.cupo} jugadores</span><span>Partidos a ${t.meta}</span><span>Entrada ${t.entrada ? fmt(t.entrada) : 'gratis'}</span><span>Pozo <b style="color:var(--amarillo)">${fmt(pozo(t))}</b></span>${t.codigo ? `<span>Código <b>${t.codigo}</b></span>` : ''}</div>
    <div class="fases">${fases.map((f, i) => `<span class="fase ${t.fase === 'fin' || i < iAct ? 'hecha' : i === iAct ? 'actual' : ''}">${f}</span>`).join('')}</div>
    <div style="margin-top:16px">${bloque}</div>
    <div class="tabs">${tabs.map(([k, n]) => `<button data-tab="${k}" class="${k === tabSel ? 'activo' : ''}">${n}</button>`).join('')}</div>
    <div id="cont"></div>${pie()}`;

  const cont = $('#cont');
  const pintar = (k, clic) => {
    if (clic) pestaña = { ...(pestaña || {}), [id]: k };
    app.querySelectorAll('[data-tab]').forEach(b => b.classList.toggle('activo', b.dataset.tab === k));
    if (k === 'grupos') cont.innerHTML = grupos(t);
    else if (k === 'llaves') cont.innerHTML = llaves(t);
    else cont.innerHTML = premios(t);
  };
  app.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => pintar(b.dataset.tab, true));
  pintar(tabSel);

  $('#anotar')?.addEventListener('click', () => {
    if (E.monedas < t.entrada) { toast('No te alcanzan las monedas'); location.hash = '#/tienda'; return; }
    E.monedas -= t.entrada; E.torneosJugados++;
    T.arrancar(t); guardar(); toast('¡Adentro! Arrancó el torneo'); verTorneo(id); pintarMonedas();
  });
  $('#simMio')?.addEventListener('click', () => {
    const r = T.miPartido(t); const s = (() => { const p = r.p; const x = Math.random() < .5; return x ? [t.meta, Math.floor(Math.random() * t.meta)] : [Math.floor(Math.random() * t.meta), t.meta]; })();
    T.cargarMio(t, s[0], s[1]); E.pj++; if (s[0] > s[1]) E.pg++; guardar();
    toast(s[0] > s[1] ? `Ganaste ${s[0]} a ${s[1]}` : `Perdiste ${s[0]} a ${s[1]}`); verTorneo(id);
  });
  $('#avanzar')?.addEventListener('click', () => { const e = T.avanzar(t); cobrar(t); guardar(); if (e) toast(e); verTorneo(id); });
  $('#simTodo')?.addEventListener('click', () => { T.simularTodo(t); cobrar(t); guardar(); verTorneo(id); });
}
function cobrar(t) {
  if (t.fase === 'fin' && t.premio && !t.cobrado) { t.cobrado = true; E.monedas += t.premio; if (t.puesto === 1) E.ganadas++; toast(`¡Premio! +${fmt(t.premio)} monedas`); }
}

function grupos(t) {
  const n = id => (id === T.YO ? '<b>Vos</b>' : T.nombre(t, id));
  return `<div class="grupos">${t.grupos.map(g => {
    const tb = T.tabla(t, g);
    return `<div class="grupo"><h4>GRUPO ${g.letra}</h4><table>
      <tr><th>#</th><th>Jugador</th><th>PJ</th><th>PG</th><th>Dif</th><th>Pts</th></tr>
      ${tb.map((f, i) => `<tr class="${i < 2 ? 'pasa' : ''} ${f.id === T.YO ? 'yo' : ''}"><td>${i + 1}</td><td>${n(f.id)}</td><td>${f.pj}</td><td>${f.pg}</td><td>${f.tf - f.tc > 0 ? '+' : ''}${f.tf - f.tc}</td><td><b>${f.pts}</b></td></tr>`).join('')}
    </table></div>`;
  }).join('')}</div><p class="gris chico" style="margin-top:10px">Pasan los 2 primeros de cada grupo. Ganar = 3 puntos. Desempate: diferencia de tantos.</p>`;
}

function cruce(t, p, extra = '') {
  const jug = p.ra !== null;
  const lado = (id, r, gana) => `<div class="${jug ? (gana ? 'gana' : 'pierde') : ''} ${id === T.YO ? 'yo' : ''}"><span>${id ? T.nombre(t, id) : 'A definir'}</span><span>${jug ? r : ''}</span></div>`;
  const mio = p.a === T.YO || p.b === T.YO;
  return `<div class="cruce ${mio ? 'mio' : ''} ${extra}">${lado(p.a, p.ra, p.ra > p.rb)}${lado(p.b, p.rb, p.rb > p.ra)}</div>`;
}
function llaves(t) {
  if (!t.llaves.length) {
    const n = t.formato === 'grupos' ? t.cupo / 2 : t.cupo;
    return `<div class="aviso">Las llaves se arman ${t.formato === 'grupos' ? `cuando termina la fase de grupos (1º A vs 2º B, 1º B vs 2º A…). Arranca en <b>${T.RONDAS[n]}</b>` : 'cuando arranca el torneo'}.</div>`;
  }
  // rondas jugadas + vacías por venir
  const cols = [...t.llaves];
  let n = cols[cols.length - 1].length;
  while (n > 1) { n /= 2; cols.push(Array.from({ length: n }, () => ({ a: null, b: null, ra: null, rb: null }))); }
  return `<div class="llaves">${cols.map((r, i) => `<div class="ronda"><h4>${T.RONDAS[r.length * 2]}</h4>${r.map(p => cruce(t, p)).join('')}
    ${r.length === 1 ? `<h4 style="margin-top:18px">Tercer puesto</h4>${cruce(t, t.tercero || { a: null, b: null, ra: null, rb: null }, 'tercero')}` : ''}</div>`).join('')}</div>`;
}
function premios(t) {
  const p = pozo(t);
  return `<div class="lista">${['🏆 Campeón', '🥈 Subcampeón', '🥉 Tercero', '4º puesto'].map((n, i) =>
    `<div class="partido"><span>${n}</span><span class="res">${mon(Math.floor(p * T.REPARTO[i]))}</span></div>`).join('')}</div>
    <p class="gris chico" style="margin-top:10px">${t.pozoFijo ? 'Pozo garantizado por la casa.' : `Pozo = ${t.cupo} × ${fmt(t.entrada)} − 10% de comisión de la casa.`}</p>`;
}

function crearPrivado() {
  const sel = { cupo: 8, formato: 'llaves', meta: 15, entrada: 0 };
  app.innerHTML = `<h1>Armá tu torneo privado</h1><p class="gris" style="margin:6px 0 18px">Solo entra quien tenga el código.</p>
  <div class="form">
    <label>Nombre<input id="nom" value="Torneo de los pibes" maxlength="40"></label>
    <label>Jugadores<div class="opciones" data-k="cupo">${[4, 8, 16, 32, 64].map(n => `<button data-v="${n}">${n}</button>`).join('')}</div></label>
    <label>Formato<div class="opciones" data-k="formato"><button data-v="llaves">Eliminación directa</button><button data-v="grupos">Grupos + llaves</button></div></label>
    <label>Partidos a<div class="opciones" data-k="meta"><button data-v="15">15 puntos</button><button data-v="30">30 puntos</button></div></label>
    <label>Entrada (monedas)<div class="opciones" data-k="entrada">${[0, 20, 50, 100, 500].map(n => `<button data-v="${n}">${n ? fmt(n) : 'Gratis'}</button>`).join('')}</div></label>
    <p class="gris chico" id="resumen"></p>
    <button class="btn amarillo" id="crear">Crear y sacar código</button>
  </div>${pie()}`;
  const pint = () => {
    app.querySelectorAll('.opciones').forEach(o => o.querySelectorAll('button').forEach(b => b.classList.toggle('activo', String(sel[o.dataset.k]) === b.dataset.v)));
    const okGr = sel.cupo >= 16;
    app.querySelector('[data-k=formato] [data-v=grupos]').disabled = !okGr;
    if (!okGr) sel.formato = 'llaves';
    const f = T.etapas({ ...sel, formato: sel.formato });
    $('#resumen').innerHTML = `Fases: ${f.join(' → ')}${sel.cupo < 16 ? ' · (grupos desde 16 jugadores)' : ''}`;
  };
  app.querySelectorAll('.opciones').forEach(o => o.onclick = e => {
    const b = e.target.closest('button'); if (!b || b.disabled) return;
    sel[o.dataset.k] = isNaN(b.dataset.v) ? b.dataset.v : +b.dataset.v; pint();
  });
  pint();
  $('#crear').onclick = () => {
    const t = T.crear({ nombre: $('#nom').value || 'Torneo privado', tipo: 'privado', formato: sel.formato, cupo: sel.cupo, entrada: sel.entrada, meta: sel.meta, privado: true, empieza: 'Cuando se llene' });
    E.torneos.unshift(t); guardar(); location.hash = `#/torneo/${t.id}`;
  };
}

function unirse() {
  app.innerHTML = `<h1>Entrar con código</h1><div class="form" style="margin-top:16px">
    <label>Código de 6 letras<input id="cod" maxlength="6" placeholder="Ej: K7TRUQ" style="text-transform:uppercase;font-size:22px;letter-spacing:6px;text-align:center"></label>
    <button class="btn amarillo" id="ent">Entrar</button>
    <p class="gris chico">En el prototipo cualquier código abre un torneo de ejemplo de 8 jugadores.</p></div>${pie()}`;
  $('#ent').onclick = () => {
    const c = $('#cod').value.trim().toUpperCase();
    if (c.length < 4) return toast('Poné el código completo');
    let t = E.torneos.find(x => x.codigo === c);
    if (!t) { t = T.crear({ nombre: 'Privado de un amigo', tipo: 'privado', formato: 'llaves', cupo: 8, entrada: 0, privado: true }); t.codigo = c; t.inscriptos = 5; E.torneos.unshift(t); guardar(); }
    location.hash = `#/torneo/${t.id}`;
  };
}

function tienda() {
  const packs = [
    { m: 500, p: 990 }, { m: 1200, p: 1990, extra: '+20%' }, { m: 3000, p: 4490, extra: 'MÁS VENDIDO' }, { m: 8000, p: 9990, extra: '+60%' },
  ];
  app.innerHTML = `<h1>Tienda de monedas</h1>
  <p class="gris" style="margin:6px 0 18px">Con las monedas pagás la entrada a los torneos y los premios se cobran en monedas. Pago con Mercado Pago (en el prototipo es simulado: no se cobra nada).</p>
  <div class="packs">${packs.map((k, i) => `<div class="pack">${k.extra ? `<span class="cinta">${k.extra}</span>` : ''}
    <div class="pila">${'<span class="moneda">$</span>'.repeat(i + 2)}</div>
    <div class="cant">${fmt(k.m)}</div><div class="gris chico">monedas</div>
    <div class="precio">$ ${fmt(k.p)} ARS</div>
    <button class="btn amarillo ancho" data-i="${i}">Comprar</button></div>`).join('')}</div>
  <h2>Pase Forro de Oro</h2>
  <div class="torneo"><span class="etiqueta mundial">Suscripción</span><h3>$ 2.990 por mes</h3>
    <p class="gris chico">1.500 monedas por mes · entrada gratis a un torneo semanal exclusivo · mazo dorado · sin publicidad.</p><button class="btn" id="pase">Suscribirme (simulado)</button></div>
  <h2>Gratis</h2><div class="lista">
    <div class="partido">🎁 Bono diario<span class="res"><button class="btn" id="bono">Reclamar ${mon(50)}</button></span></div>
    <div class="partido">📺 Mirar un video de Proyecto Truco<span class="res">${mon(30)}</span></div></div>${pie()}`;
  app.querySelectorAll('[data-i]').forEach(b => b.onclick = () => {
    const k = packs[b.dataset.i]; E.monedas += k.m; E.compras.push({ ...k, f: Date.now() }); guardar(); pintarMonedas();
    toast(`Compra simulada: +${fmt(k.m)} monedas`);
  });
  $('#pase').onclick = () => { E.monedas += 1500; guardar(); pintarMonedas(); toast('Pase simulado: +1.500 monedas'); };
  $('#bono').onclick = () => {
    const hoy = new Date().toDateString();
    if (E.bono === hoy) return toast('Ya lo reclamaste hoy, volvé mañana');
    E.bono = hoy; E.monedas += 50; guardar(); pintarMonedas(); toast('+50 monedas');
  };
}

function perfil() {
  const mios = E.torneos.filter(t => t.fase !== 'inscripcion');
  app.innerHTML = `<h1>Tu perfil</h1>
  <div class="grilla" style="margin-top:16px">
    <div class="torneo"><span class="gris chico">Monedas</span><div class="pozo">${mon(E.monedas)}</div></div>
    <div class="torneo"><span class="gris chico">Partidos</span><h1>${E.pg}/${E.pj}</h1><span class="gris chico">ganados</span></div>
    <div class="torneo"><span class="gris chico">Torneos</span><h1>${E.torneosJugados}</h1><span class="gris chico">${E.ganadas} campeón</span></div>
  </div>
  <h2>Tus torneos</h2><div class="lista">${mios.length ? mios.map(t => `<a class="partido" href="#/torneo/${t.id}">${t.nombre}<span class="res">${t.fase === 'fin' ? (typeof t.puesto === 'number' ? t.puesto + 'º' : 'Afuera') : T.etapaActual(t)}</span></a>`).join('') : '<p class="gris">Todavía no jugaste ninguno.</p>'}</div>
  <div class="botonera" style="margin-top:22px"><button class="btn rojo" id="reset">Reiniciar prototipo</button></div>${pie()}`;
  $('#reset').onclick = () => { E = semilla(); guardar(); toast('Listo, como nuevo'); ir(); };
}

function pie() {
  return `<p class="pie">Proyecto Truco · prototipo. Cartas: "Baraja española completa" de Basquetteur, Wikimedia Commons (CC BY-SA 3.0).
  Las monedas no se pueden cambiar por plata.</p>`;
}

// ===== Mesa de juego =====
let P = null, timer = null, ctx = null;
function pararMesa() { clearTimeout(timer); timer = null; P = null; }

function mesa(arg) {
  const t = arg && arg !== 'rapida' ? torneo(arg) : null;
  let rival = 'Bot Tano', meta = 15, etapa = 'Partida rápida';
  if (t) {
    const m = T.miPartido(t);
    if (!m) { location.hash = `#/torneo/${t.id}`; return; }
    rival = T.nombre(t, T.rivalDe(t, m.p)); meta = t.meta; etapa = `${t.nombre} · ${m.etapa}`;
  }
  ctx = { t, rival, etapa };
  P = new Truco.Partida({ meta, nombres: ['Vos', rival] });
  P.on(ev => alEvento(ev));
  app.innerHTML = `<div class="mesa-pag">
    <div class="gris chico" style="margin-bottom:8px">${etapa}</div>
    <div class="marcador">
      <div class="lado yo"><span class="avatar yo">V</span><span class="nombre">Vos</span><span class="pts" id="p0">0</span></div>
      <div class="meta">a ${meta}</div>
      <div class="lado"><span class="avatar">${rival[0]}</span><span class="nombre">${rival}</span><span class="pts" id="p1">0</span></div>
    </div>
    <div class="paño" id="paño">
      <div class="mano rival" id="manoRival"></div>
      <div class="centro" id="centro"></div>
      <div class="estado" id="estado"></div>
      <div class="mano mia" id="manoMia"></div>
    </div>
    <div class="acciones" id="acc"></div>
    <div class="registro" id="log"></div>
  </div>`;
  render();
}

function globo(j, txt) {
  const paño = $('#paño'); if (!paño) return;
  paño.querySelectorAll('.globo.' + (j ? 'arriba' : 'abajo')).forEach(g => g.remove());
  const g = document.createElement('div'); g.className = 'globo ' + (j ? 'arriba' : 'abajo'); g.textContent = txt;
  paño.append(g); setTimeout(() => g.remove(), 1500);
}

function alEvento(ev) {
  if (!P) return;
  if (ev.tipo === 'canto') globo(ev.j, ev.txt);
  if (ev.tipo === 'envido') setTimeout(() => $('#estado') && ($('#estado').textContent = `Tantos: vos ${ev.tantos[0]}, ${ctx.rival} ${ev.tantos[1]} → ${ev.gana ? ctx.rival : 'vos'} +${ev.q}`), 10);
  if (ev.tipo === 'finmano') {
    render();
    $('#estado').textContent = `${ev.gana ? ctx.rival : 'Vos'} +${ev.p}`;
    const yo = P;
    setTimeout(() => { if (P === yo && !P.fin) { P.siguiente(); } }, 1900);
    return;
  }
  if (ev.tipo === 'fin') { setTimeout(() => finPartido(ev.gana), 900); }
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
  $('#centro').innerHTML = [0, 1, 2].map(k => {
    const a = P.mesa[1][k], b = P.mesa[0][k], r = P.bazas[k];
    const im = (c, gano) => c ? `<img class="carta ${gano ? 'gano' : ''}" src="${carta(c)}" alt="">` : '<div class="vacia"></div>';
    return `<div class="baza">${im(a, r === 1)}<div class="res">${r === undefined ? '' : r === 'p' ? 'parda' : r === 0 ? 'tuya' : 'de él'}</div>${im(b, r === 0)}</div>`;
  }).join('');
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
  $('#log').innerHTML = P.log.slice(0, 30).join('<br>');
  // turno del bot
  if (!P.fin && !P.manoTerminada && P.quienActua() === 1 && !timer) {
    const yo = P;
    timer = setTimeout(() => {
      timer = null;
      if (P !== yo || P.fin || P.manoTerminada || P.quienActua() !== 1) return;
      const d = Truco.bot(P, 1);
      if (d) P.accion(1, d.tipo, d.arg);
    }, 850);
  }
}

function finPartido(g) {
  if (!P) return;
  const pts = [...P.pts];
  E.pj++; if (g === 0) E.pg++;
  const t = ctx.t;
  if (t) { T.cargarMio(t, pts[0], pts[1]); }
  guardar();
  const d = document.createElement('div'); d.className = 'modal';
  d.innerHTML = `<div><div style="font-size:46px">${g === 0 ? '🏆' : '😤'}</div><div class="grande">${pts[0]} – ${pts[1]}</div>
    <h3>${g === 0 ? '¡Ganaste!' : `Te ganó ${ctx.rival}`}</h3>
    ${t ? `<a class="btn amarillo" href="#/torneo/${t.id}">Volver al torneo</a>` : `<a class="btn amarillo" href="#/mesa/rapida" id="otra">Otra partida</a><a class="btn" href="#/">Inicio</a>`}</div>`;
  document.body.append(d);
  d.querySelectorAll('a').forEach(a => a.addEventListener('click', () => { d.remove(); if (a.id === 'otra') setTimeout(() => mesa('rapida'), 0); }));
}

ir();
