// El pingüino: caga a presión, a más de un metro, el nido queda rodeado de rayos de caca, colonias que se ven desde el espacio, piedra afanada.
// Zona útil: y 560-1340. Titular con curvas GSAP. Estrella del día (19:00).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    caga: cue(0, 'caga'), presion: cue(0, 'presión'), joda: cue(0, 'joda'),
    ensuciar: cue(1, 'ensuciar'), nido: cue(1, 'nido'), cola: cue(1, 'cola'), afuera: cue(1, 'afuera'),
    estudio: cue(2, 'estudio'), metro: cue(2, 'metro'),
    limpito: cue(3, 'limpito'), alrededor: cue(3, 'alrededor'), sol: cue(3, 'sol'),
    colonias: cue(4, 'colonias'), espacio: cue(4, 'espacio'),
    mina: cue(5, 'mina'), regala: cue(5, 'regala'), piedra: cue(5, 'piedra'), afano: cue(5, 'afanó'), vecino: cue(5, 'vecino'),
    frac: cue(6, 'frac'), casamiento: cue(6, 'casamiento'),
    vuela: cue(7, 'vuela'), metro2: cue(7, 'metro'), levante: cue(7, 'levante'), pelotudo: cue(7, 'pelotudo'),
  };
  const INK = '#0b1030', NEGRO = '#1E2230', CACA = '#E8E0C8', ROSA = '#E8A0A8';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  function hielo(ctx, t, top = '#BFE4FF', bot = '#EAF6FF') {
    C.bg(ctx, top, bot);
    G.poly(ctx, [[-60, 980], [180, 820], [360, 940], [560, 780], [800, 950], [1140, 820], [1140, 1100], [-60, 1100]], { fill: '#DDEFFF', lw: 5, seed: 10 });
    G.poly(ctx, [[-60, 1220], [1140, 1200], [1140, 2100], [-60, 2100]], { fill: '#F4FAFF', lw: 6, seed: 11 });
    for (let i = 0; i < 18; i++) { const x = (i * 131 + t * 30) % 1180 - 50, y = 600 + ((i * 89 + t * 70) % 800); ctx.save(); ctx.globalAlpha = 0.7; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, 4 + (i % 3), 0, 7); ctx.fill(); ctx.restore(); }
  }
  // pingüino de costado mirando a la derecha. o: agachado (0..1, cola para arriba), corbata, piedra, flip
  function pinguino(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return { cx: x, cy: y };
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    const ag = o.agachado || 0, bob = Math.sin(t * 4) * 4;
    ctx.rotate(ag * 0.5);
    // patas
    G.ellipse(ctx, 10, 170, 40, 16, { fill: '#F28C28', lw: 4, seed: 20 }); G.ellipse(ctx, 70, 172, 40, 16, { fill: '#F28C28', lw: 4, seed: 21 });
    // cola
    G.poly(ctx, [[-90, 120], [-150, 160 - ag * 40], [-80, 150]], { fill: NEGRO, lw: 5, seed: 22 });
    // cuerpo
    G.ellipse(ctx, 0, 40 + bob, 120, 160, { fill: NEGRO, lw: 6, seed: 23 });
    G.ellipse(ctx, 40, 60 + bob, 80, 130, { fill: '#FAFAFA', lw: 4, seed: 24 });
    // aleta
    G.limb(ctx, [[-30, -10 + bob], [-60, 80 + Math.sin(t * 6) * 10], [-50, 140]], { color: NEGRO, lw: 34, outline: 5, seed: 25 });
    // cabeza
    G.ellipse(ctx, 30, -150 + bob, 80, 72, { fill: NEGRO, lw: 6, seed: 26 });
    G.ellipse(ctx, 52, -150 + bob, 22, 22, { fill: '#fff', lw: 3, seed: 27 }); G.ellipse(ctx, 58, -150 + bob, 10, 10, { fill: INK, lw: 0, seed: 28 });
    G.poly(ctx, [[100, -150 + bob], [160, -136 + bob], [100, -126 + bob]], { fill: '#F28C28', lw: 4, seed: 29 });
    if (o.corbata) { G.poly(ctx, [[30, -80 + bob], [70, -100 + bob], [70, -60 + bob]], { fill: '#E8324A', lw: 4, seed: 30 }); G.poly(ctx, [[30, -80 + bob], [-10, -100 + bob], [-10, -60 + bob]], { fill: '#E8324A', lw: 4, seed: 31 }); }
    if (o.piedra) G.ellipse(ctx, 160, -128 + bob, 26, 20, { fill: '#9A9AA4', lw: 4, seed: 32 });
    ctx.restore();
    const k = o.flip ? -1 : 1;
    return { cx: x - k * 150 * s, cy: y + (160 - ag * 60) * s };
  }
  function chorro(ctx, x0, y0, dir, L, p, t, seed = 40) {
    if (p <= 0) return;
    const pts = []; for (let k = 0; k <= 12; k++) { const u = (k / 12) * p; pts.push([x0 + dir * L * u, y0 - Math.sin(u * Math.PI * 0.9) * 90 + u * u * 60 + Math.sin(t * 25 + k) * 3]); }
    G.limb(ctx, pts, { color: CACA, lw: 24, outline: 4, ink: '#8A8060', seed });
  }
  function nidoTop(ctx, x, y, r, t, rayos = 1, seed = 50) {
    // nido visto desde arriba: piedritas en ronda, pingüino adentro y rayos de caca alrededor
    for (let i = 0; i < 16; i++) { const an = i * Math.PI / 8 + 0.1, L = r * (1.3 + 0.8 * Math.abs(Math.sin(i * 2.3))) * rayos;
      if (L > 0) G.line(ctx, [[x + Math.cos(an) * r * 0.9, y + Math.sin(an) * r * 0.9], [x + Math.cos(an) * (r + L), y + Math.sin(an) * (r + L)]], { color: ROSA, lw: 16, seed: seed + i }); }
    for (let i = 0; i < 14; i++) { const an = i * 0.45; G.ellipse(ctx, x + Math.cos(an) * r, y + Math.sin(an) * r, 22, 18, { fill: '#8A8A94', lw: 3, seed: seed + 20 + i }); }
    G.ellipse(ctx, x, y, r * 0.6, r * 0.5, { fill: NEGRO, lw: 5, seed: seed + 40 });
    G.ellipse(ctx, x + r * 0.35, y, r * 0.25, r * 0.22, { fill: NEGRO, lw: 4, seed: seed + 41 });
    G.poly(ctx, [[x + r * 0.55, y - 6], [x + r * 0.75, y], [x + r * 0.55, y + 6]], { fill: '#F28C28', lw: 2, seed: seed + 42 });
  }

  C.film([
    function hook(ctx, t, a) {
      hielo(ctx, t);
      const [sx, sy] = shake(t, ev.presion, 18);
      ctx.save(); ctx.translate(sx, sy);
      const ag = t > ev.caga ? out(t, ev.caga, 0.3) : 0;
      const p = pinguino(ctx, 720, 1040, 1.15 * pop(t, a, 0.5), t, { agachado: ag });
      chorro(ctx, p.cx, p.cy, -1, 560, t > ev.presion ? out(t, ev.presion, 0.3) : 0, t);
      ctx.restore();
      if (t > ev.presion) C.cartel(ctx, t, ev.presion, 'A PRESIÓN', 330, 720, { col: '#3A8AFF', size: 64 });
      return ['Y no es joda', 'Este hijo de p#ta *caga a presión*'];
    },
    function cola(ctx, t, a) {
      hielo(ctx, t, '#C8E8FF', '#F0F8FF');
      // nido de piedras y el pingüino que levanta la cola para afuera
      for (let i = 0; i < 9; i++) G.ellipse(ctx, 600 + (i - 4) * 50, 1210 + Math.abs(i - 4) * -6, 28, 20, { fill: '#8A8A94', lw: 4, seed: 60 + i });
      const ag = t > ev.cola ? out(t, ev.cola, 0.4) : 0;
      const p = pinguino(ctx, 640, 1010, 1.05, t, { agachado: ag });
      chorro(ctx, p.cx, p.cy, -1, 460, t > ev.afuera ? out(t, ev.afuera, 0.35) : 0, t, 70);
      if (t > ev.nido) C.pill(ctx, t, ev.nido, 'el nido limpito', 640, 1300, '#8A8A94');
      if (t > ev.afuera) C.cartel(ctx, t, ev.afuera, 'PARA AFUERA', 300, 730, { col: '#E8324A', size: 54 });
      return ['Levanta la cola', 'y *la tira para afuera*'];
    },
    function metro(ctx, t, a) {
      hielo(ctx, t, '#FFF0D0', '#FFF8E8');
      const p = pinguino(ctx, 840, 1040, 0.85, t, { agachado: 1 });
      const L = 620, q = out(t, ev.metro - 0.4, 0.5);
      chorro(ctx, p.cx, p.cy, -1, L, q, t, 80);
      // regla gigante abajo
      G.rrect(ctx, p.cx - L, 1240, L, 60, 8, { fill: '#FFD22E', lw: 6, seed: 90 });
      for (let k = 0; k <= 10; k++) G.line(ctx, [[p.cx - L + k * L / 10, 1240], [p.cx - L + k * L / 10, 1240 + (k % 5 ? 20 : 40)]], { lw: 4, seed: 91 + k });
      if (t > ev.estudio) C.pill(ctx, t, ev.estudio, 'según un estudio', CX, 650, '#19B8B2');
      if (t > ev.metro) BIG(ctx, t, ev.metro, '+1 METRO', 420, 820, '#E8324A', 110);
      return ['La tira', 'a *más de un metro*'];
    },
    function estrella(ctx, t, a) {
      C.bg(ctx, '#F4FAFF', '#DDEEFF');
      // vista desde arriba: el nido con los rayos de caca como un sol
      nidoTop(ctx, CX, 990, 150, t, t > ev.alrededor ? out(t, ev.alrededor, 0.9) : 0);
      for (let k = 0; k < 6; k++) { const an = t * 0.4 + k; G.ellipse(ctx, CX + Math.cos(an) * 420, 1000 + Math.sin(an) * 320, 8, 8, { fill: '#C8DCF0', lw: 0, seed: 100 + k }); }
      if (t > ev.limpito) C.pill(ctx, t, ev.limpito, 'adentro, limpito', CX, 650, '#19B8B2');
      if (t > ev.sol) C.cartel(ctx, t, ev.sol, 'UN SOL DE CACA', CX, 1300, { col: '#E8A0A8', size: 52 });
      return ['Visto desde arriba', '*un sol de caca*'];
    },
    function espacio(ctx, t, a) {
      C.space(ctx, t);
      // la Tierra desde arriba con la Antártida y una mancha rosa
      const R = 330;
      C.earth(ctx, CX, 1000, R, t * 0.2);
      ctx.save(); ctx.beginPath(); ctx.arc(CX, 1000, R - 4, 0, 7); ctx.clip();
      G.ellipse(ctx, CX, 1000 + R * 0.8, R * 0.9, R * 0.35, { fill: '#F4FAFF', lw: 4, seed: 110 });
      const k = t > ev.espacio ? pop(t, ev.espacio, 0.5) : 0;
      G.ellipse(ctx, CX - 60, 1000 + R * 0.62, 60 * k, 28 * k, { fill: ROSA, lw: 4, seed: 111 });
      ctx.restore();
      // satélite
      const sx = CX + Math.cos(t * 0.8) * 420, sy = 640 + Math.sin(t * 0.8) * 30;
      G.rrect(ctx, sx - 30, sy - 20, 60, 40, 6, { fill: '#C8C8D0', lw: 4, seed: 112 }); G.rrect(ctx, sx - 110, sy - 14, 70, 28, 4, { fill: '#3A6AFF', lw: 3, seed: 113 }); G.rrect(ctx, sx + 40, sy - 14, 70, 28, 4, { fill: '#3A6AFF', lw: 3, seed: 114 });
      if (t > ev.espacio) C.cartel(ctx, t, ev.espacio, 'SE VE DESDE EL ESPACIO', CX, 1300, { col: '#E8A0A8', size: 44 });
      return ['Tanta caca', 'que *se ve desde el espacio*'];
    },
    function piedra(ctx, t, a) {
      hielo(ctx, t, '#FFE0EA', '#FFF4F8');
      // el vecino con su pila de piedras; él le afana una y se la regala a la mina
      for (let i = 0; i < 6; i++) G.ellipse(ctx, 160 + (i % 3) * 40, 1210 - Math.floor(i / 3) * 30, 24, 18, { fill: '#8A8A94', lw: 3, seed: 120 + i });
      pinguino(ctx, 180, 1020, 0.6, t, { flip: false });
      const lleva = t > ev.afano - 0.6;
      pinguino(ctx, lerp(380, 520, out(t, ev.regala, 0.8)), 1030, 0.8, t, { piedra: lleva });
      pinguino(ctx, 860, 1030, 0.75, t, { flip: true });
      if (t > ev.piedra) for (let k = 0; k < 3; k++) { const p = ((t * 0.7) + k / 3) % 1; G.heart(ctx, 800 + k * 40, 820 - p * 140, 1.8, { fill: `rgba(224,80,106,${1 - p})`, seed: 130 + k }); }
      if (t > ev.afano) C.cartel(ctx, t, ev.afano, 'AFANADA', 200, 760, { col: '#E8324A', size: 54 });
      if (t > ev.vecino) C.pill(ctx, t, ev.vecino, 'del vecino', 200, 880, '#8A8A94');
      return ['Le regala una piedra', '*que le afanó al vecino*'];
    },
    function frac(ctx, t, a) {
      C.bg(ctx, '#FFF4E0', '#F8E0C0');
      // altar de casamiento con guirnaldas
      for (let k = 0; k < 8; k++) G.ellipse(ctx, 120 + k * 120, 660 + Math.sin(k + t) * 10, 30, 30, { fill: k % 2 ? '#FFB0C8' : '#fff', lw: 4, seed: 140 + k });
      G.line(ctx, [[80, 660], [1000, 660]], { color: '#C8A060', lw: 4, seed: 150 });
      pinguino(ctx, 420, 1030, 1.0, t, { corbata: true });
      pinguino(ctx, 720, 1030, 0.95, t, { flip: true });
      G.ellipse(ctx, 690, 860 + Math.sin(t * 4) * 4, 50, 22, { fill: '#fff', lw: 4, seed: 151 });
      if (t > ev.frac) C.pill(ctx, t, ev.frac, 'de frac', 420, 1290, '#E8324A');
      if (t > ev.casamiento) C.cartel(ctx, t, ev.casamiento, 'CASAMIENTO', 760, 780, { col: '#C8A060', size: 54 });
      return ['Y todo vestido', '*de frac*'];
    },
    function cierre(ctx, t, a) {
      hielo(ctx, t, '#FFD0DC', '#FFF0F4');
      pinguino(ctx, 340, 1040, 0.85, t, { corbata: true });
      pinguino(ctx, 600, 1040, 0.8, t, { flip: true });
      for (let k = 0; k < 4; k++) { const p = ((t * 0.6) + k / 4) % 1; G.heart(ctx, 470 + Math.sin(t + k) * 40, 860 - p * 200, 2.2, { fill: `rgba(224,80,106,${1 - p})`, seed: 160 + k }); }
      // el espectador solo, gris, en el rincón
      ctx.save(); ctx.globalAlpha = 0.85; G.ellipse(ctx, 880, 1170, 70, 100, { fill: '#9A9AA8', lw: 5, seed: 170 }); G.ellipse(ctx, 880, 1040, 52, 52, { fill: '#9A9AA8', lw: 5, seed: 171 }); ctx.restore();
      G.line(ctx, [[860, 1040], [900, 1046]], { lw: 4, seed: 172 });
      if (t > ev.levante) C.pill(ctx, t, ev.levante, 'más levante que vos', 470, 650, '#FF6A9A');
      BIG(ctx, t, ev.pelotudo, 'VOS', 880, 900, '#9A9AA8', 90);
      return ['No vuela y caga a un metro', '*pero levanta más que vos*'];
    },
  ], { titular: 'gsap' });
})();
