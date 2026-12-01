// Por qué se contagia el bostezo, versión re puteada. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    bosteza: cue(0, 'bostezá'), bostezaste: cue(0, 'bostezaste'), contagia: cue(0, 'contagia'), facil: cue(0, 'fácil'),
    mitad: cue(1, 'mitad'), otro: cue(1, 'otro'), leyendo: cue(1, 'leyendo'),
    nacer: cue(2, 'nacer'), once: cue(2, 'once'), panza: cue(2, 'panza'), clase: cue(2, 'clase'),
    teorias: cue(3, 'teorías'), enfriar: cue(3, 'enfriar'), tuyo: cue(3, 'tuyo'),
    perros: cue(4, 'perros'), duenos: cue(4, 'dueños'), empatia: cue(4, 'empatía'),
    comenta: cue(5, 'comentá'), grabandolo: cue(5, 'grabándolo'),
  };
  const SKIN = '#F2C8A0', SKD = '#C8946A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  // bostezo: 0 = boca cerrada, 1 = bostezo completo (sube, se sostiene y baja)
  const yawn = (t, t0, d = 2.2) => { const p = (t - t0) / d; if (p <= 0 || p >= 1) return 0; return Math.sin(Math.PI * Math.min(1, p * 1.4)) ** 0.6 * (p < 0.7 ? 1 : (1 - p) / 0.3); };
  function room(ctx, t, top = '#2C3E6A', bot = '#0E1630') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 12; i++) { const x = (i * 97.3 + t * 8) % 1080, y = 620 + (i * 61) % 600; ctx.save(); ctx.globalAlpha = 0.18; C.text(ctx, 'z', x, y, { size: 30 + (i % 3) * 14, color: '#BFD4FF', shadow: false }); ctx.restore(); }
  }
  // cara grande; y = centro
  function face(ctx, x, y, s, t, y0 = 0, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const k = y0; ctx.rotate(-0.12 * k);
    G.ellipse(ctx, -150, 0, 30, 46, { fill: SKIN, lw: 6, seed: 800 }); G.ellipse(ctx, 150, 0, 30, 46, { fill: SKIN, lw: 6, seed: 801 });
    G.ellipse(ctx, 0, 0, 155, 175, { fill: o.skin || SKIN, lw: 7, seed: 802 });
    G.poly(ctx, [[-140, -80], [-120, -170], [0, -200], [120, -170], [140, -80], [80, -140], [-60, -130]], { fill: o.hair || '#3A2A1E', lw: 6, seed: 803 });
    // ojos: se cierran con el bostezo
    for (const ex of [-58, 58]) {
      if (k > 0.35) G.line(ctx, [[ex - 26, -30], [ex, -22 + 6 * k], [ex + 26, -30]], { lw: 7, seed: 804 + ex });
      else { G.ellipse(ctx, ex, -30, 22, 22 * (1 - k), { fill: '#fff', lw: 5, seed: 806 + ex }); G.ellipse(ctx, ex, -28, 9, 9 * (1 - k), { fill: '#111', lw: 0, seed: 808 + ex }); }
    }
    if (k > 0.5) for (const ex of [-90, 90]) { ctx.save(); ctx.globalAlpha = (k - 0.5) * 2; G.ellipse(ctx, ex, 0, 8, 12, { fill: '#7FD4FF', lw: 2, seed: 810 + ex }); ctx.restore(); }
    // boca
    if (k > 0.03) { G.ellipse(ctx, 0, 85, 34 + 26 * k, 14 + 70 * k, { fill: '#5A1A28', lw: 6, seed: 812 }); G.ellipse(ctx, 0, 85 + 50 * k, 20 + 12 * k, 10 * k, { fill: '#E46A7A', lw: 0, seed: 813 }); }
    else G.line(ctx, [[-30, 82], [0, 90], [30, 82]], { lw: 6, seed: 814 });
    if (o.brain) { const b = o.brain; ctx.save(); ctx.globalAlpha = b; G.ellipse(ctx, 0, -95, 90, 55, { fill: '#FF9AB4', lw: 5, seed: 815 }); for (let i = 0; i < 4; i++) G.line(ctx, [[-60 + i * 40, -130], [-50 + i * 40, -70]], { color: '#C8607A', lw: 4, seed: 816 + i }); ctx.restore(); }
    ctx.restore();
  }
  function dog(ctx, x, y, s, t, k) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 60, 150, 90, { fill: '#C89A5A', lw: 6, seed: 830 });
    G.ellipse(ctx, 0, -60, 110, 100, { fill: '#C89A5A', lw: 6, seed: 831 });
    G.ellipse(ctx, -100, -60, 34, 70, { fill: '#8A5A2A', lw: 5, seed: 832 }); G.ellipse(ctx, 100, -60, 34, 70, { fill: '#8A5A2A', lw: 5, seed: 833 });
    for (const ex of [-40, 40]) { if (k > 0.35) G.line(ctx, [[ex - 16, -80], [ex + 16, -80]], { lw: 6, seed: 834 + ex }); else G.ellipse(ctx, ex, -80, 12, 12, { fill: '#111', lw: 0, seed: 836 + ex }); }
    G.ellipse(ctx, 0, -30, 20, 14, { fill: '#2A1A10', lw: 3, seed: 838 });
    if (k > 0.03) G.ellipse(ctx, 0, 20, 22 + 14 * k, 8 + 40 * k, { fill: '#5A1A28', lw: 5, seed: 839 });
    else G.line(ctx, [[-20, 10], [0, 18], [20, 10]], { lw: 5, seed: 840 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      room(ctx, t);
      const k = Math.max(yawn(t, ev.bosteza - 0.3, 2.4), yawn(t, ev.facil - 0.6, 2.0));
      face(ctx, CX, 1060, 1.35 * pop(t, a, 0.5), t, k);
      BIG(ctx, t < ev.bostezaste ? ev.bosteza : ev.bostezaste, ev.bosteza, t < ev.bostezaste ? '¡BOSTEZÁ!' : 'YA BOSTEZASTE', CX, 720, '#FFD22E', 100);
      C.pill(ctx, t, ev.contagia, 'se contagia', CX, 820, '#7FD4FF');
      return ['Bostezá', 'que *se contagia*'];
    },
    function contagio(ctx, t, a) {
      room(ctx, t, '#24365E', '#0B1228');
      // fila de caras que se contagian una tras otra
      for (let i = 0; i < 5; i++) { const x = 140 + i * 200, y = 1020 + (i % 2) * 70;
        const k = yawn(t, ev.otro - 0.3 + i * 0.35, 2.0);
        face(ctx, x, y, 0.5 * pop(t, a + i * 0.08, 0.4), t, i < 3 || t > ev.leyendo ? k : 0, { hair: ['#3A2A1E', '#C8A040', '#1A1A1A', '#8A3A2A', '#5A4030'][i], skin: ['#F2C8A0', '#E8B888', '#C88A60', '#F6D2B0', '#A8704A'][i] }); }
      C.count(ctx, t, ev.mitad - 0.3, 50, CX, 720, { suf: '%', size: 120 });
      C.pill(ctx, t, ev.mitad, 'de la gente', CX, 810, '#FFD22E');
      BIG(ctx, t, ev.leyendo, 'VOS TAMBIÉN', CX, 1300, '#FF8A8A', 64);
      return ['Más o menos', '*la mitad* se contagia'];
    },
    function panza(ctx, t, a) {
      room(ctx, t, '#3A2A50', '#120A20');
      // panza con bebé adentro
      const k0 = pop(t, ev.panza - 0.4, 0.5);
      C.glow(ctx, CX, 1040, 300, '255,170,200', 0.35 * k0);
      ctx.save(); ctx.translate(CX, 1040); ctx.scale(k0, k0);
      G.ellipse(ctx, 0, 0, 230, 220, { fill: '#F6C2C8', lw: 7, seed: 850 });
      G.ellipse(ctx, 0, 0, 180, 170, { fill: '#FBE0E2', lw: 3, seed: 851 });
      // bebé hecho bolita
      G.ellipse(ctx, 30, 30, 95, 75, { fill: '#F4C4A4', lw: 5, seed: 852 });
      const k = yawn(t, ev.panza - 0.1, 2.0) + yawn(t, ev.clase - 0.4, 1.8);
      G.ellipse(ctx, -60, -50, 70, 66, { fill: '#F4C4A4', lw: 5, seed: 853 });
      G.line(ctx, [[-90, -66], [-70, -62]], { lw: 5, seed: 854 }); G.line(ctx, [[-50, -66], [-30, -62]], { lw: 5, seed: 855 });
      if (k > 0.05) G.ellipse(ctx, -60, -20, 12 + 8 * k, 6 + 20 * k, { fill: '#5A1A28', lw: 4, seed: 856 }); else G.line(ctx, [[-72, -24], [-48, -24]], { lw: 4, seed: 857 });
      ctx.restore();
      C.count(ctx, t, ev.once - 0.3, 11, CX, 740, { suf: ' SEMANAS', size: 96 });
      C.pill(ctx, t, ev.nacer, 'antes de nacer', CX, 640, '#FF9AB4');
      return ['Bostezamos', 'desde *la panza*'];
    },
    function cerebro(ctx, t, a) {
      room(ctx, t, '#1E3A5A', '#06142A');
      const k = yawn(t, ev.enfriar - 0.4, 2.4);
      face(ctx, 430, 1080, 1.0, t, k, { brain: out(t, ev.teorias, 0.5) });
      // termómetro bajando y copos
      const cold = out(t, ev.enfriar, 1.2);
      G.rrect(ctx, 820, 660, 60, 420, 30, { fill: '#F4F4F8', lw: 6, seed: 860 });
      G.ellipse(ctx, 850, 1110, 55, 55, { fill: '#E24A4A', lw: 6, seed: 861 });
      const h = lerp(360, 120, cold); G.rrect(ctx, 836, 1080 - h, 28, h, 14, { fill: '#E24A4A', lw: 0, seed: 862 });
      if (cold > 0.05) for (let i = 0; i < 6; i++) { const yy = 700 + ((t * 80 + i * 90) % 400); ctx.save(); ctx.globalAlpha = cold * 0.9; G.star(ctx, 600 + (i * 53) % 160, yy, 18, { fill: '#DFF4FF', lw: 3, seed: 863 + i }); ctx.restore(); }
      C.pill(ctx, t, ev.enfriar, 'enfría el cerebro', 470, 760, '#7FD4FF');
      BIG(ctx, t, ev.tuyo, 'TU CEREBRO: 2 NEURONAS', CX, 1300, '#FF8A8A', 54);
      return ['Una teoría:', '*enfría* el cerebro'];
    },
    function perro(ctx, t, a) {
      room(ctx, t, '#2A4A3A', '#0A1A12');
      const kh = yawn(t, ev.perros - 0.3, 2.2), kd = yawn(t, ev.duenos - 0.1, 2.2);
      face(ctx, 300, 1040, 0.85, t, kh);
      dog(ctx, 780, 1130, 1.0 * pop(t, ev.perros - 0.3, 0.4), t, kd);
      if (t > ev.duenos) { ctx.save(); ctx.globalAlpha = clamp((t - ev.duenos) / 0.3); ctx.strokeStyle = '#FFD22E'; ctx.lineWidth = 7; ctx.setLineDash([16, 12]); ctx.beginPath(); ctx.moveTo(430, 920); ctx.quadraticCurveTo(560, 820, 690, 940); ctx.stroke(); ctx.restore(); }
      C.pill(ctx, t, ev.duenos, 'contagio de dueño', CX, 720, '#FFD22E');
      if (t > ev.empatia - 0.2) { const s = pop(t, ev.empatia - 0.2, 0.4); ctx.save(); ctx.translate(780, 850); ctx.scale(s, s); G.heart(ctx, 0, 0, 1.3, { fill: '#FF6A8A', lw: 5, seed: 870 }); ctx.restore(); C.pill(ctx, t, ev.empatia, 'más empatía que vos', CX, 1290, '#FF9AB4'); }
      return ['Hasta los perros', 'se *contagian*'];
    },
    function cierre(ctx, t, a) {
      room(ctx, t);
      if (t > ev.comenta - 0.1) G.rays(ctx, CX, 1060, { n: 18, r0: 300, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.2, spin: t * 0.4 });
      const k = Math.max(yawn(t, a, 2.0), yawn(t, ev.grabandolo - 0.6, 2.2));
      face(ctx, CX, 1090, 1.1 * pop(t, a, 0.5), t, k);
      BIG(ctx, t, ev.comenta, 'COMENTÁ "BOSTECÉ"', CX, 740, '#fff', 84);
      C.pill(ctx, t, ev.grabandolo, 'yo también', CX, 840, '#FFD22E');
      return ['Si bostezaste', '*comentá*'];
    },
  ]);
})();
