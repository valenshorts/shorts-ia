// La foca (pedido del hijo de Vane). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    foca0: cue(0, 'foca'), concha: cue(0, 'concha'),
    mar: cue(1, 'mar'), lobo: cue(1, 'lobo'), orejitas: cue(1, 'orejitas'), arrastra: cue(1, 'arrastra'), asado: cue(1, 'asado'),
    bigotes: cue(2, 'bigotes'), rastro: cue(2, 'rastro'), oscuro: cue(2, 'oscuro'), llaves: cue(2, 'llaves'),
    elefante: cue(3, 'elefante'), dos: cue(3, 'dos'), horas: cue(3, 'horas'), escalera: cue(3, 'escalera'),
    siesta: cue(4, 'siesta'), espiral: cue(4, 'espiral'), ventilador: cue(4, 'ventilador'),
    vane: cue(5, 'vane'), campeon: cue(5, 'campeón'), puteadas: cue(5, 'puteadas'), goma: cue(5, 'goma'),
  };
  const SK = '#8A96A8', SKD = '#5E6A7E', SKL = '#B8C2D0', INK = '#1E2430';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function beach(ctx, t) {
    C.bg(ctx, '#8FD0F0', '#E0F4FF');
    C.glow(ctx, 860, 640, 180, '255,230,120', 0.5); G.ellipse(ctx, 860, 640, 66, 66, { fill: '#FFE07A', lw: 5, seed: 500 });
    for (let i = 0; i < 3; i++) { const x = ((i * 430 + t * 22) % 1500) - 200; G.ellipse(ctx, x, 620 + i * 26, 90, 28, { fill: 'rgba(255,255,255,0.85)', lw: 3, seed: 501 + i }); }
    G.poly(ctx, [[-60, 900], [1140, 890], [1140, 1080], [-60, 1080]], { fill: '#3A8AC0', lw: 6, seed: 510 });
    for (let i = 0; i < 7; i++) { const x = ((i * 180 + t * 50) % 1300) - 100; G.line(ctx, [[x, 930 + (i % 3) * 40], [x + 80, 930 + (i % 3) * 40]], { color: 'rgba(255,255,255,0.6)', lw: 5, seed: 511 + i }); }
    G.poly(ctx, [[-60, 1060 + Math.sin(t * 2) * 6], [1140, 1050 + Math.sin(t * 2 + 1) * 6], [1140, 2000], [-60, 2000]], { fill: '#F2D8A0', lw: 6, seed: 520 });
  }
  function deep(ctx, t, top = '#1E5A9A', bot = '#02081A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 14; i++) { const p = (t * 0.25 + i * 0.137) % 1; const x = (i * 83.7) % 1080 + Math.sin(t * 2 + i) * 10, y = 1340 - p * 780; ctx.save(); ctx.globalAlpha = 0.5 * (1 - p); ctx.strokeStyle = '#CFF6FF'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, Math.max(0, 6 + (i % 3) * 4), 0, 7); ctx.stroke(); ctx.restore(); }
  }
  // foca acostada mirando a la derecha; (x,y) = centro del cuerpo
  function seal(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s * (o.big ? 1.35 : 1), s);
    const wig = o.crawl ? Math.sin(t * 7) : Math.sin(t * 2) * 0.3;
    // cola
    G.poly(ctx, [[-200, -10], [-290, -50 + wig * 15], [-280, 50 - wig * 15]], { fill: SKD, lw: 6, seed: 600 });
    // cuerpo
    ctx.save(); ctx.scale(1 + wig * 0.04, 1 - wig * 0.04);
    G.ellipse(ctx, 0, 0, 230, 105, { fill: SK, lw: 7, seed: 601 });
    G.ellipse(ctx, 10, 40, 170, 55, { fill: SKL, lw: 0, seed: 602 });
    for (let i = 0; i < 8; i++) G.ellipse(ctx, -150 + (i * 47) % 260, -50 + (i * 31) % 60, 9, 7, { fill: SKD, lw: 0, seed: 603 + i });
    ctx.restore();
    // aleta
    G.poly(ctx, [[40, 50], [100, 120 + wig * 20], [10, 110]], { fill: SKD, lw: 5, seed: 620 });
    // cabeza
    const nod = Math.sin(t * 2.2) * 6;
    ctx.save(); ctx.translate(200, -50 + nod);
    if (o.big) G.ellipse(ctx, 80, 20, 60, 40, { fill: SKD, lw: 5, seed: 629 });
    G.ellipse(ctx, 0, 0, 95, 85, { fill: SK, lw: 7, seed: 630 });
    G.ellipse(ctx, 60, 20, 50, 38, { fill: SKL, lw: 5, seed: 631 });
    G.ellipse(ctx, 90, 8, 12, 9, { fill: '#111', lw: 0, seed: 632 });
    const wl = o.whiskers ? 1.6 : 1;
    for (let i = 0; i < 3; i++) for (const sg of [-1, 1]) G.line(ctx, [[70, 26 + i * 8], [70 + sg * 0 + 70 * wl, 14 + i * 16 + sg * 0 + Math.sin(t * 6 + i) * 4 * wl]], { color: o.whiskers ? '#FFD22E' : INK, lw: o.whiskers ? 4 : 3, seed: 633 + i + (sg + 1) });
    if (o.sleep || (t % 3.4) < 0.12) G.line(ctx, [[0, -22], [36, -18]], { color: INK, lw: 6, seed: 640 });
    else { G.ellipse(ctx, 18, -20, 20, 22, { fill: '#111', lw: 0, seed: 641 }); G.ellipse(ctx, 12, -28, 7, 7, { fill: '#fff', lw: 0, seed: 642 }); }
    if (o.ears) G.ellipse(ctx, -40, -70, 14, 24, { fill: SKD, lw: 4, seed: 643 });
    ctx.restore();
    ctx.restore();
  }
  function fish(ctx, x, y, s, t, i) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 50, 26, { fill: '#FFB040', lw: 5, seed: 700 + i }); G.poly(ctx, [[-45, 0], [-80, -26 + Math.sin(t * 10) * 8], [-80, 26 - Math.sin(t * 10) * 8]], { fill: '#FF9020', lw: 5, seed: 702 + i }); G.ellipse(ctx, 26, -6, 6, 6, { fill: '#111', lw: 0, seed: 704 + i }); ctx.restore(); }

  C.film([
    function hook(ctx, t, a) {
      beach(ctx, t);
      seal(ctx, CX - 60, 1100 + Math.sin(t * 2) * 6, 1.05 * pop(t, ev.foca0 - 0.4, 0.5), t, {});
      BIG(ctx, t, ev.foca0, 'LA FOCA', CX, 720, '#fff', 110);
      return ['Pará de scrollear, sorete:', 'la *foca*'];
    },
    function lobo(ctx, t, a) {
      beach(ctx, t);
      const isSeal = t > ev.orejitas - 0.2;
      if (!isSeal) { seal(ctx, CX - 60, 1100, 1.0, t, { ears: true }); C.pill(ctx, t, ev.mar, 'mar del plata', CX, 650, '#7FD4FF'); BIG(ctx, t, ev.lobo, 'LOBO MARINO', CX, 760, '#FFD22E', 96);
        if (t > ev.lobo + 0.3) { ctx.save(); ctx.translate(CX + 260, 900); ctx.scale(pop(t, ev.lobo + 0.3, 0.4), pop(t, ev.lobo + 0.3, 0.4)); G.line(ctx, [[-30, -40], [30, 40]], { color: '#E04040', lw: 12, seed: 650 }); G.line(ctx, [[30, -40], [-30, 40]], { color: '#E04040', lw: 12, seed: 651 }); ctx.restore(); } }
      else { const crawl = t > ev.arrastra - 0.2; const px = crawl ? lerp(260, 700, ((t - ev.arrastra) * 0.15) % 1) : 380;
        seal(ctx, px, 1110, 0.95, t, { crawl });
        C.pill(ctx, t, ev.orejitas, 'sin orejitas', CX, 650, '#FFD22E');
        if (crawl && t < ev.asado) BIG(ctx, t, ev.arrastra, 'A LA RASTRA', CX, 760, '#fff', 90);
        if (t > ev.asado - 0.2) { const s = pop(t, ev.asado - 0.2, 0.4); ctx.save(); ctx.translate(CX, 780); ctx.scale(s, s); G.rrect(ctx, -160, -40, 320, 80, 14, { fill: '#555', lw: 6, seed: 660 }); for (let i = 0; i < 3; i++) G.rrect(ctx, -130 + i * 95, -70, 70, 40, 16, { fill: '#9A3A2A', lw: 4, seed: 661 + i }); ctx.restore(); } }
      return [isSeal ? 'La foca' : 'El de Mar del Plata', isSeal ? 'no tiene *orejitas*' : 'es *lobo marino*'];
    },
    function bigotes(ctx, t, a) {
      deep(ctx, t, '#0E3A6A', '#020818');
      const dark = t > ev.oscuro - 0.2 ? out(t, ev.oscuro - 0.2, 0.6) : 0;
      seal(ctx, 330, 1000, 0.9, t, { whiskers: t > ev.bigotes - 0.1, rot: Math.sin(t) * 0.05 });
      // rastro del pez
      if (t > ev.rastro - 0.3) { const k = out(t, ev.rastro - 0.3, 1);
        for (let i = 0; i < 9; i++) { const xx = 620 + i * 60, yy = 960 + Math.sin(i * 0.8 + t * 3) * 30; ctx.save(); ctx.globalAlpha = 0.7 * k; ctx.strokeStyle = '#FFD22E'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(xx, yy, Math.max(0, 12 + i * 2), 0, 7); ctx.stroke(); ctx.restore(); }
        fish(ctx, 1160 - ((t * 60) % 120), 950, 0.9 * k, t, 0); }
      if (dark > 0) { ctx.save(); ctx.globalAlpha = 0.55 * dark; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 1080, 1920); ctx.restore(); }
      C.pill(ctx, t, ev.bigotes, 'bigotes radar', CX, 650, '#FFD22E');
      if (t > ev.llaves - 0.2) { const s = pop(t, ev.llaves - 0.2, 0.4); ctx.save(); ctx.translate(780, 1180); ctx.scale(s, s); ctx.rotate(Math.sin(t * 4) * 0.2); G.ellipse(ctx, 0, 0, 40, 40, { fill: '#E8C040', lw: 6, seed: 670 }); G.ellipse(ctx, 0, 0, 16, 16, { fill: '#0E3A6A', lw: 4, seed: 671 }); G.rrect(ctx, 36, -10, 110, 20, 6, { fill: '#E8C040', lw: 5, seed: 672 }); ctx.restore(); BIG(ctx, t, ev.llaves, '¿Y LAS LLAVES?', CX, 780, '#fff', 80); }
      return ['Con los bigotes', 'siente el *rastro del pez*'];
    },
    function buceo(ctx, t, a) {
      const d = t > ev.dos - 0.3 ? out(t, ev.dos - 0.3, 1.6) : 0;
      deep(ctx, t, lerp(0, 1, d) > 0.5 ? '#0A2A50' : '#1E5A9A', '#010410');
      if (d > 0) { ctx.save(); ctx.globalAlpha = 0.5 * d; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 1080, 1920); ctx.restore(); }
      seal(ctx, 420, lerp(900, 1080, d) + Math.sin(t * 2) * 10, 0.8 * pop(t, ev.elefante - 0.3, 0.5), t, { big: true, rot: 0.5 * d });
      C.pill(ctx, t, ev.elefante, 'elefante marino', CX, 650, '#FFD22E');
      if (t > ev.dos - 0.2) C.count(ctx, t, ev.dos - 0.2, 2, 820, 790, { suf: ' KM', size: 90 });
      if (t > ev.horas - 0.2) { C.count(ctx, t, ev.horas - 0.2, 2, 820, 920, { suf: ' HORAS', size: 70 }); C.pill(ctx, t, ev.horas, 'sin respirar', 820, 1010, '#7FD4FF'); }
      if (t > ev.escalera - 0.2) { const s = pop(t, ev.escalera - 0.2, 0.4); ctx.save(); ctx.translate(820, 1200); ctx.scale(s, s); for (let i = 0; i < 4; i++) G.rrect(ctx, -120 + i * 60, 60 - i * 40, 60 + (3 - i) * 0, 40 + i * 40, 4, { fill: '#C8C8D0', lw: 5, seed: 680 + i }); ctx.restore(); }
      return ['Baja más de', '*2 kilómetros*'];
    },
    function siesta(ctx, t, a) {
      deep(ctx, t, '#0A2A50', '#010410');
      const p = (t - a) * 0.6;
      const sx = CX + Math.cos(p * 2.2) * 200, sy = 820 + ((p * 90) % 420);
      seal(ctx, sx, sy, 0.6, t, { big: true, sleep: true, rot: Math.sin(p * 2.2) * 0.8 });
      for (let i = 0; i < 3; i++) { const q = (t * 0.8 + i * 0.33) % 1; ctx.save(); ctx.globalAlpha = 1 - q; C.text(ctx, 'z', sx + 120 + q * 60, sy - 120 - q * 120, { size: 50 + i * 14, color: '#fff', stroke: '#0b1030', strokeW: 8 }); ctx.restore(); }
      C.pill(ctx, t, ev.siesta, 'siesta en el fondo', CX, 650, '#FFD22E');
      if (t > ev.espiral - 0.1 && t < ev.ventilador) BIG(ctx, t, ev.espiral, 'EN ESPIRAL', CX, 760, '#7FE0FF', 90);
      if (t > ev.ventilador - 0.2) { const s = pop(t, ev.ventilador - 0.2, 0.4); ctx.save(); ctx.translate(820, 1180); ctx.scale(s, s); G.rrect(ctx, -8, 0, 16, 110, 4, { fill: '#888', lw: 4, seed: 690 }); ctx.save(); ctx.rotate(t * 12); for (let i = 0; i < 3; i++) { ctx.rotate(Math.PI * 2 / 3); G.ellipse(ctx, 0, -45, 22, 45, { fill: '#7FD4FF', lw: 4, seed: 691 + i }); } ctx.restore(); G.ellipse(ctx, 0, 0, 14, 14, { fill: '#555', lw: 3, seed: 695 }); ctx.restore(); }
      return ['Duerme', 'mientras se *hunde*'];
    },
    function cierre(ctx, t, a) {
      beach(ctx, t);
      if (t > ev.campeon - 0.1) G.rays(ctx, CX, 1000, { n: 18, r0: 280, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.2, spin: t * 0.4 });
      seal(ctx, CX - 60, 1100 + Math.sin(t * 3) * 10, 1.0 * pop(t, a, 0.5), t, {});
      // aleta que saluda
      if (t > ev.campeon - 0.2) { const w = Math.sin(t * 8) * 0.5; ctx.save(); ctx.translate(CX + 80, 1060); ctx.rotate(-1 + w); G.poly(ctx, [[0, 0], [30, -120], [-30, -110]], { fill: SKD, lw: 5, seed: 900 }); ctx.restore(); }
      C.pill(ctx, t, ev.vane, 'pedido del hijo de vane', CX, 650, '#FFD22E');
      if (t < ev.puteadas) BIG(ctx, t, ev.campeon, '¡SALUDOS, CAMPEÓN!', CX, 770, '#fff', 76);
      else BIG(ctx, t, ev.puteadas, 'PERDÓN POR LAS PUTEADAS', CX, 770, '#FF8A8A', 60);
      return [t > ev.puteadas ? 'El maleducado' : 'Pedido del hijo de Vane', t > ev.puteadas ? 'acá soy *yo*' : '*¡saludos, campeón!*'];
    },
  ]);
})();
