// Motor de truco argentino 1 contra 1 (con o sin flor) + bot.
// Jugador 0 = vos, jugador 1 = rival.
const Truco = (() => {
  const PALOS = ['e', 'b', 'o', 'c'];
  const NOM_PALO = { e: 'espada', b: 'basto', o: 'oro', c: 'copa' };
  const NUMS = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12];

  function jerarquia(c) {
    const { n, p } = c;
    if (n === 1 && p === 'e') return 14;
    if (n === 1 && p === 'b') return 13;
    if (n === 7 && p === 'e') return 12;
    if (n === 7 && p === 'o') return 11;
    if (n === 3) return 10;
    if (n === 2) return 9;
    if (n === 1) return 8;
    if (n === 12) return 7;
    if (n === 11) return 6;
    if (n === 10) return 5;
    if (n === 7) return 4;
    if (n === 6) return 3;
    if (n === 5) return 2;
    return 1; // 4
  }
  const nombreCarta = c => `${c.n} de ${NOM_PALO[c.p]}`;
  const valorEnvido = n => (n >= 10 ? 0 : n);

  function envido(mano) {
    let mejor = 0;
    for (let i = 0; i < mano.length; i++) {
      mejor = Math.max(mejor, valorEnvido(mano[i].n));
      for (let j = i + 1; j < mano.length; j++)
        if (mano[i].p === mano[j].p) mejor = Math.max(mejor, 20 + valorEnvido(mano[i].n) + valorEnvido(mano[j].n));
    }
    return mejor;
  }

  // Las cartas con las que se arma el tanto (para "mostrar los tantos" al final de la mano)
  function cartasDelTanto(mano) {
    let mejor = -1, cuales = [];
    for (let i = 0; i < mano.length; i++) {
      if (valorEnvido(mano[i].n) > mejor) { mejor = valorEnvido(mano[i].n); cuales = [mano[i]]; }
      for (let j = i + 1; j < mano.length; j++)
        if (mano[i].p === mano[j].p) { const v = 20 + valorEnvido(mano[i].n) + valorEnvido(mano[j].n); if (v > mejor) { mejor = v; cuales = [mano[i], mano[j]]; } }
    }
    return cuales;
  }

  // Flor: tres cartas del mismo palo. Vale 20 + las tres (las negras valen 0).
  const tieneFlor = mano => mano.length === 3 && mano.every(c => c.p === mano[0].p);
  const valorFlor = mano => 20 + mano.reduce((s, c) => s + valorEnvido(c.n), 0);

  function mazo(rnd = Math.random) {
    const m = [];
    for (const p of PALOS) for (const n of NUMS) m.push({ n, p, id: n + p });
    for (let i = m.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [m[i], m[j]] = [m[j], m[i]]; }
    return m;
  }

  const VALOR_TRUCO = [1, 2, 3, 4];
  const NOM_TRUCO = ['', 'TRUCO', 'RETRUCO', 'VALE CUATRO'];
  const NOM_ENV = { envido: 'ENVIDO', real: 'REAL ENVIDO', falta: 'FALTA ENVIDO' };

  class Partida {
    constructor({ meta = 15, nombres = ['Vos', 'Rival'], nivel = 1, flor = false, rng = null, invertir = false } = {}) {
      // online de verdad: los dos navegadores usan la misma semilla (rng) y el invitado ve la partida al revés (invertir)
      this.rng = rng || Math.random; this.invertir = !!invertir;
      this.meta = meta; this.nombres = nombres; this.nivel = nivel; this.conFlor = !!flor;
      this.pts = [0, 0]; this.manoDe = this.rng() < .5 ? 0 : 1; if (this.invertir) this.manoDe = 1 - this.manoDe;
      this.log = []; this.fin = null; this.oyentes = [];
      this.nuevaMano(true);
    }
    on(f) { this.oyentes.push(f); }
    emitir(ev) { this.oyentes.forEach(f => f(ev)); }
    anotar(t) { this.log.unshift(t); }

    nuevaMano(primera) {
      if (!primera) this.manoDe = 1 - this.manoDe;
      const m = mazo(this.rng), a = this.invertir ? 3 : 0, b = 3 - a;
      this.cartas = [m.slice(a, a + 3), m.slice(b, b + 3)];
      this.inicial = [m.slice(a, a + 3), m.slice(b, b + 3)];
      this.envidoTengo = [envido(this.cartas[0]), envido(this.cartas[1])];
      this.florDe = this.conFlor ? [tieneFlor(this.cartas[0]), tieneFlor(this.cartas[1])] : [false, false];
      this.florTengo = [valorFlor(this.cartas[0]), valorFlor(this.cartas[1])];
      this.flor = { hecho: false, gana: null };
      this.mesa = [[], []];          // cartas jugadas por cada uno
      this.bazas = [];               // 0 / 1 / 'p'
      this.turno = this.manoDe;
      this.truco = { nivel: 0, puedeSubir: null, pend: null }; // pend = {por, nivel}
      this.env = { hecho: false, pend: null, dichos: null, canto: null };     // pend = {por, cadena:[...]}; dichos = tantos cantados
      this.manoTerminada = false;
      this.anotar(`— Nueva mano. Es mano ${this.nombres[this.manoDe]}.`);
      this.emitir({ tipo: 'mano' });
    }

    // ¿A quién le toca decidir algo ahora?
    quienActua() {
      if (this.env.canto) return this.env.canto.fase === 'mano' ? this.manoDe : 1 - this.manoDe;
      if (this.env.pend) return 1 - this.env.pend.por;
      if (this.truco.pend) return 1 - this.truco.pend.por;
      return this.turno;
    }
    bazaActual() { return Math.min(this.mesa[0].length, this.mesa[1].length); }

    // La flor se canta antes de tirar la primera carta; tapa al envido (y si te cantaron envido, contestás con flor)
    puedeFlor(j) {
      if (!this.florDe[j] || this.flor.hecho || this.manoTerminada || this.env.canto) return false;
      if (this.mesa[j].length > 0) return false;
      if (this.truco.pend && this.truco.pend.nivel > 1) return false;
      return true;
    }
    puedeEnvido(j) {
      if (this.florDe[j] || this.flor.hecho) return false; // con flor no se canta envido: se canta la flor
      if (this.env.hecho || this.env.pend || this.env.canto || this.manoTerminada) return false;
      if (this.bazaActual() > 0) return false;
      if (this.truco.nivel > 0 && !this.truco.pend) return false; // truco ya querido
      if (this.truco.pend && this.truco.pend.nivel > 1) return false;
      // ya tiraste tu carta: no hay envido ni "el envido está primero", aunque te canten truco (Valentín 23/12).
      // Solo puede el que todavía no tiró la suya.
      if (this.mesa[j].length > 0) return false;
      return true;
    }
    puedeTruco(j) {
      if (this.manoTerminada || this.env.pend || this.env.canto) return false;
      const t = this.truco;
      // "al último cuatro no se le canta": si el rival ya tiró su última carta y es un 4, el que falta tirar gana
      // igual (o empata y gana por primera), así que no tiene sentido cantar truco: se tira la carta y listo.
      const o = 1 - j, ult = this.mesa[o][2];
      if (ult && ult.n === 4 && this.mesa[j].length === 2) return false;
      if (t.pend) return t.pend.por !== j && t.pend.nivel < 3; // subir en la respuesta
      if (this.turno !== j) return false;
      if (t.nivel >= 3) return false;
      return t.puedeSubir === null || t.puedeSubir === j;
    }

    opciones(j) {
      const o = [];
      if (this.fin || this.manoTerminada || this.quienActua() !== j) return o;
      // envido querido: cada uno canta lo suyo con un botón. El mano dice sus tantos; el otro elige
      // "N son mejores" (solo si de verdad le gana) o "son buenas".
      if (this.env.canto) {
        if (this.env.canto.fase === 'mano') return ['tanto'];
        return this.envidoTengo[j] > this.envidoTengo[this.manoDe] ? ['mejores', 'buenas'] : ['buenas'];
      }
      if (this.env.pend) {
        const c = this.env.pend.cadena;
        o.push('quiero', 'noquiero');
        if (this.puedeFlor(j)) { o.push('flor'); return o; } // con flor no se sube el envido: se canta la flor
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
      const t = tipo === 'subir' ? 'truco' : tipo;
      if (!op.includes(tipo) && !(tipo === 'truco' && op.includes('subir'))) return false;
      const N = this.nombres[j];
      if (tipo === 'jugar') return this.jugar(j, arg);
      if (tipo === 'tanto') {
        this.env.canto.fase = 'otro';
        this.anotar(`${N}: tengo ${this.envidoTengo[j]}.`);
        this.emitir({ tipo: 'tanto', j, n: this.envidoTengo[j], dice: 'n' });
        return true;
      }
      if (tipo === 'mejores' || tipo === 'buenas') {
        const mej = tipo === 'mejores';
        this.anotar(`${N}: ${mej ? this.envidoTengo[j] + ' son mejores' : 'son buenas'}.`);
        this.emitir({ tipo: 'tanto', j, n: this.envidoTengo[j], dice: mej ? 'm' : 'buenas' });
        return this.cerrarEnvido(mej ? j : this.manoDe);
      }
      if (tipo === 'flor') {
        // se corta cualquier envido cantado; si el otro también tiene flor, gana la más alta (a igual, el mano) y vale 6
        this.env.pend = null; this.env.hecho = true; this.flor.hecho = true;
        this.anotar(`${N}: ¡FLOR!`); this.emitir({ tipo: 'canto', j, txt: 'FLOR!' });
        const o = 1 - j, f = this.florTengo;
        let gana = j, p = 3;
        if (this.florDe[o]) {
          this.anotar(`${this.nombres[o]}: ¡yo también tengo flor!`);
          this.emitir({ tipo: 'canto', j: o, txt: 'CON FLOR!' });
          gana = f[j] > f[o] ? j : f[o] > f[j] ? o : this.manoDe; p = 6;
        }
        this.flor.gana = gana;
        this.anotar(`Flor para ${this.nombres[gana]} (+${p}).`);
        this.emitir({ tipo: 'flor', gana, p, ambas: this.florDe[o], tantos: [...f] });
        this.sumar(gana, p);
        if (!this.fin) this.emitir({ tipo: 'estado' });
        return true;
      }
      if (tipo === 'mazo') {
        this.anotar(`${N} se fue al mazo.`); this.emitir({ tipo: 'canto', j, txt: 'ME VOY AL MAZO' });
        let p = VALOR_TRUCO[this.truco.nivel];
        if (!this.env.hecho && this.bazaActual() === 0 && this.mesa[j].length === 0) p += 1; // se va sin tirar y sin envido: +1 por el envido
        return this.cerrarMano(1 - j, p, `${N} se fue al mazo`);
      }
      if (['envido', 'real', 'falta'].includes(tipo)) {
        // "el envido está primero": cantado contra un truco, el truco queda anulado y hay que volver a cantarlo
        const primero = !this.env.pend && !!this.truco.pend;
        if (primero) this.truco.pend = null;
        if (this.env.pend) this.env.pend.cadena.push(tipo), this.env.pend.por = j;
        else this.env.pend = { por: j, cadena: [tipo] };
        this.anotar(`${N}: ¡${NOM_ENV[tipo]}!`); this.emitir({ tipo: 'canto', j, txt: (primero ? 'PRIMERO ' : '') + NOM_ENV[tipo] + '!' });
        return true;
      }
      if (t === 'truco') {
        const nivel = (this.truco.pend ? this.truco.pend.nivel : this.truco.nivel) + 1;
        if (this.truco.pend) this.truco.nivel = this.truco.pend.nivel; // subir = acepta lo anterior
        this.truco.pend = { por: j, nivel };
        this.anotar(`${N}: ¡${NOM_TRUCO[nivel]}!`); this.emitir({ tipo: 'canto', j, txt: NOM_TRUCO[nivel] + '!' });
        return true;
      }
      if (tipo === 'quiero' || tipo === 'noquiero') {
        const si = tipo === 'quiero';
        this.emitir({ tipo: 'canto', j, txt: si ? 'QUIERO' : 'NO QUIERO' });
        if (this.env.pend) return this.resolverEnvido(j, si);
        const tp = this.truco.pend;
        if (si) {
          this.truco.nivel = tp.nivel; this.truco.puedeSubir = j; this.truco.pend = null;
          this.anotar(`${N}: quiero.`);
          this.emitir({ tipo: 'estado' });
          return true;
        }
        this.anotar(`${N}: no quiero.`);
        return this.cerrarMano(tp.por, VALOR_TRUCO[tp.nivel - 1], `no quiso el ${NOM_TRUCO[tp.nivel].toLowerCase()}`);
      }
      return false;
    }

    puntosEnvido(cadena) {
      const falta = this.meta - Math.max(...this.pts);
      let q = 0;
      for (const c of cadena) q += c === 'envido' ? 2 : c === 'real' ? 3 : 0;
      if (cadena.includes('falta')) q = falta;
      let nq = 1;
      if (cadena.length > 1) {
        nq = 0;
        for (const c of cadena.slice(0, -1)) nq += c === 'envido' ? 2 : c === 'real' ? 3 : 0;
      }
      return { q, nq };
    }

    resolverEnvido(j, si) {
      const { cadena, por } = this.env.pend;
      let { q, nq } = this.puntosEnvido(cadena);
      this.env.pend = null; this.env.hecho = true;
      if (!si) {
        this.anotar(`${this.nombres[j]}: no quiero (${nq} para ${this.nombres[por]}).`);
        this.sumar(por, nq);
      } else {
        this.env.canto = { fase: 'mano', cadena, q };
        this.anotar(`${this.nombres[j]}: quiero. Canta los tantos ${this.nombres[this.manoDe]}.`);
      }
      if (!this.fin) this.emitir({ tipo: 'estado' });
      return true;
    }

    cerrarEnvido(gana) {
      let { cadena, q } = this.env.canto;
      this.env.canto = null;
      // la falta envido vale siempre lo que le falta al que va ganando (también en las malas)
      const m = this.manoDe, o = 1 - m, t = this.envidoTengo;
      this.env.dichos = { [m]: t[m], [o]: gana === o ? t[o] : 'buenas', gana };
      this.anotar(`Envido para ${this.nombres[gana]} (+${q}).`);
      this.emitir({ tipo: 'envido', tantos: [...t], gana, q });
      this.sumar(gana, q);
      if (!this.fin) this.emitir({ tipo: 'estado' });
      return true;
    }

    sumar(j, p) {
      this.pts[j] += p; // si te pasás de la meta, se cuenta igual (14 + real envido = 17)
      if (this.pts[j] >= this.meta && !this.fin) {
        this.fin = { gana: j, pts: [...this.pts] };
        this.anotar(`🏆 ${this.nombres[j]} ganó el partido ${this.pts[0]} a ${this.pts[1]}.`);
        this.emitir({ tipo: 'fin', gana: j });
      }
    }

    jugar(j, idx) {
      const c = this.cartas[j][idx];
      if (!c) return false;
      this.cartas[j].splice(idx, 1);
      this.mesa[j].push(c);
      this.anotar(`${this.nombres[j]} tiró el ${nombreCarta(c)}.`);
      this.emitir({ tipo: 'jugada', j, c });
      const k = this.mesa[j].length - 1;
      if (this.mesa[1 - j].length > k) {
        // se completó la baza
        const a = jerarquia(this.mesa[0][k]), b = jerarquia(this.mesa[1][k]);
        const r = a > b ? 0 : b > a ? 1 : 'p';
        this.bazas.push(r);
        this.emitir({ tipo: 'baza', gana: r });
        const g = this.ganadorMano();
        if (g !== null) return this.cerrarMano(g, VALOR_TRUCO[this.truco.nivel], 'ganó las bazas');
        this.turno = r === 'p' ? this.manoDe : r;
      } else this.turno = 1 - j;
      this.emitir({ tipo: 'estado' });
      return true;
    }

    ganadorMano() {
      const r = this.bazas, w = [0, 0];
      r.forEach(x => { if (x !== 'p') w[x]++; });
      if (w[0] >= 2) return 0;
      if (w[1] >= 2) return 1;
      if (r.length === 2) {
        if (r[0] === 'p' && r[1] !== 'p') return r[1];
        if (r[1] === 'p' && r[0] !== 'p') return r[0];
      }
      if (r.length === 3) {
        if (r[2] !== 'p' && r[0] === 'p' && r[1] === 'p') return r[2];
        const primera = r.find(x => x !== 'p');
        return primera === undefined ? this.manoDe : primera;
      }
      return null;
    }

    cerrarMano(g, p, motivo) {
      this.manoTerminada = true; this.env.pend = null; this.env.canto = null; this.truco.pend = null;
      this.anotar(`${this.nombres[g]} se lleva ${p} punto${p > 1 ? 's' : ''} (${motivo}).`);
      // el que ganó el envido muestra sus tantos al terminar la mano
      let muestra = null;
      if (this.flor.gana !== null) { const w = this.flor.gana; muestra = { j: w, cartas: this.inicial[w], tanto: this.florTengo[w], flor: true }; }
      else if (this.env.dichos) { const w = this.env.dichos.gana; muestra = { j: w, cartas: cartasDelTanto(this.inicial[w]), tanto: this.envidoTengo[w] }; }
      this.emitir({ tipo: 'finmano', gana: g, p, muestra });
      this.sumar(g, p);
      return true;
    }
    siguiente() { if (!this.fin && this.manoTerminada) this.nuevaMano(false); }
  }

  // ===== Bot =====
  // Calcula qué tan probable es ganar simulando las cartas que puede tener el rival (las que no vio),
  // usando lo que el rival ya mostró: cartas en la mesa y los tantos que cantó.
  const BARAJA = (() => { const m = []; for (const p of PALOS) for (const n of NUMS) m.push({ n, p, id: n + p }); return m; })();
  function ganadorDe(r, mano) {
    const w = [0, 0]; r.forEach(x => { if (x !== 'p') w[x]++; });
    if (w[0] >= 2) return 0; if (w[1] >= 2) return 1;
    if (r.length >= 2 && r[0] === 'p' && r[1] !== 'p') return r[1];
    if (r.length >= 2 && r[1] === 'p' && r[0] !== 'p') return r[0];
    if (r.length === 3) { const pr = r.find(x => x !== 'p'); if (r[0] === 'p' && r[1] === 'p') return r[2] === 'p' ? mano : r[2]; return pr === undefined ? mano : pr; }
    return null;
  }
  function muestrasRival(P, j, n = 160) {
    const o = 1 - j, vistas = new Set([...P.inicial[j], ...P.mesa[o]].map(c => c.id));
    const libres = BARAJA.filter(c => !vistas.has(c.id)), r = P.cartas[o].length, out = [];
    const d = P.env.dichos;
    for (let k = 0; k < n * 4 && out.length < n; k++) {
      const pool = libres.slice(), s = [];
      for (let q = 0; q < r; q++) s.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
      if (d) { const e = envido([...P.mesa[o], ...s]); if (typeof d[o] === 'number' ? e !== d[o] : e > P.envidoTengo[j]) continue; }
      out.push(s);
    }
    return out.length ? out : [libres.slice(0, r)];
  }
  function chanceTruco(P, j) {
    const o = 1 - j, ms = muestrasRival(P, j);
    let g = 0;
    for (const suyas of ms) {
      const mias = P.cartas[j].slice(), rs = suyas.slice(), bazas = P.bazas.slice();
      let k = bazas.length, lider = P.turno;
      const mesaJ = P.mesa[j][k], mesaO = P.mesa[o][k];
      let gan = ganadorDe(bazas, P.manoDe);
      while (gan === null && k < 3) {
        let a = k === bazas.length ? mesaJ : undefined, b = k === bazas.length ? mesaO : undefined;
        const juega = (mano, contra) => { mano.sort((x, y) => jerarquia(x) - jerarquia(y)); if (!contra) return mano.pop(); const i = mano.findIndex(c => jerarquia(c) > jerarquia(contra)); return mano.splice(i >= 0 ? i : 0, 1)[0]; };
        if (a === undefined && b === undefined) { if (lider === j) { a = juega(mias); b = juega(rs, a); } else { b = juega(rs); a = juega(mias, b); } }
        else if (a === undefined) a = juega(mias, b);
        else if (b === undefined) b = juega(rs, a);
        if (!a || !b) break;
        const r = jerarquia(a) > jerarquia(b) ? j : jerarquia(b) > jerarquia(a) ? o : 'p';
        bazas.push(r); lider = r === 'p' ? lider : r; k++;
        gan = ganadorDe(bazas, P.manoDe);
      }
      if (gan === j) g++;
    }
    return g / ms.length;
  }
  function chanceEnvido(P, j) {
    const o = 1 - j, mio = P.envidoTengo[j], vistas = new Set(P.inicial[j].map(c => c.id));
    const libres = BARAJA.filter(c => !vistas.has(c.id));
    let g = 0, n = 0;
    for (let k = 0; k < 400 && n < 150; k++) {
      const pool = libres.slice(), s = [...P.mesa[o]];
      while (s.length < 3) s.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
      const e = envido(s);
      if (P.env.pend && P.env.pend.por === o && e < 24 && Math.random() < .6) continue; // si cantó, suele tener
      n++; if (mio > e || (mio === e && P.manoDe === j)) g++;
    }
    return n ? g / n : .5;
  }

  function bot(P, j, nivel = 1, pers = {}) {
    const op = P.opciones(j);
    if (!op.length) return null;
    const o = 1 - j, mia = P.cartas[j];
    const azar = Math.random();
    const bluff = (0.07 + 0.05 * nivel) * (pers.bluff ?? 1);
    const cauto = (pers.bluff ?? 1) < .6 ? .08 : (pers.bluff ?? 1) > 2 ? -.06 : 0;
    const falta = P.meta - Math.max(...P.pts);

    if (op.includes('flor')) return { tipo: 'flor' }; // la flor se canta siempre
    if (P.env.canto) return { tipo: op.includes('mejores') ? 'mejores' : op[0] };
    if (P.env.pend) {
      const c = P.env.pend.cadena, q = P.puntosEnvido(c), pe = chanceEnvido(P, j);
      // si no querer ya le da el partido al rival, hay que querer sí o sí
      if (P.pts[o] + q.nq >= P.meta) return { tipo: 'quiero' };
      if (pe > .85 && op.includes('falta') && falta <= 10 && azar < .5) return { tipo: 'falta' };
      if (pe > .75 && op.includes('real') && azar < .45) return { tipo: 'real' };
      // con 28 o más el envido se quiere siempre; la falta, con 29 o más
      const tengo = P.envidoTengo[j];
      if (!c.includes('falta') && tengo >= 28) return { tipo: 'quiero' };
      if (c.includes('falta') && tengo >= 29) return { tipo: 'quiero' };
      const cuanto = c.includes('falta') ? Math.max(q.q, falta) : q.q;
      const pierdeTodo = P.pts[o] + cuanto >= P.meta;
      const umbral = Math.max(.05, (cuanto - q.nq) / (2 * cuanto)) + .08 + cauto + (pierdeTodo ? .12 : 0) - (pers.envido ?? 0) * .02;
      return { tipo: pe >= umbral ? 'quiero' : 'noquiero' };
    }
    if (P.truco.pend) {
      if (op.includes('envido') && P.envidoTengo[j] >= 27 && azar < .8) return { tipo: P.envidoTengo[j] >= 30 ? 'real' : 'envido' };
      const L = P.truco.pend.nivel, gana = VALOR_TRUCO[L], pierde = VALOR_TRUCO[L - 1];
      if (P.pts[o] + pierde >= P.meta) return { tipo: 'quiero' };          // no querer = perder el partido
      const pt = chanceTruco(P, j);
      if (op.includes('subir') && (pt > .8 || (azar < bluff * .5 && pt > .45))) return { tipo: 'subir' };
      const umbral = (gana - pierde) / (2 * gana) + .1 + cauto + (P.pts[o] + gana >= P.meta && P.pts[o] + pierde < P.meta ? .12 : 0);
      return { tipo: pt >= umbral || azar < bluff * .6 ? 'quiero' : 'noquiero' };
    }
    // Me toca jugar
    if (op.includes('envido')) {
      const env = P.envidoTengo[j] + (pers.envido ?? 0);
      const esMano = P.manoDe === j, ultimo = !esMano && P.mesa[o].length > 0;
      // a la pesca: el mano con mucho envido a veces se calla y espera que le canten para subir
      const pesca = esMano && env >= 29 && Math.random() < .35;
      if (!pesca) {
        // la falta solo cuando al rival le falta poco: con 31 contra 28, una falta lo asusta y se va por 1
        if (env >= 31 && azar < .2 && P.pts[o] >= P.meta - 4) return { tipo: 'falta' };
        // con mucho, casi siempre un envido simple, para que lo quieran (hacerse el que no tiene)
        if (env >= 29 && azar < .25) return { tipo: 'real' };
        if (env >= 26 && azar < .8) return { tipo: 'envido' };
        if (env < 20 && azar < bluff * .7) return { tipo: 'envido' };
        // el último en tirar, si nadie cantó nada, a veces se la juega con la falta sin tener nada para rascar un punto
        if (ultimo && env < 23 && azar > .94 && P.pts[o] < P.meta - 6) return { tipo: 'falta' };
      }
    }
    if (op.includes('truco')) {
      const pt = chanceTruco(P, j), sig = P.truco.nivel + 1;
      const umbral = [0, .66, .74, .82][sig] + cauto;
      if (pt >= umbral || (azar < bluff && P.truco.nivel === 0 && pt > .3)) return { tipo: 'truco' };
    }
    if (op.includes('mazo') && P.truco.nivel >= 2 && P.cartas[j].length === 3 && chanceTruco(P, j) < .1) return { tipo: 'mazo' };
    // Elegir carta
    const k = P.mesa[j].length;
    const ganadas = P.bazas.filter(x => x === j).length;
    const idxs = mia.map((c, i) => ({ i, f: jerarquia(c) })).sort((a, b) => a.f - b.f);
    if (P.mesa[o].length > k) {
      const suya = jerarquia(P.mesa[o][k]);
      const gana = idxs.find(x => x.f > suya);
      if (gana) return { tipo: 'jugar', arg: gana.i };
      const empata = idxs.find(x => x.f === suya);
      if (empata && ganadas > 0) return { tipo: 'jugar', arg: empata.i };
      return { tipo: 'jugar', arg: idxs[0].i };
    }
    if (k === 0) return { tipo: 'jugar', arg: idxs[Math.min(1, idxs.length - 1)].i };
    if (ganadas > 0) return { tipo: 'jugar', arg: idxs[0].i };
    return { tipo: 'jugar', arg: idxs[idxs.length - 1].i };
  }

  // generador con semilla (mulberry32): mismo número = mismo mazo en los dos navegadores
  function semilla(a) { a = a >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  return { Partida, semilla, bot, jerarquia, nombreCarta, envido, cartasDelTanto, chanceTruco, tieneFlor, valorFlor };
})();
