// La banana (versión random). Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    baya: cue(0, 'baya'), frutilla: cue(0, 'frutilla'), mintio: cue(0, 'mintió'),
    tio: cue(1, 'tío'), vela: cue(1, 'vela'), queso: cue(1, 'queso'), nada: cue(1, 'nada'),
    radiactiva: cue(2, 'radiactiva'), potasio: cue(2, 'potasio'), millones: cue(2, 'millones'),
    arbol: cue(3, 'árbol'), hierba: cue(3, 'hierba'), vacas: cue(3, 'vacas'), martes: cue(3, 'martes'),
    clones: cue(4, 'clones'), cavendish: cue(4, 'cavendish'), misma: cue(4, 'misma'),
    pato: cue(5, 'pato'), segui: cue(5, 'seguí'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const kitchen = (ctx, a = '#FFF0B8', b = '#FFF8E0') => { C.bg(ctx, a, b); G.poly(ctx, [[-60, 1260], [1140, 1250], [1140, 1360], [-60, 1360]], { fill: '#C89A6A', lw: 6, seed: 600 }); };
  function banana(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    G.poly(ctx, [[-160, -40], [-80, 40], [40, 60], [150, 20], [190, -40], [170, -50], [120, -10], [20, 10], [-80, -10], [-150, -60]], { fill: o.glow ? '#D8FF6A' : '#FFD84A', lw: 7, seed: 610 });
    G.line(ctx, [[-150, -50], [-175, -70]], { color: '#6A4A20', lw: 10, seed: 611 });
    G.ellipse(ctx, 190, -44, 10, 8, { fill: '#4A3A20', lw: 0, seed: 612 });
    G.ellipse(ctx, -10, 0, 9, 11, { fill: '#111', lw: 0, seed: 613 }); G.ellipse(ctx, 40, 4, 9, 11, { fill: '#111', lw: 0, seed: 614 });
    G.line(ctx, o.sad ? [[-4, 36], [16, 28], [36, 36]] : [[-4, 26], [16, 36], [36, 28]], { lw: 5, seed: 615 });
    ctx.restore();
  }
  function strawberry(ctx, x, y, s) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.poly(ctx, [[-90, -40], [90, -40], [60, 60], [0, 120], [-60, 60]], { fill: '#E8324A', lw: 7, seed: 620 });
    G.poly(ctx, [[-70, -40], [-30, -80], [0, -50], [30, -80], [70, -40]], { fill: '#3FA03A', lw: 5, seed: 621 });
    for (let i = 0; i < 8; i++) G.ellipse(ctx, -50 + (i * 31) % 100, -10 + (i * 23) % 80, 4, 6, { fill: '#FFE07A', lw: 0, seed: 622 });
    G.line(ctx, [[-30, 0], [-10, 8]], { lw: 5, seed: 623 }); G.line(ctx, [[30, 0], [10, 8]], { lw: 5, seed: 624 });
    G.line(ctx, [[-20, 40], [0, 30], [20, 40]], { lw: 5, seed: 625 });
    ctx.restore();
  }
  function cow(ctx, x, y, s, t) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 150, 90, { fill: '#fff', lw: 7, seed: 630 });
    G.ellipse(ctx, -50, -20, 40, 30, { fill: '#222', lw: 0, seed: 631 }); G.ellipse(ctx, 60, 20, 34, 24, { fill: '#222', lw: 0, seed: 632 });
    for (const lx of [-90, -40, 50, 100]) G.limb(ctx, [[lx, 60], [lx, 140]], { color: '#fff', lw: 30, ink: '#111', outline: 5, seed: 633 + lx });
    G.ellipse(ctx, 170, -50, 70, 56, { fill: '#fff', lw: 6, seed: 640 }); G.ellipse(ctx, 210, -30, 40, 28, { fill: '#FFB4C8', lw: 5, seed: 641 });
    G.ellipse(ctx, 160, -70, 8, 10, { fill: '#111', lw: 0, seed: 642 });
    C.text(ctx, '?', 230, -140 + Math.sin(t * 4) * 8, { size: 80, color: '#fff', stroke: '#0b1030', strokeW: 10 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      kitchen(ctx);
      banana(ctx, 330, 1050, 1.3 * pop(t, a, 0.5), t);
      if (t > ev.baya) C.pill(ctx, t, ev.baya, 'baya', 330, 880, '#3FE07A');
      strawberry(ctx, 790, 1060, 1.4 * pop(t, ev.frutilla - 0.2, 0.4));
      if (t > ev.frutilla + 0.3) C.pill(ctx, t, ev.frutilla + 0.3, 'no es baya', 790, 880, '#E8324A');
      BIG(ctx, t, ev.mintio, 'TE MINTIÓ', CX, 720, '#fff', 100);
      return ['La banana', 'es una *baya*'];
    },
    function tio(ctx, t, a) {
      C.bg(ctx, '#B47AE8', '#6A3AB0');
      if (t > ev.tio - 0.1) G.rays(ctx, CX, 1000, { n: 22, r0: 200, r1: 1300, color: '#fff', lw: 10, alpha: 0.15, spin: t * 1.2 });
      C.person(ctx, 360, 1320, 1.25 * pop(t, ev.tio - 0.2, 0.5), { pose: 'stand', eyes: 'wide', mouth: 'o', style: { shirt: '#E8A23A', hairStyle: 'bald' } });
      if (t > ev.vela - 0.2) { ctx.save(); ctx.translate(780, 1050); const s = pop(t, ev.vela - 0.2, 0.4); ctx.scale(s, s);
        G.rrect(ctx, -30, -100, 60, 200, 10, { fill: '#FFF4E0', lw: 6, seed: 650 }); G.line(ctx, [[0, -100], [0, -125]], { lw: 5, seed: 651 });
        ctx.save(); ctx.globalAlpha = 0.9; G.ellipse(ctx, 0, -150 + Math.sin(t * 14) * 3, 16, 28, { fill: '#FFB43A', lw: 0, seed: 652 }); ctx.restore(); ctx.restore(); }
      C.pill(ctx, t, ev.queso, '¿queso?', 780, 860, '#FFD22E');
      BIG(ctx, t, ev.nada, 'NADA QUE VER', CX, 700, '#fff', 90);
      return ['Mi tío Carlos', 'se comió una *vela*'];
    },
    function radio(ctx, t, a) {
      C.bg(ctx, '#2A3A1A', '#0A1406');
      const g = t > ev.radiactiva - 0.2;
      if (g) C.glow(ctx, CX, 1000, 380, '200,255,90', 0.45 + 0.1 * Math.sin(t * 8));
      banana(ctx, CX, 1020, 1.6, t, { glow: g });
      if (t > ev.potasio - 0.2) { ctx.save(); ctx.translate(820, 760); const s = pop(t, ev.potasio - 0.2, 0.4); ctx.scale(s, s); G.rrect(ctx, -70, -70, 140, 140, 12, { fill: '#fff', lw: 6, seed: 660 }); C.text(ctx, 'K', 0, 30, { size: 90, color: '#1A1A1A', shadow: false }); ctx.restore(); }
      C.count(ctx, t, ev.millones - 0.3, 10000000, CX, 1270, { size: 80, color: '#D8FF6A' });
      C.pill(ctx, t, ev.millones + 0.6, 'de golpe, salame', CX, 1190, '#D8FF6A');
      return ['La banana es', 'un poquito *radiactiva*'];
    },
    function arbol(ctx, t, a) {
      const cowOn = t > ev.vacas - 0.2;
      C.bg(ctx, cowOn ? '#FF8AB4' : '#BFE6FF', cowOn ? '#FFD0E0' : '#E8F8D8');
      G.poly(ctx, [[-60, 1240], [1140, 1220], [1140, 1360], [-60, 1360]], { fill: '#7CC65A', lw: 6, seed: 670 });
      if (!cowOn) {
        ctx.save(); ctx.translate(CX, 1240); const s = pop(t, a, 0.5); ctx.scale(s, s);
        G.rrect(ctx, -40, -420, 80, 420, 20, { fill: '#7AA84A', lw: 7, seed: 671 });
        for (let i = 0; i < 5; i++) { ctx.save(); ctx.translate(0, -420); ctx.rotate(-1.4 + i * 0.7 + Math.sin(t * 2 + i) * 0.05); G.ellipse(ctx, 0, -160, 60, 170, { fill: '#4FB03A', lw: 6, seed: 672 + i }); ctx.restore(); }
        ctx.restore();
        if (t > ev.arbol) { ctx.save(); ctx.strokeStyle = '#E8324A'; ctx.lineWidth = 14; const k = out(t, ev.arbol, 0.3); ctx.beginPath(); ctx.moveTo(260, 620); ctx.lineTo(260 + 140 * k, 620 + 140 * k); ctx.moveTo(400, 620); ctx.lineTo(400 - 140 * k, 620 + 140 * k); ctx.stroke(); ctx.restore(); C.text(ctx, 'ÁRBOL', 330, 860, { size: 60, color: '#fff', stroke: '#0b1030', strokeW: 10 }); }
        C.pill(ctx, t, ev.hierba, 'hierba gigante', 780, 700, '#3FE07A');
      } else {
        cow(ctx, 480, 1080, 1.4 * pop(t, ev.vacas - 0.2, 0.4), t);
        BIG(ctx, t, ev.martes, '¿ES MARTES?', CX, 720, '#fff', 100);
      }
      return cowOn ? ['Las vacas', 'no saben que es *martes*'] : ['No es un árbol', 'es una *hierba*'];
    },
    function clones(ctx, t, a) {
      kitchen(ctx, '#FFF4C8', '#FFFBEA');
      const n = t > ev.clones - 0.2 ? Math.min(9, 1 + Math.floor((t - ev.clones + 0.2) * 8)) : 1;
      for (let i = 0; i < n; i++) banana(ctx, 230 + (i % 3) * 310, 650 + Math.floor(i / 3) * 170, 0.62, t + i * 0.01, { rot: 0 });
      C.pill(ctx, t, ev.cavendish, 'cavendish', CX, 1270, '#FFD22E');
      BIG(ctx, t, ev.misma, 'TODAS IGUALES', CX, 1180, '#fff', 84);
      return ['Casi todas son', '*clones*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#3A2A6A', '#120A2A');
      if (t > ev.pato - 0.1) { // pato que aparece y se tacha
        ctx.save(); ctx.translate(CX, 1020); const s = pop(t, ev.pato - 0.1, 0.4); ctx.scale(s, s);
        G.ellipse(ctx, 0, 40, 140, 90, { fill: '#FFE04A', lw: 7, seed: 680 }); G.ellipse(ctx, 110, -60, 70, 64, { fill: '#FFE04A', lw: 6, seed: 681 });
        G.poly(ctx, [[160, -60], [230, -40], [160, -30]], { fill: '#FF9A2A', lw: 5, seed: 682 }); G.ellipse(ctx, 120, -80, 9, 9, { fill: '#111', lw: 0, seed: 683 });
        ctx.restore();
        if (t > ev.pato + 0.5) { ctx.save(); ctx.strokeStyle = '#E8324A'; ctx.lineWidth = 18; const k = out(t, ev.pato + 0.5, 0.3); ctx.beginPath(); ctx.moveTo(300, 820); ctx.lineTo(300 + 480 * k, 820 + 400 * k); ctx.moveTo(780, 820); ctx.lineTo(780 - 480 * k, 820 + 400 * k); ctx.stroke(); ctx.restore(); }
      } else banana(ctx, CX, 1020, 1.4 * pop(t, a, 0.5), t);
      C.pill(ctx, t, ev.pato + 0.5, 'nunca existió', CX, 1290, '#FF9AB4');
      BIG(ctx, t, ev.segui, 'SEGUÍ', CX, 720, '#FFD22E', 110);
      return ['Y eso es todo', '*seguí*'];
    },
  ]);
})();
