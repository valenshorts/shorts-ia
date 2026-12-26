// Truco de a cuatro (2 contra 2) y de a seis (3 contra 3) contra las máquinas, con señas privadas al compañero.
// De a 4: 0 vos (abajo), 1 rival a tu derecha, 2 tu compañero (arriba), 3 rival a tu izquierda.
// De a 6: 0 vos, 1 rival der. abajo, 2 compañero der. arriba, 3 rival enfrente, 4 compañero izq. arriba, 5 rival izq. abajo.
// Se juega en ese orden. Equipo = asiento % 2: 0 "Nosotros", 1 "Ellos".
// De a 6 hay pica pica (18/12): se alternan una redonda y una de pica pica mientras algún equipo tenga 5 o más
// y ninguno llegue a 25 (a 15: de 3 a 12). En la pica pica cada uno juega un mano a mano contra el de enfrente,
// los tres uno detrás del otro (primero el mano, el que da último) y cada punto va al equipo.
// El partido 1 contra 1 (motor.js) queda igual; esto va aparte y se carga después de app.js.
const Truco4 = (() => {
  const { jerarquia, envido, cartasDelTanto, tieneFlor, valorFlor } = Truco;
  const PALOS = ['e', 'b', 'o', 'c'], NUMS = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12];
  const BARAJA = []; for (const p of PALOS) for (const n of NUMS) BARAJA.push({ n, p, id: n + p });
  const eq = j => j % 2;
  const VALOR_TRUCO = [1, 2, 3, 4];
  const NOM_TRUCO = ['', 'TRUCO', 'RETRUCO', 'VALE CUATRO'];
  const NOM_ENV = { envido: 'ENVIDO', real: 'REAL ENVIDO', falta: 'FALTA ENVIDO' };
  const mezclar = () => { const m = BARAJA.map(c => ({ ...c })); for (let i = m.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); [m[i], m[k]] = [m[k], m[i]]; } return m; };

  function ganadorDe(r, equipoMano) {
    const w = [0, 0]; r.forEach(x => { if (x !== 'p') w[x]++; });
    if (w[0] >= 2) return 0; if (w[1] >= 2) return 1;
    if (r.length === 2) { if (r[0] === 'p' && r[1] !== 'p') return r[1]; if (r[1] === 'p' && r[0] !== 'p') return r[0]; }
    if (r.length === 3) { const pr = r.find(x => x !== 'p'); if (r[0] === 'p' && r[1] === 'p') return r[2] === 'p' ? equipoMano : r[2]; return pr === undefined ? equipoMano : pr; }
    return null;
  }

  class Partida4 {
    constructor({ meta = 15, nombres = ['Vos', 'Rival 1', 'Compañero', 'Rival 2'], flor = false, n = 4 } = {}) {
      this.meta = meta; this.nombres = nombres; this.conFlor = !!flor;
      this.n = n === 6 ? 6 : 4; this.asientos = [...Array(this.n).keys()];
      this.ultima = 'pica'; // la primera es redonda
      this.pts = [0, 0]; this.manoDe = Math.floor(Math.random() * this.n);
      this.fin = null; this.oyentes = [];
      this.nuevaMano(true);
    }
    on(f) { this.oyentes.push(f); }
    emitir(ev) { this.oyentes.forEach(f => f(ev)); }

    // pica pica: de a 6, alternada con la redonda, mientras algún equipo tenga 5 o más y ninguno llegue a 25 (a 15: 3 y 12)
    enPica() {
      if (this.n !== 6) return false;
      const [desde, hasta] = this.meta === 30 ? [5, 25] : [3, 12], mx = Math.max(...this.pts);
      return mx >= desde && mx < hasta;
    }
    nuevaMano(primera) {
      if (!primera) this.manoDe = (this.manoDe + 1) % this.n;
      const m = mezclar();
      this.cartas = this.asientos.map(j => m.slice(j * 3, j * 3 + 3));
      this.inicial = this.cartas.map(h => h.slice());
      this.envidoTengo = this.cartas.map(envido);
      this.florDe = this.cartas.map(h => this.conFlor && tieneFlor(h));
      this.florTengo = this.cartas.map(valorFlor);
      this.pica = null;
      if (this.enPica() && this.ultima === 'redonda') {
        const d = this.manoDe;
        this.pica = { i: 0, duelos: [0, 1, 2].map(k => [(d + k) % 6, (d + k + 3) % 6]) };
        this.ultima = 'pica';
      } else this.ultima = 'redonda';
      this.empezar();
      this.emitir({ tipo: 'mano' });
    }
    // arranca la mano (o el mano a mano de la pica pica que toca) con las cartas ya repartidas
    empezar() {
      this.act = this.pica ? this.pica.duelos[this.pica.i].slice() : this.asientos.map(i => (this.manoDe + i) % this.n);
      this.flor = { hecho: false, gana: null, j: null };
      this.mesa = this.asientos.map(() => []);
      this.bazas = [];          // 0 / 1 / 'p' (equipo que ganó cada baza)
      this.gano = [];           // asiento que ganó cada baza (null si parda)
      this.lider = this.act[0]; // quien abre la baza en curso
      this.turno = this.act[0];
      this.truco = { nivel: 0, puedeSubir: null, pend: null };
      this.env = { hecho: false, pend: null, canto: null, dichos: null };
      this.manoTerminada = false;
    }
    get mano() { return this.act[0]; }
    juega(j) { return this.act.includes(j); }
    sig(j) { return this.act[(this.act.indexOf(j) + 1) % this.act.length]; }
    cerca(x) { return this.act.indexOf(x); }

    // Al canto contesta el otro equipo: si cantan ellos, contestás vos; si canta tu equipo, el rival que sigue.
    responde(por) {
      if (eq(por) === 1 && this.juega(0)) return 0;
      let x = this.sig(por); while (eq(x) === eq(por)) x = this.sig(x);
      return x;
    }
    quienActua() {
      if (this.env.canto) return this.env.canto.orden[this.env.canto.i];
      if (this.env.pend) return this.responde(this.env.pend.por);
      if (this.truco.pend) return this.responde(this.truco.pend.por);
      return this.turno;
    }
    // cartas de la baza en curso, en el orden en que se tiraron
    jugadasBaza() {
      const k = this.bazas.length, out = [];
      const L = this.act.indexOf(this.lider);
      for (let i = 0; i < this.act.length; i++) { const x = this.act[(L + i) % this.act.length]; if (this.mesa[x].length > k) out.push({ j: x, c: this.mesa[x][k] }); }
      return out;
    }
    // la carta que va ganando la baza en curso (parda si empatan dos de equipos distintos)
    ganandoAhora() {
      const js = this.jugadasBaza(); if (!js.length) return null;
      const top = Math.max(...js.map(o => jerarquia(o.c)));
      const w = js.filter(o => jerarquia(o.c) === top);
      return { j: w[0].j, c: w[0].c, parda: new Set(w.map(o => eq(o.j))).size > 1 };
    }

    // a igual tanto gana el que está más cerca del mano
    leGana(j, mejor) { const n = this.envidoTengo[j]; return n > mejor.n || (n === mejor.n && this.cerca(j) < this.cerca(mejor.j)); }
    puedeFlor(j) {
      if (!this.florDe[j] || this.flor.hecho || this.manoTerminada || this.env.canto) return false;
      if (this.mesa[j].length > 0) return false;
      if (this.truco.pend && this.truco.pend.nivel > 1) return false;
      return true;
    }
    puedeEnvido(j) {
      if (this.florDe[j] || this.flor.hecho) return false;
      if (this.env.hecho || this.env.pend || this.env.canto || this.manoTerminada) return false;
      if (this.bazas.length > 0) return false;
      if (this.truco.nivel > 0 && !this.truco.pend) return false;
      if (this.truco.pend && this.truco.pend.nivel > 1) return false;
      // ya tiraste tu carta: no hay envido ni "el envido está primero", aunque te canten truco (Valentín 23/12).
      // Solo puede el que todavía no tiró la suya.
      if (this.mesa[j].length > 0) return false;
      return true;
    }
    puedeTruco(j) {
      if (this.manoTerminada || this.env.pend || this.env.canto) return false;
      const t = this.truco;
      // "al último cuatro no se le canta": si falto solo yo en la última baza y lo mejor de ellos es un 4, se tira la carta y listo
      const k = this.bazas.length, ellos = this.act.filter(x => eq(x) !== eq(j));
      if (k === 2 && this.act.every(x => x === j || this.mesa[x].length > 2) && Math.max(...ellos.map(x => jerarquia(this.mesa[x][2]))) === 1) return false;
      if (t.pend) return eq(t.pend.por) !== eq(j) && t.pend.nivel < 3;
      if (this.turno !== j || t.nivel >= 3) return false;
      return t.puedeSubir === null || t.puedeSubir === eq(j);
    }

    opciones(j) {
      const o = [];
      if (this.fin || this.manoTerminada || this.quienActua() !== j) return o;
      if (this.env.canto) {
        const c = this.env.canto;
        if (!c.mejor) return ['tanto'];
        return this.leGana(j, c.mejor) ? ['mejores', 'buenas'] : ['buenas'];
      }
      if (this.env.pend) {
        const c = this.env.pend.cadena;
        o.push('quiero', 'noquiero');
        if (this.puedeFlor(j)) { o.push('flor'); return o; }
        if (c.filter(x => x === 'envido').length < 2 && !c.includes('real') && !c.includes('falta')) o.push('envido');
        if (!c.includes('real') && !c.includes('falta')) o.push('real');
        if (!c.includes('falta')) o.push('falta');
        return o;
      }
      if (this.truco.pend) {
        o.push('quiero', 'noquiero');
        if (this.puedeTruco(j)) o.push('subir');
        if (this.puedeFlor(j)) o.push('flor');
        if (this.puedeEnvido(j)) o.push('envido', 'real', 'falta');
        return o;
      }
      o.push('jugar');
      if (this.puedeFlor(j)) o.push('flor');
      if (this.puedeEnvido(j)) o.push('envido', 'real', 'falta');
      if (this.puedeTruco(j)) o.push('truco');
      o.push('mazo');
      return o;
    }

    accion(j, tipo, arg) {
      const op = this.opciones(j);
      if (!op.includes(tipo) && !(tipo === 'truco' && op.includes('subir'))) return false;
      const t = tipo === 'subir' ? 'truco' : tipo;
      if (tipo === 'jugar') return this.jugar(j, arg);
      if (tipo === 'tanto' || tipo === 'mejores' || tipo === 'buenas') {
        const c = this.env.canto, n = this.envidoTengo[j];
        if (tipo === 'buenas') {
          // "son buenas" vale para todo el equipo y lo dice uno solo: si todavía falta hablar un compañero,
          // este pasa y deja que diga él; si no queda ninguno, el equipo dice "son buenas" y no habla más (18/12)
          const falta = c.orden.slice(c.i + 1).some(x => x !== j && eq(x) === eq(j));
          if (falta && !this.leGana(j, c.mejor)) { this.emitir({ tipo: 'tanto', j, n, dice: 'paso' }); return this.avanzarCanto(); }
          c.cerrados.push(eq(j));
        } else {
          // si cambia de equipo el que va ganando, los que habían pasado del otro equipo vuelven a decir
          if (c.mejor && eq(c.mejor.j) !== eq(j)) { const vuelven = c.pasaron.filter(x => eq(x) !== eq(j)); c.pasaron = c.pasaron.filter(x => eq(x) === eq(j)); c.orden.push(...vuelven); }
          c.mejor = { j, n };
        }
        this.emitir({ tipo: 'tanto', j, n, dice: tipo === 'tanto' ? 'n' : tipo === 'mejores' ? 'm' : 'buenas' });
        return this.avanzarCanto();
      }
      if (tipo === 'flor') return this.cantarFlor(j);
      if (tipo === 'mazo') {
        this.emitir({ tipo: 'canto', j, txt: 'ME VOY AL MAZO' });
        let p = VALOR_TRUCO[this.truco.nivel];
        if (!this.env.hecho && this.truco.nivel === 0 && this.bazas.length === 0 && this.mesa[j].length === 0) p += 1; // con un truco ya querido el envido no corre más (26/12)
        return this.cerrarMano(1 - eq(j), p, `${this.nombres[j]} se fue al mazo`);
      }
      if (['envido', 'real', 'falta'].includes(tipo)) {
        // "el envido está primero": cantado contra un truco, el truco queda anulado y hay que volver a cantarlo
        const primero = !this.env.pend && !!this.truco.pend;
        if (primero) this.truco.pend = null;
        if (this.env.pend) this.env.pend.cadena.push(tipo), this.env.pend.por = j;
        else this.env.pend = { por: j, cadena: [tipo] };
        this.emitir({ tipo: 'canto', j, txt: (primero ? 'PRIMERO ' : '') + NOM_ENV[tipo] + '!' });
        return true;
      }
      if (t === 'truco') {
        const nivel = (this.truco.pend ? this.truco.pend.nivel : this.truco.nivel) + 1;
        if (this.truco.pend) this.truco.nivel = this.truco.pend.nivel;
        this.truco.pend = { por: j, nivel };
        this.emitir({ tipo: 'canto', j, txt: NOM_TRUCO[nivel] + '!' });
        return true;
      }
      if (tipo === 'quiero' || tipo === 'noquiero') {
        const si = tipo === 'quiero';
        this.emitir({ tipo: 'canto', j, txt: si ? 'QUIERO' : 'NO QUIERO' });
        if (this.env.pend) return this.resolverEnvido(j, si);
        const tp = this.truco.pend;
        if (si) {
          this.truco.nivel = tp.nivel; this.truco.puedeSubir = eq(j); this.truco.pend = null;
          this.emitir({ tipo: 'estado' });
          return true;
        }
        return this.cerrarMano(eq(tp.por), VALOR_TRUCO[tp.nivel - 1], `no quisieron el ${NOM_TRUCO[tp.nivel].toLowerCase()}`);
      }
      return false;
    }

    puntosEnvido(cadena) {
      // en la pica pica la falta vale 6 como mucho: si al que va ganando le falta menos, vale lo que le falta
      let falta = this.meta - Math.max(...this.pts);
      if (this.pica) falta = Math.min(6, falta);
      let q = 0;
      for (const c of cadena) q += c === 'envido' ? 2 : c === 'real' ? 3 : 0;
      if (cadena.includes('falta')) q = falta;
      let nq = 1;
      if (cadena.length > 1) { nq = 0; for (const c of cadena.slice(0, -1)) nq += c === 'envido' ? 2 : c === 'real' ? 3 : 0; }
      return { q, nq };
    }
    resolverEnvido(j, si) {
      const { cadena, por } = this.env.pend;
      const { q, nq } = this.puntosEnvido(cadena);
      this.env.pend = null; this.env.hecho = true;
      if (!si) this.sumar(eq(por), nq);
      else {
        // se cantan los tantos en orden desde el mano; el que no mejora dice "son buenas",
        // y los compañeros del que va ganando pasan
        const orden = this.act.slice();
        this.env.canto = { orden, i: 0, mejor: null, cadena, q, pasaron: [], cerrados: [] };
      }
      if (!this.fin) this.emitir({ tipo: 'estado' });
      return true;
    }
    avanzarCanto() {
      const c = this.env.canto;
      c.i++;
      while (c.i < c.orden.length && (eq(c.orden[c.i]) === eq(c.mejor.j) || c.cerrados.includes(eq(c.orden[c.i])))) {
        const x = c.orden[c.i];
        if (eq(x) === eq(c.mejor.j)) c.pasaron.push(x); // los del equipo que ya dijo "son buenas" no vuelven

        this.emitir({ tipo: 'tanto', j: x, n: this.envidoTengo[x], dice: 'paso' });
        c.i++;
      }
      if (c.i >= c.orden.length) return this.cerrarEnvido();
      this.emitir({ tipo: 'estado' });
      return true;
    }
    cerrarEnvido() {
      const { cadena, mejor } = this.env.canto;
      let q = this.env.canto.q;
      this.env.canto = null;
      const gana = eq(mejor.j);
      this.env.dichos = { gana, j: mejor.j, n: mejor.n };
      this.emitir({ tipo: 'envido', gana, j: mejor.j, n: mejor.n, q });
      this.sumar(gana, q);
      if (!this.fin) this.emitir({ tipo: 'estado' });
      return true;
    }
    cantarFlor(j) {
      this.env.pend = null; this.env.hecho = true; this.flor.hecho = true;
      this.emitir({ tipo: 'canto', j, txt: 'FLOR!' });
      const f = this.florTengo, cerca = x => this.cerca(x);
      const mejorDe = e => this.act.filter(x => eq(x) === e && this.florDe[x]).sort((a, b) => f[b] - f[a] || cerca(a) - cerca(b))[0];
      const mia = mejorDe(eq(j)), suya = mejorDe(1 - eq(j));
      let w = mia, p = 3;
      if (suya !== undefined) {
        this.emitir({ tipo: 'canto', j: suya, txt: 'CON FLOR!' });
        w = f[mia] > f[suya] ? mia : f[suya] > f[mia] ? suya : cerca(mia) < cerca(suya) ? mia : suya;
        p = 6;
      }
      this.flor.gana = eq(w); this.flor.j = w;
      this.emitir({ tipo: 'flor', gana: eq(w), j: w, p, ambas: suya !== undefined, n: f[w] });
      this.sumar(eq(w), p);
      if (!this.fin) this.emitir({ tipo: 'estado' });
      return true;
    }

    sumar(e, p) {
      this.pts[e] += p;
      if (this.pts[e] >= this.meta && !this.fin) { this.fin = { gana: e, pts: [...this.pts] }; this.emitir({ tipo: 'fin', gana: e }); }
    }

    jugar(j, idx) {
      const c = this.cartas[j][idx];
      if (!c) return false;
      this.cartas[j].splice(idx, 1);
      this.mesa[j].push(c);
      this.emitir({ tipo: 'jugada', j, c });
      const k = this.bazas.length;
      if (this.act.every(x => this.mesa[x].length > k)) {
        const g = this.ganandoAhora();
        const r = g.parda ? 'p' : eq(g.j);
        this.bazas.push(r); this.gano.push(g.parda ? null : g.j);
        this.emitir({ tipo: 'baza', gana: r, j: g.j });
        const w = ganadorDe(this.bazas, eq(this.mano));
        if (w !== null) return this.cerrarMano(w, VALOR_TRUCO[this.truco.nivel], 'ganaron las bazas');
        this.lider = g.j; this.turno = g.j; // abre la que sigue el que ganó (en parda, el primero que la empató)
      } else this.turno = this.sig(j);
      this.emitir({ tipo: 'estado' });
      return true;
    }

    cerrarMano(g, p, motivo) {
      this.manoTerminada = true; this.env.pend = null; this.env.canto = null; this.truco.pend = null;
      let muestra = null;
      if (this.flor.j !== null) { const w = this.flor.j; muestra = { j: w, cartas: this.inicial[w], tanto: this.florTengo[w], flor: true }; }
      else if (this.env.dichos) { const w = this.env.dichos.j; muestra = { j: w, cartas: cartasDelTanto(this.inicial[w]), tanto: this.envidoTengo[w] }; }
      const pica = this.pica ? { i: this.pica.i, act: this.act.slice() } : null;
      this.emitir({ tipo: 'finmano', gana: g, p, motivo, muestra, pica });
      this.sumar(g, p);
      return true;
    }
    siguiente() {
      if (this.fin || !this.manoTerminada) return;
      if (this.pica && this.pica.i < 2) { this.pica.i++; this.empezar(); this.emitir({ tipo: 'mano', duelo: true }); }
      else this.nuevaMano(false);
    }
  }

  // ===== Máquinas =====
  // Cada máquina conoce sus cartas y las del compañero si se las mostró; las demás las simula muchas veces.
  function elegirSim(h, actual, x) {
    h.sort((a, b) => jerarquia(a) - jerarquia(b));
    if (!actual.length) return h.pop();
    const top = actual.reduce((m, o) => (jerarquia(o.c) > jerarquia(m.c) ? o : m));
    if (eq(top.j) === eq(x)) return h.shift();
    const i = h.findIndex(c => jerarquia(c) > jerarquia(top.c));
    return h.splice(i >= 0 ? i : 0, 1)[0];
  }
  function simular(P, manos) {
    const bazas = P.bazas.slice(), A = P.act, n = A.length; let lider = P.lider, actual = P.jugadasBaza();
    let g = ganadorDe(bazas, eq(P.mano));
    while (g === null && bazas.length < 3) {
      const L = A.indexOf(lider);
      for (let i = 0; i < n; i++) { const x = A[(L + i) % n]; if (actual.some(o => o.j === x) || !manos[x].length) continue; actual.push({ j: x, c: elegirSim(manos[x], actual, x) }); }
      if (actual.length < n) break;
      const top = Math.max(...actual.map(o => jerarquia(o.c))), w = actual.filter(o => jerarquia(o.c) === top);
      bazas.push(new Set(w.map(o => eq(o.j))).size > 1 ? 'p' : eq(w[0].j));
      lider = w[0].j; actual = [];
      g = ganadorDe(bazas, eq(P.mano));
    }
    return g === null ? eq(P.mano) : g;
  }
  function chanceTruco(P, j, conoce, n = 90) {
    const vistas = new Set();
    [j, ...conoce].forEach(x => P.cartas[x].forEach(c => vistas.add(c.id)));
    P.mesa.flat().forEach(c => vistas.add(c.id));
    const libres = BARAJA.filter(c => !vistas.has(c.id));
    let g = 0;
    for (let s = 0; s < n; s++) {
      const pool = libres.slice();
      const manos = P.asientos.map(x => {
        if (!P.juega(x)) return [];
        if (x === j || conoce.has(x)) return P.cartas[x].slice();
        const h = []; for (let q = 0; q < P.cartas[x].length; q++) h.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
        return h;
      });
      if (simular(P, manos) === eq(j)) g++;
    }
    return g / n;
  }
  const tantoEquipo = (P, j, conoce) => Math.max(P.envidoTengo[j], ...[...conoce].filter(x => eq(x) === eq(j) && P.juega(x)).map(x => P.envidoTengo[x]));
  function chanceEnvido(P, j, conoce) {
    const mio = tantoEquipo(P, j, conoce), vistas = new Set();
    [j, ...conoce].forEach(x => P.inicial[x].forEach(c => vistas.add(c.id)));
    const libres = BARAJA.filter(c => !vistas.has(c.id));
    let g = 0;
    for (let k = 0; k < 140; k++) {
      let mejor = 0;
      for (const x of P.act.filter(x => eq(x) !== eq(j))) {
        const pool = libres.slice(), s = [...P.mesa[x]];
        while (s.length < 3) s.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
        mejor = Math.max(mejor, envido(s));
      }
      if (P.env.pend && eq(P.env.pend.por) !== eq(j) && mejor < 24 && Math.random() < .5) mejor += 4; // si cantaron, suelen tener
      g += mio > mejor ? 1 : mio === mejor ? .5 : 0;
    }
    return g / 140;
  }

  // sena: lo que le pidió el compañero ('mata', 'pone', 'deja', 'truco', 'envido'); animo: +/- según "vengo bien/mal"
  function bot(P, j, { conoce = new Set(), pers = {}, sena = null, animo = 0 } = {}) {
    const op = P.opciones(j);
    if (!op.length) return null;
    const yo = eq(j), o = 1 - yo, az = Math.random();
    const bluff = 0.1 * (pers.bluff ?? 1);
    const falta = P.puntosEnvido(['falta']).q, mis = P.pts[yo], sus = P.pts[o];
    if (op.includes('flor')) return { tipo: 'flor' };
    if (P.env.canto) return { tipo: op.includes('mejores') ? 'mejores' : op[0] };
    if (P.env.pend) {
      const c = P.env.pend.cadena, q = P.puntosEnvido(c), pe = chanceEnvido(P, j, conoce);
      if (P.pts[o] + q.nq >= P.meta) return { tipo: 'quiero' };
      if (pe > .85 && op.includes('falta') && falta <= 10 && az < .5) return { tipo: 'falta' };
      if (pe > .75 && op.includes('real') && az < .45) return { tipo: 'real' };
      const tengo = tantoEquipo(P, j, conoce);
      if (!c.includes('falta') && tengo >= 28) return { tipo: 'quiero' };
      if (c.includes('falta') && tengo >= 29) return { tipo: 'quiero' };
      const cuanto = c.includes('falta') ? Math.max(q.q, falta) : q.q;
      const umbral = Math.max(.05, (cuanto - q.nq) / (2 * cuanto)) + .1 + (P.pts[o] + cuanto >= P.meta ? .12 : 0) - (pers.envido ?? 0) * .02;
      return { tipo: pe >= umbral ? 'quiero' : 'noquiero' };
    }
    if (P.truco.pend) {
      if (op.includes('envido') && tantoEquipo(P, j, conoce) >= 28 && az < .8) return { tipo: tantoEquipo(P, j, conoce) >= 31 ? 'real' : 'envido' };
      const L = P.truco.pend.nivel, gana = VALOR_TRUCO[L], pierde = VALOR_TRUCO[L - 1];
      if (P.pts[o] + pierde >= P.meta) return { tipo: 'quiero' };
      const pt = chanceTruco(P, j, conoce) + animo;
      if (op.includes('subir') && (pt > .82 || (az < bluff * .5 && pt > .5))) return { tipo: 'subir' };
      const umbral = (gana - pierde) / (2 * gana) + .1;
      return { tipo: pt >= umbral || az < bluff * .6 ? 'quiero' : 'noquiero' };
    }
    if (sena === 'callado') return { tipo: 'jugar', arg: cartaBot(P, j, null) };
    if (op.includes('envido')) {
      if (sena === 'envido') return { tipo: 'envido' };
      if (mis === P.meta - 1) return { tipo: 'falta' };                // a uno de ganar: la falta, y si no la quieren también gana
      const env = tantoEquipo(P, j, conoce) + (pers.envido ?? 0);
      const ultimo = j === P.act[P.act.length - 1]; // el último en tirar en la primera
      // a la pesca: con mucho envido, si todavía le pueden cantar, a veces se calla y espera para subir
      const pesca = !ultimo && env >= 29 && Math.random() < .35;
      if (!pesca) {
        // la falta solo cuando al rival le falta poco: si no, el otro se asusta y se va por 1
        if (env >= 31 && az < .2 && P.pts[o] >= P.meta - 4) return { tipo: 'falta' };
        // con mucho, casi siempre un envido simple, haciéndose el que no tiene, para que lo quieran
        if (env >= 29 && az < .25) return { tipo: 'real' };
        if (env >= 27 && az < .75) return { tipo: 'envido' };
        if (env < 20 && az < bluff * .6) return { tipo: 'envido' };
        // si nadie cantó nada, el último en tirar a veces se la juega con la falta sin tener nada, para rascar un punto
        if (ultimo && env < 23 && az > .94 && P.pts[o] < P.meta - 6) return { tipo: 'falta' };
      }
    }
    if (op.includes('truco')) {
      if (sena === 'truco') return { tipo: 'truco' };
      if (mis + VALOR_TRUCO[P.truco.nivel] >= P.meta) return { tipo: 'jugar', arg: cartaBot(P, j, sena) }; // con esta mano ya gana: subir regala
      if (sus === P.meta - 1 && P.truco.nivel === 0) return { tipo: 'truco' };                          // ellos a uno: perder la mano es perder igual
      const pt = chanceTruco(P, j, conoce) + animo, sig = P.truco.nivel + 1;
      if (pt >= [0, .64, .74, .82][sig] || (az < bluff && P.truco.nivel === 0 && pt > .35)) return { tipo: 'truco' };
    }
    return { tipo: 'jugar', arg: cartaBot(P, j, sena) };
  }
  function cartaBot(P, j, sena) {
    const idx = P.cartas[j].map((c, i) => ({ i, f: jerarquia(c) })).sort((a, b) => a.f - b.f);
    const baja = idx[0].i, alta = idx[idx.length - 1].i;
    const g = P.ganandoAhora();
    if (sena === 'pone') return alta;
    if (sena === 'deja') return baja;
    if (!g) { // abre la baza
      if (P.bazas.length === 0) return idx[Math.min(1, idx.length - 1)].i;
      return P.bazas.includes(eq(j)) ? baja : alta;
    }
    if (eq(g.j) === eq(j) && !g.parda && sena !== 'mata') return baja; // va ganando el compañero
    const mata = idx.find(x => x.f > jerarquia(g.c));
    if (mata) return mata.i;
    const empata = idx.find(x => x.f === jerarquia(g.c));
    if (empata && P.bazas.includes(eq(j))) return empata.i;
    return baja;
  }

  return { Partida4, bot, chanceTruco, tantoEquipo, eq };
})();

// ===== Mesa de a cuatro =====
let M4 = null;
// el menú de envido se cierra al tocar cualquier otro lado
document.addEventListener('click', e => { if (M4 && M4.envAbierto && M4.P && $('#acc4') && !e.target.closest('.env-pop')) { M4.envAbierto = false; render4(); } });
const SENAS4 = [['mata', 'Matala'], ['pone', 'Poné la mejor'], ['deja', 'Dejá, voy yo'], ['truco', 'Cantá truco'], ['envido', 'Cantá envido'], ['mostrar', 'Mostrarle mis cartas'], ['callado', 'Callado'], ['bien', 'Vengo bien'], ['mal', 'Vengo mal']];
const POS4 = ['abajo', 'der', 'arriba', 'izq'];
const POS6 = ['abajo', 'dab', 'dar', 'arriba', 'iar', 'iab'];
const pos4 = j => (M4 && M4.n === 6 ? POS6 : POS4)[j];
// mesa de a seis armada como trucogame (18/12): mesa de ocho lados en perspectiva, cada uno en su lugar del borde
// con sus cartas al lado, la marca de su equipo en la mesa y "vs" en el medio (dibujo propio, solo la disposición)
const ANG6 = [270, 330, 30, 90, 150, 210];          // ángulo de cada asiento sobre la mesa (0 = derecha, 90 = el de enfrente)
const CAJA6 = { x: 4, w: 92, y: 19, h: 50 };        // dónde va la mesa, en % del paño
function pto6(a, r) {
  const rad = a * Math.PI / 180, px = Math.cos(rad) * r, pz = Math.sin(rad) * r, k = .6, t = (pz + 1) / 2;
  return { u: .5 + .5 * px / (1 + k * t), v: 1 - t * (1 + k) / (1 + k * t) };
}
const en6 = (a, r) => { const { u, v } = pto6(a, r); return { x: CAJA6.x + u * CAJA6.w, y: CAJA6.y + v * CAJA6.h }; };
const sty6 = (a, r, minx = 0, maxx = 100) => { const q = en6(a, r); return `left:${Math.min(maxx, Math.max(minx, q.x)).toFixed(2)}%;top:${q.y.toFixed(2)}%`; };
function tabla6() {
  const R = 1 / Math.cos(Math.PI / 8);
  const poli = (r, dv = 0) => [...Array(8).keys()].map(i => { const { u, v } = pto6(22.5 + i * 45, r); return `${(u * 1000).toFixed(1)},${((v + dv) * 1000).toFixed(1)}`; }).join(' ');
  const pts = (arr) => arr.map(([a, r]) => { const { u, v } = pto6(a, r); return `${(u * 1000).toFixed(1)},${(v * 1000).toFixed(1)}`; }).join(' ');
  const marcas = ANG6.map((a, j) => `<polyline class="marca6 ${j % 2 ? 'ellos' : 'nos'}" points="${pts([[a - 25, .80], [a - 20, .62], [a + 20, .62], [a + 25, .80]])}"/>`).join('');
  const c = pto6(0, 0);
  return `<svg class="mesa6-svg" viewBox="0 0 1000 1000" preserveAspectRatio="none" aria-hidden="true">
    <defs><radialGradient id="t6m" cx="50%" cy="38%" r="70%"><stop offset="0" stop-color="#5a3721"/><stop offset=".5" stop-color="#3c2416"/><stop offset="1" stop-color="#22140b"/></radialGradient>
      <linearGradient id="t6b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0c777"/><stop offset=".45" stop-color="#c48a3c"/><stop offset="1" stop-color="#6e4518"/></linearGradient>
      </defs>
    <polygon class="falda6" points="${poli(R * 1.03, .05)}"/>
    <polygon points="${poli(R * 1.03)}" fill="url(#t6b)"/>
    <polygon points="${poli(R * .975)}" fill="url(#t6m)"/>
    <polygon class="filete6" points="${poli(R * .955)}"/>
    ${marcas}
  </svg><span class="vs6" style="left:${(c.u * 100).toFixed(2)}%;top:${(c.v * 100).toFixed(2)}%">vs</span>`;
}
const sillas4 = () => [...Array(M4 ? M4.n : 4).keys()];

function parar4() { if (!M4) return; clearTimeout(M4.timer); M4.timers.forEach(clearTimeout); M4 = null; }
function mesa4(sub, n = 4) {
  parar4();
  const partes = location.hash.replace(/^#\/?/, '').split('/');
  const meta = +sub === 30 ? 30 : 15, flor = partes[4] === 'flor';
  let keys;
  if (n === 6) {
    // los dos que comparten voz (Don Ramón y El Chueco) van en equipos distintos
    const mezcla = a => a.sort(() => Math.random() - .5);
    if (window.MODO_IA) { // como en el video de a seis: vos y el resto del mundo contra los yanquis
      const y = mezcla(['calculador', 'chamuyero', 'memoriosa']), c = mezcla(['gasolero', 'calladita', 'ventarron']);
      keys = [null, y[0], c[0], y[1], c[1], y[2]];
    } else {
    const o = mezcla(['tano', 'pepa', 'gringo']), r = Math.random() < .5;
    const rivales = mezcla([r ? 'ramon' : 'chueco', o[0], o[1]]), compas = mezcla([r ? 'chueco' : 'ramon', o[2]]);
    keys = [null, rivales[0], compas[0], rivales[1], compas[1], rivales[2]]; }
  } else {
    const ks = Object.keys(PERSONAJES).sort(() => Math.random() - .5).slice(0, 3); // compañero, rival der, rival izq
    keys = [null, ks[1], ks[0], ks[2]];
  }
  const nombres = keys.map(k => (k ? PERSONAJES[k].nombre : E.apodo));
  const lado = n / 2;
  M4 = { n, meta, flor, keys, nombres, hash: location.hash, timer: null, timers: [], sena: null, animo: 0, compartio: false, vistas: new Set(), manoAnim: null };
  const P = new Truco4.Partida4({ meta, nombres, flor, n });
  M4.P = P;
  P.on(ev4);
  document.body.classList.add('en-mesa');
  Sonido.musica('mesa');
  const lado6 = j => (n !== 6 || !j ? '' : j === 3 ? ' lado-arriba' : j < 3 ? ' lado-der' : ' lado-izq');
  const asiento = j => `<div class="asiento a-${pos4(j)} ${j % 2 ? 'ellos' : 'nos'}${j && j % 2 === 0 ? ' tocable' : ''}${lado6(j)}" id="as${j}"${n === 6 && j ? ` style="${sty6(ANG6[j], 1.13, 14, 86)}"` : ''}${j && j % 2 === 0 ? ` role="button" tabindex="0" title="Tocá para ver las cartas de ${esc(nombres[j])}"` : ''}>
      <span class="anillo4">${j ? cara(keys[j], true) : avYo('m')}<span class="es-mano" id="mn${j}">MANO</span></span>
      <div class="nom"><b class="elipsis">${esc(nombres[j])}</b><small>${j === 0 ? 'Vos' : j % 2 === 0 ? 'Compañero' : 'Rival'}</small></div>
      <span class="chapa4" id="ch${j}"></span><div class="glob4" id="gl${j}"></div><div class="mu4" id="mu${j}"></div>
      ${j ? `<div class="dorsos" id="do${j}"></div>` : ''}</div>`;
  app.innerHTML = `<div class="mesa-pag mesa4 ${n === 6 ? 'mesa6' : ''} es-practica">
    <div class="mesa-top"><a class="icono" href="${window.MODO_IA ? '#/' : '#/practica'}" aria-label="Salir">‹</a>
      <span class="modo-chip off">${window.MODO_IA ? 'CONTRA LA MÁQUINA' : '🤖 PRÁCTICA'}</span>
      <span class="etapa">${lado} contra ${lado} · a ${meta}${flor ? ' · con flor' : ''}</span>
      <button class="icono" id="mesaSonido" aria-label="Sonido"><svg><use href="#i-${Sonido.cfg.mudo ? 'mudo' : 'sonido'}"/></svg></button>
      <button class="senas-fab" id="senasFab4" aria-expanded="false" aria-controls="senasPop4">🤫 Señas</button></div>
    <div class="paño p4 ${n === 6 ? 'p6' : ''}" id="paño4">
      ${n === 6 ? `<div class="tabla t6" aria-hidden="true" style="left:${CAJA6.x}%;width:${CAJA6.w}%;top:${CAJA6.y}%;height:${CAJA6.h}%">${tabla6()}</div>` : '<div class="tabla" aria-hidden="true"><div class="tapa"></div></div>'}
      <div class="marcador4"><div class="eq nos"><small>NOSOTROS</small><b id="m4p0">0</b><span class="anotador" id="m4a0"></span></div>
        <div class="eq ellos"><small>ELLOS</small><b id="m4p1">0</b><span class="anotador" id="m4a1"></span></div></div>
      ${n === 6 ? asiento(4) + asiento(3) + asiento(2) + asiento(5) + asiento(1) : asiento(2) + asiento(3) + asiento(1)}
      <div class="pica-chip" id="pica4"></div>
      <div class="centro4" id="centro4"></div>
      <div class="mano mia" id="manoMia4"></div>
      ${asiento(0)}
      <div class="senas4 senas-pop" id="senasPop4" hidden><small>🔒 Solo ${n === 6 ? 'las ven tus compañeros' : `las ve ${esc(nombres[2])}`}</small>
        <div class="botones">${SENAS4.map(([k, t]) => k === 'mostrar' ? `<button class="mostrar4">${t}</button>` : `<button data-sena="${k}">${t}</button>`).join('')}</div></div>
    </div>
    <div class="estado" id="estado4"></div>
    <div class="acciones" id="acc4"></div>
    <aside class="charla"><h3>La mesa</h3><div id="charlaLista"></div>
      <div class="senas4"><small>🔒 Señas a ${n === 6 ? `${esc(nombres[2])} y ${esc(nombres[4])} · solo las ven tus compañeros` : `${esc(nombres[2])} · solo las ve tu compañero`}</small>
        <div class="botones">${SENAS4.map(([k, t]) => k === 'mostrar' ? `<button id="mostrar4" class="mostrar4">${t}</button>` : `<button data-sena="${k}">${t}</button>`).join('')}</div></div></aside>
  </div>`;
  $('#mesaSonido').onclick = () => configuracion('audio');
  // señas siempre a mano (18/12): además de la lista al costado, un botón sobre la mesa que las abre
  const pop = $('#senasPop4'), fab = $('#senasFab4');
  const abrirSenas = si => { pop.hidden = !si; fab.setAttribute('aria-expanded', si); fab.classList.toggle('abierto', si); };
  fab.onclick = e => { e.stopPropagation(); abrirSenas(pop.hidden); };
  pop.onclick = e => e.stopPropagation();
  app.querySelector('.mesa4').addEventListener('click', () => abrirSenas(false));
  app.querySelectorAll('[data-sena]').forEach(b => b.onclick = () => { sena4(b.dataset.sena, b.textContent); abrirSenas(false); });
  app.querySelectorAll('.mostrar4').forEach(b => b.onclick = () => { mostrarMias4(); abrirSenas(false); });
  // tocando el mazo (o la foto) de un compañero ves sus cartas en un globito
  sillas4().filter(j => j && j % 2 === 0).forEach(j => {
    const a = $('#as' + j); if (!a) return;
    a.onclick = () => verCompa4(j);
    a.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); verCompa4(j); } };
  });
  franja4(null, '¡Arranca el partido!');
  charla4(null, n === 6 ? `Partido 3 contra 3 a ${meta}. Tus compañeros son ${nombres[2]} y ${nombres[4]}. Con pica pica.` : `Partido 2 contra 2 a ${meta}. Tu compañero es ${nombres[2]}.`);
  charla4(null, n === 6 ? 'Tocá el mazo de un compañero para ver sus cartas.' : 'Tocá el mazo de tu compañero para ver sus cartas.');
  nuevaMano4();
  render4();
  if (window.MODO_IA) IA.ajustar();
}

const vozDe4 = j => (j === 0 ? miVozEn(M4.keys.filter(Boolean).map(k => PERSONAJES[k].voz)) : PERSONAJES[M4.keys[j]].voz);
const mini4 = cs => cs.map(c => `<img class="mini4" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`).join('');
function luego4(f, ms) { if (!M4) return; const yo = M4; const t = setTimeout(() => { if (M4 === yo) f(); }, ms); M4.timers.push(t); }

function charla4(j, txt, { privado = false, html = false, auto = false } = {}) {
  const l = $('#charlaLista'); if (!l || !M4) return;
  const d = document.createElement('div');
  d.className = 'msj ' + (j === null ? 'sis' : j === 0 ? 'yo' : j % 2 === 0 ? 'compa' : 'el') + (privado ? ' privado' : '');
  const cuerpo = (html ? txt : esc(txt)) + (auto ? ' <em class="auto">(respuesta automática)</em>' : '');
  d.innerHTML = j === null ? `<span>${esc(txt)}</span>`
    : `${j ? cara(M4.keys[j], true) : avYo('xs')}<div><small>${esc(M4.nombres[j])}${privado ? ' · 🔒' : ''}</small><b>${cuerpo}</b></div>`;
  l.append(d);
  while (l.children.length > 80) l.firstElementChild.remove();
  l.scrollTop = l.scrollHeight;
}
function franja4(j, txt) {
  const p = $('#paño4'); if (!p) return;
  p.querySelectorAll('.globo').forEach(g => g.remove());
  const g = document.createElement('div'); g.className = 'globo franja ' + (j === null ? 'sistema' : j % 2 ? 'arriba' : 'abajo');
  g.innerHTML = `${j === null ? '' : `<small>${j ? esc(M4.nombres[j]) : 'VOS'}</small>`}<span>${esc(txt)}</span>`;
  p.append(g); setTimeout(() => g.remove(), j === null ? 1500 : 1600);
}
function glob4(j, html, ms = 1900) {
  const e = $('#gl' + j); if (!e) return;
  e.innerHTML = html; e.classList.remove('ve'); void e.offsetWidth; e.classList.add('ve');
  // el globito va arriba de todo, también de las cartas ya tiradas (18/12)
  const a = e.closest('.asiento'); if (a) a.classList.add('hablando');
  clearTimeout(e._t); e._t = setTimeout(() => { e.classList.remove('ve'); if (a) a.classList.remove('hablando'); }, ms);
}
function chapa4(j, txt) { const e = $('#ch' + j); if (!e) return; e.textContent = txt; e.classList.toggle('si', !!txt); }
// lo que está en juego, como en la pastilla sobre la foto: "Envido +2", "R. envido +5", "Truco +2"
function enJuego4(txt) {
  const P = M4.P;
  if (/ENVIDO/.test(txt) && P.env.pend) {
    const c = P.env.pend.cadena, q = P.puntosEnvido(c).q;
    const ult = c[c.length - 1];
    return `${ult === 'envido' ? 'Envido' : ult === 'real' ? 'R. envido' : 'F. envido'}${ult === 'falta' ? '' : ' +' + q}`;
  }
  const t = { 'TRUCO!': 'Truco +2', 'RETRUCO!': 'Retruco +3', 'VALE CUATRO!': 'Vale 4 +4', 'ME VOY AL MAZO': 'Al mazo', 'FLOR!': 'Flor', 'CON FLOR!': 'Con flor', QUIERO: 'Quiero', 'NO QUIERO': 'No quiero' };
  return t[txt] || '';
}

function nuevaMano4() {
  const P = M4.P;
  M4.sena = null; M4.animo = 0; M4.compartio = false;
  sillas4().forEach(j => { chapa4(j, ''); const m = $('#mu' + j); if (m) m.innerHTML = ''; });
  charla4(null, `Nueva mano${P.pica ? ' de pica pica' : M4.n === 6 ? ' redonda' : ''} · es mano ${P.manoDe ? M4.nombres[P.manoDe] : 'vos'}`);
  Sonido.efecto('mezclar', { vol: .8 });
  for (let i = 0; i < M4.n * 3; i++) Sonido.efecto('tirar', { vol: .3, demora: 1 + i * .07, vel: 1.3 });
  if (P.pica) { luego4(() => duelo4(), 900); return; }
  if (M4.n === 6 && P.enPica()) luego4(() => franja4(null, 'Redonda'), 900);
  // los compañeros casi siempre te muestran lo que tienen (como en las mesas de a cuatro)
  sillas4().filter(j => j && j % 2 === 0).forEach((c, i) => {
    if (Math.random() < .7) luego4(() => {
      if (M4.P !== P || P.manoTerminada) return;
      const suyas = P.cartas[c].concat(P.mesa[c]);
      charla4(c, `Tengo ${mini4(suyas)}${P.florDe[c] ? ' · ¡flor!' : ` · ${P.envidoTengo[c]} de envido`}`, { privado: true, html: true });
      glob4(c, cartasGlob4(suyas), 3800);
    }, 1500 + i * 1400);
  });
}
// pica pica: arranca uno de los tres mano a mano
function duelo4() {
  const P = M4.P; if (!P.pica) return;
  const [a, b] = P.act, nom = j => (j ? M4.nombres[j] : 'Vos');
  sillas4().forEach(j => chapa4(j, ''));
  const tx = `Pica pica ${P.pica.i + 1} de 3 · ${nom(a)} contra ${nom(b)}`;
  franja4(null, `Pica pica ${P.pica.i + 1} de 3`);
  charla4(null, tx);
  const e = $('#estado4'); if (e) e.textContent = P.juega(0) ? `Pica pica: jugás vos contra ${nom(P.act.find(x => x))}` : tx;
  render4();
}

function sena4(k, txt) {
  if (!M4 || M4.P.fin) return;
  const P = M4.P;
  charla4(0, txt, { privado: true });
  Sonido.efecto('clic', { vol: .4 });
  if (k === 'tanto') return luego4(() => {
    const t = P.florDe[2] ? '¡Tengo flor!' : `Tengo ${P.envidoTengo[2]}${P.envidoTengo[2] < 24 ? ', poco' : ''}`;
    charla4(2, t, { privado: true }); glob4(2, t);
  }, 700);
  if (k === 'bien' || k === 'mal') { M4.animo = k === 'bien' ? .15 : -.15; }
  else M4.sena = k;
  if (Math.random() < .5) luego4(() => charla4(2, azar(['Dale', 'Ok', 'Va', 'Listo']), { privado: true }), 600);
}
const cartasGlob4 = cs => `<div class="ver-cartas grande">${mini4(cs)}</div>`;
function mostrarMias4() {
  if (!M4 || M4.compartio || M4.P.manoTerminada) return;
  const P = M4.P; M4.compartio = true;
  const mias = P.cartas[0].concat(P.mesa[0]);
  charla4(0, `Tengo ${mini4(mias)}`, { privado: true, html: true });
  glob4(0, cartasGlob4(mias), 3800);
  Sonido.efecto('clic', { vol: .4 });
  app.querySelectorAll('.mostrar4').forEach(b => b.disabled = true);
  // el compañero que la vio te contesta
  const c = sillas4().find(j => j && j % 2 === 0 && P.juega(j)) || 2;
  if (Math.random() < .6) luego4(() => { const t = azar(['Vi', 'Joya', 'Ok, ya vi', 'Dale']); charla4(c, t, { privado: true }); glob4(c, t); }, 900);
}
// las cartas que le quedan en la mano a un compañero (lo que ves al tocar su mazo)
function verCompa4(j) {
  if (!M4 || M4.P.fin) return;
  const P = M4.P, quedan = P.cartas[j] || [];
  Sonido.efecto('clic', { vol: .35 });
  glob4(j, quedan.length ? cartasGlob4(quedan) : 'Ya no tiene cartas', quedan.length ? 3500 : 1600);
}
// cada máquina conoce las cartas de sus compañeros de máquina, y las tuyas si se las mostraste
const conoce4 = j => { const s = new Set(sillas4().filter(x => x && x !== j && x % 2 === j % 2)); if (j % 2 === 0 && M4.compartio) s.add(0); return s; };

// el compañero te sopla qué hacer cuando te cantan (lo ve solo vos)
function consejo4() {
  const P = M4.P;
  const c = P.act.find(x => x && x % 2 === 0); // en la pica pica estás solo: nadie te sopla
  if (c === undefined || Math.random() > .6 || P.quienActua() !== 0) return;
  let t = null;
  if (P.env.pend) t = P.florDe[c] ? 'Tengo flor' : P.envidoTengo[c] >= 28 ? `Querelo, tengo ${P.envidoTengo[c]}` : P.envidoTengo[c] <= 22 ? 'Yo no tengo nada' : `Tengo ${P.envidoTengo[c]}, vos fijate`;
  else if (P.truco.pend) {
    const pt = Truco4.chanceTruco(P, c, conoce4(c), 60);
    t = pt > .62 ? 'Querelo, vengo bien' : pt < .35 ? 'No, vengo mal' : 'Ni fu ni fa, vos sabés';
  }
  if (t) luego4(() => { if (P.quienActua() === 0) { charla4(c, t, { privado: true }); glob4(c, t, 2400); } }, 650);
}

function ev4(ev) {
  if (!M4) return;
  const P = M4.P;
  if (ev.tipo === 'mano') { if (ev.duelo) return duelo4(); nuevaMano4(); }
  if (ev.tipo === 'canto') {
    const tx = TEXTO_CANTO[ev.txt] || ev.txt;
    franja4(ev.j, tx); glob4(ev.j, esc(tx)); charla4(ev.j, tx, { auto: M4.auto && ev.j === 0 });
    // el envido está primero: se borra el truco que estaba en juego, hay que volver a cantarlo
    if (/^PRIMERO/.test(ev.txt)) P.act.forEach(x => { if (Truco4.eq(x) !== Truco4.eq(ev.j)) chapa4(x, ''); });
    chapa4(ev.j, enJuego4(ev.txt));
    if (CANTO_VOZ[ev.txt]) Sonido.voz(vozDe4(ev.j), CANTO_VOZ[ev.txt]);
    if (/TRUCO|VALE|FLOR/.test(ev.txt)) Sonido.efecto('canto', { vol: .7 });
    if (Truco4.eq(ev.j) === 1 && !/QUIERO|MAZO/.test(ev.txt)) setTimeout(() => M4 && consejo4(), 0);
  }
  if (ev.tipo === 'jugada') Sonido.efecto(Truco.jerarquia(ev.c) >= 12 ? 'tirar_fuerte' : 'tirar', { vol: .85 });
  if (ev.tipo === 'baza' && ev.gana !== 'p') setTimeout(() => Sonido.efecto(ev.gana === 0 ? 'gana_baza' : 'pierde_baza', { vol: .3 }), 250);
  if (ev.tipo === 'tanto') {
    const tx = ev.dice === 'n' ? `Tengo ${ev.n}` : ev.dice === 'm' ? `${ev.n} son mejores` : ev.dice === 'paso' ? 'Paso' : 'Son buenas';
    if (ev.dice !== 'paso') Sonido.voz(vozDe4(ev.j), ev.dice === 'buenas' ? 'buenas' : (ev.dice === 'n' ? 't' : 'm') + ev.n, { espera: 8000 });
    glob4(ev.j, esc(tx)); charla4(ev.j, tx, { auto: M4.auto && ev.j === 0 });
    if (ev.dice !== 'paso') franja4(ev.j, tx);
  }
  if (ev.tipo === 'envido') { const tx = `Envido para ${ev.gana ? 'ellos' : 'ustedes'} · +${ev.q}`; charla4(null, tx); setTimeout(() => { const e = $('#estado4'); if (e) e.textContent = tx; }, 20); }
  if (ev.tipo === 'flor') { const tx = `Flor de ${ev.n} para ${ev.gana ? 'ellos' : 'ustedes'} · +${ev.p}`; charla4(null, tx); setTimeout(() => { const e = $('#estado4'); if (e) e.textContent = tx; }, 20); }
  if (ev.tipo === 'finmano') {
    render4();
    const tx = `${ev.pica ? `Pica pica ${ev.pica.i + 1}` : 'Mano'} para ${ev.gana ? 'ellos' : 'ustedes'} · +${ev.p}`;
    $('#estado4').textContent = tx; charla4(null, tx);
    setTimeout(() => pintarPuntos4(), 0);
    Sonido.efecto('punto', { vol: .5 });
    if (ev.muestra) luego4(() => mostrarTantos4(ev.muestra), 500);
    const yo = P, desde = Date.now(), minimo = ev.muestra ? 3600 : ev.pica && !ev.pica.act.includes(0) ? 1800 : 2600;
    const espera = () => luego4(() => {
      if (M4.P !== yo || P.fin) return;
      if (Sonido.hablando() || Date.now() - desde < minimo) return espera();
      P.siguiente();
    }, 400);
    espera();
    return;
  }
  if (ev.tipo === 'fin') { charla4(null, `Fin del partido: ganaron ${ev.gana ? 'ellos' : 'ustedes'}`); luego4(() => fin4(ev.gana), 1400); }
  render4();
}
function mostrarTantos4(mu) {
  // como en la de a dos: las cartas del tanto se apoyan en la mesa, delante de quien las muestra (18/12)
  const pa = $('#paño4'); if (!pa || !mu) return;
  const enMano = new Set(M4.P.cartas[mu.j].map(c => c.id));
  const apoya = mu.cartas.filter(c => enMano.has(c.id)), ids = new Set(apoya.map(c => c.id));
  if (mu.j) { const d = $('#do' + mu.j); if (d) d.innerHTML = M4.P.cartas[mu.j].filter(c => !ids.has(c.id)).map(() => `<img class="dorso4" src="${DORSO}" alt="">`).join(''); }
  else $('#manoMia4').innerHTML = M4.P.cartas[0].filter(c => !ids.has(c.id)).map(c => `<img class="carta" src="${carta(c)}" alt="">`).join('');
  pa.querySelectorAll('.tanto-mesa.j' + mu.j).forEach(e => e.remove());
  pa.insertAdjacentHTML('beforeend', `<div data-tanto="${mu.tanto}" class="tanto-mesa tm4 j${mu.j} t-${pos4(mu.j)}"${M4.n === 6 ? ` style="${sty6(ANG6[mu.j], mu.j ? .78 : .70)}"` : ''}><div class="tm-cartas">${apoya.map((c, i) => `<img class="carta gira" style="animation-delay:${i * .12}s" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`).join('')}</div></div>`);
  franja4(mu.j, 'En mesa'); // como en trucogame: la franja "EN MESA" y las cartas apoyadas, sin carteles
}
function pintarPuntos4() {
  if (!M4 || !$('#m4p0')) return;
  [0, 1].forEach(e => { $('#m4p' + e).textContent = M4.P.pts[e]; $('#m4a' + e).innerHTML = anotador(Math.min(M4.P.pts[e], M4.meta), M4.meta); });
}

function render4() {
  if (!M4 || !$('#paño4')) return;
  const P = M4.P;
  pintarPuntos4();
  if (!P.manoTerminada) $('#paño4').querySelectorAll('.tanto-mesa').forEach(e => e.remove());
  $('#centro4')?.classList.remove('con-tanto');
  const q = P.manoTerminada || P.fin ? null : P.quienActua();
  sillas4().forEach(j => {
    $('#mn' + j)?.classList.toggle('si', P.mano === j);
    $('#as' + j)?.classList.toggle('turno', q === j);
    $('#as' + j)?.classList.toggle('fuera', !P.juega(j)); // en la pica pica, los que no juegan este mano a mano
    const d = $('#do' + j); if (d) d.innerHTML = P.cartas[j].map(() => `<img class="dorso4" src="${DORSO}" alt="">`).join('');
  });
  // cartas tiradas: cada uno las deja delante suyo, una encima de la otra; la que va ganando brilla con recuadro
  const k = P.bazas.length, g = P.manoTerminada ? null : P.ganandoAhora();
  if (P.mesa.every(m => !m.length)) M4.vistas.clear();
  const pc = $('#pica4'); if (pc) { pc.textContent = P.pica ? `PICA PICA ${P.pica.i + 1}/3` : ''; pc.classList.toggle('si', !!P.pica); }
  $('#centro4').innerHTML = (M4.n === 6 ? [4, 3, 2, 5, 1, 0] : [2, 3, 1, 0]).map(j => `<div class="pila p-${pos4(j)}"${M4.n === 6 ? ` style="${sty6(ANG6[j], j ? .44 : .40)}"` : ''}>${P.mesa[j].map((c, b) => {
    const cls = [b < k && P.gano[b] === j ? 'gano' : '', b === k && g && !g.parda && g.j === j ? 'gana' : '', b < k && P.gano[b] !== j ? 'vieja' : '', b === k && g && !g.parda && g.j !== j ? 'atras' : '', M4.vistas.has(c.id) ? '' : 'tirada'].join(' ');
    return `<span class="c4 ${cls}" data-id="${c.id}"><img class="carta" style="--g:${((([...String(c.id)].reduce((x, ch) => (x * 31 + ch.charCodeAt(0)) % 997, 7)) % 9) - 4)}deg" src="${carta(c)}" alt="${Truco.nombreCarta(c)}"></span>`;
  }).join('')}</div>`).join('') + `<div class="bazas4">${[0, 1, 2].map(b => `<i class="${P.bazas[b] === undefined ? '' : P.bazas[b] === 'p' ? 'p' : P.bazas[b] === 0 ? 'nos' : 'ellos'}">${P.bazas[b] === undefined ? ['Primera', 'Segunda', 'Tercera'][b] : P.bazas[b] === 'p' ? 'Parda' : P.bazas[b] === 0 ? 'Nosotros' : 'Ellos'}</i>`).join('')}</div>`;
  P.mesa.flat().forEach(c => M4.vistas.add(c.id));
  // mi mano
  const reparte = M4.manoAnim !== P.inicial; M4.manoAnim = P.inicial;
  const puede = P.opciones(0).includes('jugar');
  const mm = $('#manoMia4');
  mm.classList.toggle('puede', puede);
  mm.innerHTML = P.cartas[0].map((c, i) => `<img class="carta${reparte ? ` reparte" style="animation-delay:${.9 + i * .08}s` : ''}" data-i="${i}" src="${carta(c)}" alt="${Truco.nombreCarta(c)}">`).join('');
  mm.querySelectorAll('.carta').forEach(im => im.onclick = () => { if (P.opciones(0).includes('jugar')) P.accion(0, 'jugar', +im.dataset.i); });
  app.querySelectorAll('.mostrar4').forEach(b => b.disabled = M4.compartio || P.manoTerminada);
  // botones (mismo orden que en la mesa de a dos)
  const op = P.opciones(0);
  const NT = ['', 'Truco', 'Retruco', 'Vale cuatro'];
  const nivelSig = (P.truco.pend ? P.truco.pend.nivel : P.truco.nivel) + 1;
  const b = (o, txt, cls) => `<button class="btn ${cls}" data-o="${o}">${txt}</button>`;
  const env = op.filter(o => ['envido', 'real', 'falta'].includes(o));
  if (!env.length) M4.envAbierto = false;
  // botonera como trucogame (18/12): pastillas en una fila, solo lo que se puede; envido, real y falta sueltos
  // si te cantaron truco en la primera, el envido sale como "El envido está primero" (anula el truco)
  const etEnv = o => P.truco.pend && o === 'envido' ? 'El envido está primero' : ETIQ[o];
  const junta = env.length && op.includes('quiero');
  const fila = junta ? [] : env.map(o => b(o, etEnv(o), 'canto'));
  if (op.includes('quiero')) fila.push(b('quiero', 'Quiero', 'verde'));
  if (junta) env.forEach(o => fila.push(b(o, etEnv(o), 'canto')));
  if (op.includes('quiero')) { /* ya está */ } else if (op.includes('mejores')) fila.push(b('mejores', `${P.envidoTengo[0]} son mejores`, 'verde'));
  if (op.includes('flor')) fila.push(b('flor', 'Flor', 'amarillo flor-btn'));
  if (op.includes('truco') || op.includes('subir')) fila.push(b(op.includes('subir') ? 'subir' : 'truco', NT[nivelSig], 'amarillo'));
  if (op.includes('tanto')) fila.push(b('tanto', `Tengo ${P.envidoTengo[0]}`, 'amarillo'));
  const soloBuenas = op.length === 1 && op[0] === 'buenas'; // perdiste el envido: se dice solo, sin botón
  if (op.includes('noquiero')) fila.push(b('noquiero', 'No quiero', 'rojo'));
  else if (op.includes('buenas') && !soloBuenas) fila.push(b('buenas', 'Son buenas', 'canto'));
  else if (op.includes('mazo')) fila.push(b('mazo', 'Al mazo', 'rojo mazo'));
  $('#acc4').classList.add('pills'); $('#acc4').classList.toggle('muchas', fila.length >= 5);
  $('#acc4').innerHTML = fila.length ? `<div class="fila-pill${junta ? ' junta' : ''}">${fila.join('')}</div>` : '';
  $('#acc4').querySelectorAll('[data-o]').forEach(x => x.onclick = () => { M4.envAbierto = false; P.accion(0, x.dataset.o); });
  if (soloBuenas) { const yo = P; luego4(() => { if (M4.P === yo && P.opciones(0).join() === 'buenas') { M4.auto = true; P.accion(0, 'buenas'); M4.auto = false; } }, 900); }
  // estado
  const est = $('#estado4');
  if (q !== null) {
    if (P.env.canto && q === 0) est.textContent = P.env.canto.mejor ? `${M4.nombres[P.env.canto.mejor.j]} dijo ${P.env.canto.mejor.n} · vos tenés ${P.envidoTengo[0]}` : `Quisieron. Cantá tus tantos: tenés ${P.envidoTengo[0]}`;
    else if (P.env.pend && q === 0) est.textContent = `Te cantaron ${P.env.pend.cadena.map(x => ETIQ[x].toLowerCase()).join(' + ')} · tenés ${P.envidoTengo[0]}`;
    else if (P.truco.pend && q === 0) est.textContent = `Te cantaron ${NT[P.truco.pend.nivel].toLowerCase()}`;
    else if (q === 0 && op.includes('flor')) est.textContent = `¡Tenés flor de ${P.florTengo[0]}! Cantala antes de tirar`;
    else if (q === 0) est.textContent = `Te toca${P.truco.nivel ? ` · en juego: ${NT[P.truco.nivel].toLowerCase()}` : !P.env.hecho && P.bazas.length === 0 ? ` · tenés ${P.envidoTengo[0]} de envido` : ''}`;
    else if (!/^(Envido|Flor)/.test(est.textContent)) est.textContent = `Piensa ${M4.nombres[q]}…`;
  }
  turno4();
}
function turno4() {
  if (!M4 || M4.timer) return;
  const P = M4.P;
  if (P.fin || P.manoTerminada) return;
  const q = P.quienActua();
  if (q === 0) return;
  const yo = M4;
  M4.timer = setTimeout(() => {
    if (M4 !== yo) return;
    M4.timer = null;
    if (P.fin || P.manoTerminada || P.quienActua() !== q) return render4();
    if (Sonido.hablando()) return turno4();
    const compa = q % 2 === 0 && P.juega(0); // las señas valen cuando jugás con ellos (en la pica pica cada uno está solo)
    const sena = compa ? M4.sena : null;
    const d = Truco4.bot(P, q, { conoce: conoce4(q), pers: PERSONAJES[M4.keys[q]].pers || {}, sena, animo: compa ? M4.animo : 0 });
    if (!d) return;
    // la seña se usa una vez: en la carta que tira o en el canto que pediste
    if (compa && sena && ((d.tipo === 'jugar' && ['mata', 'pone', 'deja'].includes(sena)) || d.tipo === sena)) M4.sena = null;
    P.accion(q, d.tipo, d.arg);
  }, (P.env.canto ? 700 + Math.random() * 400 : 850 + Math.random() * 700) * (P.juega(0) ? 1 : .7));
}

function fin4(g) {
  if (!M4) return;
  const pts = [...M4.P.pts], gane = g === 0, hash = M4.hash, n = M4.n, compa = n === 6 ? `${M4.nombres[2]} y ${M4.nombres[4]}` : M4.nombres[2];
  const k = n === 6 ? 'practica6' : 'practica4';
  E[k] = E[k] || { pj: 0, pg: 0 };
  E[k].pj++; if (gane) E[k].pg++;
  guardar();
  const rivales = M4.keys.filter((x, i) => i % 2);
  parar4();
  if (window.MODO_IA) return IA.finEquipo({ pts, gane, n, compa, hash, rivales });
  if (gane) { Sonido.efecto('victoria'); } else Sonido.efecto('derrota', { vol: .8 });
  const m = modal(`<div style="font-size:44px">${gane ? '🏆' : '🃏'}</div><h2>${gane ? `¡Ganaron con ${esc(compa)}!` : 'Ganaron ellos'}</h2>
    <p class="gris">${pts[0]} a ${pts[1]} · práctica ${n / 2} contra ${n / 2}, no suma al ranking</p>
    <p class="gris chico">Llevás ${E[k].pg} ganados de ${E[k].pj} de a ${n === 6 ? 'seis' : 'cuatro'}.</p>
    <button class="btn amarillo ancho" id="otra4">Otra partida</button><a class="btn fantasma ancho" href="#/practica" data-cerrar>Volver</a>`, null, true);
  $('#otra4', m).onclick = () => { m.remove(); history.replaceState(null, '', hash); mesa4(hash.split('/')[3], n); };
}

// enganche con el sitio: ruta #/mesa/pareja/<15|30>[/flor] (de a 4) y #/mesa/trio/<15|30>[/flor] (de a 6), y salir de la mesa corta todo
(function () {
  const mesa1 = rutas.mesa;
  rutas.mesa = (arg, sub) => { parar4(); return arg === 'pareja' ? mesa4(sub) : arg === 'trio' ? mesa4(sub, 6) : mesa1(arg, sub); };
  const parar1 = pararMesa;
  pararMesa = function () { parar1(); parar4(); };
  if (/^#\/mesa\/(pareja|trio)/.test(location.hash)) ir();
})();
