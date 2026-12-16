// Zángano (abeja macho): no pica ni junta miel; persigue a la reina, al aparearse le explota y se muere; en otoño lo echan.
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530). Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    pobre: cue(0, 'pobre'), coge: cue(0, 'coge'), muere: cue(0, 'muere'),
    macho: cue(1, 'macho'), pica: cue(1, 'pica'), miel: cue(1, 'miel'), comer: cue(1, 'comer'), inutil: cue(1, 'inútil'),
    reina: cue(2, 'reina'), aire: cue(2, 'aire'), pajeros: cue(2, 'pajeros'),
    veinte: cue(3, 'veinte'), alcanzan: cue(3, 'alcanzan'), explota: cue(3, 'explota'), concha: cue(3, 'concha'),
    ruidito: cue(4, 'ruidito'), adentro: cue(4, 'adentro'), muerto: cue(4, 'muerto'),
    despues: cue(5, 'después'), anterior: cue(5, 'anterior'), suyo: cue(5, 'suyo'), asco: cue(5, 'asco'),
    ganan: cue(6, 'ganan'), otono: cue(6, 'otoño'), echan: cue(6, 'echan'), frio: cue(6, 'frío'),
    muere2: cue(7, 'muere'), echan2: cue(7, 'echan'), alas: cue(7, 'alas'),
  };
  const INK = '#0b1030', YEL = '#FFC21A', BRN = '#3A2410', PINK = '#F59AB4';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // abeja de costado mirando a la derecha. o: reina (más larga, corona), zangano (ojos enormes, gordo), mood: love|dead|sad|smug|cold, flip, rot
  function abeja(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + (o.quieta ? 0 : Math.sin(t * 9 + (o.seed || 0)) * 6)); ctx.rotate(o.rot || 0); ctx.scale(o.flip ? -s : s, s);
    const L = o.reina ? 150 : o.zangano ? 105 : 90, W = o.zangano ? 75 : 55;
    // alas
    const wa = o.mood === 'dead' ? 0 : Math.sin(t * 55 + (o.seed || 0)) * 0.5;
    ctx.save(); ctx.globalAlpha = 0.55; ctx.translate(20, -40); ctx.rotate(-0.5 + wa); G.ellipse(ctx, -50, -30, 75, 30, { fill: '#E8F8FF', lw: 4, seed: 300 }); ctx.restore();
    // abdomen rayado
    G.ellipse(ctx, -L * 0.6, 10, L, W, { fill: YEL, lw: 7, seed: 301 });
    for (let k = 0; k < 3; k++) G.line(ctx, [[-L * 0.95 + k * L * 0.45, 10 - W * 0.85], [-L * 0.95 + k * L * 0.45, 10 + W * 0.85]], { color: BRN, lw: 18, seed: 302 + k });
    if (!o.zangano && !o.reina) G.poly(ctx, [[-L * 1.55, 10], [-L * 1.55 - 30, 18], [-L * 1.55, 24]], { fill: '#111', lw: 3, seed: 306 });
    // patas
    for (let k = 0; k < 3; k++) G.line(ctx, [[k * 25 - 10, 40], [k * 25 - 20, 85 + (o.mood === 'dead' ? -30 : 0)]], { color: BRN, lw: 7, seed: 307 + k });
    G.ellipse(ctx, 20, 0, 50, 46, { fill: '#C8901A', lw: 7, seed: 310 }); // tórax peludo
    G.ellipse(ctx, 85, -10, o.zangano ? 46 : 36, o.zangano ? 44 : 34, { fill: BRN, lw: 6, seed: 311 }); // cabeza
    const er = o.zangano ? 30 : 16;
    if (o.mood === 'dead') { for (const d of [-1, 1]) G.line(ctx, [[85 - 14, -24 + d * 12], [85 + 14, -24 - d * 12]], { color: '#fff', lw: 7, seed: 312 + d }); }
    else if (o.mood === 'love') G.heart(ctx, 92, -22, o.zangano ? 0.7 : 0.45, { fill: '#E8324A' });
    else { G.ellipse(ctx, 92, -22, er, er, { fill: '#fff', lw: 4, seed: 314 }); G.ellipse(ctx, 98, -20, er * 0.45, er * 0.45, { fill: '#111', lw: 0, seed: 315 }); }
    if (o.mood === 'smug') G.line(ctx, [[70, -56], [116, -48]], { lw: 6, seed: 316 });
    if (o.mood === 'sad' || o.mood === 'cold') G.line(ctx, [[70, -46], [116, -58]], { lw: 6, seed: 317 });
    G.line(ctx, [[100, -45], [130, -95], [150, -100]], { color: '#111', lw: 5, seed: 318 });
    if (o.reina) G.poly(ctx, [[60, -50], [65, -90], [80, -65], [92, -98], [104, -65], [118, -90], [116, -50]], { fill: '#FFD22E', lw: 5, seed: 319 });
    if (o.mood === 'cold') for (let k = 0; k < 3; k++) { const p = ((t * 1.5) + k / 3) % 1; G.ellipse(ctx, 140 + p * 40, -10 - p * 30, 8 + 10 * p, 6 + 8 * p, { fill: `rgba(255,255,255,${0.8 * (1 - p)})`, lw: 2, seed: 320 + k }); }
    if (o.pedazo) G.line(ctx, [[-L * 1.55, 10], [-L * 1.55 - 25, 20], [-L * 1.55 - 40, 8]], { color: PINK, lw: 10, seed: 323 });
    ctx.restore();
  }
  function panal(ctx, t) {
    C.bg(ctx, '#FFE7A0', '#F2B640');
    for (let r = 0; r < 9; r++) for (let c = 0; c < 8; c++) { const x = c * 150 + (r % 2) * 75 - 20, y = 560 + r * 120 + Math.sin(t * 0.8 + r) * 3;
      const pts = []; for (let k = 0; k < 6; k++) pts.push([x + Math.cos(k * Math.PI / 3 + Math.PI / 6) * 78, y + Math.sin(k * Math.PI / 3 + Math.PI / 6) * 78]);
      G.poly(ctx, pts, { fill: (r + c) % 3 ? '#FFD86A' : '#F4A81C', lw: 5, seed: 330 + r * 8 + c }); }
  }
  function cielo(ctx, t) {
    C.bg(ctx, '#8FD3FF', '#E6F6FF');
    for (let i = 0; i < 4; i++) { const x = ((i * 330 + t * 40) % 1400) - 160; G.ellipse(ctx, x, 640 + i * 150, 120, 45, { fill: '#FFFFFF', lw: 4, seed: 340 + i }); }
  }

  C.film([
    function hook(ctx, t, a) {
      cielo(ctx, t);
      const dead = t > ev.muere;
      // persigue a la reina con corazones; en "muere" se cae dando vueltas
      abeja(ctx, 800, 820, 1.0 * pop(t, a, 0.4), t, { reina: true, seed: 1 });
      if (!dead) abeja(ctx, 380 + Math.sin(t * 3) * 30, 950, 1.1, t, { zangano: true, mood: t > ev.coge - 0.2 ? 'love' : 'smug', seed: 2 });
      else { const p = out(t, ev.muere, 0.8); abeja(ctx, 380 - p * 40, lerp(950, 1260, p), 1.1, t, { zangano: true, mood: 'dead', rot: p * 3.5, quieta: true }); }
      if (t > ev.coge && !dead) for (let i = 0; i < 5; i++) { const p = ((t - ev.coge) * 1.2 + i / 5) % 1; G.heart(ctx, 460 + Math.sin(i * 2 + t * 3) * 60, 860 - p * 220, 0.5, { fill: `rgba(232,50,74,${1 - p})` }); }
      if (dead) C.cartel(ctx, t, ev.muere, 'Y SE MUERE', CX, 660, { col: '#0b1030', size: 56 });
      return ['El bicho más hdp #7', 'Este pobre hijo de p#ta *c#ge una vez*'];
    },
    function inutil(ctx, t, a) {
      panal(ctx, t);
      abeja(ctx, 330, 1060, 1.15 * pop(t, a, 0.4), t, { zangano: true, mood: 'smug', quieta: true });
      // una obrera le da de comer con cuchara
      if (t > ev.comer - 0.4) { abeja(ctx, 620, 1000, 0.8, t, { flip: true, mood: 'sad', seed: 3 }); G.line(ctx, [[540, 1000], [450, 990]], { color: '#888', lw: 8, seed: 350 }); G.ellipse(ctx, 445, 990, 16, 10, { fill: '#FFC21A', lw: 3, seed: 351 }); }
      const items = [[ev.pica, 'NO PICA'], [ev.miel, 'NO HACE MIEL'], [ev.comer, 'NO COME SOLO']];
      items.forEach(([t0, s], i) => { if (t > t0) C.pill(ctx, t, t0, s, 790, 640 + i * 90, '#E8324A'); });
      if (t > ev.inutil) BIG(ctx, t, ev.inutil, 'INÚTIL', 330, 760, '#FFD22E', 100);
      return ['La abeja macho:', '*no sirve para nada*'];
    },
    function persecucion(ctx, t, a) {
      cielo(ctx, t);
      const qx = lerp(1180, 250, out(t, a, 4.0));
      abeja(ctx, qx, 760, 0.8, t, { reina: true, flip: true, seed: 4 });
      // la nube de zánganos detrás
      for (let i = 0; i < 16; i++) { const dx = 160 + (i % 5) * 90 + Math.sin(t * 2 + i) * 20, dy = (Math.floor(i / 5) - 1.5) * 110 + Math.cos(t * 2.3 + i) * 20;
        abeja(ctx, qx + dx, 860 + dy, 0.45 * pop(t, a + i * 0.05, 0.3), t, { zangano: true, flip: true, mood: 'love', seed: 10 + i }); }
      if (t > ev.pajeros) C.pill(ctx, t, ev.pajeros, 'miles de pajeros', CX, 1290, '#E8324A');
      return ['Su único laburo:', '*perseguir a la reina*'];
    },
    function explota(ctx, t, a) {
      cielo(ctx, t);
      const [sx, sy] = shake(t, ev.explota, 30);
      ctx.save(); ctx.translate(sx, sy);
      abeja(ctx, 620, 880, 1.1, t, { reina: true, flip: true, seed: 5 });
      if (t < ev.explota) abeja(ctx, lerp(950, 820, out(t, ev.alcanzan - 0.4, 0.6)), 830, 0.85, t, { zangano: true, flip: true, mood: 'love', seed: 6 });
      if (t > ev.explota) { const k = pop(t, ev.explota, 0.3); const pts = []; for (let i = 0; i < 16; i++) { const r = (i % 2 ? 110 : 190) * k, an = i * Math.PI / 8; pts.push([830 + Math.cos(an) * r, 840 + Math.sin(an) * r]); }
        G.poly(ctx, pts, { fill: '#FFD22E', lw: 8, seed: 360 }); C.text(ctx, 'POP!', 830, 870, { size: 80 * k, color: '#E8324A', stroke: INK, strokeW: 10, libre: false }); }
      ctx.restore();
      if (t > ev.veinte) C.pill(ctx, t, ev.veinte, 'solo 10 a 20 llegan', CX, 640, '#19B8B2');
      return ['Y cuando llega...', '*le explota*'];
    },
    function ruidito(ctx, t, a) {
      cielo(ctx, t);
      // la reina se va volando con el pedacito y el zángano cae muerto
      abeja(ctx, lerp(560, 260, out(t, a, 3)), 760, 0.9, t, { reina: true, flip: true, pedazo: t > ev.adentro - 0.3, seed: 7 });
      const p = out(t, ev.muerto - 0.2, 1.0);
      abeja(ctx, 760, lerp(860, 1250, p), 0.9, t, { zangano: true, mood: t > ev.muerto - 0.2 ? 'dead' : 'love', rot: p * 4, quieta: p > 0 });
      if (t > ev.ruidito) C.globo(ctx, t, ev.ruidito, 'POP', 860, 700, { size: 50 });
      if (t > ev.muerto) BIG(ctx, t, ev.muerto, 'MUERTO', CX, 1180, '#E8324A', 96);
      return ['Se le queda adentro', 'y *se muere*'];
    },
    function siguiente(ctx, t, a) {
      cielo(ctx, t);
      abeja(ctx, 420, 860, 1.0, t, { reina: true, flip: true, pedazo: t < ev.anterior, seed: 8 });
      abeja(ctx, lerp(900, 640, out(t, a, 1.0)), 820, 0.85, t, { zangano: true, flip: true, mood: 'smug', seed: 9 });
      // el pedazo del anterior sale revoleado
      if (t > ev.anterior) { const p = out(t, ev.anterior, 0.9); G.line(ctx, [[lerp(260, 120, p), lerp(870, 600, p) + p * p * 500], [lerp(230, 90, p), lerp(880, 610, p) + p * p * 500]], { color: PINK, lw: 12, seed: 370 }); }
      if (t > ev.asco) BIG(ctx, t, ev.asco, 'QUÉ ASCO', CX, 660, '#9AE070', 96);
      return ['El que sigue', 'saca *el del anterior*'];
    },
    function otono(ctx, t, a) {
      C.bg(ctx, '#FFC890', '#E8743A');
      // la colmena: las obreras empujan a los zánganos afuera; hojas cayendo y viento
      G.rrect(ctx, 600, 640, 380, 560, 60, { fill: '#C8901A', lw: 8, seed: 380 }); G.ellipse(ctx, 790, 1080, 60, 40, { fill: '#3A2410', lw: 6, seed: 381 });
      for (let i = 0; i < 10; i++) { const p = ((t * 0.4) + i / 10) % 1; G.ellipse(ctx, (i * 113 + p * 200) % 1080, 560 + p * 800, 18, 10, { fill: ['#E8743A', '#C0302A', '#FFB020'][i % 3], lw: 3, seed: 382 + i }); }
      const kick = out(t, ev.echan, 0.6);
      abeja(ctx, 720, 1060, 0.7, t, { flip: true, mood: 'smug', seed: 11 });
      for (let i = 0; i < 2; i++) abeja(ctx, lerp(560, 200 - i * 120, kick), 1060 + i * 90 + kick * 60, 0.75, t, { zangano: true, mood: t > ev.frio ? 'cold' : 'sad', flip: true, rot: kick * (i ? -0.6 : 0.5), seed: 12 + i });
      if (t > ev.otono) C.cartel(ctx, t, ev.otono, 'OTOÑO', 290, 660, { col: '#C0302A', size: 60 });
      if (t > ev.echan) C.pill(ctx, t, ev.echan, 'a la calle', 290, 800, '#0b1030');
      return ['Los que no ganan:', '*a la calle*'];
    },
    function cierre(ctx, t, a) {
      // vos con alitas y antenas, tirado en el sillón
      C.bg(ctx, '#EDE4FF', '#C8B4FF');
      G.rrect(ctx, 150, 1080, 780, 220, 50, { fill: '#7A5AD9', lw: 8, seed: 390 });
      const wa = Math.sin(t * 40) * 0.4;
      ctx.save(); ctx.globalAlpha = 0.6; for (const d of [-1, 1]) { ctx.save(); ctx.translate(CX + d * 70, 900); ctx.rotate(d * (0.5 + wa)); G.ellipse(ctx, d * 70, -40, 90, 36, { fill: '#E8F8FF', lw: 4, seed: 391 + d }); ctx.restore(); } ctx.restore();
      C.person(ctx, CX, 1300, 0.9 * pop(t, a, 0.4), { eyes: t > ev.alas ? 'closed' : 'normal', mouth: 'wavy', brows: 'worried', style: { shirt: '#FFC21A' } });
      for (const d of [-1, 1]) G.line(ctx, [[CX + d * 30, 830], [CX + d * 70, 740], [CX + d * 90, 730]], { color: '#111', lw: 6, seed: 393 + d });
      if (t > ev.muere2) C.pill(ctx, t, ev.muere2, 'si coge: se muere', CX, 620, '#E8324A');
      if (t > ev.echan2) C.pill(ctx, t, ev.echan2, 'si no coge: lo echan', CX, 700, '#0b1030');
      if (t > ev.alas) BIG(ctx, t, ev.alas, 'GIL CON ALAS', CX, 1200, '#FFD22E', 84);
      return ['Igual que vos,', '*pero con alas*'];
    },
  ], { titular: 'gsap' });
})();
