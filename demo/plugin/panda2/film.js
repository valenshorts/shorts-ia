// El panda parte 2 (El bicho más hijo de puta #2). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
// Reusa el panda, el bosque y el bambú de demo/plugin/panda/film.js.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, fade, out, cue } = C;
  const ev = {
    volvio: cue(0, 'volvió'), pelotudo: cue(0, 'pelotudo'),
    kilos: cue(1, 'kilos'), bambu: cue(1, 'bambú'), digiere: cue(1, 'digiere'), ahorro: cue(1, 'ahorro'),
    energia: cue(2, 'energía'), perezoso: cue(2, 'perezoso'), bateria: cue(2, 'batería'),
    territorio: cue(3, 'territorio'), manos: cue(3, 'manos'), mea: cue(3, 'mea'), vertical: cue(3, 'vertical'),
    mellizos: cue(4, 'mellizos'), uno: cue(4, 'uno'), deja: cue(4, 'deja'), madre: cue(4, 'madre'),
    china: cue(5, 'china'), alquila: cue(5, 'alquila'), palo: cue(5, 'palo'), garca: cue(5, 'garca'),
    vago: cue(6, 'vago'), meon: cue(6, 'meón'), carisimo: cue(6, 'carísimo'), amas: cue(6, 'amás'), volvio2: cue(6, 'volvió'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 110) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const WH = '#F4F1EA', BK = '#22232B', GR = '#5FB04A', GD = '#2F6A2A', POO = '#7A5A2A';
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  function forest(ctx, t) {
    C.bg(ctx, '#BFE6C0', '#F4F0D8');
    for (let i = 0; i < 7; i++) bamboo(ctx, 40 + i * 170 + (i % 2) * 40, 1350, 900 + (i % 3) * 120, 900 + i, 0.35);
    G.poly(ctx, [[-60, 1320], [1140, 1300], [1140, 2000], [-60, 2000]], { fill: '#8CC66A', lw: 6, seed: 880 });
  }
  function bamboo(ctx, x, y, h, seed, alpha = 1) {
    ctx.save(); ctx.globalAlpha = alpha;
    const seg = 150;
    for (let k = 0; k * seg < h; k++) {
      const yy = y - (k + 1) * seg;
      G.rrect(ctx, x - 22, yy, 44, seg, 12, { fill: GR, lw: 5, seed: seed * 7 + k });
      G.line(ctx, [[x - 24, yy + 2], [x + 24, yy + 2]], { color: GD, lw: 6, seed: seed * 11 + k });
      if (k % 2) G.poly(ctx, [[x + 20, yy + 20], [x + 110, yy - 20], [x + 30, yy + 40]], { fill: '#7FCB5A', lw: 4, seed: seed * 13 + k });
    }
    ctx.restore();
  }
  function poo(ctx, x, y, s, seed, alpha = 1) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.globalAlpha = alpha;
    G.ellipse(ctx, 0, 0, 60, 26, { fill: POO, lw: 5, seed });
    G.ellipse(ctx, 0, -28, 44, 22, { fill: POO, lw: 5, seed: seed + 1 });
    G.ellipse(ctx, 0, -52, 28, 18, { fill: POO, lw: 5, seed: seed + 2 });
    ctx.restore();
  }
  // panda sentado de frente. o: { chew, mood: 'happy'|'angry'|'dumb'|'smug', blush, wink, look }
  function panda(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, -120, 180, 80, 60, { fill: BK, lw: 6, seed: 900 });
    G.ellipse(ctx, 120, 180, 80, 60, { fill: BK, lw: 6, seed: 901 });
    G.ellipse(ctx, 0, 60, 200, 175, { fill: WH, lw: 7, seed: 902 });
    G.rrect(ctx, -195, -60, 390, 90, 45, { fill: BK, lw: 6, seed: 903 });
    const ch = o.chew ? Math.sin(t * 12) : 0;
    if (o.chew) {
      G.limb(ctx, [[-170, -10], [-110, -120 + ch * 10]], { color: BK, lw: 70, ink: BK, outline: 5, seed: 904 });
      bamboo(ctx, -70, -60 + ch * 8, 300, 905);
    } else {
      G.limb(ctx, [[-170, -10], [-220, 120]], { color: BK, lw: 70, ink: BK, outline: 5, seed: 906 });
    }
    G.limb(ctx, [[170, -10], [220, 120]], { color: BK, lw: 70, ink: BK, outline: 5, seed: 907 });
    ctx.save(); ctx.translate(0, -190);
    G.ellipse(ctx, -105, -100, 48, 44, { fill: BK, lw: 6, seed: 908 });
    G.ellipse(ctx, 105, -100, 48, 44, { fill: BK, lw: 6, seed: 909 });
    G.ellipse(ctx, 0, 0, 160, 130, { fill: WH, lw: 7, seed: 910 });
    G.ellipse(ctx, -58, -10, 40, 52, { fill: BK, lw: 0, seed: 911 });
    G.ellipse(ctx, 58, -10, 40, 52, { fill: BK, lw: 0, seed: 912 });
    const lk = o.look || 0;
    if (o.wink) G.line(ctx, [[-75, -12], [-40, -12]], { color: '#fff', lw: 7, seed: 913 });
    else { G.ellipse(ctx, -55, -14, 15, 15, { fill: '#fff', lw: 0, seed: 914 }); G.ellipse(ctx, -55 + lk * 6, -12, 7, 7, { fill: '#111', lw: 0, seed: 915 }); }
    G.ellipse(ctx, 55, -14, 15, 15, { fill: '#fff', lw: 0, seed: 916 }); G.ellipse(ctx, 55 + lk * 6, -12, 7, 7, { fill: '#111', lw: 0, seed: 917 });
    if (o.mood === 'angry') { G.line(ctx, [[-90, -62], [-30, -44]], { lw: 7, seed: 918 }); G.line(ctx, [[90, -62], [30, -44]], { lw: 7, seed: 919 }); }
    G.ellipse(ctx, 0, 40, 24, 16, { fill: BK, lw: 0, seed: 920 });
    if (o.chew) G.ellipse(ctx, 0, 78, 22, 10 + Math.abs(ch) * 10, { fill: '#7A2A3A', lw: 4, seed: 921 });
    else if (o.mood === 'dumb') { G.ellipse(ctx, 0, 82, 26, 20, { fill: '#7A2A3A', lw: 4, seed: 922 }); }
    else G.line(ctx, [[-30, 72], [0, 84], [30, 72]], { lw: 6, seed: 923 });
    if (o.blush) { G.ellipse(ctx, -100, 45, 22, 12, { fill: '#FF9AB4', lw: 0, seed: 924, alpha: 0.8 }); G.ellipse(ctx, 100, 45, 22, 12, { fill: '#FF9AB4', lw: 0, seed: 925, alpha: 0.8 }); }
    ctx.restore();
    ctx.restore();
  }
  function bateria(ctx, x, y, nivel, t) {
    ctx.save(); ctx.translate(x, y);
    G.rrect(ctx, -110, -60, 220, 120, 18, { fill: '#fff', lw: 7, seed: 1100 }); G.rrect(ctx, 110, -24, 24, 48, 8, { fill: '#fff', lw: 6, seed: 1101 });
    const w = Math.max(0, 196 * nivel), col = nivel < 0.25 ? '#E8324A' : nivel < 0.5 ? '#FFB020' : '#4CC05A';
    if (w > 2) G.rrect(ctx, -98, -48, w, 96, 10, { fill: col, lw: 0, seed: 1102, alpha: nivel < 0.25 ? 0.6 + 0.4 * Math.sin(t * 10) : 1 });
    ctx.restore();
  }
  function bebe(ctx, x, y, s, t, seed, triste) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 3 + seed) * 6); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 80, 60, { fill: WH, lw: 5, seed });
    G.ellipse(ctx, -50, -50, 18, 16, { fill: BK, lw: 4, seed: seed + 1 }); G.ellipse(ctx, 50, -50, 18, 16, { fill: BK, lw: 4, seed: seed + 2 });
    G.ellipse(ctx, -24, -6, 14, 18, { fill: BK, lw: 0, seed: seed + 3 }); G.ellipse(ctx, 24, -6, 14, 18, { fill: BK, lw: 0, seed: seed + 4 });
    if (triste) { G.line(ctx, [[-14, 34], [0, 26], [14, 34]], { lw: 4, seed: seed + 5 }); const p = (t * 0.8) % 1; G.ellipse(ctx, -26, 14 + p * 40, 6, 9, { fill: '#7FD4FF', lw: 2, seed: seed + 6 }); }
    else G.line(ctx, [[-14, 26], [0, 34], [14, 26]], { lw: 4, seed: seed + 5 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      forest(ctx, t);
      const [sx, sy] = shake(t, ev.volvio, 26);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.volvio - 0.05) G.rays(ctx, CX, 1100, { n: 18, r0: 340, r1: 1300, color: '#FF6A3A', lw: 10, alpha: 0.25, spin: t * 0.4 });
      panda(ctx, CX + Math.sin(t * 1.3) * 30, 1150, 1.05 * (0.6 + 0.4 * pop(t, a, 0.5)), t, { mood: t > ev.pelotudo ? 'dumb' : 'angry', chew: t > ev.pelotudo + 0.4 });
      ctx.restore();
      BIG(ctx, t, ev.volvio, '¡VOLVIÓ!', CX, 680, '#FFD22E', 130);
      return ['El bicho más hdp #2', 'Este hijo de p#ta *volvió*'];
    },
    function morfa(ctx, t, a) {
      forest(ctx, t);
      const n = t < ev.kilos ? 0 : Math.min(9, Math.floor((t - ev.kilos) * 5));
      for (let i = 0; i < n; i++) { ctx.save(); ctx.translate(760 + (i % 3) * 60 - 60, 1240 - Math.floor(i / 3) * 50); ctx.rotate(1.45 + Math.sin(i) * 0.1);
        bamboo(ctx, 0, 140, 300, 1200 + i); ctx.restore(); }
      panda(ctx, 330, 1180, 0.85 * pop(t, a, 0.5), t, { chew: true });
      if (t > ev.kilos - 0.2) C.count(ctx, t, ev.kilos - 0.2, 38, 760, 760, { suf: ' KG', size: 120 });
      C.pill(ctx, t, ev.ahorro, 'modo ahorro', 760, 900, '#4CC05A');
      return ['Come por día', 'hasta *38 kilos* de bambú'];
    },
    function energia(ctx, t, a) {
      C.bg(ctx, '#C8D8F0', '#EEF2FA');
      for (let i = 0; i < 5; i++) { const p = ((t - a) * 0.4 + i / 5) % 1; C.text(ctx, 'z', 520 + i * 20 + Math.sin(t * 2 + i) * 14, 980 - p * 300, { size: 60 + p * 40, color: '#5A6A9A', shadow: false }); }
      G.poly(ctx, [[-60, 1300], [1140, 1290], [1140, 2000], [-60, 2000]], { fill: '#9CC6E8', lw: 6, seed: 1110 });
      panda(ctx, 380, 1180, 0.85 * pop(t, a, 0.5), t, { mood: 'dumb', look: Math.sin(t) });
      bateria(ctx, 800, 720, Math.max(0.05, 1 - out(t, ev.energia, 2.2)), t);
      if (t < ev.bateria) C.pill(ctx, t, ev.perezoso, 'como un perezoso', 800, 860, '#5A6A9A');
      else C.text(ctx, 'BATERÍA', 800, 880, { size: 64 * pop(t, ev.bateria, 0.35), color: '#E8324A', stroke: '#fff', strokeW: 10 }), C.text(ctx, 'BAJA', 800, 950, { size: 64 * pop(t, ev.bateria, 0.35), color: '#E8324A', stroke: '#fff', strokeW: 10 });
      return ['Gasta tan poco', 'como un *perezoso*'];
    },
    function pis(ctx, t, a) {
      forest(ctx, t);
      G.rrect(ctx, 760, 520, 150, 820, 30, { fill: '#8A5A3A', lw: 7, seed: 1120 });
      for (let k = 0; k < 4; k++) G.line(ctx, [[780, 600 + k * 180], [890, 640 + k * 180]], { color: '#5A3A22', lw: 5, seed: 1121 + k });
      const flip = out(t, ev.manos - 0.3, 0.6);
      ctx.save(); ctx.translate(480, 1060); ctx.rotate(Math.PI * flip + Math.sin(t * 3) * 0.04 * flip); panda(ctx, 0, 0, 0.75 * pop(t, a, 0.5), t, { mood: flip > 0.5 ? 'dumb' : 'happy' }); ctx.restore();
      if (t > ev.mea) { const p = clamp((t - ev.mea) / 0.6);
        for (let i = 0; i < 14; i++) { const q = ((t * 2 + i / 14) % 1) * p; const x = lerp(480, 760, q), y = lerp(880, 720, q) - Math.sin(q * Math.PI) * 160;
          G.ellipse(ctx, x, y, 9, 9, { fill: '#F2D23A', lw: 2, seed: 1130 + i }); }
        G.ellipse(ctx, 770, 720 + Math.sin(t * 4) * 6, 30 * p, 70 * p, { fill: 'rgba(242,210,58,0.6)', lw: 0, seed: 1145 }); }
      BIG(ctx, t, ev.vertical, '¡LA VERTICAL!', CX, 640, '#FFD22E', 100);
      return ['Para marcar territorio,', 'mea haciendo la *vertical*'];
    },
    function mellizos(ctx, t, a) {
      forest(ctx, t);
      panda(ctx, 380, 1170, 0.85 * pop(t, a, 0.5), t, { mood: 'happy', blush: t > ev.uno });
      const sep = out(t, ev.deja - 0.2, 0.9);
      bebe(ctx, lerp(560, 330, out(t, ev.uno, 0.6)), lerp(1250, 1080, out(t, ev.uno, 0.6)), 0.9 * pop(t, ev.mellizos, 0.4), t, 1150, false);
      bebe(ctx, lerp(700, 880, sep), 1260, 0.9 * pop(t, ev.mellizos + 0.15, 0.4), t, 1160, t > ev.deja);
      if (t > ev.mellizos && t < ev.madre - 0.1) C.pill(ctx, t, ev.mellizos, 'mellizos', CX, 680, '#FF8AB0');
      BIG(ctx, t, ev.madre, 'MADRE DEL AÑO', CX, 680, '#FFD22E', 90);
      return ['Si tiene mellizos,', 'cría a *uno solo*'];
    },
    function china(ctx, t, a) {
      C.bg(ctx, '#C8202A', '#7A0A12');
      for (let i = 0; i < 16; i++) { const p = ((t - a) * 0.5 + i / 16) % 1;
        ctx.save(); ctx.translate((i * 137) % 1080, 500 + p * 1000); ctx.rotate(t * 3 + i); G.ellipse(ctx, 0, 0, 34, 34, { fill: '#FFD22E', lw: 5, seed: 1170 + i }); C.text(ctx, '$', 0, 14, { size: 40, color: '#7A5A00', shadow: false }); ctx.restore(); }
      for (let i = 0; i < 5; i++) G.star(ctx, 150 + i * 70, 640 + (i % 2) * 40, i ? 22 : 48, { fill: '#FFD22E', rot: t * 0.5 + i });
      panda(ctx, 360, 1180, 0.85 * pop(t, a, 0.5), t, { mood: 'happy', wink: Math.sin(t * 2) > 0.7 });
      if (t > ev.palo - 0.3) C.count(ctx, t, ev.palo - 0.3, 1, 780, 900, { pre: 'USD ', suf: ' M', size: 110 });
      C.pill(ctx, t, ev.alquila, 'en alquiler', 780, 760, '#FFD22E');
      BIG(ctx, t, ev.garca, 'GARCA', 780, 1040, '#FFD22E', 80); BIG(ctx, t, ev.garca, 'DE PELUCHE', 780, 1120, '#FFD22E', 64);
      return ['China los alquila a', '*un palo* por año'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFD0E0', '#FFF2D8');
      for (let i = 0; i < 14; i++) { const p = ((t - a) * 0.25 + i / 14) % 1; G.heart(ctx, (i * 151) % 1080, 500 + p * 1400, 1 + (i % 3) * 0.4, { fill: i % 2 ? '#FF6A8A' : '#FF9AB4', seed: 1190 + i }); }
      const [sx, sy] = shake(t, ev.volvio2, 26);
      ctx.save(); ctx.translate(sx, sy);
      panda(ctx, (t < ev.amas ? 360 : CX) + Math.sin(t * 1.4) * 30, 1180, 0.95 * pop(t, a, 0.5), t, { mood: 'happy', blush: true, chew: t > ev.amas });
      ctx.restore();
      // apiladas (una debajo de la otra) para que nunca se pisen
      const pal = [[ev.vago, 'VAGO', 610], [ev.meon, 'MEÓN', 690], [ev.carisimo, 'CARÍSIMO', 770]];
      for (const [t0, s, y] of pal) if (t > t0 - 0.1 && t < ev.amas) C.text(ctx, s, 820, y, { size: 64 * pop(t, t0 - 0.1, 0.3), color: '#E8324A', stroke: '#fff', strokeW: 10 });
      return ['Vago, meón y carísimo:', 'el hijo de p#ta *volvió*'];
    },
  ]);
})();
