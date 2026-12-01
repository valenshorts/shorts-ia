// Los perros (pedido de Uma, versión puteada). Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    uma: cue(0, 'uma'), perros: cue(0, 'perros'), giles: cue(0, 'giles'),
    nariz: cue(1, 'nariz'), huella: cue(1, 'huella'), iguales: cue(1, 'iguales'),
    miles: cue(2, 'miles'), ayer: cue(2, 'ayer'), escondiste: cue(2, 'escondiste'),
    mito: cue(3, 'mito'), azules: cue(3, 'azules'), lunes: cue(3, 'lunes'),
    sesenta: cue(4, 'sesenta'), palabras: cue(4, 'palabras'), otario: cue(4, 'otario'),
    norte: cue(5, 'norte'), brujula: cue(5, 'brújula'), shopping: cue(5, 'shopping'),
    inteligente: cue(6, 'inteligente'), menos: cue(6, 'menos'), nada: cue(6, 'nada'),
  };
  const FUR = '#C8884A', FURD = '#8A5A2A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  function room(ctx, top = '#FFE2B8', bot = '#FFF2DC') { C.bg(ctx, top, bot); G.poly(ctx, [[-60, 1250], [1140, 1240], [1140, 1360], [-60, 1360]], { fill: '#B98A5A', lw: 6, seed: 400 }); }
  // perro sentado mirando a la derecha. o: { tilt, tongue, sniff, gray, smug }
  function dog(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const f = o.gray ? '#9A9A9A' : FUR, fd = o.gray ? '#6A6A6A' : FURD;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const wag = Math.sin(t * 12) * 0.5;
    ctx.save(); ctx.translate(-120, -40); ctx.rotate(-0.8 + wag); G.limb(ctx, [[0, 0], [-40, -70], [-30, -130]], { color: f, lw: 28, ink: '#111', outline: 5, seed: 410 }); ctx.restore();
    G.ellipse(ctx, -40, -80, 130, 110, { fill: f, lw: 7, seed: 411 });
    G.limb(ctx, [[30, -40], [40, 0]], { color: f, lw: 44, ink: '#111', outline: 5, seed: 412 });
    G.limb(ctx, [[-90, -10], [-70, 0]], { color: f, lw: 50, ink: '#111', outline: 5, seed: 413 });
    ctx.save(); ctx.translate(50, -200); ctx.rotate(o.tilt || 0);
    G.ellipse(ctx, 0, 0, 90, 80, { fill: f, lw: 7, seed: 414 });
    G.ellipse(ctx, 80, 20, 60, 42, { fill: f, lw: 6, seed: 415 });
    const sn = o.sniff ? Math.sin(t * 20) * 3 : 0;
    G.ellipse(ctx, 132 + sn, 8, 20, 16, { fill: '#222', lw: 3, seed: 416 });
    G.poly(ctx, [[-50, -50], [-90, 40], [-30, 20]], { fill: fd, lw: 6, seed: 417 });
    G.ellipse(ctx, 40, -16, 11, o.smug ? 7 : 12, { fill: '#111', lw: 0, seed: 418 });
    if (o.smug) G.line(ctx, [[22, -36], [60, -30]], { lw: 5, seed: 419 });
    if (o.tongue) G.ellipse(ctx, 100, 64, 18, 26, { fill: '#FF7A9A', lw: 4, seed: 420 });
    G.line(ctx, [[90, 50], [130, 46]], { lw: 5, seed: 421 });
    ctx.restore();
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      room(ctx);
      if (t > ev.perros - 0.1) G.rays(ctx, CX, 1000, { n: 18, r0: 280, r1: 1200, color: '#FFD22E', lw: 10, alpha: 0.2, spin: t * 0.3 });
      dog(ctx, CX - 40, 1250, 1.5 * pop(t, ev.perros - 0.3, 0.5), t, { tongue: true });
      C.pill(ctx, t, ev.uma, 'pedido de uma', CX, 650, '#FF9AB4');
      BIG(ctx, t, ev.giles, 'ATENCIÓN', CX, 790, '#fff', 100);
      return ['Uma pidió', 'un video de *perros*'];
    },
    function nariz(ctx, t, a) {
      room(ctx, '#FFE8D0', '#FFF6EA');
      ctx.save(); ctx.translate(CX, 990); const s = pop(t, ev.nariz - 0.3, 0.5); ctx.scale(s, s);
      G.ellipse(ctx, 0, 0, 280, 200, { fill: '#2A2A2A', lw: 8, seed: 430 });
      G.ellipse(ctx, -110, 10, 60, 46, { fill: '#111', lw: 5, seed: 431 }); G.ellipse(ctx, 110, 10, 60, 46, { fill: '#111', lw: 5, seed: 432 });
      if (t > ev.huella - 0.2) { ctx.globalAlpha = out(t, ev.huella - 0.2, 0.6); for (let i = 0; i < 7; i++) { ctx.strokeStyle = '#7A7A7A'; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(0, -60, 40 + i * 26, 22 + i * 16, 0, Math.PI * 1.05, Math.PI * 1.95); ctx.stroke(); } }
      ctx.restore();
      C.pill(ctx, t, ev.huella, 'como una huella digital', CX, 680, '#FFD22E');
      BIG(ctx, t, ev.iguales, 'ÚNICA', CX, 1290, '#fff', 90);
      return ['La nariz', 'es *única*'];
    },
    function olfato(ctx, t, a) {
      room(ctx);
      dog(ctx, 330, 1250, 1.15, t, { sniff: true });
      for (let i = 0; i < 6; i++) { const p = ((t - a) * 0.6 + i / 6) % 1; ctx.save(); ctx.globalAlpha = 0.6 * (1 - p); ctx.strokeStyle = '#7FC85A'; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(900 - p * 360, 980 - Math.sin(p * 9 + i) * 30); ctx.quadraticCurveTo(820 - p * 360, 940, 760 - p * 360, 990); ctx.stroke(); ctx.restore(); }
      C.count(ctx, t, ev.miles - 0.4, 10000, 720, 700, { pre: '+', suf: 'x', size: 96 });
      if (t > ev.ayer - 0.2) { ctx.save(); ctx.translate(820, 1120); const s = pop(t, ev.ayer - 0.2, 0.4); ctx.scale(s, s);
        G.ellipse(ctx, 0, 0, 90, 60, { fill: '#F2C25A', lw: 6, seed: 440 }); G.ellipse(ctx, -30, -10, 14, 10, { fill: '#C8402A', lw: 0, seed: 441 }); G.ellipse(ctx, 25, 12, 14, 10, { fill: '#C8402A', lw: 0, seed: 442 }); ctx.restore(); }
      C.pill(ctx, t, ev.escondiste, 'y dónde la escondiste', 720, 810, '#7FC85A');
      return ['Huele miles de veces', 'mejor que *vos*'];
    },
    function colores(ctx, t, a) {
      const k = out(t, ev.azules - 0.2, 0.8);
      room(ctx, k > 0.5 ? '#9AB4FF' : '#BFBFBF', k > 0.5 ? '#FFF0A0' : '#E8E8E8');
      dog(ctx, 330, 1250, 1.15, t, { gray: k < 0.5, tilt: Math.sin(t * 2) * 0.15 });
      if (t > ev.mito - 0.2) { ctx.save(); ctx.translate(780, 760); ctx.rotate(-0.18); const s = pop(t, ev.mito - 0.2, 0.3); ctx.scale(s, s); ctx.strokeStyle = '#E8324A'; ctx.lineWidth = 12; ctx.beginPath(); ctx.roundRect(-160, -60, 320, 120, 18); ctx.stroke(); C.text(ctx, 'MITO', 0, 30, { size: 84, color: '#E8324A', shadow: false }); ctx.restore(); }
      if (t > ev.azules - 0.2) { G.ellipse(ctx, 700, 1000, 70 * k, 70 * k, { fill: '#3A6AE8', lw: 5, seed: 450 }); G.ellipse(ctx, 870, 1000, 70 * k, 70 * k, { fill: '#F2D22A', lw: 5, seed: 451 }); }
      C.pill(ctx, t, ev.lunes, 'vos: todo gris (es lunes)', 640, 1200, '#BFBFBF');
      return ['No ve en', '*blanco y negro*'];
    },
    function palabras(ctx, t, a) {
      room(ctx);
      dog(ctx, 330, 1250, 1.15, t, { tilt: 0.25 + Math.sin(t * 3) * 0.08 });
      const W = ['SENTADO', 'PASEO', 'COMIDA', 'NO', 'PELOTA', 'MIMOS'];
      W.forEach((w, i) => { const t0 = ev.palabras + i * 0.15; if (t < t0) return; const x = 650 + (i % 2) * 230, y = 880 + Math.floor(i / 2) * 110; C.pill(ctx, t, t0, w, x, y, '#FFD22E'); });
      C.count(ctx, t, ev.sesenta - 0.6, 165, 760, 720, { suf: ' PALABRAS', size: 80 });
      BIG(ctx, t, ev.otario, 'MÁS QUE VOS', CX, 1300, '#fff', 70);
      return ['Entiende unas', '*165 palabras*'];
    },
    function caca(ctx, t, a) {
      room(ctx, '#BFE6C0', '#F4F0D8');
      G.poly(ctx, [[-60, 1250], [1140, 1240], [1140, 1360], [-60, 1360]], { fill: '#7CC65A', lw: 6, seed: 460 });
      dog(ctx, 360, 1250, 1.1, t, { smug: true });
      ctx.save(); ctx.translate(800, 860); const s = pop(t, ev.norte - 0.3, 0.5); ctx.scale(s, s);
      G.ellipse(ctx, 0, 0, 150, 150, { fill: '#fff', lw: 8, seed: 461 });
      ctx.save(); ctx.rotate(Math.sin(t * 2) * 0.12); G.poly(ctx, [[0, -120], [24, 0], [-24, 0]], { fill: '#E8324A', lw: 4, seed: 462 }); G.poly(ctx, [[0, 120], [24, 0], [-24, 0]], { fill: '#DDD', lw: 4, seed: 463 }); ctx.restore();
      C.text(ctx, 'N', 0, -128, { size: 44, color: '#E8324A', shadow: false }); ctx.restore();
      C.pill(ctx, t, ev.brujula, 'tiene brújula', 800, 1080, '#FFD22E');
      C.pill(ctx, t, ev.shopping, 'vos: perdido en el shopping', CX, 660, '#FF9AB4');
      return ['Para hacer caca', 'mira al *norte*'];
    },
    function cierre(ctx, t, a) {
      room(ctx);
      if (t > ev.nada - 0.1) G.rays(ctx, CX, 1000, { n: 18, r0: 300, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.2, spin: t * 0.4 });
      dog(ctx, CX - 40, 1250, 1.3 * pop(t, a, 0.5), t, { smug: true });
      // anteojos de genio
      if (t > ev.inteligente - 0.2) { const k = pop(t, ev.inteligente - 0.2, 0.4); ctx.save(); ctx.translate(CX - 40, 1250); ctx.scale(1.3, 1.3); ctx.translate(50, -200); ctx.scale(k, k); G.rrect(ctx, 10, -40, 70, 40, 12, { fill: '#111522', lw: 4, seed: 470 }); ctx.restore(); }
      BIG(ctx, t, ev.inteligente, 'MÁS LISTO QUE VOS', CX, 700, '#fff', 74);
      C.pill(ctx, t, ev.nada, 'de nada, uma', CX, 820, '#FF9AB4');
      return ['Tu perro', 'es más *inteligente*'];
    },
  ]);
})();
