// El tiburón toro: canibalismo entre hermanos adentro de la madre. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    comen: cue(0, 'comen'), hermanos: cue(0, 'hermanos'), nacer: cue(0, 'nacer'),
    uteros: cue(1, 'úteros'), embriones: cue(1, 'embriones'),
    primero: cue(2, 'primero'), dientes: cue(2, 'dientes'), comer: cue(2, 'comer'), uno: cue(2, 'uno'),
    liquido: cue(3, 'liquidó'), huevos: cue(3, 'huevos'), gordo: cue(3, 'gordo'),
    dos: cue(4, 'dos'), asesinos: cue(4, 'asesinos'),
    metro: cue(5, 'metro'), cazar: cue(5, 'cazar'),
    traga: cue(6, 'traga'), aire: cue(6, 'aire'), flotar: cue(6, 'flotar'),
    hermano: cue(7, 'hermano'), control: cue(7, 'control'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  function mar(ctx, t, top = '#2A8CC0', bot = '#05244A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 14; i++) { const p = ((t * (0.08 + (i % 3) * 0.03) + i * 0.17) % 1 + 1) % 1;
      G.ellipse(ctx, (i * 211) % 1080 + Math.sin(t * 2 + i) * 14, 1450 - p * 1000, 7 + (i % 3) * 4, 7 + (i % 3) * 4, { fill: 'rgba(230,250,255,0.35)', lw: 3, seed: 30 + i }); }
  }
  // tiburón de costado mirando a la izquierda. o: { teeth, mood, belly (globo de aire), bite }
  function tiburon(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s); ctx.rotate(Math.sin(t * 2) * 0.04);
    ctx.save(); ctx.translate(220, 0); ctx.rotate(Math.sin(t * 6) * 0.2); G.poly(ctx, [[0, 0], [130, -130], [100, 0], [110, 90]], { fill: '#7A8A9A', lw: 7, seed: 10 }); ctx.restore();
    G.poly(ctx, [[-20, -90], [40, -210], [90, -85]], { fill: '#7A8A9A', lw: 7, seed: 11 });
    G.poly(ctx, [[-260, 0], [-150, -95], [100, -100], [240, -20], [240, 20], [100, 90], [-150, 85]], { fill: '#8A9AAA', lw: 8, seed: 12 });
    G.poly(ctx, [[-240, 20], [-120, 80], [100, 85], [200, 20]], { fill: '#E8ECF0', lw: 0, seed: 13 });
    // manchas (el toro tiene)
    for (let i = 0; i < 6; i++) G.ellipse(ctx, -60 + i * 45, -50 + (i % 2) * 30, 10, 8, { fill: '#B8805A', lw: 0, seed: 14 + i });
    G.ellipse(ctx, -170, -40, 16, 16, { fill: '#111', lw: 0, seed: 20 }); G.ellipse(ctx, -174, -44, 5, 5, { fill: '#fff', lw: 0, seed: 21 });
    if (o.mood === 'angry') G.line(ctx, [[-200, -70], [-150, -60]], { lw: 6, seed: 22 });
    const bite = o.bite ? Math.abs(Math.sin(t * 10)) : 0;
    G.poly(ctx, [[-250, 10], [-150, 30 + bite * 40], [-90, 25]], { fill: '#5A1A2A', lw: 5, seed: 23 });
    if (o.teeth !== false) for (let i = 0; i < 6; i++) G.poly(ctx, [[-235 + i * 22, 12 + i * 2], [-226 + i * 22, 34 + i * 2 + bite * 10], [-217 + i * 22, 14 + i * 2]], { fill: '#fff', lw: 2, seed: 24 + i });
    for (let i = 0; i < 4; i++) G.line(ctx, [[-110 + i * 18, -30], [-100 + i * 18, 30]], { color: '#5A6A7A', lw: 4, seed: 30 + i });
    if (o.belly) G.ellipse(ctx, 0, 40, 120 * o.belly, 70 * o.belly, { fill: 'rgba(220,245,255,0.55)', lw: 4, seed: 35 });
    ctx.restore();
  }
  function embrion(ctx, x, y, s, t, seed, dead) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x + Math.sin(t * 3 + seed) * 6, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2 + seed) * 0.3);
    G.ellipse(ctx, 0, 0, 40, 22, { fill: '#C8D4E0', lw: 4, seed });
    G.poly(ctx, [[30, 0], [55, -18], [50, 0], [55, 16]], { fill: '#C8D4E0', lw: 3, seed: seed + 1 });
    if (dead) { G.line(ctx, [[-30, -10], [-18, 2]], { lw: 3, seed: seed + 2 }); G.line(ctx, [[-30, 2], [-18, -10]], { lw: 3, seed: seed + 3 }); }
    else G.ellipse(ctx, -24, -4, 5, 5, { fill: '#111', lw: 0, seed: seed + 2 });
    ctx.restore();
  }
  // las dos bolsas (úteros) vistas como un corte dentro de la madre
  function madre(ctx, t, alpha = 1) {
    ctx.save(); ctx.globalAlpha = alpha;
    G.ellipse(ctx, CX, 1010, 470, 290, { fill: 'rgba(138,154,170,0.55)', lw: 8, seed: 40 });
    G.ellipse(ctx, 330, 1010, 180, 170, { fill: 'rgba(255,170,190,0.85)', lw: 6, seed: 41 });
    G.ellipse(ctx, 750, 1010, 180, 170, { fill: 'rgba(255,170,190,0.85)', lw: 6, seed: 42 });
    ctx.restore();
  }
  const pos = [[-80, -70], [40, -90], [90, 10], [-40, 40], [60, 90], [-100, 100], [0, -10]];
  C.film([
    function hook(ctx, t, a) {
      mar(ctx, t);
      const [sx, sy] = shake(t, ev.comen, 26);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.comen - 0.1) G.rays(ctx, CX, 1000, { n: 16, r0: 300, r1: 1200, color: '#FF6A6A', lw: 10, alpha: 0.22, spin: t * 0.4 });
      tiburon(ctx, CX + 40 + Math.sin(t * 1.1) * 40, 1000, 1.45, t, { mood: 'angry', bite: true });
      ctx.restore();
      for (let i = 0; i < 3; i++) if (t > ev.hermanos + i * 0.12) embrion(ctx, 160 + i * 70, 1220 - i * 30, 0.9, t, 50 + i * 4, true);
      BIG(ctx, t, ev.hermanos, 'A LOS HERMANOS', CX, 680, '#E8324A', 90);
      return ['Antes de nacer', 'Estos hijos de p#ta *se comen*'];
    },
    function uteros(ctx, t, a) {
      mar(ctx, t, '#3A7CB0', '#0A2448');
      madre(ctx, t, pop(t, a, 0.4));
      for (let k = 0; k < 2; k++) for (let i = 0; i < pos.length; i++) { const t0 = ev.embriones + i * 0.1 + k * 0.05;
        embrion(ctx, (k ? 750 : 330) + pos[i][0], 1010 + pos[i][1], 0.8 * pop(t, t0, 0.3), t, 60 + k * 40 + i * 4, false); }
      C.pill(ctx, t, ev.uteros, 'dos úteros', CX, 660, '#FF8AB0');
      return ['Dos úteros llenos', 'de *embriones*'];
    },
    function come(ctx, t, a) {
      mar(ctx, t, '#3A6CA8', '#0A1A40');
      madre(ctx, t);
      const eaten = t < ev.uno ? 0 : Math.min(6, Math.floor((t - ev.uno) * 3.5));
      for (let k = 0; k < 2; k++) {
        for (let i = 1; i < pos.length; i++) if (i > eaten) embrion(ctx, (k ? 750 : 330) + pos[i][0], 1010 + pos[i][1], 0.8, t, 60 + k * 40 + i * 4, false);
        const big = t > ev.dientes ? 1.3 : 0.8;
        const tgt = pos[Math.min(pos.length - 1, eaten + 1)];
        const p = (t * 2) % 1;
        ctx.save(); ctx.translate((k ? 750 : 330) + lerp(pos[0][0], tgt[0], p * 0.5), 1010 + lerp(pos[0][1], tgt[1], p * 0.5)); ctx.scale(big * 0.32, big * 0.32);
        tiburon(ctx, 0, 0, 1, t, { mood: 'angry', bite: t > ev.comer, teeth: t > ev.dientes }); ctx.restore();
      }
      BIG(ctx, t, ev.comer, 'ÑAM', CX, 680, '#E8324A', 120);
      return ['El primero con dientes', '*se come al resto*'];
    },
    function huevos(ctx, t, a) {
      mar(ctx, t, '#3A6CA8', '#0A1A40');
      madre(ctx, t);
      for (let k = 0; k < 2; k++) {
        const cx = k ? 750 : 330, g = 0.4 + 0.12 * out(t, ev.huevos, 2);
        for (let i = 0; i < 5; i++) { const p = ((t * 0.6 + i / 5 + k * 0.3) % 1); G.ellipse(ctx, cx + lerp(-150, -20, p), 1010 + Math.sin(i * 2) * 60, 16 * (1 - p * 0.7), 16 * (1 - p * 0.7), { fill: '#FFD27A', lw: 3, seed: 70 + i + k * 5 }); }
        ctx.save(); ctx.translate(cx + 20, 1010); ctx.scale(g, g); tiburon(ctx, 0, 0, 1, t, { mood: 'angry', bite: true }); ctx.restore();
      }
      C.pill(ctx, t, ev.huevos, 'después: huevos', CX, 660, '#FFD27A');
      BIG(ctx, t, ev.gordo, 'GORDO', CX, 1300, '#FFD22E', 90);
      return ['Y sigue morfando', 'los *huevos* que le manda'];
    },
    function dos(ctx, t, a) {
      mar(ctx, t);
      madre(ctx, t, 1 - out(t, ev.asesinos, 0.6) * 0.6);
      for (let k = 0; k < 2; k++) { ctx.save(); ctx.translate(k ? 750 : 330, 1010); ctx.scale(0.5, 0.5); tiburon(ctx, 0, 0, 1, t + k, { mood: 'angry', flip: k === 1 }); ctx.restore(); }
      if (t > ev.dos) C.text(ctx, '2', CX, 1010, { size: 160 * pop(t, ev.dos, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 14, libre: false });
      C.pill(ctx, t, ev.asesinos, 'los más asesinos', CX, 680, '#E8324A');
      return ['De un montón', 'nacen *solo dos*'];
    },
    function metro(ctx, t, a) {
      mar(ctx, t);
      tiburon(ctx, lerp(1200, CX + 60, out(t, a, 0.8)), 950, 0.75, t, { mood: 'angry' });
      // cinta métrica
      const m = out(t, ev.metro - 0.3, 0.8);
      G.rrect(ctx, 200, 1180, 680 * m, 60, 8, { fill: '#FFD22E', lw: 6, seed: 90 });
      for (let i = 0; i < 10; i++) if (i / 10 < m) G.line(ctx, [[200 + i * 68, 1180], [200 + i * 68, 1210]], { lw: 4, seed: 91 + i });
      if (t > ev.metro) C.text(ctx, '1 METRO', CX, 1300, { size: 70 * pop(t, ev.metro, 0.3), color: '#FFD22E', stroke: '#0b1030', strokeW: 10 });
      C.pill(ctx, t, ev.cazar, 'nace listo para cazar', CX, 680, '#E8324A');
      return ['Nace de casi', 'un *metro*'];
    },
    function aire(ctx, t, a) {
      C.bg(ctx, '#9AD8F0', '#1E5A90');
      G.poly(ctx, [[-60, 700], [1140, 700], [1140, 2000], [-60, 2000]], { fill: 'rgba(30,108,160,0.85)', lw: 6, seed: 100 });
      const up = t < ev.aire + 0.4, b = out(t, ev.aire, 0.8);
      tiburon(ctx, CX, up ? lerp(1100, 760, out(t, ev.traga - 0.4, 0.6)) : lerp(760, 1050, out(t, ev.aire + 0.4, 0.8)), 1.0 * pop(t, a, 0.4), t, { belly: b, mood: t > ev.flotar ? undefined : 'angry' });
      if (t > ev.traga && t < ev.aire + 0.6) for (let i = 0; i < 6; i++) { const p = ((t * 2 + i / 6) % 1); G.ellipse(ctx, CX - 230 + Math.sin(i) * 30, 690 + p * 80, 12, 12, { fill: 'rgba(255,255,255,0.7)', lw: 3, seed: 101 + i }); }
      if (t > ev.flotar) for (let i = 0; i < 3; i++) C.text(ctx, 'z', 760 + i * 40, 900 - i * 50 - ((t * 30) % 20), { size: 60 + i * 10, color: '#fff', shadow: false });
      C.pill(ctx, t, ev.flotar, 'flota quieto, el vago', CX, 1290, '#5FB8FF');
      return ['Traga aire', 'para *flotar quieto*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F4D0A0');
      G.rrect(ctx, 100, 1150, 880, 110, 30, { fill: '#7A4A8A', lw: 7, seed: 110 });
      const tug = Math.sin(t * 6) * 30;
      C.person(ctx, 290 + tug * 0.3, 1300, 0.85 * pop(t, a, 0.4), { eyes: 'focus', mouth: 'open', brows: 'worried', style: { shirt: '#19B8B2' } });
      C.person(ctx, 790 + tug * 0.3, 1300, 0.85 * pop(t, a + 0.1, 0.4), { eyes: 'focus', mouth: 'open', brows: 'worried', style: { shirt: '#E8A23A' } });
      ctx.save(); ctx.translate(540 + tug, 1000); ctx.rotate(Math.sin(t * 6) * 0.1); G.rrect(ctx, -110, -40, 220, 80, 20, { fill: '#2A2A34', lw: 6, seed: 111 });
      for (let i = 0; i < 4; i++) G.ellipse(ctx, -70 + i * 46, 0, 14, 14, { fill: ['#E8324A', '#4CC05A', '#FFD22E', '#5FB8FF'][i], lw: 0, seed: 112 + i }); ctx.restore();
      ctx.save(); ctx.translate(CX, 700); ctx.scale(0.35, 0.35); tiburon(ctx, 0, 0, 1, t, { mood: 'angry', bite: true }); ctx.restore();
      BIG(ctx, t, ev.control, 'AMATEUR', CX, 860, '#FFD22E', 90);
      return ['Y vos te peleabas', 'por el *control remoto*'];
    },
  ]);
})();
