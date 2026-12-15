// Motor de truco argentino 1 contra 1 (sin flor) + bot.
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

  function mazo() {
    const m = [];
    for (const p of PALOS) for (const n of NUMS) m.push({ n, p, id: n + p });
    for (let i = m.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [m[i], m[j]] = [m[j], m[i]]; }
    return m;
  }

  const VALOR_TRUCO = [1, 2, 3, 4];
  const NOM_TRUCO = ['', 'TRUCO', 'RETRUCO', 'VALE CUATRO'];
  const NOM_ENV = { envido: 'ENVIDO', real: 'REAL ENVIDO', falta: 'FALTA ENVIDO' };

  class Partida {
    constructor({ meta = 15, nombres = ['Vos', 'Rival'], nivel = 1 } = {}) {
      this.meta = meta; this.nombres = nombres; this.nivel = nivel;
      this.pts = [0, 0]; this.manoDe = Math.random() < .5 ? 0 : 1;
      this.log = []; this.fin = null; this.oyentes = [];
      this.nuevaMano(true);
    }
    on(f) { this.oyentes.push(f); }
    emitir(ev) { this.oyentes.forEach(f => f(ev)); }
    anotar(t) { this.log.unshift(t); }

    nuevaMano(primera) {
      if (!primera) this.manoDe = 1 - this.manoDe;
      const m = mazo();
      this.cartas = [m.slice(0, 3), m.slice(3, 6)];
      this.envidoTengo = [envido(this.cartas[0]), envido(this.cartas[1])];
      this.mesa = [[], []];          // cartas jugadas por cada uno
      this.bazas = [];               // 0 / 1 / 'p'
      this.turno = this.manoDe;
      this.truco = { nivel: 0, puedeSubir: null, pend: null }; // pend = {por, nivel}
      this.env = { hecho: false, pend: null };                   // pend = {por, cadena:[...]}
      this.manoTerminada = false;
      this.anotar(`— Nueva mano. Es mano ${this.nombres[this.manoDe]}.`);
      this.emitir({ tipo: 'mano' });
    }

    // ¿A quién le toca decidir algo ahora?
    quienActua() {
      if (this.env.pend) return 1 - this.env.pend.por;
      if (this.truco.pend) return 1 - this.truco.pend.por;
      return this.turno;
    }
    bazaActual() { return Math.min(this.mesa[0].length, this.mesa[1].length); }

    puedeEnvido(j) {
      if (this.env.hecho || this.env.pend || this.manoTerminada) return false;
      if (this.bazaActual() > 0 || this.mesa[j].length > 0) return false;
      if (this.truco.nivel > 0 && !this.truco.pend) return false; // truco ya querido
      if (this.truco.pend && this.truco.pend.nivel > 1) return false;
      return true;
    }
    puedeTruco(j) {
      if (this.manoTerminada || this.env.pend) return false;
      const t = this.truco;
      if (t.pend) return t.pend.por !== j && t.pend.nivel < 3; // subir en la respuesta
      if (this.turno !== j) return false;
      if (t.nivel >= 3) return false;
      return t.puedeSubir === null || t.puedeSubir === j;
    }

    opciones(j) {
      const o = [];
      if (this.fin || this.manoTerminada || this.quienActua() !== j) return o;
      if (this.env.pend) {
        const c = this.env.pend.cadena;
        o.push('quiero', 'noquiero');
        if (c.filter(x => x === 'envido').length < 2 && !c.includes('real') && !c.includes('falta')) o.push('envido');
        if (!c.includes('real') && !c.includes('falta')) o.push('real');
        if (!c.includes('falta')) o.push('falta');
        return o;
      }
      if (this.truco.pend) {
        o.push('quiero', 'noquiero');
        if (this.puedeTruco(j)) o.push('subir');
        if (this.puedeEnvido(j)) o.push('envido', 'real', 'falta');
        return o;
      }
      o.push('jugar');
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
      if (tipo === 'mazo') {
        this.anotar(`${N} se fue al mazo.`); this.emitir({ tipo: 'canto', j, txt: 'ME VOY AL MAZO' });
        let p = VALOR_TRUCO[this.truco.nivel];
        if (!this.env.hecho && this.bazaActual() === 0 && this.mesa[j].length === 0) p += 1; // se va sin tirar y sin envido: +1 por el envido
        return this.cerrarMano(1 - j, p, `${N} se fue al mazo`);
      }
      if (['envido', 'real', 'falta'].includes(tipo)) {
        if (this.env.pend) this.env.pend.cadena.push(tipo), this.env.pend.por = j;
        else this.env.pend = { por: j, cadena: [tipo] };
        this.anotar(`${N}: ¡${NOM_ENV[tipo]}!`); this.emitir({ tipo: 'canto', j, txt: NOM_ENV[tipo] + '!' });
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
        const [a, b] = this.envidoTengo;
        const gana = a > b ? 0 : b > a ? 1 : this.manoDe;
        // falta envido a 30 con el que va ganando en las malas: se lleva el partido
        if (cadena.includes('falta') && this.meta === 30 && Math.max(...this.pts) < 15) q = this.meta - this.pts[gana];
        // se dicen los tantos como en la mesa: el mano dice los suyos; el otro solo si le gana, si no "son buenas"
        const m = this.manoDe, o = 1 - m, t = this.envidoTengo;
        this.anotar(`Envido: ${this.nombres[m]} ${t[m]}, ${this.nombres[o]} ${gana === o ? t[o] : 'son buenas'}. Gana ${this.nombres[gana]} (+${q}).`);
        this.emitir({ tipo: 'envido', tantos: [a, b], gana, q });
        this.sumar(gana, q);
      }
      if (!this.fin) this.emitir({ tipo: 'estado' });
      return true;
    }

    sumar(j, p) {
      this.pts[j] = Math.min(this.meta, this.pts[j] + p);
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
      this.manoTerminada = true; this.env.pend = null; this.truco.pend = null;
      this.anotar(`${this.nombres[g]} se lleva ${p} punto${p > 1 ? 's' : ''} (${motivo}).`);
      this.emitir({ tipo: 'finmano', gana: g, p });
      this.sumar(g, p);
      return true;
    }
    siguiente() { if (!this.fin && this.manoTerminada) this.nuevaMano(false); }
  }

  // ===== Bot =====
  function bot(P, j, nivel = 1, pers = {}) {
    const op = P.opciones(j);
    if (!op.length) return null;
    const mia = P.cartas[j];
    const fuerzas = mia.map(jerarquia).sort((a, b) => b - a);
    const env = P.envidoTengo[j] + 0;
    const azar = Math.random();
    const bluff = (0.07 + 0.05 * nivel) * (pers.bluff ?? 1);
    const ganas = pers.envido ?? 0; // suma o resta puntos de tanto para animarse
    const ganadas = P.bazas.filter(x => x === j).length;
    const perdidas = P.bazas.filter(x => x === 1 - j).length;
    // potencia de la mano para el truco (0..1)
    const pot = () => {
      if (!fuerzas.length) return 0;
      let s = fuerzas[0] / 14 * .6 + (fuerzas[1] || 0) / 14 * .3 + (fuerzas[2] || 0) / 14 * .1;
      s += ganadas * .25 - perdidas * .3;
      const k = P.mesa[j].length;
      if (P.mesa[1 - j].length > k) { // el rival ya tiró en esta baza
        const suya = jerarquia(P.mesa[1 - j][k]);
        s += fuerzas[0] > suya ? .25 : -.35;
      }
      return Math.max(0, Math.min(1, s));
    };

    if (P.env.pend) {
      const c = P.env.pend.cadena;
      if (env >= 31 && op.includes('falta') && azar < .5) return { tipo: 'falta' };
      if (env >= 29 && op.includes('real') && azar < .5) return { tipo: 'real' };
      if (env >= 27 && op.includes('envido') && azar < .3) return { tipo: 'envido' };
      const umbral = c.includes('falta') ? 30 : c.includes('real') ? 27 : 25;
      return { tipo: env >= umbral || (env >= umbral - 3 && azar < .3) || (j === P.manoDe && env >= umbral - 2) ? 'quiero' : 'noquiero' };
    }
    if (P.truco.pend) {
      if (op.includes('envido') && env >= 27 && azar < .85) return { tipo: env >= 30 ? 'real' : 'envido' };
      const p = pot();
      if (op.includes('subir') && (p > .8 || azar < bluff * .6)) return { tipo: 'subir' };
      const umbral = [0, .42, .55, .68][P.truco.pend.nivel];
      return { tipo: p >= umbral || azar < bluff ? 'quiero' : 'noquiero' };
    }
    // Me toca jugar
    if (op.includes('envido')) {
      const env = P.envidoTengo[j] + ganas;
      if (env >= 31 && azar < .25 && P.pts[1 - j] > P.meta - 6) return { tipo: 'falta' };
      if (env >= 29 && azar < .45) return { tipo: 'real' };
      if (env >= 26 && azar < .75) return { tipo: 'envido' };
      if (env < 20 && azar < bluff * .7) return { tipo: 'envido' };
    }
    if (op.includes('truco')) {
      const p = pot();
      const nivelSig = P.truco.nivel + 1;
      const umbral = [0, .66, .78, .88][nivelSig];
      if (p >= umbral || (azar < bluff && P.truco.nivel === 0)) return { tipo: 'truco' };
    }
    if (op.includes('mazo') && P.truco.nivel >= 2 && pot() < .15 && P.cartas[j].length === 3) return { tipo: 'mazo' };
    // Elegir carta
    const k = P.mesa[j].length;
    const idxs = mia.map((c, i) => ({ i, f: jerarquia(c) })).sort((a, b) => a.f - b.f);
    if (P.mesa[1 - j].length > k) {
      const suya = jerarquia(P.mesa[1 - j][k]);
      const gana = idxs.find(x => x.f > suya);
      if (gana) return { tipo: 'jugar', arg: gana.i };
      const empata = idxs.find(x => x.f === suya);
      if (empata && ganadas > 0) return { tipo: 'jugar', arg: empata.i };
      return { tipo: 'jugar', arg: idxs[0].i };
    }
    // Abre la baza
    if (k === 0) return { tipo: 'jugar', arg: idxs[Math.min(1, idxs.length - 1)].i };
    if (ganadas > 0) return { tipo: 'jugar', arg: idxs[0].i };
    return { tipo: 'jugar', arg: idxs[idxs.length - 1].i };
  }

  return { Partida, bot, jerarquia, nombreCarta, envido };
})();
