// Torneos: mundial (grupos + llaves con tercer puesto), copas de eliminación directa y privados.
// En el prototipo los rivales son bots con un "rating"; tus partidos los jugás en la mesa (o los simulás).
const Torneos = (() => {
  const YO = 'yo';
  const A = ['Tano', 'Pepa', 'Chiche', 'Mono', 'Gordo', 'Flaco', 'Ruso', 'Negro', 'Pocho', 'Cacho', 'Tito', 'Lali', 'Colo', 'Rulo', 'Pato',
    'Toto', 'Quique', 'Nacho', 'Juanchi', 'Beto', 'Mati', 'Pipa', 'Sofi', 'Caro', 'Luli', 'Dante', 'Facu', 'Chino', 'Turco', 'Vasco'];
  const B = ['Truquero', 'DelOeste', 'Mazo', 'AnchoDeEspada', 'SieteBravo', 'Envido33', 'ValeCuatro', 'Retruco', 'Mentiroso', 'DeQuilmes',
    'DeLanus', 'Cordobes', 'Rosarino', 'Tucu', 'Platense', 'DelBarrio', 'Fantasma', 'Picante', 'Patron', 'Gaucho'];
  const RONDAS = { 64: '32avos', 32: '16avos de final', 16: 'Octavos de final', 8: 'Cuartos de final', 4: 'Semifinal', 2: 'Final' };
  const CORTO = { 64: '32avos', 32: '16avos', 16: 'Octavos', 8: 'Cuartos', 4: 'Semi', 2: 'Final' };
  const LETRAS = 'ABCDEFGHIJKLMNOP';

  const rnd = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
  const uid = () => Math.random().toString(36).slice(2, 9);

  function bots(n, usados = new Set()) {
    const out = [];
    while (out.length < n) {
      const nom = A[rnd(0, A.length - 1)] + B[rnd(0, B.length - 1)] + (Math.random() < .4 ? rnd(1, 99) : '');
      if (usados.has(nom)) continue;
      usados.add(nom);
      out.push({ id: uid(), nombre: nom, rating: rnd(1150, 1850) });
    }
    return out;
  }

  function codigo() {
    const L = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    return Array.from({ length: 6 }, () => L[rnd(0, L.length - 1)]).join('');
  }

  function crear({ nombre, tipo, formato, cupo, entrada, meta = 15, privado = false, empieza = '' }) {
    return {
      id: uid(), nombre, tipo, formato, cupo, entrada, meta, privado, empieza,
      codigo: privado ? codigo() : null,
      inscriptos: privado ? 1 : rnd(Math.floor(cupo * .35), Math.floor(cupo * .8)),
      jugadores: [], grupos: [], llaves: [], tercero: null,
      fase: 'inscripcion', fecha: 0, ronda: 0, eliminado: false, puesto: null, premio: 0, creado: Date.now(),
    };
  }

  const pozo = t => Math.floor(t.entrada * t.cupo * 0.9); // la casa se queda 10%
  const REPARTO = [0.5, 0.25, 0.15, 0.10];
  const nombre = (t, id) => id === YO ? 'Vos' : (t.jugadores.find(j => j.id === id) || {}).nombre || '—';
  const rating = (t, id) => (t.jugadores.find(j => j.id === id) || {}).rating || 1500;

  function simular(t, a, b) {
    const pa = 1 / (1 + Math.pow(10, (rating(t, b) - rating(t, a)) / 400));
    const gana = Math.random() < pa ? a : b;
    const perd = rnd(0, t.meta - 1 - (Math.random() < .5 ? rnd(0, 5) : 0));
    return gana === a ? [t.meta, Math.max(0, perd)] : [Math.max(0, perd), t.meta];
  }

  // Arranca el torneo: completa el cupo con bots y arma grupos o llaves
  function arrancar(t) {
    t.jugadores = [{ id: YO, nombre: 'Vos', rating: 1500 }, ...bots(t.cupo - 1)];
    const ids = t.jugadores.map(j => j.id).sort(() => Math.random() - .5);
    if (t.formato === 'grupos') {
      const n = t.cupo / 4;
      t.grupos = [];
      for (let g = 0; g < n; g++) {
        const m = ids.slice(g * 4, g * 4 + 4);
        // todos contra todos, 3 fechas
        const fx = [[[0, 1], [2, 3]], [[0, 2], [1, 3]], [[0, 3], [1, 2]]];
        const partidos = [];
        fx.forEach((f, i) => f.forEach(([x, y]) => partidos.push({ a: m[x], b: m[y], ra: null, rb: null, fecha: i + 1 })));
        t.grupos.push({ letra: LETRAS[g], ids: m, partidos });
      }
      t.fase = 'grupos'; t.fecha = 1;
    } else {
      t.llaves = [parejas(ids)]; t.fase = 'llaves'; t.ronda = 0;
    }
    t.inscriptos = t.cupo;
  }
  const parejas = ids => { const r = []; for (let i = 0; i < ids.length; i += 2) r.push({ a: ids[i], b: ids[i + 1], ra: null, rb: null }); return r; };

  function tabla(t, g) {
    const f = {};
    g.ids.forEach(id => f[id] = { id, pj: 0, pg: 0, pp: 0, tf: 0, tc: 0, pts: 0 });
    g.partidos.filter(p => p.ra !== null).forEach(p => {
      const A_ = f[p.a], B_ = f[p.b];
      A_.pj++; B_.pj++; A_.tf += p.ra; A_.tc += p.rb; B_.tf += p.rb; B_.tc += p.ra;
      if (p.ra > p.rb) { A_.pg++; B_.pp++; A_.pts += 3; } else { B_.pg++; A_.pp++; B_.pts += 3; }
    });
    return Object.values(f).sort((x, y) => y.pts - x.pts || (y.tf - y.tc) - (x.tf - x.tc) || y.tf - x.tf || rating(t, y.id) - rating(t, x.id));
  }

  // Partido tuyo pendiente en la etapa actual
  function miPartido(t) {
    if (t.eliminado || t.fase === 'fin' || t.fase === 'inscripcion') return null;
    if (t.fase === 'grupos') {
      for (const g of t.grupos) for (const p of g.partidos)
        if (p.fecha === t.fecha && p.ra === null && (p.a === YO || p.b === YO)) return { p, etapa: `Grupo ${g.letra} · Fecha ${t.fecha}` };
      return null;
    }
    const r = t.llaves[t.ronda];
    const p = r.find(p => p.ra === null && (p.a === YO || p.b === YO));
    if (p) return { p, etapa: RONDAS[r.length * 2] };
    if (t.tercero && t.tercero.ra === null && (t.tercero.a === YO || t.tercero.b === YO)) return { p: t.tercero, etapa: 'Tercer puesto' };
    return null;
  }
  const rivalDe = (t, p) => (p.a === YO ? p.b : p.a);

  function cargarMio(t, misPts, suyos) {
    const m = miPartido(t); if (!m) return;
    if (m.p.a === YO) { m.p.ra = misPts; m.p.rb = suyos; } else { m.p.ra = suyos; m.p.rb = misPts; }
  }

  // Simula todo lo que falta de la fecha/ronda (menos tu partido) y pasa a la siguiente
  function avanzar(t) {
    if (miPartido(t)) return 'Primero jugá tu partido.';
    if (t.fase === 'grupos') {
      t.grupos.forEach(g => g.partidos.forEach(p => { if (p.fecha === t.fecha && p.ra === null) [p.ra, p.rb] = simular(t, p.a, p.b); }));
      if (t.fecha < 3) { t.fecha++; return null; }
      // Clasifican los 2 primeros: 1A-2B, 1B-2A, 1C-2D...
      const T = t.grupos.map(g => tabla(t, g));
      const ids = [];
      for (let i = 0; i < T.length; i += 2) { ids.push(T[i][0].id, T[i + 1][1].id, T[i + 1][0].id, T[i][1].id); }
      if (!ids.includes(YO)) { t.eliminado = true; t.puesto = 'Fase de grupos'; }
      t.llaves = [parejas(ids)]; t.fase = 'llaves'; t.ronda = 0;
      return null;
    }
    if (t.fase === 'llaves') {
      const r = t.llaves[t.ronda];
      r.forEach(p => { if (p.ra === null) [p.ra, p.rb] = simular(t, p.a, p.b); });
      if (t.tercero && t.tercero.ra === null) [t.tercero.ra, t.tercero.rb] = simular(t, t.tercero.a, t.tercero.b);
      const gan = r.map(p => (p.ra > p.rb ? p.a : p.b));
      const per = r.map(p => (p.ra > p.rb ? p.b : p.a));
      if (r.length === 2) { // semis → final + tercer puesto (el que pierde la semi sigue jugando)
        t.llaves.push(parejas(gan)); t.tercero = { a: per[0], b: per[1], ra: null, rb: null }; t.ronda++;
        return null;
      }
      if (r.length > 2 && per.includes(YO)) { t.eliminado = true; t.puesto = RONDAS[r.length * 2]; }
      if (r.length === 1) { finalizar(t, gan[0], per[0]); return null; }
      t.llaves.push(parejas(gan)); t.ronda++;
      return null;
    }
    return null;
  }

  function finalizar(t, campeon, sub) {
    t.fase = 'fin';
    const tc = t.tercero;
    const ter = tc ? (tc.ra > tc.rb ? tc.a : tc.b) : null;
    const cuar = tc ? (tc.ra > tc.rb ? tc.b : tc.a) : null;
    t.podio = [campeon, sub, ter, cuar].filter(Boolean);
    const pos = t.podio.indexOf(YO);
    if (pos >= 0) { t.puesto = pos + 1; t.premio = Math.floor(pozo(t) * REPARTO[pos]); }
    t.eliminado = pos < 0;
  }

  // Avanza hasta el final (si quedaste afuera o querés ver cómo termina)
  function simularTodo(t) {
    let n = 0;
    while (t.fase !== 'fin' && n++ < 20) {
      const m = miPartido(t);
      if (m) { const r = simular(t, m.p.a, m.p.b); m.p.ra = r[0]; m.p.rb = r[1]; }
      avanzar(t);
    }
  }

  function etapas(t) {
    const l = [];
    if (t.formato === 'grupos') l.push('Grupos');
    let n = t.formato === 'grupos' ? t.cupo / 2 : t.cupo;
    while (n >= 2) { l.push(CORTO[n]); n /= 2; }
    if (t.cupo >= 4) l.splice(l.length - 1, 0, '3er puesto');
    return l;
  }
  function etapaActual(t) {
    if (t.fase === 'inscripcion') return 'Inscripción';
    if (t.fase === 'fin') return 'Terminado';
    if (t.fase === 'grupos') return 'Grupos';
    return CORTO[t.llaves[t.ronda].length * 2];
  }

  return { YO, RONDAS, crear, arrancar, tabla, miPartido, rivalDe, cargarMio, avanzar, simularTodo, nombre, rating, pozo, REPARTO, etapas, etapaActual, bots };
})();
