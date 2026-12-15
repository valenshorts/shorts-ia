// El pez gota (blobfish): feo solo cuando lo sacamos del fondo. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    feo: cue(0, 'feo'), culpa: cue(0, 'culpa'), tuya: cue(0, 'tuya'),
    votaron: cue(1, 'votaron'), planeta: cue(1, 'planeta'), cara: cue(1, 'cara'),
    seiscientos: cue(2, 'seiscientos'), presion: cue(2, 'presión'), aplasta: cue(2, 'aplasta'),
    normal: cue(3, 'normal'), armadito: cue(3, 'armadito'),
    musculos: cue(4, 'músculos'), gelatina: cue(4, 'gelatina'), vago: cue(4, 'vago'),
    red: cue(5, 'red'), baja: cue(5, 'baja'), desarma: cue(5, 'desarma'), moco: cue(5, 'moco'),
    domingo: cue(6, 'domingo'),
    deformamos: cue(7, 'deformamos'), votamos: cue(7, 'votamos'), nosotros: cue(7, 'nosotros'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  function fondo(ctx, t, top = '#0A1A3A', bot = '#02040C') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 30; i++) { const p = ((t * 0.04 + i * 0.13) % 1 + 1) % 1; G.ellipse(ctx, (i * 173) % 1080 + Math.sin(t + i) * 10, 520 + p * 1000, 3, 3, { fill: 'rgba(200,220,255,0.5)', lw: 0, seed: 10 + i }); }
  }
  // feo: 0 = pez normal del fondo, 1 = moco deformado
  function gota(ctx, x, y, s, t, feo, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const sag = feo, wob = Math.sin(t * 2.2) * 0.03;
    ctx.save(); ctx.translate(200, 10); ctx.rotate(Math.sin(t * 4) * 0.15); G.poly(ctx, [[0, 0], [90, -60], [80, 0], [90, 60]], { fill: '#E8A8B0', lw: 6, seed: 20 }); ctx.restore();
    // cuerpo: de pez (ovalado) a gota caída
    const body = [];
    for (let k = 0; k <= 24; k++) { const a = (k / 24) * Math.PI * 2; let rx = 210, ry = 110 + sag * 40;
      let px = Math.cos(a) * rx, py = Math.sin(a) * ry;
      if (px < 0) { py += sag * 70 * (-px / rx) * (py > 0 ? 1 : 0.4); px *= 1 + sag * 0.15; }
      body.push([px * (1 + wob), py * (1 - wob) + sag * 20]); }
    G.poly(ctx, body, { fill: sag > 0.5 ? '#F0B8C0' : '#C8A0A8', lw: 7, seed: 21 });
    // nariz (lo que se cae)
    G.ellipse(ctx, -150 - sag * 20, 10 + sag * 80, 30 + sag * 50, 24 + sag * 60, { fill: '#E8A0AC', lw: 6, seed: 22 });
    // ojos
    G.ellipse(ctx, -90, -40 + sag * 30, 26, 26, { fill: '#fff', lw: 5, seed: 23 }); G.ellipse(ctx, -94, -36 + sag * 34, 12, 12 + sag * 4, { fill: '#111', lw: 0, seed: 24 });
    // boca
    if (sag > 0.5) G.line(ctx, [[-200, 110 + sag * 40], [-150, 140 + sag * 30], [-90, 110 + sag * 40]], { lw: 7, seed: 25 });
    else G.line(ctx, [[-205, 30], [-170, 40]], { lw: 6, seed: 26 });
    if (o.sad) G.line(ctx, [[-120, -78], [-70, -64]], { lw: 6, seed: 27 });
    if (o.blush) { G.ellipse(ctx, -40, 30, 22, 12, { fill: '#FF8AB4', lw: 0, seed: 28, alpha: 0.7 }); }
    ctx.restore();
  }
  function trofeo(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2) * 0.05);
    G.poly(ctx, [[-90, -120], [90, -120], [60, 20], [-60, 20]], { fill: '#FFD22E', lw: 7, seed: 40 });
    G.rrect(ctx, -20, 20, 40, 60, 6, { fill: '#FFD22E', lw: 6, seed: 41 }); G.rrect(ctx, -70, 80, 140, 40, 8, { fill: '#C8902E', lw: 6, seed: 42 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      C.bg(ctx, '#BFE6F5', '#EAF6FF');
      const [sx, sy] = shake(t, ev.feo, 24);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.feo - 0.1) G.rays(ctx, CX, 1000, { n: 16, r0: 300, r1: 1200, color: '#FF8AB0', lw: 10, alpha: 0.22, spin: t * 0.4 });
      gota(ctx, CX - 20, 1000, 1.5, t, 1);
      ctx.restore();
      BIG(ctx, t, ev.feo, 'EL MÁS FEO', CX, 680, '#E8324A', 110);
      if (t > ev.tuya) C.pill(ctx, t, ev.tuya, 'culpa tuya', CX, 1280, '#FFD22E');
      return ['¿Y la culpa?', 'Este hijo de p#ta *es un chanta*'];
    },
    function votaron(ctx, t, a) {
      C.bg(ctx, '#FFD0E0', '#FFF2D8');
      for (let i = 0; i < 16; i++) { const p = ((t - a) * 0.35 + i / 16) % 1; ctx.save(); ctx.translate((i * 151) % 1080, 520 + p * 900); ctx.rotate(t * 3 + i); G.rrect(ctx, -10, -5, 20, 10, 2, { fill: ['#FF4A9A', '#FFD22E', '#19B8B2'][i % 3], lw: 0, seed: 50 + i }); ctx.restore(); }
      trofeo(ctx, 820, 1100, 0.9 * pop(t, ev.votaron, 0.4), t);
      gota(ctx, 380, 1050, 0.95 * pop(t, a, 0.4), t, 1, { sad: true });
      C.pill(ctx, t, ev.planeta, 'el más feo del planeta', CX, 680, '#E8324A');
      BIG(ctx, t, ev.cara, 'CARA DE GOMA', CX, 800, '#FFD22E', 80);
      return ['Lo votaron', 'el *más feo*'];
    },
    function hondo(ctx, t, a) {
      fondo(ctx, t);
      // medidor de profundidad
      const d = out(t, ev.seiscientos - 0.6, 1.0);
      G.rrect(ctx, 120, 600, 60, 700, 30, { fill: '#1A2A4A', lw: 6, seed: 60 });
      G.ellipse(ctx, 150, 600 + 680 * d, 34, 34, { fill: '#FFD22E', lw: 5, seed: 61 });
      C.count(ctx, t, ev.seiscientos - 0.6, 600, 560, 760, { pre: '-', suf: ' m', size: 110 });
      // flechas de presión que aprietan
      if (t > ev.presion) for (let i = 0; i < 6; i++) { const an = i * Math.PI / 3 + 0.3, r = 300 - 30 * Math.abs(Math.sin(t * 4)); const px = 600 + Math.cos(an) * r, py = 1080 + Math.sin(an) * r * 0.7;
        G.line(ctx, [[px, py], [600 + Math.cos(an) * (r - 90), 1080 + Math.sin(an) * (r - 90) * 0.7]], { color: '#5FB8FF', lw: 12, seed: 62 + i }); }
      C.pill(ctx, t, ev.aplasta, 'la presión aplasta todo', 600, 1300, '#5FB8FF');
      return ['Vive a más de', '*600 metros*'];
    },
    function normal(ctx, t, a) {
      fondo(ctx, t, '#0E2248', '#030814');
      C.glow(ctx, CX, 1000, 380, '120,180,255', 0.25);
      gota(ctx, CX + Math.sin(t * 0.8) * 50, 1000 + Math.sin(t * 1.3) * 20, 1.35 * pop(t, a, 0.4), t, 0, { blush: true });
      BIG(ctx, t, ev.normal, 'PEZ NORMAL', CX, 700, '#7AD88A', 110);
      C.pill(ctx, t, ev.armadito, 'la presión lo arma', CX, 1290, '#5FB8FF');
      return ['Allá abajo es', 'un pez *normal*'];
    },
    function gelatina(ctx, t, a) {
      fondo(ctx, t);
      const jig = Math.sin(t * 10) * 0.06;
      ctx.save(); ctx.translate(CX, 1000); ctx.scale(1 + jig, 1 - jig); gota(ctx, 0, 0, 1.2 * pop(t, a, 0.4), t, 0.15); ctx.restore();
      if (t > ev.musculos) { const k = pop(t, ev.musculos, 0.3); ctx.save(); ctx.translate(250, 700); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 60, 40, { fill: '#FF8A8A', lw: 5, seed: 70 }); G.line(ctx, [[-90, -90], [90, 90]], { color: '#E8324A', lw: 14, seed: 71 }); ctx.restore(); }
      C.pill(ctx, t, ev.gelatina, 'gelatina', 800, 700, '#FFB0C0');
      for (let i = 0; i < 3; i++) if (t > ev.vago) C.text(ctx, 'z', 760 + i * 40, 1250 - i * 40 - ((t * 30) % 20), { size: 50 + i * 10, color: '#fff', shadow: false });
      return ['Ni músculos:', 'una *gelatina*'];
    },
    function red(ctx, t, a) {
      const up = out(t, ev.red - 0.2, 1.4);
      C.bg(ctx, lerp(0, 1, up) > 0.5 ? '#9AD8F0' : '#0A1A3A', lerp(0, 1, up) > 0.5 ? '#2A7CB0' : '#02040C');
      const y = lerp(1100, 900, up);
      const feo = out(t, ev.desarma - 0.2, 0.8);
      const [sx, sy] = shake(t, ev.desarma, 20);
      gota(ctx, CX + sx, y + sy, 1.15, t, feo);
      // red
      ctx.save(); ctx.globalAlpha = 0.85; for (let i = 0; i < 8; i++) { G.line(ctx, [[CX - 300 + i * 85, y - 230], [CX - 250 + i * 70, y + 230]], { color: '#C8A060', lw: 5, seed: 80 + i }); G.line(ctx, [[CX - 320, y - 200 + i * 60], [CX + 320, y - 200 + i * 60]], { color: '#C8A060', lw: 5, seed: 90 + i }); } ctx.restore();
      G.line(ctx, [[CX, y - 240], [CX, 500]], { color: '#C8A060', lw: 8, seed: 100 });
      C.pill(ctx, t, ev.baja, 'baja la presión', CX, 680, '#5FB8FF');
      BIG(ctx, t, ev.moco, 'CARA DE MOCO', CX, 1290, '#7AD88A', 80);
      return ['Al sacarlo,', '*se desarma*'];
    },
    function domingo(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F4D8B8');
      G.rrect(ctx, 120, 1100, 840, 200, 30, { fill: '#7AA8E0', lw: 7, seed: 110 }); G.rrect(ctx, 160, 1020, 260, 120, 40, { fill: '#fff', lw: 6, seed: 111 });
      C.person(ctx, 380, 1300, 0.9 * pop(t, a, 0.4), { pose: 'stand', eyes: 'closed', mouth: 'wavy', style: { shirt: '#9A9AAA', hairStyle: 'curlytop' } });
      gota(ctx, 790, 1000, 0.6, t, 1);
      if (t > ev.domingo) C.text(ctx, 'DOMINGO 8 AM', CX, 720, { size: 80 * pop(t, ev.domingo, 0.35), color: '#E8324A', stroke: '#fff', strokeW: 10 });
      return ['Es como vos', 'un *domingo*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#2A1A3A', '#0A0614');
      for (let i = 0; i < 4; i++) C.person(ctx, 160 + i * 250, 1320, 0.65 * pop(t, a + i * 0.1, 0.4), { eyes: 'normal', mouth: 'smirk', style: { shirt: ['#19B8B2', '#E8A23A', '#5FB8FF', '#C8A0E0'][i] } });
      gota(ctx, CX, 820, 0.7, t, 1, { sad: true });
      if (t > ev.votamos) for (let i = 0; i < 4; i++) { const p = ((t * 0.8 + i / 4) % 1); G.rrect(ctx, 160 + i * 250 - 30, 1000 - p * 120, 60, 40, 6, { fill: '#fff', lw: 4, seed: 120 + i, alpha: 1 - p }); }
      BIG(ctx, t, ev.nosotros, 'LOS FEOS SOMOS NOSOTROS', CX, 640, '#FFD22E', 60);
      return ['Lo deformamos', 'y encima *lo votamos*'];
    },
  ]);
})();
