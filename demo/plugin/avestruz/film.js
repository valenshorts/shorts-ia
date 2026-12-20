// El avestruz: ojo más grande que el cerebro, no mete la cabeza en la tierra, 70 km/h, patada mortal, traga piedras, huevo = 2 docenas.
// Zona útil: y 560-1340. Titular con curvas GSAP. Avestruz de costado mirando a la derecha.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    boludo: cue(0, 'boludo'), peligroso: cue(0, 'peligroso'),
    ojo: cue(1, 'ojo'), cerebro: cue(1, 'cerebro'),
    cabeza: cue(2, 'cabeza'), tierra: cue(2, 'tierra'), pico: cue(2, 'pico'), huevos: cue(2, 'huevos'), lejos: cue(2, 'lejos'),
    corre: cue(3, 'corre'), setenta: cue(3, 'setenta'), general: cue(3, 'general'),
    patada: cue(4, 'patada'), matar: cue(4, 'matar'), una: cue(4, 'uña'), garra: cue(4, 'garra'),
    dientes: cue(5, 'dientes'), piedras: cue(5, 'piedras'), panza: cue(5, 'panza'),
    huevo: cue(6, 'huevo'), docenas: cue(6, 'docenas'), gallina: cue(6, 'gallina'),
    cerebro2: cue(7, 'cerebro'), milanesa: cue(7, 'milanesa'), papafrita: cue(7, 'papafrita'),
  };
  const INK = '#0b1030', NEGRO = '#2A2420', PIEL = '#F0B8A0';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  function sabana(ctx, t, top = '#FFD08A', bot = '#F8A860') {
    C.bg(ctx, top, bot);
    C.glow(ctx, 800, 700, 300, '255,250,210', 0.4);
    G.ellipse(ctx, 800, 700, 90, 90, { fill: '#FFF0B0', lw: 4, seed: 10 });
    G.poly(ctx, [[-60, 1250], [1140, 1230], [1140, 2100], [-60, 2100]], { fill: '#D8B060', lw: 6, seed: 11 });
    for (let i = 0; i < 12; i++) { const x = (i * 97 + 40) % 1080; G.line(ctx, [[x, 1260 + (i % 3) * 40], [x - 10 + Math.sin(t * 2 + i) * 8, 1220 + (i % 3) * 40]], { color: '#8A7A30', lw: 5, seed: 12 + i }); }
    G.ellipse(ctx, 180, 1200, 120, 40, { fill: '#5A8A3A', lw: 5, seed: 25 }); G.line(ctx, [[180, 1210], [180, 1260]], { color: '#5A3A1A', lw: 14, seed: 26 });
  }
  // avestruz de costado. o: cuello ('arriba'|'abajo'), paso (0..1 corriendo), patada (0..1), ojoGrande (0..1), boca
  function avestruz(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    const run = o.paso ? Math.sin(t * 18) : 0, kick = o.patada || 0;
    // patas
    const pata = (dx, ph) => {
      const sw = run * ph;
      const knee = [dx + 20 + sw * 40, 140], foot = [dx - 20 + sw * 90 + (ph > 0 ? kick * 200 : 0), 300 - (ph > 0 ? kick * 120 : 0)];
      G.limb(ctx, [[dx, 40], knee, foot], { color: PIEL, lw: 22, outline: 4, seed: 30 + ph });
      G.poly(ctx, [[foot[0] - 10, foot[1]], [foot[0] + 60, foot[1] + 6], [foot[0] + 60, foot[1] + 20], [foot[0] - 10, foot[1] + 20]], { fill: PIEL, lw: 4, seed: 32 + ph });
      if (o.garra) G.poly(ctx, [[foot[0] + 58, foot[1] + 2], [foot[0] + 90, foot[1] + 12], [foot[0] + 58, foot[1] + 20]], { fill: '#fff', lw: 4, seed: 34 + ph });
    };
    pata(-30, -1); pata(30, 1);
    // cuerpo de plumas negras con cola blanca
    G.ellipse(ctx, 0, 0, 170, 110, { fill: NEGRO, lw: 6, seed: 40 });
    for (let k = 0; k < 5; k++) G.ellipse(ctx, -170 - k * 6, -40 + k * 18 + Math.sin(t * 4 + k) * 4, 50, 22, { fill: '#F4F0E8', lw: 4, seed: 41 + k });
    G.ellipse(ctx, 40, -20, 90, 50, { fill: '#3A332C', lw: 4, seed: 47 });
    // cuello y cabeza
    const abajo = o.cuello === 'abajo';
    const hx = abajo ? 260 : 120 + Math.sin(t * 1.5) * 10, hy = abajo ? 270 : -330;
    G.limb(ctx, [[110, -40], [abajo ? 220 : 130, abajo ? 80 : -160], [hx, hy]], { color: PIEL, lw: 34, outline: 5, seed: 50 });
    G.ellipse(ctx, hx, hy, 56, 44, { fill: PIEL, lw: 5, seed: 51 });
    G.poly(ctx, [[hx + 40, hy - 8], [hx + 120, hy + 6], [hx + 40, hy + 22]], { fill: '#E89A6A', lw: 4, seed: 52 });
    if (o.boca) G.poly(ctx, [[hx + 40, hy + 8], [hx + 110, hy + 30 * o.boca], [hx + 40, hy + 22]], { fill: '#8A2A2A', lw: 3, seed: 53 });
    const er = lerp(20, 44, o.ojoGrande || 0);
    G.ellipse(ctx, hx + 10, hy - 6, er, er, { fill: '#fff', lw: 4, seed: 54 });
    G.ellipse(ctx, hx + 14 + Math.sin(t * 2) * 3, hy - 6, er * 0.5, er * 0.5, { fill: INK, lw: 0, seed: 55 });
    G.line(ctx, [[hx - 20, hy - 34], [hx + 34, hy - 30]], { lw: 4, seed: 56 });
    ctx.restore();
    return { hx: x + (o.flip ? -1 : 1) * hx * s, hy: y + hy * s };
  }
  function huevoA(ctx, x, y, s, seed) { G.ellipse(ctx, x, y, 70 * s, 90 * s, { fill: '#FFF8E8', lw: 5, seed }); }

  C.film([
    function hook(ctx, t, a) {
      sabana(ctx, t);
      const [sx, sy] = shake(t, ev.peligroso, 20);
      ctx.save(); ctx.translate(sx, sy);
      avestruz(ctx, 470, 960, 1.15 * pop(t, a, 0.5), t, { patada: t > ev.peligroso ? Math.max(0, Math.sin((t - ev.peligroso) * 6)) : 0, boca: 0.5 + 0.5 * Math.sin(t * 5) });
      ctx.restore();
      if (t > ev.boludo) C.pill(ctx, t, ev.boludo, 'boludo', 850, 660, '#FFB0C8');
      if (t > ev.peligroso) C.cartel(ctx, t, ev.peligroso, 'Y PELIGROSO', 820, 790, { col: '#E8324A', size: 52 });
      return ['Boludo y peligroso', 'Este hijo de p#ta *es un peligro*'];
    },
    function ojo(ctx, t, a) {
      C.bg(ctx, '#E8F4FF', '#B8D8F8');
      // cabeza gigante en corte: el ojo y al lado el cerebrito
      ctx.save(); ctx.translate(CX - 40, 980 + Math.sin(t * 1.5) * 8);
      G.ellipse(ctx, 0, 0, 330, 260, { fill: PIEL, lw: 7, seed: 60 });
      G.poly(ctx, [[250, -40], [480, 20], [250, 90]], { fill: '#E89A6A', lw: 6, seed: 61 });
      const k = t > ev.ojo ? pop(t, ev.ojo, 0.4) : 0.6;
      G.ellipse(ctx, 40, -20, 150 * k, 150 * k, { fill: '#fff', lw: 6, seed: 62 });
      G.ellipse(ctx, 60 + Math.sin(t * 2) * 10, -20, 72 * k, 72 * k, { fill: INK, lw: 0, seed: 63 });
      G.ellipse(ctx, 90, -60, 22 * k, 22 * k, { fill: '#fff', lw: 0, seed: 64 });
      if (t > ev.cerebro) { const b = pop(t, ev.cerebro, 0.4); G.ellipse(ctx, -220, -60, 52 * b, 40 * b, { fill: '#F8A8C8', lw: 5, seed: 65 });
        G.line(ctx, [[-250, -70], [-220, -50], [-190, -70]], { color: '#C0607E', lw: 4, seed: 66 }); }
      ctx.restore();
      if (t > ev.ojo) C.pill(ctx, t, ev.ojo, 'el ojo', CX + 0, 700, '#19B8B2');
      if (t > ev.cerebro) C.pill(ctx, t, ev.cerebro, 'el cerebro', 260, 1290, '#E8324A');
      return ['Tiene el ojo', '*más grande que el cerebro*'];
    },
    function mito(ctx, t, a) {
      sabana(ctx, t, '#FFE0A8', '#F8C080');
      // de lejos parece que mete la cabeza: está dando vuelta los huevos en el pozo
      G.ellipse(ctx, 700, 1255, 170, 40, { fill: '#8A6A3A', lw: 5, seed: 70 });
      for (let k = 0; k < 3; k++) huevoA(ctx, 640 + k * 60, 1240, 0.45, 71 + k);
      avestruz(ctx, 400, 960, 1.0, t, { cuello: t > ev.pico - 0.3 ? 'abajo' : 'arriba' });
      if (t > ev.tierra && t < ev.pico) C.cartel(ctx, t, ev.tierra, 'MITO', 780, 760, { col: '#E8324A', size: 64 });
      if (t > ev.huevos) C.pill(ctx, t, ev.huevos, 'da vuelta los huevos', CX, 660, '#FFD22E');
      return ['No mete la cabeza', '*en la tierra*'];
    },
    function corre(ctx, t, a) {
      C.bg(ctx, '#9AD0FF', '#D8F0FF');
      // ruta con autos y el avestruz que los pasa
      G.poly(ctx, [[-60, 1150], [1140, 1150], [1140, 2100], [-60, 2100]], { fill: '#4A4A52', lw: 6, seed: 80 });
      for (let k = 0; k < 6; k++) { const x = ((k * 260 - (t * 900)) % 1300 + 1300) % 1300 - 110; G.rrect(ctx, x, 1290, 120, 18, 6, { fill: '#FFF', lw: 0, seed: 81 + k }); }
      const auto = 900 - ((t - a) * 60) % 300;
      G.rrect(ctx, auto - 130, 1080, 260, 90, 30, { fill: '#3A8AFF', lw: 6, seed: 90 }); G.ellipse(ctx, auto - 70, 1170, 30, 30, { fill: INK, lw: 4, seed: 91 }); G.ellipse(ctx, auto + 70, 1170, 30, 30, { fill: INK, lw: 4, seed: 92 });
      avestruz(ctx, 360 + Math.sin(t * 3) * 20, 900, 0.85, t, { paso: 1 });
      for (let k = 0; k < 5; k++) G.line(ctx, [[120 - k * 30, 830 + k * 40], [40 - k * 30, 830 + k * 40]], { color: '#fff', lw: 6, seed: 93 + k });
      if (t > ev.setenta) BIG(ctx, t, ev.setenta, '70 KM/H', CX, 700, '#FFD22E', 110);
      if (t > ev.general) C.cartel(ctx, t, ev.general, 'GENERAL PAZ', 780, 860, { col: '#19B8B2', size: 46 });
      return ['Corre', 'a *setenta por hora*'];
    },
    function patada(ctx, t, a) {
      sabana(ctx, t, '#FFB070', '#E86A40');
      const [sx, sy] = shake(t, ev.patada, 30);
      ctx.save(); ctx.translate(sx, sy);
      const k = t > ev.patada ? Math.max(0, Math.sin((t - ev.patada) * 4)) : 0;
      avestruz(ctx, 380, 950, 1.0, t, { patada: k, garra: t > ev.una });
      if (t > ev.patada) { const p = out(t, ev.patada, 0.3); C.glow(ctx, 760, 1060, 200 * p, '255,255,255', 0.6 * (1 - p)); }
      ctx.restore();
      if (t > ev.matar) C.cartel(ctx, t, ev.matar, 'TE MATA', 800, 760, { col: '#0b1030', size: 60 });
      if (t > ev.garra) C.pill(ctx, t, ev.garra, 'uña tipo garra', 760, 1290, '#E8324A');
      return ['La patada', '*puede matar*'];
    },
    function piedras(ctx, t, a) {
      C.bg(ctx, '#EAF6E0', '#C8E8B0');
      const r = avestruz(ctx, 420, 980, 1.0, t, { boca: t > ev.piedras ? 0.6 + 0.4 * Math.sin(t * 9) : 0 });
      // piedras que caen al pico y aparecen en la panza (rayos X)
      if (t > ev.piedras) for (let k = 0; k < 4; k++) { const p = ((t - ev.piedras) * 1.2 + k / 4) % 1; G.ellipse(ctx, lerp(900, r.hx + 60, p), lerp(700, r.hy, p), 18, 14, { fill: '#9A9A9A', lw: 4, seed: 100 + k }); }
      if (t > ev.panza) { ctx.save(); ctx.globalAlpha = 0.85; G.ellipse(ctx, 420, 980, 110, 70, { fill: '#F8E6C8', lw: 4, seed: 105 }); ctx.restore();
        for (let k = 0; k < 6; k++) G.ellipse(ctx, 360 + (k % 3) * 55 + Math.sin(t * 8 + k) * 4, 960 + Math.floor(k / 3) * 40, 18, 14, { fill: '#8A8A8A', lw: 3, seed: 106 + k }); }
      if (t > ev.dientes) C.pill(ctx, t, ev.dientes, 'sin dientes', 800, 820, '#E8324A');
      if (t > ev.panza) C.pill(ctx, t, ev.panza, 'muele en la panza', 420, 1290, '#9A9A9A');
      return ['Traga piedras', '*para masticar*'];
    },
    function huevo(ctx, t, a) {
      C.bg(ctx, '#FFF6E0', '#FFE2B0');
      const k = t > ev.huevo ? pop(t, ev.huevo, 0.45) : 0.3;
      G.ellipse(ctx, 330, 990 + Math.sin(t * 2) * 6, 170 * k, 220 * k, { fill: '#FFF8E8', lw: 7, seed: 110 });
      // 24 huevitos de gallina en grilla 4x6
      const n = t > ev.docenas ? Math.min(24, Math.floor((t - ev.docenas) * 30) + 1) : 0;
      for (let i = 0; i < n; i++) { const c = i % 4, r = Math.floor(i / 4); G.ellipse(ctx, 650 + c * 80, 760 + r * 90 + Math.sin(t * 3 + i) * 3, 28, 36, { fill: '#F4D8B0', lw: 3, seed: 120 + i }); }
      if (t > ev.huevo) C.pill(ctx, t, ev.huevo, 'el más grande del mundo', 330, 1290, '#FFD22E');
      if (t > ev.docenas) BIG(ctx, t, ev.docenas, '= 24', 770, 690, '#E8324A', 90);
      return ['Un huevo', '*= dos docenas*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F8C890');
      // la milanesa en un plato y el avestruz con el ojo enorme
      const r = avestruz(ctx, 360, 1000, 1.0, t, { ojoGrande: t > ev.milanesa ? 1 : 0.4, boca: 0.3 });
      G.ellipse(ctx, 800, 1150, 170, 50, { fill: '#fff', lw: 6, seed: 130 });
      G.ellipse(ctx, 800, 1130, 120, 40, { fill: '#D8A050', lw: 5, seed: 131 });
      G.ellipse(ctx, 870, 1115, 30, 14, { fill: '#F8F080', lw: 3, seed: 132 });
      if (t > ev.milanesa) for (let k = 0; k < 3; k++) { const p = ((t * 1.2) + k / 3) % 1; G.heart(ctx, 760 + k * 40, 1040 - p * 160, 1.6, { fill: `rgba(224,80,106,${1 - p})`, seed: 133 + k }); }
      if (t > ev.milanesa) C.pill(ctx, t, ev.milanesa, 'milanesa', 800, 1260, '#D8A050');
      BIG(ctx, t, ev.papafrita, 'PAPAFRITA', 760, 880, '#FFD22E', 80);
      return ['Ojo más grande que el cerebro', '*como vos*'];
    },
  ], { titular: 'gsap' });
})();
