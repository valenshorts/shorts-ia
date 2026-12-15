// Cymothoa exigua: el isópodo que se come la lengua del pez y hace de lengua. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    lengua: cue(0, 'lengua'), labura: cue(0, 'labura'),
    cucaracha: cue(1, 'cucaracha'), branquias: cue(1, 'branquias'),
    agarra: cue(2, 'agarra'), sangre: cue(2, 'sangre'), seca: cue(2, 'seca'), cae: cue(2, 'cae'),
    enfermo: cue(3, 'enfermo'), engancha: cue(3, 'engancha'), hace: cue(3, 'hace'),
    comiendo: cue(4, 'comiendo'), parasito: cue(4, 'parásito'), organo: cue(4, 'órgano'),
    supermercado: cue(5, 'supermercado'), caga: cue(5, 'caga'),
    humanos: cue(6, 'humanos'), asco: cue(6, 'asco'),
    ratones: cue(7, 'ratones'), fue: cue(7, 'fue'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  function mar(ctx, t, top = '#2A9CC8', bot = '#05244A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 14; i++) { const p = ((t * (0.08 + (i % 3) * 0.03) + i * 0.17) % 1 + 1) % 1;
      G.ellipse(ctx, (i * 211) % 1080 + Math.sin(t * 2 + i) * 14, 1450 - p * 1000, 7 + (i % 3) * 4, 7 + (i % 3) * 4, { fill: 'rgba(230,250,255,0.35)', lw: 3, seed: 30 + i }); }
  }
  // el bicho: tipo cucaracha de mar (isópodo), de arriba. o: { mood }
  function isopodo(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    for (let i = 0; i < 7; i++) { const yy = -80 + i * 28, w = Math.sin(t * 10 + i) * 8;
      G.line(ctx, [[-70, yy], [-120 + w, yy + 18]], { lw: 6, seed: 10 + i }); G.line(ctx, [[70, yy], [120 - w, yy + 18]], { lw: 6, seed: 20 + i }); }
    G.ellipse(ctx, 0, 20, 85, 130, { fill: '#D8C8B0', lw: 7, seed: 30 });
    for (let i = 0; i < 6; i++) G.line(ctx, [[-78 + Math.abs(i - 2.5) * 6, -50 + i * 32], [78 - Math.abs(i - 2.5) * 6, -50 + i * 32]], { color: '#8A7A60', lw: 4, seed: 31 + i });
    G.ellipse(ctx, 0, -110, 52, 34, { fill: '#C8B898', lw: 6, seed: 40 });
    G.ellipse(ctx, -24, -116, 13, 13, { fill: '#111', lw: 0, seed: 41 }); G.ellipse(ctx, 24, -116, 13, 13, { fill: '#111', lw: 0, seed: 42 });
    G.ellipse(ctx, -20, -120, 4, 4, { fill: '#fff', lw: 0, seed: 43 }); G.ellipse(ctx, 28, -120, 4, 4, { fill: '#fff', lw: 0, seed: 44 });
    if (o.mood === 'smug') { G.line(ctx, [[-44, -138], [-8, -128]], { lw: 5, seed: 45 }); G.line(ctx, [[44, -138], [8, -128]], { lw: 5, seed: 46 }); }
    ctx.restore();
  }
  // pez de frente con la boca abierta. o: { tongue: 0..1 (tamaño de la lengua), isopod, chew, scared }
  function pezBoca(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 330, 300, { fill: '#E8803A', lw: 8, seed: 50 });
    G.ellipse(ctx, -190, -150, 70, 70, { fill: '#fff', lw: 6, seed: 51 }); G.ellipse(ctx, 190, -150, 70, 70, { fill: '#fff', lw: 6, seed: 52 });
    const lk = o.scared ? 0 : Math.sin(t * 1.2) * 10;
    G.ellipse(ctx, -190 + lk, -140, o.scared ? 18 : 30, o.scared ? 18 : 30, { fill: '#111', lw: 0, seed: 53 }); G.ellipse(ctx, 190 + lk, -140, o.scared ? 18 : 30, o.scared ? 18 : 30, { fill: '#111', lw: 0, seed: 54 });
    const open = o.chew ? 0.55 + 0.45 * Math.abs(Math.sin(t * 6)) : 1;
    G.ellipse(ctx, 0, 90, 220, 160 * open, { fill: '#5A0A1A', lw: 8, seed: 55 });
    for (let i = 0; i < 9; i++) G.poly(ctx, [[-180 + i * 45, 90 - 150 * open], [-160 + i * 45, 90 - 110 * open], [-140 + i * 45, 90 - 150 * open]], { fill: '#fff', lw: 3, seed: 56 + i });
    const tg = o.tongue === undefined ? 1 : o.tongue;
    if (tg > 0.02) G.ellipse(ctx, 0, 140 + (1 - tg) * 40, 120 * tg, 70 * tg * open, { fill: '#FF6A8A', lw: 6, seed: 70 });
    ctx.restore();
    if (o.isopod) isopodo(ctx, x, y + 120 * s, 0.85 * s * (o.isopod), t, { mood: 'smug' });
  }
  function pezCostado(ctx, x, y, s, t, flip) {
    ctx.save(); ctx.translate(x, y); ctx.scale(flip ? -s : s, s); ctx.rotate(Math.sin(t * 2.4) * 0.05);
    ctx.save(); ctx.translate(170, 0); ctx.rotate(Math.sin(t * 8) * 0.25); G.poly(ctx, [[0, 0], [110, -90], [90, 0], [110, 90]], { fill: '#E8803A', lw: 7, seed: 80 }); ctx.restore();
    G.ellipse(ctx, 0, 0, 190, 110, { fill: '#F29A4A', lw: 7, seed: 81 });
    G.line(ctx, [[-60, -80], [-40, 0], [-60, 80]], { color: '#B8501A', lw: 8, seed: 82 }); // branquias
    G.ellipse(ctx, -120, -30, 24, 24, { fill: '#fff', lw: 5, seed: 83 }); G.ellipse(ctx, -124, -30, 11, 11, { fill: '#111', lw: 0, seed: 84 });
    G.line(ctx, [[-190, 20], [-150, 34]], { lw: 6, seed: 85 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      mar(ctx, t);
      const [sx, sy] = shake(t, ev.lengua, 24);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.lengua - 0.1) G.rays(ctx, CX, 1000, { n: 16, r0: 300, r1: 1200, color: '#FFB0C0', lw: 10, alpha: 0.2, spin: t * 0.4 });
      pezBoca(ctx, CX, 980, 1.05, t, { tongue: 0, isopod: 1 });
      ctx.restore();
      BIG(ctx, t, ev.labura, 'LA LENGUA', CX, 660, '#FFD22E', 110);
      return ['Mirá lo que tiene en la boca', 'Este hijo de p#ta *es la lengua*'];
    },
    function branquias(ctx, t, a) {
      mar(ctx, t);
      pezCostado(ctx, 620, 1020, 1.4 * pop(t, a, 0.4), t, false);
      const p = out(t, ev.branquias - 0.3, 1.0);
      isopodo(ctx, lerp(150, 540, p), lerp(720, 1000, p), lerp(0.5, 0.18, p), t, { rot: 2.2 });
      if (t > ev.branquias) C.text(ctx, '→', 470, 950, { size: 90, color: '#FFD22E', stroke: '#0b1030', strokeW: 10, libre: false });
      C.pill(ctx, t, ev.cucaracha, 'cucaracha de mar', 300, 640, '#D8C8B0');
      C.pill(ctx, t, ev.branquias, 'entra por las branquias', 620, 1270, '#E8324A');
      return ['Se te mete', 'por las *branquias*'];
    },
    function chupa(ctx, t, a) {
      mar(ctx, t, '#2A7CB0', '#0A2040');
      const tg = t < ev.seca ? 1 : 1 - out(t, ev.seca, 1.2) * 0.75;
      const fall = clamp((t - ev.cae) / 0.8);
      pezBoca(ctx, CX, 980, 1.05 * pop(t, a, 0.4), t, { tongue: t > ev.cae ? 0 : tg });
      if (t < ev.cae) isopodo(ctx, CX, 1100 - 40 * tg, 0.45 * pop(t, ev.agarra - 0.2, 0.4), t, { mood: 'smug' });
      else { G.ellipse(ctx, CX, 1150 + fall * 300, 50, 30, { fill: '#C86A7A', lw: 5, seed: 90 }); isopodo(ctx, CX, 1100, 0.45, t, { mood: 'smug' }); }
      if (t > ev.sangre) for (let i = 0; i < 6; i++) { const p = ((t * 1.3 + i / 6) % 1); G.ellipse(ctx, CX - 80 + i * 32, 1120 + p * 200, 9, 13, { fill: '#C8102A', lw: 2, seed: 91 + i, alpha: 1 - p }); }
      BIG(ctx, t, ev.cae, 'SE CAE', CX, 650, '#E8324A', 110);
      return ['Le chupa la sangre', 'hasta que la lengua *se cae*'];
    },
    function reemplaza(ctx, t, a) {
      mar(ctx, t, '#3A6CA8', '#101A40');
      const [sx, sy] = shake(t, ev.enfermo, 18);
      ctx.save(); ctx.translate(sx, sy);
      pezBoca(ctx, CX, 980, 1.05, t, { tongue: 0, isopod: pop(t, ev.engancha - 0.1, 0.4) });
      ctx.restore();
      if (t > ev.hace) { const ax = 760, ay = 1200 + Math.sin(t * 4) * 8; G.line(ctx, [[ax + 60, ay + 40], [ax - 120, ay - 40]], { color: '#FFD22E', lw: 12, seed: 100 }); G.poly(ctx, [[ax - 140, ay - 50], [ax - 90, ay - 60], [ax - 110, ay - 20]], { fill: '#FFD22E', lw: 4, seed: 101 }); }
      BIG(ctx, t, ev.hace, 'HACE DE LENGUA', CX, 660, '#FFD22E', 85);
      return ['Se engancha donde estaba', 'y hace de *lengua*'];
    },
    function unico(ctx, t, a) {
      mar(ctx, t);
      pezBoca(ctx, CX, 1000, 0.85 * pop(t, a, 0.4), t, { tongue: 0, isopod: 1, chew: true });
      for (let i = 0; i < 3; i++) { const p = ((t * 0.6 + i / 3) % 1); ctx.save(); ctx.translate(lerp(1100, CX + 40, p), 1060 + Math.sin(t * 3 + i) * 30); ctx.globalAlpha = 1 - clamp((p - 0.85) / 0.15);
        G.ellipse(ctx, 0, 0, 36, 16, { fill: '#FF9A8A', lw: 4, seed: 110 + i }); ctx.restore(); }
      C.pill(ctx, t, ev.comiendo, 'come como si nada', CX, 660, '#7AD88A');
      if (t > ev.parasito) C.text(ctx, 'ÚNICO', CX, 1290, { size: 80 * pop(t, ev.parasito, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      C.pill(ctx, t, ev.organo, 'reemplaza un órgano', CX, 760, '#FFD22E');
      return ['El único parásito que', 'reemplaza un *órgano*'];
    },
    function super_(ctx, t, a) {
      C.bg(ctx, '#F4F8FF', '#D8E4F0');
      for (let i = 0; i < 4; i++) G.rrect(ctx, 40, 600 + i * 170, 1000, 20, 4, { fill: '#B8C4D4', lw: 4, seed: 120 + i });
      G.rrect(ctx, 240, 1000, 600, 220, 30, { fill: '#fff', lw: 7, seed: 130 });
      pezCostado(ctx, 540, 1100, 1.1, 0, false);
      const open = t > ev.supermercado + 0.5;
      if (open) isopodo(ctx, 340, 1110, 0.3 * pop(t, ev.supermercado + 0.5, 0.3), t, { rot: -1.6 });
      const [sx, sy] = shake(t, ev.caga, 20, 0.8);
      C.person(ctx, 860 + sx, 980 + sy, 0.75 * pop(t, a, 0.4), { eyes: t > ev.caga ? 'wide' : 'normal', mouth: t > ev.caga ? 'open' : 'smile', brows: t > ev.caga ? 'up' : undefined, sweat: t > ev.caga, style: { shirt: '#E8A23A' } });
      C.pill(ctx, t, ev.supermercado, 'en el súper', 400, 700, '#19B8B2');
      BIG(ctx, t, ev.caga + 0.1, '¡AAAH!', 400, 880, '#E8324A', 100);
      return ['Aparece en pescados', 'del *supermercado*'];
    },
    function humanos(ctx, t, a) {
      C.bg(ctx, '#C8F0D8', '#F4FFF0');
      G.rrect(ctx, 120, 1180, 840, 40, 10, { fill: '#B07A4A', lw: 6, seed: 140 });
      C.person(ctx, 360, 1300, 0.9 * pop(t, a, 0.4), { eyes: 'happy', mouth: t > ev.asco ? 'wavy' : 'grin', style: { shirt: '#19B8B2' } });
      G.ellipse(ctx, 700, 1170, 140, 30, { fill: '#fff', lw: 6, seed: 141 });
      pezCostado(ctx, 700, 1130, 0.5, t, true);
      if (t > ev.asco) for (let i = 0; i < 3; i++) G.line(ctx, [[260 + i * 40, 820 - (t * 40 % 20)], [270 + i * 40, 790]], { color: '#5FB04A', lw: 6, seed: 142 + i });
      C.pill(ctx, t, ev.humanos, 'a vos no te hace nada', CX, 680, '#7AD88A');
      BIG(ctx, t, ev.asco, 'SOLO ASCO', CX, 800, '#5FB04A', 90);
      return ['Tranqui:', 'a vos *no te hace nada*'];
    },
    function cierre(ctx, t, a) {
      mar(ctx, t, '#3A5A98', '#101A38');
      const rat = t < ev.fue;
      for (let i = 0; i < 2; i++) { const x = 260 + i * 220, y = 1150; ctx.save(); ctx.translate(x, y); ctx.scale(0.8 * pop(t, ev.ratones - 0.1, 0.4), 0.8 * pop(t, ev.ratones - 0.1, 0.4));
        G.ellipse(ctx, 0, 0, 90, 60, { fill: '#9A9AAA', lw: 6, seed: 150 + i }); G.ellipse(ctx, -70, -50, 30, 30, { fill: '#C8C8D4', lw: 5, seed: 152 + i }); G.ellipse(ctx, -95, 0, 8, 8, { fill: '#111', lw: 0, seed: 154 + i });
        G.line(ctx, [[90, 10], [150, 30 + Math.sin(t * 5 + i) * 20]], { lw: 5, seed: 156 + i }); ctx.restore();
        if (!rat) { G.line(ctx, [[x - 90, y - 80], [x + 90, y + 80]], { color: '#E8324A', lw: 14, seed: 158 + i }); G.line(ctx, [[x + 90, y - 80], [x - 90, y + 80]], { color: '#E8324A', lw: 14, seed: 160 + i }); } }
      isopodo(ctx, 800, 980 + Math.sin(t * 2) * 15, 0.85 * pop(t, a, 0.4), t, { mood: 'smug' });
      if (t > ev.fue) G.rays(ctx, 800, 980, { n: 12, r0: 170, r1: 400, color: '#FFD22E', lw: 8, alpha: 0.4, spin: t });
      BIG(ctx, t, ev.fue, 'FUE ESTE', 800, 700, '#FFD22E', 100);
      return ['No fueron los ratones:', 'fue *este forro*'];
    },
  ]);
})();
