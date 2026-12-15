// La mantis religiosa. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    arranca: cue(0, 'arranca'), cabeza: cue(0, 'cabeza'), novio: cue(0, 'novio'),
    rezando: cue(1, 'rezando'), chanta: cue(1, 'chanta'), patas: cue(1, 'patas'), cazar: cue(1, 'cazar'),
    pinches: cue(2, 'pinches'), atrapa: cue(2, 'atrapa'), fraccion: cue(2, 'fracción'),
    girar: cue(3, 'girar'), hombro: cue(3, 'hombro'),
    cita: cue(4, 'cita'), come: cue(4, 'come'), cabeza2: cue(4, 'cabeza'),
    pobre: cue(5, 'pobre'), sigue: cue(5, 'sigue'), solo: cue(5, 'solo'),
    colibries: cue(6, 'colibríes'), pajaros: cue(6, 'pájaros'), insecto: cue(6, 'insecto'),
    visto: cue(7, 'visto'), ex: cue(7, 'ex'), mantis: cue(7, 'mantis'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  const GR = '#7AC84A', GR2 = '#4F9A2A';
  function jardin(ctx, t, top = '#C8F0B0', bot = '#F4FFE8') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 6; i++) { const x = 60 + i * 200; ctx.save(); ctx.translate(x, 1350); ctx.rotate(Math.sin(t + i) * 0.05);
      G.line(ctx, [[0, 0], [10, -350 - (i % 3) * 80]], { color: GR2, lw: 10, seed: 10 + i }); G.ellipse(ctx, 30, -250, 50, 20, { fill: '#8AD06A', lw: 4, seed: 20 + i }); ctx.restore(); }
    G.poly(ctx, [[-60, 1300], [1140, 1290], [1140, 2000], [-60, 2000]], { fill: '#8CC66A', lw: 6, seed: 30 });
  }
  // mantis de costado mirando a la izquierda. o: { head (true/false), headRot, strike 0..1, mood, fem, flip, bow }
  function mantis(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    // patas de atrás
    for (let i = 0; i < 2; i++) { const lx = 40 + i * 80; G.line(ctx, [[lx, 30], [lx + 30, 130], [lx + 10, 230]], { color: GR2, lw: 10, seed: 40 + i }); G.line(ctx, [[lx, 30], [lx - 20, 140], [lx - 50, 230]], { color: GR2, lw: 10, seed: 42 + i }); }
    // abdomen
    G.ellipse(ctx, 150, 20, 160, 55, { fill: GR, lw: 7, seed: 44 });
    G.ellipse(ctx, 140, -10, 140, 30, { fill: '#9ADA6A', lw: 4, seed: 45 }); // alas
    // tórax largo
    G.limb(ctx, [[0, 0], [-90, -160]], { color: GR, lw: 34, outline: 6, seed: 46 });
    // patas de cazar
    const st = o.strike || 0, pray = Math.sin(t * 2) * 0.05;
    ctx.save(); ctx.translate(-70, -120); ctx.rotate(-0.3 + pray - st * 1.0);
    G.limb(ctx, [[0, 0], [-90, 60]], { color: GR, lw: 26, outline: 5, seed: 47 });
    ctx.translate(-90, 60); ctx.rotate(-1.9 + st * 1.6);
    G.limb(ctx, [[0, 0], [-100, 0]], { color: GR, lw: 20, outline: 5, seed: 48 });
    if (o.spikes) for (let i = 0; i < 5; i++) G.poly(ctx, [[-14 - i * 18, 8], [-22 - i * 18, 26], [-28 - i * 18, 8]], { fill: '#2A4A1A', lw: 2, seed: 49 + i });
    ctx.restore();
    // cabeza triangular
    if (o.head !== false) { ctx.save(); ctx.translate(-100, -180); ctx.rotate(o.headRot || 0);
      G.poly(ctx, [[-60, -30], [60, -30], [0, 70]], { fill: GR, lw: 6, seed: 60 });
      G.ellipse(ctx, -46, -30, 22, 26, { fill: '#C8E86A', lw: 4, seed: 61 }); G.ellipse(ctx, 46, -30, 22, 26, { fill: '#C8E86A', lw: 4, seed: 62 });
      G.ellipse(ctx, -46, -26, 8, 10, { fill: '#111', lw: 0, seed: 63 }); G.ellipse(ctx, 46, -26, 8, 10, { fill: '#111', lw: 0, seed: 64 });
      G.line(ctx, [[-20, -50], [-60, -140]], { lw: 4, seed: 65 }); G.line(ctx, [[20, -50], [60, -140]], { lw: 4, seed: 66 });
      if (o.mood === 'smug' || o.fem) { G.line(ctx, [[-70, -62], [-26, -52]], { lw: 5, seed: 67 }); G.line(ctx, [[70, -62], [26, -52]], { lw: 5, seed: 68 }); }
      if (o.fem) G.ellipse(ctx, 0, 50, 12, 8, { fill: '#E8324A', lw: 3, seed: 69 });
      if (o.bow) { G.poly(ctx, [[0, -40], [-40, -70], [-40, -10]], { fill: '#5FB8FF', lw: 4, seed: 70 }); G.poly(ctx, [[0, -40], [40, -70], [40, -10]], { fill: '#5FB8FF', lw: 4, seed: 71 }); }
      ctx.restore(); }
    else { G.ellipse(ctx, -95, -170, 18, 12, { fill: '#B8E070', lw: 4, seed: 72 }); }
    ctx.restore();
  }
  function mosca(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const fl = Math.sin(t * 40) * 0.4;
    for (const sg of [-1, 1]) { ctx.save(); ctx.scale(sg, 1); ctx.rotate(-0.5 + fl); G.ellipse(ctx, 50, -40, 56, 24, { fill: 'rgba(210,235,255,0.7)', lw: 3, seed: 80 + sg }); ctx.restore(); }
    G.ellipse(ctx, 0, 10, 40, 50, { fill: '#3A3A4A', lw: 5, seed: 83 }); G.ellipse(ctx, 0, -40, 30, 26, { fill: '#B8202A', lw: 4, seed: 84 });
    ctx.restore();
  }
  function colibri(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const fl = Math.sin(t * 50) * 0.6;
    ctx.save(); ctx.rotate(-0.6 + fl); G.ellipse(ctx, 40, -60, 30, 90, { fill: 'rgba(90,200,180,0.7)', lw: 4, seed: 90 }); ctx.restore();
    G.ellipse(ctx, 0, 0, 70, 46, { fill: '#2AB89A', lw: 6, seed: 91 }); G.ellipse(ctx, -60, -20, 34, 30, { fill: '#2AB89A', lw: 5, seed: 92 });
    G.line(ctx, [[-90, -20], [-170, -10]], { lw: 6, seed: 93 }); G.ellipse(ctx, -64, -26, 6, 6, { fill: '#111', lw: 0, seed: 94 });
    G.ellipse(ctx, -30, 10, 26, 16, { fill: '#E8324A', lw: 0, seed: 95 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      C.bg(ctx, '#3A0A2A', '#12040E');
      for (let i = 0; i < 10; i++) G.heart(ctx, (i * 131) % 1080, 600 + ((t * 40 + i * 90) % 700), 0.9, { fill: '#5A1A3A', seed: 100 + i });
      const [sx, sy] = shake(t, ev.arranca, 26);
      ctx.save(); ctx.translate(sx, sy);
      mantis(ctx, 360, 1060, 1.15, t, { fem: true, strike: t > ev.arranca ? 0.6 : 0 });
      const gone = t > ev.cabeza;
      mantis(ctx, 800, 1080, 0.9, t, { flip: true, head: !gone, bow: true });
      if (gone) { const p = clamp((t - ev.cabeza) / 0.9); ctx.save(); ctx.translate(lerp(700, 420, p), 880 - Math.sin(p * Math.PI) * 220); ctx.rotate(p * 8);
        G.poly(ctx, [[-50, -25], [50, -25], [0, 60]], { fill: GR, lw: 5, seed: 110 }); G.ellipse(ctx, -38, -24, 18, 20, { fill: '#C8E86A', lw: 3, seed: 111 }); G.ellipse(ctx, 38, -24, 18, 20, { fill: '#C8E86A', lw: 3, seed: 112 }); ctx.restore(); }
      ctx.restore();
      BIG(ctx, t, ev.novio, '¡AL NOVIO!', CX, 760, '#E8324A', 110);
      return ['Primera cita', 'Esta hija de p#ta *decapita*'];
    },
    function reza(ctx, t, a) {
      jardin(ctx, t);
      if (t > ev.rezando && t < ev.chanta) { C.glow(ctx, 420, 830, 260, '255,240,180', 0.6); for (let i = 0; i < 6; i++) G.star(ctx, 420 + Math.cos(t + i) * 200, 830 + Math.sin(t + i) * 120, 16, { fill: '#FFF2A0', rot: t }); }
      mantis(ctx, 560, 1050, 1.25 * pop(t, a, 0.4), t, { mood: t > ev.chanta ? 'smug' : undefined, strike: t > ev.cazar ? Math.abs(Math.sin(t * 3)) * 0.6 : 0 });
      C.pill(ctx, t, ev.rezando, 'parece que reza', 300, 660, '#FFF2A0');
      BIG(ctx, t, ev.cazar, 'PARA CAZAR', 760, 680, '#E8324A', 90);
      return ['No reza:', 'esas patas son para *cazar*'];
    },
    function patas(ctx, t, a) {
      jardin(ctx, t, '#B0E0A0', '#E8F8D8');
      const caught = t > ev.atrapa;
      const st = caught ? clamp((t - ev.atrapa) / 0.08) : 0;
      mantis(ctx, 620, 1040, 1.3 * pop(t, a, 0.4), t, { spikes: t > ev.pinches, strike: st });
      if (!caught) mosca(ctx, 230 + Math.sin(t * 5) * 30, 820 + Math.cos(t * 6) * 30, 0.6, t);
      else mosca(ctx, 400, 860, 0.45, t);
      if (t > ev.pinches) C.pill(ctx, t, ev.pinches, 'llenas de pinches', 760, 660, '#2A4A1A');
      BIG(ctx, t, ev.fraccion, 'ZAS', 260, 680, '#FFD22E', 130);
      return ['La atrapa', 'en una *fracción de segundo*'];
    },
    function gira(ctx, t, a) {
      jardin(ctx, t);
      const rot = t > ev.girar ? Math.sin(Math.min(1, (t - ev.girar) / 0.6) * Math.PI / 2) * -1.2 : 0;
      mantis(ctx, 640, 1060, 1.3 * pop(t, a, 0.4), t, { headRot: rot, mood: t > ev.hombro ? 'smug' : undefined });
      C.pill(ctx, t, ev.girar, 'gira la cabeza', 300, 680, '#19B8B2');
      BIG(ctx, t, ev.hombro, '¿QUÉ MIRÁS?', 360, 820, '#FFD22E', 80);
      return ['Te mira', 'por encima del *hombro*'];
    },
    function cita(ctx, t, a) {
      C.bg(ctx, '#2A0A2A', '#0A020A');
      C.glow(ctx, CX, 1150, 300, '255,180,80', 0.4 + 0.1 * Math.sin(t * 6));
      G.rrect(ctx, 300, 1200, 480, 30, 8, { fill: '#F4F1EA', lw: 6, seed: 120 }); G.rrect(ctx, 525, 1080, 30, 120, 6, { fill: '#F4F1EA', lw: 4, seed: 121 });
      G.ellipse(ctx, 540, 1068, 14, 26 + Math.sin(t * 9) * 5, { fill: '#FFB020', lw: 3, seed: 122 });
      const gone = t > ev.cabeza2;
      mantis(ctx, 320, 1080, 0.9 * pop(t, a, 0.4), t, { fem: true, strike: t > ev.come ? 0.7 : 0 });
      mantis(ctx, 780, 1080, 0.85 * pop(t, a + 0.1, 0.4), t, { flip: true, head: !gone, bow: true });
      for (let i = 0; i < 4; i++) G.heart(ctx, 300 + i * 160, 800 + Math.sin(t * 2 + i) * 30, 1, { fill: '#FF6A8A', seed: 130 + i });
      if (gone) C.text(ctx, 'ÑAM', 330, 780, { size: 110 * pop(t, ev.cabeza2, 0.35), color: '#E8324A', stroke: '#fff', strokeW: 12 });
      C.pill(ctx, t, ev.cita, 'la cita', CX, 660, '#FF6A8A');
      return ['Y en la cita', 'se come *al novio*'];
    },
    function sigue(ctx, t, a) {
      jardin(ctx, t, '#E0D0F0', '#F8F0FF');
      mantis(ctx, CX + Math.sin(t * 2) * 20, 1050, 1.25 * pop(t, a, 0.4), t, { flip: true, head: false, bow: false, strike: Math.abs(Math.sin(t * 3)) * 0.3 });
      if (t > ev.sigue) for (let i = 0; i < 3; i++) C.text(ctx, '?', 400 + i * 80, 820 - Math.abs(Math.sin(t * 4 + i)) * 30, { size: 70, color: '#7A4AB0', stroke: '#fff', strokeW: 8, libre: false });
      C.pill(ctx, t, ev.pobre, 'el pobre gil', CX, 660, '#C8A0E0');
      BIG(ctx, t, ev.solo, 'SIGUE IGUAL', CX, 1290, '#FFD22E', 90);
      return ['Sin cabeza,', '*sigue como si nada*'];
    },
    function colibri_(ctx, t, a) {
      jardin(ctx, t, '#FFE0F0', '#FFF8F0');
      for (let i = 0; i < 4; i++) G.ellipse(ctx, 160 + i * 260, 640 + (i % 2) * 70, 40, 40, { fill: ['#FF6A8A', '#FFB020', '#C8A0E0', '#FF8AB0'][i], lw: 5, seed: 140 + i });
      const grab = t > ev.insecto - 0.4;
      mantis(ctx, 360, 1080, 1.1 * pop(t, a, 0.4), t, { mood: 'smug', strike: grab ? 0.8 : 0 });
      colibri(ctx, grab ? 210 : 760 + Math.sin(t * 3) * 40, grab ? 910 : 860 + Math.cos(t * 4) * 30, 0.9, t);
      C.pill(ctx, t, ev.colibries, 'caza colibríes', 760, 1180, '#2AB89A');
      BIG(ctx, t, ev.insecto, 'BICHO 1 · PÁJARO 0', CX, 700, '#E8324A', 64);
      return ['Un insecto', 'que se come un *pájaro*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F4D0A0');
      C.person(ctx, 330, 1300, 0.9 * pop(t, a, 0.4), { eyes: 'normal', mouth: t > ev.ex ? 'smile' : 'wavy', style: { shirt: '#19B8B2' } });
      ctx.save(); ctx.translate(600, 900); G.rrect(ctx, -80, -150, 160, 300, 24, { fill: '#222', lw: 6, seed: 150 }); G.rrect(ctx, -66, -130, 132, 250, 14, { fill: '#F4F4F8', lw: 0, seed: 151 });
      G.rrect(ctx, -56, -60, 100, 40, 12, { fill: '#5FB8FF', lw: 0, seed: 152 }); if (t > ev.visto) C.text(ctx, '✓✓', 30, 30, { size: 40, color: '#2A8AE8', shadow: false, libre: false }); ctx.restore();
      if (t > ev.ex) mantis(ctx, 860, 1100, 0.6 * pop(t, ev.ex, 0.4), t, { flip: true, fem: true, mood: 'smug' });
      C.pill(ctx, t, ev.visto, 'en visto', 600, 680, '#5FB8FF');
      BIG(ctx, t, ev.mantis, 'AGRADECÉ', CX, 760, '#FFD22E', 100);
      return ['Te dejó en visto:', 'pudo ser *peor*'];
    },
  ]);
})();
