// "Tu primera mano" (27/12): una mano guiada para el que nunca jugó. Está escrita de principio a fin (no usa el motor) para
// que siempre muestre lo mismo: valor de las cartas, tantos, envido, vueltas, truco y cuándo no querer. El paso queda guardado.
// Cartas: vos 3 de copa, 6 de copa y 1 de basto (29 de tanto) · El Nuevo 4 de basto, 7 de oro y 2 de espada (7 de tanto).
const LECCION = [
  { tit: 'Tres cartas cada uno', txt: 'La mano se juega en tres vueltas: cada uno tira una carta y gana la más alta. <b>El que gana dos vueltas se lleva la mano.</b>', sig: 'Entendido' },
  { tit: 'No gana el número más grande', txt: 'En el truco el orden es otro. Estas son de la más alta a la más baja.', escala: true, sig: 'Ya las vi' },
  { tit: 'Probá con las tuyas', txt: '¿Cuál de tus tres cartas es la más alta? Tocala.', toca: '1b', bien: 'Es el ancho de basto: solo le gana el ancho de espada.', mal: { '6c': 'El 6 es de las más bajas. Buscá otra.', '3c': 'El 3 es buena carta, pero tenés una mejor.' } },
  { tit: 'Los tantos', txt: 'Aparte de la mano se juega el <b>envido</b>: quién suma más con dos cartas del mismo palo. Sumás los números y le agregás 20. ¿Cuánto tenés con el 3 y el 6 de copa?', marca: ['3c', '6c'], ops: ['9', '19', '29'], ok: 2, bien: '3 más 6, más 20: 29. El máximo es 33, así que es muy bueno.', malOp: 'Casi: sumá 3 más 6 y agregale 20.', nota: 'Las figuras (10, 11 y 12) valen 0 para los tantos.' },
  { tit: 'Cantá envido', txt: 'Se canta en la primera vuelta, antes de tirar tu carta. Con 29 conviene.', boton: 'Envido', cls: 'canto', dice: 'Envido', resp: 'Quiero', bien: 'Lo quiso. Vos decís "29" y él dice "son buenas", porque tiene menos. Te llevás 2 puntos.', pts: [2, 0], nota: 'Si no lo quería, te llevabas 1.' },
  { tit: 'Primera vuelta', txt: 'Te toca salir. El ancho guardalo para el final: tirá el 3, que es alta y sirve para ganar esta.', toca: '3c', mal: { '1b': 'Esa guardala: la vas a necesitar al final.', '6c': 'Con el 6 es fácil que te ganen. Tirá el 3.' }, tira: '3c', el: '4b', bien: 'Tiró un 4, la más baja de todas. Primera vuelta tuya, y salís de nuevo.' },
  { tit: 'Segunda vuelta', txt: 'Ya ganaste una. Tirá el 6: si la perdés, todavía te queda el ancho.', toca: '6c', mal: { '1b': 'También podrías, pero guardarla te sirve para cantar. Tirá el 6.' }, tira: '6c', el: '7o', bien: 'La mató con el 7 de oro. Están una a una: define la última.' },
  { tit: 'Tercera vuelta', txt: 'El Nuevo salió con el 2 de espada, y tu ancho le gana. Antes de tirarlo, cantá <b>truco</b>: si lo quiere, la mano vale 2 en vez de 1.', antes: '2e', boton: 'Truco', cls: 'amarillo', dice: 'Truco', resp: 'Quiero', bien: 'Lo quiso. Ahora la mano vale 2.', nota: 'Después se puede subir a retruco (3) y a vale cuatro (4).' },
  { tit: 'Rematala', txt: 'Tirá el ancho de basto.', toca: '1b', mal: {}, tira: '1b', bien: 'Dos vueltas tuyas: ganaste la mano y sumaste 2 más. Van 4 a 0.', pts: [4, 0] },
  { tit: 'Una más: te cantan a vos', txt: 'Otra mano. Tenés 4, 5 y 6 de distintos palos y te cantan truco. ¿Qué hacés?', otra: ['4o', '5b', '6e'], dicho: 'Truco', ops: ['Quiero', 'No quiero'], ok: 1, pts: [4, 1], bien: 'Bien. Perdés 1 punto en vez de 2. Saber irse también es jugar bien.', malOp: 'Con esas cartas casi seguro perdés 2 puntos. Mirá la otra opción.', nota: 'Y se puede mentir: cantar truco sin nada para que el otro se vaya.' },
];
Object.assign(IA, {
  paginaLeccion() {
    let n = Math.max(0, Math.min(LECCION.length, E.leccionPaso || 0));
    const C = (id, x = '', at = '') => { const c = { n: parseInt(id), p: id.slice(-1) }; return `<img class="carta ${x}" src="${carta(c)}" alt="${Truco.nombreCarta(c)}" ${at}>`; };
    if (n >= LECCION.length) {
      app.innerHTML = `<section class="diario-pag"><span class="chip verde">TU PRIMERA MANO</span><h1>Ya sabés jugar</h1>
        <ul class="diario-reglas"><li><b>La mano:</b> gana el que gana dos vueltas.</li><li><b>Envido:</b> dos cartas del mismo palo más 20. Antes de tirar.</li><li><b>Truco:</b> sube la mano a 2, después a 3 y a 4.</li><li><b>Si no tenés nada:</b> no quiero, o al mazo.</li></ul>
        <button class="btn amarillo ancho" id="lecJugar">Jugar contra El Nuevo</button>
        <p class="gris chico">En la mesa, el signo <b>?</b> de arriba te dice qué tan buenas son tus cartas.</p>
        <a class="btn ancho" href="#/aprender">Leer todas las reglas</a><button class="btn fantasma" id="lecCero">Hacerla de nuevo</button></section>${pie()}`;
      $('#lecJugar').onclick = () => IA.jugar('nuevo');
      $('#lecCero').onclick = () => { E.leccionPaso = 0; guardar(); IA.paginaLeccion(); scrollTo(0, 0); };
      return;
    }
    const p = LECCION[n], antes = LECCION.slice(0, n), pts = antes.reduce((s, x) => x.pts || s, [0, 0]);
    const mias = [], suyas = []; antes.forEach(x => { if (x.tira) mias.push(x.tira); if (x.antes) suyas.push(x.antes); if (x.el) suyas.push(x.el); });
    const est = { hecho: false };
    const pintar = () => {
      const m = [...mias], s = [...suyas]; let pt = pts;
      if (p.antes) s.push(p.antes);
      if (est.hecho) { if (p.tira) m.push(p.tira); if (p.el) s.push(p.el); if (p.pts) pt = p.pts; }
      const mano = p.otra || ['3c', '6c', '1b'].filter(c => !m.includes(c)), quedan = p.otra ? 3 : 3 - s.length, bz = p.otra ? 0 : Math.max(m.length, s.length), puede = p.toca && !est.hecho;
      app.innerHTML = `<section class="mv lec"><div class="mv-top"><a class="icono" href="#/" aria-label="Salir">‹</a><div><small>Tu primera mano</small><b>${p.tit}</b></div><span class="mv-n">${n + 1} de ${LECCION.length}</span></div>
        <div class="lec-prog" aria-hidden="true"><i style="width:${(n + (est.hecho ? 1 : 0)) / LECCION.length * 100}%"></i></div>
        <p class="lec-txt">${p.txt}</p>
        ${p.escala ? `<div class="lec-escala">${[['1e', 'Ancho de espada'], ['1b', 'Ancho de basto'], ['7e', '7 de espada'], ['7o', '7 de oro'], ['3o', 'Los 3'], ['2c', 'Los 2'], ['1o', 'Los otros 1'], ['12e', '12, 11 y 10'], ['7c', 'Los otros 7'], ['4b', '6, 5 y 4']].map(([c, t], i) => `<div class="${i < 4 ? 'brava' : ''}">${C(c)}<span>${t}</span></div>`).join('')}</div>`
        : `<div class="mv-mesa"><div class="mv-marc"><span>Vos <b>${pt[0]}</b></span><span>El Nuevo <b>${pt[1]}</b></span></div>
          <div class="lec-riv"><img src="${caraDe('nuevo', est.hecho && p.tira === '1b' ? 's' : 'n')}" alt="El Nuevo" width="44" height="44">${p.dicho || (est.hecho && p.resp) ? `<span class="lec-dice">${p.dicho || p.resp}</span>` : `<div class="mv-cartas ch">${Array(Math.max(0, quedan)).fill(`<img class="carta" src="${DORSO}" alt="carta tapada">`).join('')}</div>`}</div>
          ${bz || !p.otra ? `<div class="mv-centro">${bz ? Array.from({ length: bz }, (_, i) => `<div class="mv-baza">${s[i] ? C(s[i]) : '<i></i>'}${m[i] ? C(m[i]) : '<i></i>'}</div>`).join('') : '<span class="gris">La mesa está vacía</span>'}</div>` : ''}
          <div class="mv-fila">${est.hecho && p.dice ? `<span class="lec-dice yo">${p.dice}</span>` : ''}<div class="mv-cartas${puede ? ' tocables' : ''}">${mano.map(c => C(c, (p.marca || []).includes(c) ? 'dada' : '', puede ? `data-c="${c}" role="button" tabindex="0"` : '')).join('')}</div></div></div>`}
        <div class="lec-pie" id="lecPie" role="status">${est.hecho || !est.aviso ? '' : `<p class="lec-mal">${est.aviso}</p>`}
          ${est.hecho ? `<p class="lec-bien">${p.bien}</p>${p.nota ? `<p class="gris chico">${p.nota}</p>` : ''}<button class="btn amarillo ancho" id="lecSig">Seguir</button>`
          : p.sig ? `<button class="btn amarillo ancho" id="lecSig">${p.sig}</button>`
          : p.boton ? `<button class="btn ${p.cls === 'canto' ? 'verde' : 'amarillo'} ancho" id="lecCanto">${p.boton}</button>`
          : p.ops ? `<div class="lec-ops">${p.ops.map((o, i) => `<button class="btn" data-op="${i}">${o}</button>`).join('')}</div>` : ''}</div></section>`;
      const listo = () => { est.hecho = true; Sonido.efecto(p.tira ? 'tirar' : 'gana_baza', { vol: .5 }); pintar(); $('#lecSig')?.focus({ preventScroll: true }); $('#lecSig')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); };
      const mal = t => { est.aviso = t; pintar(); };
      $('#lecSig')?.addEventListener('click', () => { E.leccionPaso = n + 1; if (n + 1 >= LECCION.length) E.leccionHecha = true; guardar(); IA.paginaLeccion(); scrollTo(0, 0); });
      $('#lecCanto')?.addEventListener('click', () => { Sonido.voz('ramon', p.boton === 'Truco' ? 'truco' : 'envido'); Sonido.voz(PERSONAJES.nuevo.voz, 'quiero', { espera: 6000 }); listo(); });
      app.querySelectorAll('.lec [data-c]').forEach(x => { x.onclick = () => (x.dataset.c === p.toca ? listo() : mal(p.mal[x.dataset.c] || 'Probá con otra.')); x.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); x.click(); } }; });
      app.querySelectorAll('.lec [data-op]').forEach(x => { x.onclick = () => (+x.dataset.op === p.ok ? listo() : mal(p.malOp)); });
    };
    pintar();
  },
});
