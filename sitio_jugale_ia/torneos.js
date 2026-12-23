// Torneos con la metodología de trucogame + el Mundial:
//  - Copas de 8, 16 y 32: grupos de 4 (todos contra todos, 3 fechas), pasan 2, después eliminación directa
//    (semi / cuartos / octavos). Arrancan cuando se llena el cupo. Premio a campeón y subcampeón.
//  - Mundial de 64: 16 grupos → 16avos, octavos, cuartos, semi, final y partido por el 3er puesto.
//  - Privados: los arma cualquiera (cuesta 2 monedas), entrada y cupo a elección, entran con código.
// Desempate en grupo: puntos → partido entre ellos → diferencia de tantos → tantos a favor.
// En el prototipo los rivales son bots con rating; tus partidos los jugás en la mesa (o los simulás).
const Torneos = (() => {
  const YO = 'yo';
  const A = ['Tano', 'Pepa', 'Chiche', 'Mono', 'Gordo', 'Flaco', 'Ruso', 'Negro', 'Pocho', 'Cacho', 'Tito', 'Lali', 'Colo', 'Rulo', 'Pato',
    'Toto', 'Quique', 'Nacho', 'Juanchi', 'Beto', 'Mati', 'Pipa', 'Sofi', 'Caro', 'Luli', 'Dante', 'Facu', 'Chino', 'Turco', 'Vasco', 'Mabel', 'Coca'];
  const B = ['Truquero', 'DelOeste', 'Mazo', 'Ancho', 'SieteBravo', 'Envido33', 'ValeCuatro', 'Retruco', 'Mentiroso', 'DeQuilmes',
    'DeLanus', 'Cordobes', 'Rosarino', 'Tucu', 'Platense', 'DelBarrio', 'Fantasma', 'Picante', 'Patron', 'Gaucho', 'Mendocino', 'DelSur'];
  const RONDAS = { 64: '32avos de final', 32: '16avos de final', 16: 'Octavos de final', 8: 'Cuartos de final', 4: 'Semifinal', 2: 'Final' };
  const CORTO = { 64: '32avos', 32: '16avos', 16: 'Octavos', 8: 'Cuartos', 4: 'Semi', 2: 'Final' };
  const LETRAS = 'ABCDEFGHIJKLMNOP';
  // Reparto del pozo. Copas: campeón y subcampeón (como trucogame). Mundial: también 3ro.
  const REPARTO = { copa: [0.65, 0.35], mundial: [0.55, 0.30, 0.15] };
  const CASA = 0.15; // lo que se queda la casa de cada pozo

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

  function crear({ nombre, tipo = 'copa', cupo, entrada, meta = 15, privado = false, empieza = '', tercero, grupos }) {
    const t = {
      id: uid(), nombre, tipo, cupo, entrada, meta, privado, empieza,
      formato: grupos === false || cupo < 8 ? 'llaves' : 'grupos',
      tercero_activo: tercero ?? tipo === 'mundial',
      codigo: privado ? codigo() : null,
      inscriptos: privado ? 1 : rnd(Math.floor(cupo * .4), Math.floor(cupo * .85)),
      jugadores: [], grupos: [], llaves: [], tercero: null,
      fase: 'inscripcion', fecha: 0, ronda: 0, eliminado: false, puesto: null, premio: 0, creado: Date.now(),
    };
    return t;
  }

  const reparto = t => (t.tipo === 'mundial' || t.tercero_activo ? REPARTO.mundial : REPARTO.copa);
  const pozo = t => t.pozoFijo || Math.floor(t.entrada * t.cupo * (1 - CASA));
  const premios = t => reparto(t).map(p => Math.floor(pozo(t) * p));
  const nombre = (t, id) => id === YO ? 'Vos' : (t.jugadores.find(j => j.id === id) || {}).nombre || '—';
  const rating = (t, id) => (t.jugadores.find(j => j.id === id) || {}).rating || 1500;

  function simular(t, a, b) {
    const pa = 1 / (1 + Math.pow(10, (rating(t, b) - rating(t, a)) / 400));
    const gana = Math.random() < pa ? a : b;
    const perd = Math.max(0, rnd(0, t.meta - 1) - (Math.random() < .4 ? rnd(0, 5) : 0));
    const top = t.meta + (Math.random() < .25 ? rnd(1, 3) : 0); // a veces se pasa de la meta (un vale cuatro al final)
    return gana === a ? [top, perd] : [perd, top];
  }

  function arrancar(t) {
    t.jugadores = [{ id: YO, nombre: 'Vos', rating: 1500 }, ...bots(t.cupo - 1)];
    const ids = t.jugadores.map(j => j.id).sort(() => Math.random() - .5);
    if (t.formato === 'grupos') {
      t.grupos = [];
      for (let g = 0; g < t.cupo / 4; g++) {
        const m = ids.slice(g * 4, g * 4 + 4);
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
    const jugados = g.partidos.filter(p => p.ra !== null);
    jugados.forEach(p => {
      const A_ = f[p.a], B_ = f[p.b];
      A_.pj++; B_.pj++; A_.tf += p.ra; A_.tc += p.rb; B_.tf += p.rb; B_.tc += p.ra;
      if (p.ra > p.rb) { A_.pg++; B_.pp++; A_.pts += 3; } else { B_.pg++; A_.pp++; B_.pts += 3; }
    });
    const empatados = pts => Object.values(f).filter(z => z.pts === pts).length;
    const directo = (x, y) => {
      if (empatados(x.pts) !== 2) return 0; // con 3 empatados no hay "partido entre ellos": va por diferencia
      const p = jugados.find(p => (p.a === x.id && p.b === y.id) || (p.a === y.id && p.b === x.id));
      if (!p) return 0;
      const ganó = p.ra > p.rb ? p.a : p.b;
      return ganó === x.id ? -1 : 1;
    };
    return Object.values(f).sort((x, y) => y.pts - x.pts || directo(x, y) || (y.tf - y.tc) - (x.tf - x.tc) || y.tf - x.tf);
  }

  function miPartido(t) {
    if (t.eliminado || t.fase === 'fin' || t.fase === 'inscripcion') return null;
    if (t.fase === 'grupos') {
      for (const g of t.grupos) for (const p of g.partidos)
        if (p.fecha === t.fecha && p.ra === null && (p.a === YO || p.b === YO)) return { p, etapa: `Grupo ${g.letra} · Fecha ${t.fecha}`, clave: 'fecha' + t.fecha };
      return null;
    }
    const r = t.llaves[t.ronda];
    const p = r.find(p => p.ra === null && (p.a === YO || p.b === YO));
    if (p) return { p, etapa: RONDAS[r.length * 2], clave: CORTO[r.length * 2] };
    if (t.tercero && t.tercero.ra === null && (t.tercero.a === YO || t.tercero.b === YO)) return { p: t.tercero, etapa: 'Tercer puesto', clave: 'tercero' };
    return null;
  }
  const rivalDe = (t, p) => (p.a === YO ? p.b : p.a);

  function cargarMio(t, misPts, suyos) {
    const m = miPartido(t); if (!m) return;
    if (m.p.a === YO) { m.p.ra = misPts; m.p.rb = suyos; } else { m.p.ra = suyos; m.p.rb = misPts; }
  }
  // Abandono: pierde 0-15 todo lo que le quede (como en trucogame, cuenta para el % de abandonos)
  function abandonar(t) {
    let n = 0, perdidos = 0;
    while (t.fase !== 'fin' && n++ < 40) {
      const m = miPartido(t);
      if (m) { cargarMio(t, 0, t.meta); perdidos++; }
      avanzar(t);
    }
    t.abandono = true; t.puesto = 'Abandono'; t.premio = 0; t.eliminado = true;
    return perdidos;
  }

  // Simula el resto de la fecha/ronda (menos tu partido) y pasa a la siguiente. Devuelve el evento para el relator.
  function avanzar(t) {
    if (miPartido(t)) return { error: 'Primero jugá tu partido.' };
    if (t.fase === 'grupos') {
      t.grupos.forEach(g => g.partidos.forEach(p => { if (p.fecha === t.fecha && p.ra === null) [p.ra, p.rb] = p.fin || simular(t, p.a, p.b); }));
      if (t.fecha < 3) { t.fecha++; return { evento: 'fecha' + t.fecha }; }
      const T = t.grupos.map(g => tabla(t, g));
      const ids = [];
      if (T.length === 1) ids.push(T[0][0].id, T[0][1].id);
      else {
        // A1-B2, C1-D2… en la mitad de arriba y B1-A2, D1-C2… en la de abajo: los del mismo grupo solo se cruzan en la final
        const arriba = [], abajo = [];
        for (let i = 0; i < T.length; i += 2) { arriba.push(T[i][0].id, T[i + 1][1].id); abajo.push(T[i + 1][0].id, T[i][1].id); }
        ids.push(...arriba, ...abajo);
      }
      if (!ids.includes(YO) && !t.eliminado) { t.eliminado = true; t.puesto = 'Fase de grupos'; }
      t.llaves = [parejas(ids)]; t.fase = 'llaves'; t.ronda = 0;
      return { evento: CORTO[ids.length], afuera: t.puesto === 'Fase de grupos' };
    }
    if (t.fase === 'llaves') {
      const r = t.llaves[t.ronda];
      r.forEach(p => { if (p.ra === null) [p.ra, p.rb] = p.fin || simular(t, p.a, p.b); });
      if (t.tercero && t.tercero.ra === null) [t.tercero.ra, t.tercero.rb] = t.tercero.fin || simular(t, t.tercero.a, t.tercero.b);
      const gan = r.map(p => (p.ra > p.rb ? p.a : p.b));
      const per = r.map(p => (p.ra > p.rb ? p.b : p.a));
      if (r.length === 1) { finalizar(t, gan[0], per[0]); return { evento: t.puesto === 1 ? 'campeon' : 'fin' }; }
      let afuera = false;
      if (per.includes(YO) && !(r.length === 2 && t.tercero_activo)) { t.eliminado = true; t.puesto = RONDAS[r.length * 2]; afuera = true; }
      if (r.length === 2 && t.tercero_activo) t.tercero = { a: per[0], b: per[1], ra: null, rb: null };
      t.llaves.push(parejas(gan)); t.ronda++;
      return { evento: CORTO[gan.length], afuera };
    }
    return {};
  }

  function finalizar(t, campeon, sub) {
    t.fase = 'fin';
    const tc = t.tercero;
    const ter = tc ? (tc.ra > tc.rb ? tc.a : tc.b) : null;
    t.podio = [campeon, sub, ter].filter(Boolean);
    const pos = t.podio.indexOf(YO);
    const pr = premios(t);
    if (pos >= 0) { t.puesto = pos + 1; t.premio = pr[pos] || 0; }
    else if (tc && (tc.a === YO || tc.b === YO)) t.puesto = '4º puesto';
    else if (!t.puesto) t.puesto = 'Semifinal';
    t.eliminado = pos < 0;
  }

  function simularTodo(t) {
    let n = 0;
    while (t.fase !== 'fin' && n++ < 30) {
      const m = miPartido(t);
      if (m) { const r = simular(t, m.p.a, m.p.b); m.p.ra = r[0]; m.p.rb = r[1]; }
      avanzar(t);
    }
  }


  // --- En vivo (como trucogame): los demás partidos de la fecha o ronda se juegan a la vez que el tuyo.
  // El resultado se sortea al arrancar la fecha (p.fin) y se va mostrando de a poco; ra/rb quedan en null hasta que termina.
  function actuales(t) {
    if (t.fase === 'grupos') return t.grupos.flatMap(g => g.partidos.filter(p => p.fecha === t.fecha));
    if (t.fase === 'llaves') return [...t.llaves[t.ronda], ...(t.tercero ? [t.tercero] : [])];
    return [];
  }
  const esMio = p => p.a === YO || p.b === YO;
  function largarFecha(t, ahora = Date.now(), min = 40, max = 150) {
    actuales(t).forEach(p => {
      if (esMio(p) || p.ra !== null || p.vivo || !p.a || !p.b) return;
      p.fin = simular(t, p.a, p.b);
      p.vivo = { ini: ahora, dur: rnd(min, max) * 1000 };
    });
  }
  // Cierra los que ya terminaron. Devuelve true si cambió algo.
  function revelar(t, ahora = Date.now()) {
    let cambio = false;
    actuales(t).forEach(p => { if (p.vivo && p.ra === null && ahora >= p.vivo.ini + p.vivo.dur) { [p.ra, p.rb] = p.fin; cambio = true; } });
    return cambio;
  }
  // Puntaje parcial de un partido que se está jugando (sube de a poco hasta el final sorteado)
  function parcial(p, ahora = Date.now()) {
    if (p.ra !== null) return [p.ra, p.rb];
    if (!p.vivo) return [0, 0];
    const x = Math.min(1, (ahora - p.vivo.ini) / p.vivo.dur);
    const k = v => Math.floor(v * Math.pow(x, 0.75 + (v % 5) * 0.12)); // sube siempre, cada lado a su ritmo
    const [a, b] = p.fin; const m = Math.max(a, b);
    return [Math.min(k(a), m - 1), Math.min(k(b), m - 1)];
  }
  const quedanOtros = t => actuales(t).some(p => !esMio(p) && p.ra === null);
  function apurar(t) { actuales(t).forEach(p => { if (p.vivo && p.ra === null) p.vivo.dur = Math.max(0, Date.now() - p.vivo.ini); }); revelar(t); }

  function etapas(t) {
    const l = [];
    if (t.formato === 'grupos') l.push('Grupos');
    let n = t.formato === 'grupos' ? t.cupo / 2 : t.cupo;
    while (n >= 2) { l.push(CORTO[n]); n /= 2; }
    if (t.tercero_activo) l.splice(l.length - 1, 0, '3er puesto');
    return l;
  }
  function etapaActual(t) {
    if (t.fase === 'inscripcion') return 'Inscripción';
    if (t.fase === 'fin') return 'Terminado';
    if (t.fase === 'grupos') return 'Grupos';
    return CORTO[t.llaves[t.ronda].length * 2];
  }
  // Partidas que juega el campeón (dato que muestra trucogame)
  const partidasCampeon = t => (t.formato === 'grupos' ? 3 : 0) + Math.log2(t.formato === 'grupos' ? t.cupo / 2 : t.cupo);

  return { YO, RONDAS, CORTO, CASA, crear, arrancar, tabla, miPartido, rivalDe, cargarMio, abandonar, avanzar, simularTodo,
    nombre, rating, pozo, premios, reparto, etapas, etapaActual, partidasCampeon, bots,
    actuales, largarFecha, revelar, parcial, quedanOtros, apurar, LETRAS };
})();
