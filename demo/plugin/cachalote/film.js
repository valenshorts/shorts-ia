// El cachalote (pedido de Subaru, versión puteada). Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    subaru: cue(0, 'subaru'), morsa: cue(0, 'morsa'), cachalote: cue(0, 'cachalote'),
    cerebro: cue(1, 'cerebro'), kilos: cue(1, 'kilos'), alfajor: cue(1, 'alfajor'),
    metros: cue(2, 'metros'), hora: cue(2, 'hora'), escalera: cue(2, 'escalera'),
    ruidoso: cue(3, 'ruidoso'), avion: cue(3, 'avión'), vieja: cue(3, 'vieja'),
    calamares: cue(4, 'calamares'), ventosas: cue(4, 'ventosas'), guerrero: cue(4, 'guerrero'),
    tenes: cue(5, 'tenés'), compartilo: cue(5, 'compartilo'),
  };
  const SK = '#5A6A86', SD = '#3A4660', BELLY = '#8C9AB4';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  function sea(ctx, t, top = '#1E5A9A', bot = '#06203F') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = 0.06; ctx.fillStyle = '#BFE9FF'; const x = i * 240 + Math.sin(t * 0.4 + i) * 40; ctx.beginPath(); ctx.moveTo(x, 480); ctx.lineTo(x + 80, 480); ctx.lineTo(x + 240, 1500); ctx.lineTo(x + 110, 1500); ctx.fill(); ctx.restore(); }
    for (let i = 0; i < 26; i++) { const x = (i * 131.7) % 1080, y = 1340 - ((i * 97 + t * 60) % 780); ctx.save(); ctx.globalAlpha = 0.35; ctx.strokeStyle = '#DFF4FF'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, 4 + i % 4, 0, 7); ctx.stroke(); ctx.restore(); }
  }
  // cachalote mirando a la derecha: cabezota cuadrada, mandíbula finita
  function whale(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const tw = Math.sin(t * 1.4) * 0.15;
    ctx.save(); ctx.translate(-330, 10); ctx.rotate(tw);
    G.poly(ctx, [[0, 0], [-110, -90], [-150, -70], [-60, 0], [-150, 70], [-110, 90]], { fill: SK, lw: 6, seed: 300 }); ctx.restore();
    G.poly(ctx, [[-340, 0], [-200, -90], [40, -140], [330, -140], [360, -110], [360, 70], [300, 110], [20, 120], [-200, 70]], { fill: SK, lw: 7, seed: 301 });
    G.poly(ctx, [[60, 90], [320, 80], [330, 100], [280, 112], [60, 115]], { fill: BELLY, lw: 4, seed: 302 });
    for (let k = 0; k < 7; k++) G.line(ctx, [[-180 + k * 50, -40 + (k % 2) * 20], [-150 + k * 50, -30 + (k % 2) * 20]], { color: SD, lw: 4, seed: 303 + k });
    G.poly(ctx, [[-60, 0], [-20, -10], [0, 60], [-50, 50]], { fill: SD, lw: 4, seed: 311 });
    if (o.brain) { C.glow(ctx, 200, -60, 140, '255,140,190', 0.5 * o.brain); G.ellipse(ctx, 200, -60, 90 * o.brain, 60 * o.brain, { fill: '#FF9AB4', lw: 5, seed: 312 }); }
    if (o.scars) for (let k = 0; k < 9; k++) { const sx = 130 + (k * 61) % 200, sy = -110 + (k * 37) % 150; ctx.save(); ctx.globalAlpha = Math.min(1, o.scars); ctx.strokeStyle = '#D8E0F0'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(sx, sy, 10 + (k % 3) * 4, 0, 7); ctx.stroke(); ctx.restore(); }
    const m = o.mood || 'smug';
    G.ellipse(ctx, 260, 0, 14, m === 'shock' ? 16 : 11, { fill: '#111', lw: 2, seed: 313 });
    if (m === 'smug' || m === 'angry') G.line(ctx, [[238, -24], [284, m === 'angry' ? -10 : -20]], { lw: 6, seed: 314 });
    G.line(ctx, [[150, 60], [330, 56]], { lw: 5, seed: 315 });
    if (o.mouth) { G.poly(ctx, [[160, 60], [340, 56], [330, 60 + 50 * o.mouth], [170, 66]], { fill: '#2A1020', lw: 5, seed: 316 }); }
    ctx.restore();
  }
  function walrus(ctx, x, y, s) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 120, 90, { fill: '#9A6A4A', lw: 6, seed: 330 }); G.ellipse(ctx, 70, -60, 70, 60, { fill: '#9A6A4A', lw: 6, seed: 331 });
    G.poly(ctx, [[55, -20], [60, 60], [72, -20]], { fill: '#FFF8E8', lw: 4, seed: 332 }); G.poly(ctx, [[88, -20], [96, 60], [106, -20]], { fill: '#FFF8E8', lw: 4, seed: 333 });
    G.ellipse(ctx, 50, -80, 8, 8, { fill: '#111', lw: 0, seed: 334 }); G.ellipse(ctx, 95, -80, 8, 8, { fill: '#111', lw: 0, seed: 335 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      sea(ctx, t);
      const gone = t > ev.cachalote - 0.2;
      if (!gone) { walrus(ctx, CX, 1050, 1.6 * pop(t, ev.morsa - 0.2, 0.4)); if (t > ev.morsa) C.pill(ctx, t, ev.morsa, '¿una morsa?', CX, 760, '#C8A07A'); }
      else { whale(ctx, CX, 1060, 1.25 * pop(t, ev.cachalote - 0.2, 0.5), t, { mood: 'angry' }); BIG(ctx, t, ev.cachalote, 'CACHALOTE', CX, 790, '#fff', 104); }
      C.pill(ctx, t, ev.subaru, 'pedido de subaru', CX, 640, '#FFD22E');
      return ['La morsa gorda', 'que pidió *Subaru*'];
    },
    function cerebro(ctx, t, a) {
      sea(ctx, t);
      whale(ctx, 560, 1110, 1.1, t, { brain: pop(t, ev.cerebro - 0.2, 0.5), mood: 'smug' });
      C.count(ctx, t, ev.kilos - 0.4, 8, 300, 720, { suf: ' KG', size: 110 });
      if (t > ev.alfajor - 0.2) { ctx.save(); ctx.translate(800, 700); const s = pop(t, ev.alfajor - 0.2, 0.4); ctx.scale(s, s);
        G.ellipse(ctx, 0, 14, 80, 30, { fill: '#5A3A22', lw: 5, seed: 340 }); G.ellipse(ctx, 0, 0, 80, 30, { fill: '#F4E8D0', lw: 4, seed: 341 }); G.ellipse(ctx, 0, -10, 80, 30, { fill: '#6A4428', lw: 5, seed: 342 }); ctx.restore();
        C.pill(ctx, t, ev.alfajor, 'tu cerebro', 800, 800, '#FF9AB4'); }
      return ['El cerebro', 'más *grande* del planeta'];
    },
    function buceo(ctx, t, a) {
      const k = out(t, a, 3.2);
      sea(ctx, t, '#1E5A9A', '#020812');
      ctx.save(); ctx.fillStyle = `rgba(0,0,10,${0.55 * k})`; ctx.fillRect(0, 0, 1080, 1920); ctx.restore();
      // regla de profundidad
      G.rrect(ctx, 120, 600, 40, 700, 12, { fill: '#DDE6F4', lw: 5, seed: 350 });
      for (let i = 0; i <= 7; i++) G.line(ctx, [[160, 600 + i * 100], [190, 600 + i * 100]], { lw: 4, color: '#DDE6F4', seed: 351 + i });
      G.ellipse(ctx, 140, 600 + 700 * k, 22, 22, { fill: '#FFD22E', lw: 4, seed: 360 });
      ctx.save(); ctx.translate(640, lerp(860, 1000, k)); ctx.rotate(0.9 * (1 - k * 0.3)); whale(ctx, 0, 0, 0.7, t, { mood: 'smug' }); ctx.restore();
      C.count(ctx, t, ev.metros - 0.4, 2000, 760, 680, { pre: '+', suf: ' M', size: 96 });
      C.pill(ctx, t, ev.hora, 'más de 1 hora sin respirar', 700, 770, '#7FD4FF');
      BIG(ctx, t, ev.escalera, 'VOS: 3 ESCALONES', CX, 1300, '#FF8A8A', 64);
      return ['Baja a más de', '*2.000 metros*'];
    },
    function grito(ctx, t, a) {
      sea(ctx, t);
      const on = t > ev.ruidoso - 0.2;
      whale(ctx, 420, 1100, 1.0, t, { mood: on ? 'shock' : 'smug', mouth: on ? 0.6 + 0.4 * Math.abs(Math.sin(t * 9)) : 0 });
      if (on) for (let i = 0; i < 5; i++) { const p = (Math.max(0, t - ev.ruidoso + 0.2) * 0.9 + i / 5) % 1; ctx.save(); ctx.globalAlpha = 1 - p; ctx.strokeStyle = '#FFD22E'; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(760, 1110, 40 + p * 300, -0.7, 0.7); ctx.stroke(); ctx.restore(); }
      if (t > ev.avion - 0.2) { ctx.save(); ctx.translate(820, 720); const s = pop(t, ev.avion - 0.2, 0.4); ctx.scale(s, s);
        G.rrect(ctx, -110, -22, 220, 44, 22, { fill: '#F4F4F8', lw: 5, seed: 370 }); G.poly(ctx, [[-20, -10], [-70, -80], [-30, -80], [30, -10]], { fill: '#C8D2E0', lw: 4, seed: 371 }); G.poly(ctx, [[-90, -10], [-120, -60], [-100, -60], [-70, -10]], { fill: '#C8D2E0', lw: 4, seed: 372 }); ctx.restore(); }
      C.count(ctx, t, ev.ruidoso, 230, 300, 720, { suf: ' dB', size: 96 });
      C.pill(ctx, t, ev.vieja, 'tu vieja: ¡a comer!', CX, 830, '#FF9AB4');
      return ['El animal', 'más *ruidoso* del mundo'];
    },
    function calamar(ctx, t, a) {
      sea(ctx, t, '#0A2848', '#020812');
      // calamar gigante
      const k = pop(t, ev.calamares - 0.3, 0.5);
      if (k > 0.01) { ctx.save(); ctx.translate(830, 850); ctx.scale(k, k);
        for (let i = 0; i < 6; i++) { const sw = Math.sin(t * 3 + i) * 30; G.limb(ctx, [[-20 + i * 10, 60], [-60 + i * 25 + sw, 200], [-120 + i * 40 + sw * 1.5, 320]], { color: '#D86A5A', lw: 22, ink: '#6A2A20', outline: 4, seed: 380 + i }); }
        G.ellipse(ctx, 0, -40, 90, 140, { fill: '#D86A5A', lw: 6, seed: 390 }); G.ellipse(ctx, -30, 40, 18, 18, { fill: '#fff', lw: 3, seed: 391 }); G.ellipse(ctx, -30, 40, 8, 8, { fill: '#111', lw: 0, seed: 392 }); ctx.restore(); }
      whale(ctx, 380, 1120, 0.95, t, { mood: 'angry', scars: out(t, ev.ventosas - 0.2, 0.6) });
      C.pill(ctx, t, ev.ventosas, 'marcas de ventosas', 380, 790, '#D8E0F0');
      BIG(ctx, t, ev.guerrero, 'GUERRERO', CX, 680, '#FFD22E', 100);
      return ['Se morfa', '*calamares gigantes*'];
    },
    function cierre(ctx, t, a) {
      sea(ctx, t);
      if (t > ev.compartilo - 0.1) G.rays(ctx, CX, 1000, { n: 18, r0: 300, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.2, spin: t * 0.4 });
      whale(ctx, 420, 1110, 0.9 * pop(t, a, 0.5), t, { mood: 'smug' });
      ctx.save(); ctx.translate(840, 1050); const s = pop(t, ev.compartilo - 0.2, 0.4); ctx.scale(s, s);
      G.rrect(ctx, -80, -150, 160, 300, 24, { fill: '#222', lw: 6, seed: 395 }); G.rrect(ctx, -66, -132, 132, 264, 14, { fill: '#5FB8FF', lw: 0, seed: 396 });
      G.poly(ctx, [[-36, 20], [44, -26], [18, 54]], { fill: '#fff', lw: 0, seed: 397 }); ctx.restore();
      C.pill(ctx, t, ev.tenes, 'para subaru', CX, 640, '#FFD22E');
      BIG(ctx, t, ev.compartilo, 'COMPARTILO', CX, 780, '#fff', 100);
      return ['Ahí tenés, Subaru', 'tu *morsa gorda*'];
    },
  ]);
})();
