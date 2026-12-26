// La copa de "Jugale a la IA" (27/12): ocho en la llave, cuartos, semifinal y final. Vos y siete de los ocho personajes
// (uno se queda afuera por sorteo). Los partidos de los demás los juegan de verdad dos máquinas entre ellas, con su forma
// de jugar. Todo queda guardado en el teléfono: el cuadro en E.copaIA y el partido a medio jugar en su propia clave.
const RONDAS_COPA = ['Cuartos de final', 'Semifinal', 'Final'];
const AFUERA_COPA = {
  nuevo: 'se quedó actualizando', veterano: 'se quedó durmiendo la siesta', ventarron: 'se lo llevó el viento', gasolero: 'no quiso pagar la inscripción',
  chamuyero: 'dice que ya la ganó', memoriosa: 'se olvidó de anotarse', calladita: 'nadie la escuchó anotarse', calculador: 'calculó mal el horario',
};
Object.assign(IA, {
  // el cuadro completo, con quién juega cada cruce según lo que ya se jugó
  cruces(c) {
    const out = []; let js = c.orden;
    for (let r = 0; r < 3; r++) {
      const ms = [], pasan = [];
      for (let i = 0; i < js.length; i += 2) { const res = c.res[r][i / 2] || null; ms.push({ a: js[i], b: js[i + 1], res }); pasan.push(res ? (res[0] > res[1] ? js[i] : js[i + 1]) : null); }
      out.push(ms); js = pasan;
    }
    return out;
  },
  // mi próximo cruce, o null si la copa ya terminó para mí
  miCruce(c) {
    const cr = IA.cruces(c);
    for (let r = 0; r < 3; r++) { const m = cr[r].find(x => x.a === 'yo' || x.b === 'yo'); if (!m) return null; if (!m.res) return { r, rival: m.a === 'yo' ? m.b : m.a }; }
    return null;
  },
  nuevaCopa() {
    const mz = l => { l = [...l]; for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };
    const todos = mz(RIVALES), fuera = todos.pop();
    // en cuartos no te toca uno de los difíciles; el resto del cuadro es sorteo puro
    const i = todos.findIndex(k => PERSONAJES[k].dif < 3), primero = todos.splice(i, 1)[0];
    E.copaIA = { id: Date.now(), flor: !!E.practicaFlor, fuera, orden: ['yo', primero, ...todos], res: [[], [], []], ult: null };
    IA.borrarPartida('copa'); guardar();
  },
  anotarCopa(cfg, pts) {
    const c = E.copaIA; if (!c || cfg.torneo.id !== c.id) return;
    const r = cfg.torneo.r, i = IA.cruces(c)[r].findIndex(x => x.a === 'yo' || x.b === 'yo'); if (i < 0 || c.res[r][i]) return;
    const s = IA.st(), gane = pts[0] > pts[1];
    c.res[r][i] = IA.cruces(c)[r][i].a === 'yo' ? [pts[0], pts[1]] : [pts[1], pts[0]];
    c.ult = { r, rival: cfg.rivalKey, pts, gane };
    if (r === 2 && gane) s.copas = (s.copas || 0) + 1;
    if (!gane || r === 2) s.copasJug = (s.copasJug || 0) + 1;
  },
  mesaCopa() {
    const c = E.copaIA, m = c && IA.miCruce(c); if (!m || !m.rival) { location.replace('#/copa'); return; }
    const g = IA.guardado('copa'); if (g) return arrancarMesa({ ...g.cfg, sigue: g.P });
    arrancarMesa({ modo: 'bot', rivalKey: m.rival, rival: PERSONAJES[m.rival].nombre, meta: 15, flor: c.flor, etapa: `Copa · ${RONDAS_COPA[m.r]}`, volver: '#/copa', hash: '#/mesa/copa', apuesta: 0, torneo: { id: c.id, r: m.r } });
  },
  // un partido entero entre dos máquinas, a la misma cantidad de puntos
  jugarSolas(a, b, flor) {
    const p = new Truco.Partida({ meta: 15, flor }), pers = [PERSONAJES[a].pers, PERSONAJES[b].pers];
    for (let n = 0; n < 4000 && !p.fin; n++) {
      if (p.manoTerminada) { p.siguiente(); continue; }
      const j = p.quienActua(), d = Truco.bot(p, j, 1, pers[j]); if (!d || p.accion(j, d.tipo, d.arg) === false) break;
    }
    return p.fin ? p.fin.pts : Math.random() < .5 ? [15, 9] : [9, 15];
  },
  // los cruces de los demás se juegan cuando vos ya jugaste el tuyo de esa ronda (o quedaste afuera)
  pendienteCopa(c) {
    const cr = IA.cruces(c), sigo = IA.miCruce(c);
    for (let r = 0; r < 3; r++) { if (sigo && r >= sigo.r) return null; const i = cr[r].findIndex(x => !x.res && x.a && x.b); if (i >= 0) return { r, i, ...cr[r][i] }; }
    return null;
  },
  paginaCopa() {
    const c = E.copaIA, s = IA.st();
    const palmares = s.copasJug ? `<p class="gris chico">Copas ganadas: ${s.copas || 0} de ${s.copasJug}.</p>` : '';
    if (!c) {
      app.innerHTML = `<section class="diario-pag copa-pag"><span class="chip amarillo">LA COPA</span><div class="copa-ico" aria-hidden="true">🏆</div>
        <h1>Tres partidos y es tuya</h1>
        <ul class="diario-reglas"><li>Son ocho en la llave: vos y siete de los personajes.</li><li>Cuartos, semifinal y final, a 15. El que pierde queda afuera.</li><li>Queda guardada: la podés seguir otro día.</li></ul>
        <button class="btn amarillo ancho" id="copaSorteo">Sortear el cuadro</button>${palmares}</section>${pie()}`;
      $('#copaSorteo').onclick = () => { IA.nuevaCopa(); Sonido.efecto('mezclar', { vol: .8 }); IA.paginaCopa(); scrollTo(0, 0); };
      return;
    }
    const cr = IA.cruces(c), m = IA.miCruce(c), pend = IA.pendienteCopa(c), g = IA.guardado('copa'), u = c.ult;
    const campeon = u && u.r === 2 && u.gane, afuera = !m && !campeon, fin = cr[2][0], gano = fin.res && (fin.res[0] > fin.res[1] ? fin.a : fin.b);
    const nom = k => (k === 'yo' ? 'Vos' : PERSONAJES[k].nombre.replace(/^(El|La) /, ''));
    const fila = (k, n, res) => `<div class="ll-j${k === 'yo' ? ' yo' : ''}${res ? (res[n] > res[1 - n] ? ' gana' : ' cae') : ''}">${k ? (k === 'yo' ? `<span class="ll-yo">${E.avatar}</span>` : `<img src="${caraDe(k)}" alt="" width="26" height="26">`) : '<span class="ll-yo vacio"></span>'}<b>${k ? nom(k) : '…'}</b><i>${res ? res[n] : ''}</i></div>`;
    const llave = `<div class="llave" role="group" aria-label="Cuadro de la copa">${cr.map((ms, r) => `<div class="ll-r"><small>${['Cuartos', 'Semi', 'Final'][r]}</small><div class="ll-ms">${ms.map((x, i) => `<div class="ll-m${m && m.r === r && (x.a === 'yo' || x.b === 'yo') ? ' toca' : ''}${pend && pend.r === r && pend.i === i ? ' jugando' : ''}">${fila(x.a, 0, x.res)}${fila(x.b, 1, x.res)}</div>`).join('')}</div></div>`).join('')}</div>`;
    const frase = u && E.aj.chicanas !== false ? (CHICANAS[u.rival][u.gane ? 'fp' : 'fg'] || [])[c.id % 2] : '';
    let cab;
    if (campeon) cab = `<div class="copa-ico gana" aria-hidden="true">🏆</div><h1>¡La copa es tuya!</h1><p class="gris">Le ganaste la final ${u.pts[0]} a ${u.pts[1]} a ${PERSONAJES[u.rival].nombre}.</p>`;
    else if (afuera) cab = `<img class="diario-cara" src="${caraDe(u.rival, 'r')}" alt="${PERSONAJES[u.rival].nombre}" width="120" height="120" style="--c:${PERSONAJES[u.rival].color}"><h1>${u.r === 2 ? 'Llegaste a la final' : `Quedaste en ${u.r ? 'semifinal' : 'cuartos'}`}</h1><p class="gris">${PERSONAJES[u.rival].nombre} te ganó ${u.pts[1]} a ${u.pts[0]}.${frase ? ` “${frase}”` : ''}${gano && gano !== u.rival ? ` La copa se la llevó ${PERSONAJES[gano].nombre}.` : ''}</p>`;
    else cab = `${u ? `<h1>Pasaste a la ${m.r === 1 ? 'semifinal' : 'final'}</h1><p class="gris">Le ganaste ${u.pts[0]} a ${u.pts[1]} a ${PERSONAJES[u.rival].nombre}.${frase ? ` “${frase}”` : ''}</p>` : `<h1>Este es tu camino</h1><p class="gris">${PERSONAJES[c.fuera].nombre} quedó afuera: ${AFUERA_COPA[c.fuera]}.</p>`}`;
    const boton = m ? (m.rival && !pend ? `<a class="btn amarillo ancho" href="#/mesa/copa">${g ? `Seguir ${RONDAS_COPA[m.r].toLowerCase()}: van ${g.P.pts[0]} a ${g.P.pts[1]}` : `Jugar ${m.r === 0 ? 'cuartos' : m.r === 1 ? 'la semifinal' : 'la final'} contra ${PERSONAJES[m.rival].nombre}`}</a>` : '<button class="btn ancho" disabled>Se está jugando el otro partido</button>')
      : `${IA.botonesCompartir()}<button class="btn amarillo ancho" id="copaOtra">Jugar otra copa</button><a class="btn fantasma ancho" href="#/">Volver al inicio</a>`;
    app.innerHTML = `<section class="diario-pag copa-pag"><span class="chip amarillo">LA COPA${m ? ` · ${RONDAS_COPA[m.r].toUpperCase()}` : ''}</span>${cab}${llave}${boton}${m ? '<button class="btn fantasma" id="copaCero">Empezar otra copa</button>' : ''}${palmares}</section>${pie()}`;
    const otra = () => { E.copaIA = null; IA.borrarPartida('copa'); guardar(); IA.paginaCopa(); scrollTo(0, 0); };
    $('#copaOtra')?.addEventListener('click', otra);
    $('#copaCero')?.addEventListener('click', () => { const d = modal(`<h2>¿Empezar otra copa?</h2><p class="gris">Se pierde la que estás jugando.</p><button class="btn amarillo ancho" data-cerrar>Seguir con esta</button><button class="btn ancho" id="copaSi">Empezar otra</button>`); $('#copaSi', d).onclick = () => { d.remove(); otra(); }; });
    if (!m) {
      const txt = campeon ? `Gané la copa de truco contra la IA: ${[0, 1, 2].map(r => { const x = cr[r].find(y => y.a === 'yo' || y.b === 'yo'), yo = x.a === 'yo' ? 0 : 1; return `${x.res[yo]} a ${x.res[1 - yo]} a ${PERSONAJES[yo ? x.a : x.b].nombre}`; }).join(', ')}. ¿Vos la ganás?`
        : `Llegué hasta ${u.r === 2 ? 'la final' : u.r ? 'la semifinal' : 'cuartos'} de la copa de truco contra la IA. Me sacó ${PERSONAJES[u.rival].nombre} ${u.pts[1]} a ${u.pts[0]}. ¿Vos la ganás?`;
      IA.engancharCompartir(app, { texto: txt, hash: '#/copa', img: { tit: campeon ? 'Gané la copa' : u.r === 2 ? 'Llegué a la final' : `Llegué a ${u.r ? 'semifinal' : 'cuartos'}`, rival: u.rival, pts: u.pts, copa: campeon } });
      if (campeon && c.festejo !== true) { c.festejo = true; guardar(); papelitos(document.body); }
    }
    if (pend) setTimeout(() => {
      if (E.copaIA !== c || c.res[pend.r][pend.i]) return;
      c.res[pend.r][pend.i] = [...IA.jugarSolas(pend.a, pend.b, c.flor)]; guardar();
      if (/^#\/copa/.test(location.hash)) { const y = scrollY; IA.paginaCopa(); scrollTo(0, y); }
    }, 550);
  },
});
