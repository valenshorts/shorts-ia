// Mike, el pollo sin cabeza (Fruita, Colorado, 1945-1947). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    pollo: cue(0, 'pollo'), anio: cue(0, 'año'), cabeza: cue(0, 'cabeza'),
    colorado: cue(1, 'colorado'), corto: cue(1, 'cortó'), caminando: cue(1, 'caminando'),
    hacha: cue(2, 'hacha'), oreja: cue(2, 'oreja'), tronco: cue(2, 'tronco'), andando: cue(2, 'andando'),
    gotero: cue(3, 'gotero'), cuello: cue(3, 'cuello'), enfermo: cue(3, 'enfermo'),
    gira: cue(4, 'gira'), pagaba: cue(4, 'pagaba'), fortuna: cue(4, 'fortuna'),
    cacarear: cue(5, 'cacarear'), gorgoteo: cue(5, 'gorgoteo'),
    atragantado: cue(6, 'atragantado'), motel: cue(6, 'motel'), jeringa: cue(6, 'jeringa'),
    festival: cue(7, 'festival'), anios: cue(7, 'años'), vos: cue(7, 'vos'), cumple: cue(7, 'cumpleaños'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  function granja(ctx, t, top = '#8FD3F5', bot = '#FFF0C8') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 3; i++) { const x = ((t * 20 + i * 400) % 1400) - 200; G.ellipse(ctx, x, 620 + i * 60, 110, 40, { fill: '#fff', lw: 4, seed: 10 + i }); }
    G.rrect(ctx, 760, 900, 260, 300, 8, { fill: '#C8323A', lw: 7, seed: 15 });
    G.poly(ctx, [[740, 905], [890, 790], [1040, 905]], { fill: '#8A1A22', lw: 7, seed: 16 });
    G.rrect(ctx, 850, 1060, 80, 140, 6, { fill: '#F4F1EA', lw: 5, seed: 17 });
    G.poly(ctx, [[-60, 1200], [1140, 1190], [1140, 2000], [-60, 2000]], { fill: '#8CC66A', lw: 6, seed: 18 });
    for (let i = 0; i < 8; i++) G.line(ctx, [[i * 140 + 20, 1250], [i * 140 + 30, 1225]], { color: '#4F8A3A', lw: 5, seed: 19 + i });
  }
  // pollo. o: { head, walk, x-eyes muerto, glu }
  function pollo(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const w = o.walk ? Math.sin(t * 10) : 0;
    ctx.save(); ctx.translate(x, y + Math.abs(w) * -10); ctx.scale(s, s); if (o.lying) ctx.rotate(Math.PI / 2);
    G.limb(ctx, [[-30, 90], [-30 + w * 25, 190]], { color: '#F2A12A', lw: 14, outline: 4, seed: 30 });
    G.limb(ctx, [[30, 90], [30 - w * 25, 190]], { color: '#F2A12A', lw: 14, outline: 4, seed: 31 });
    G.poly(ctx, [[110, -10], [200, -90], [180, 20], [210, 40], [120, 50]], { fill: '#F4F1EA', lw: 6, seed: 32 });
    G.ellipse(ctx, 0, 20, 150, 110, { fill: '#F4F1EA', lw: 7, seed: 33 });
    ctx.save(); ctx.rotate(Math.sin(t * (o.walk ? 12 : 4)) * 0.2); G.ellipse(ctx, 20, 20, 80, 50, { fill: '#E6E0D4', lw: 5, seed: 34 }); ctx.restore();
    // cuello
    G.limb(ctx, [[-90, -40], [-110, -150]], { color: '#F4F1EA', lw: 70, outline: 6, seed: 35 });
    if (o.head) {
      ctx.save(); ctx.translate(-115, -200);
      G.ellipse(ctx, 0, 0, 60, 58, { fill: '#F4F1EA', lw: 6, seed: 36 });
      G.poly(ctx, [[-20, -50], [-10, -90], [10, -60], [25, -95], [35, -45]], { fill: '#E8324A', lw: 5, seed: 37 });
      G.poly(ctx, [[-55, 0], [-100, 14], [-55, 26]], { fill: '#F2A12A', lw: 5, seed: 38 });
      G.ellipse(ctx, -50, 40, 12, 22, { fill: '#E8324A', lw: 4, seed: 39 });
      G.ellipse(ctx, -18, -10, 10, 12, { fill: '#111', lw: 0, seed: 40 });
      ctx.restore();
    } else {
      G.ellipse(ctx, -112, -152, 38, 18, { fill: '#E87A8A', lw: 5, seed: 41 });
      G.ellipse(ctx, -112, -152, 12, 6, { fill: '#7A1A2A', lw: 0, seed: 42 });
    }
    if (o.glu) for (let i = 0; i < 3; i++) { const p = ((t * 1.6 + i / 3) % 1); G.ellipse(ctx, -112 + Math.sin(t * 5 + i) * 20, -170 - p * 160, 14 + p * 10, 14 + p * 10, { fill: 'rgba(200,240,255,0.7)', lw: 3, seed: 43 + i }); }
    ctx.restore();
  }
  function cabezaSuelta(ctx, x, y, s, rot) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 60, 58, { fill: '#F4F1EA', lw: 6, seed: 50 });
    G.poly(ctx, [[-20, -50], [-10, -90], [10, -60], [25, -95], [35, -45]], { fill: '#E8324A', lw: 5, seed: 51 });
    G.poly(ctx, [[-55, 0], [-100, 14], [-55, 26]], { fill: '#F2A12A', lw: 5, seed: 52 });
    G.line(ctx, [[-30, -20], [-6, 4]], { lw: 5, seed: 53 }); G.line(ctx, [[-30, 4], [-6, -20]], { lw: 5, seed: 54 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      granja(ctx, t);
      const [sx, sy] = shake(t, ev.cabeza, 26);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.cabeza - 0.1) G.rays(ctx, 500, 1050, { n: 16, r0: 260, r1: 1200, color: '#FFB020', lw: 10, alpha: 0.22, spin: t * 0.4 });
      pollo(ctx, 300 + ((t - a) * 90) % 500, 1000, 1.0, t, { walk: true });
      ctx.restore();
      BIG(ctx, t, ev.cabeza, 'SIN CABEZA', CX, 680, '#FFD22E', 110);
      if (t > ev.anio) C.count(ctx, t, ev.anio, 18, 820, 840, { suf: ' MESES', size: 70 });
      return ['Vivió 18 meses así', 'Este pollo hijo de p#ta *sin cabeza*'];
    },
    function hacha(ctx, t, a) {
      granja(ctx, t);
      const sw = out(t, ev.corto - 0.15, 0.2);
      C.person(ctx, 720, 1250, 0.95 * pop(t, a, 0.4), { eyes: 'focus', mouth: 'flat', style: { shirt: '#3A6AB0', hairStyle: 'short' } });
      ctx.save(); ctx.translate(780, 900); ctx.rotate(lerp(-1.2, 0.9, sw));
      G.line(ctx, [[0, 0], [-260, 0]], { color: '#7A4A22', lw: 18, seed: 60 }); G.poly(ctx, [[-240, -50], [-300, -60], [-300, 60], [-240, 40]], { fill: '#C8CCD8', lw: 6, seed: 61 });
      ctx.restore();
      const cut = t > ev.corto;
      const walk = out(t, ev.caminando - 0.3, 2.5);
      pollo(ctx, lerp(380, 120, walk), 1040, 0.8 * pop(t, a, 0.4), t, { head: !cut, walk: cut });
      if (cut) { const p = clamp((t - ev.corto) / 1.1); cabezaSuelta(ctx, lerp(290, 620, p), 860 - Math.sin(p * Math.PI) * 300 + p * 330, 0.8, p * 9); }
      C.pill(ctx, t, ev.colorado, '1945 · Colorado', CX, 660, '#19B8B2');
      return ['Le cortaron la cabeza', 'y siguió *caminando*'];
    },
    function cerebro(ctx, t, a) {
      C.bg(ctx, '#0E1A3A', '#04081A');
      for (let i = 0; i < 12; i++) G.line(ctx, [[0, 600 + i * 70], [1080, 600 + i * 70]], { color: 'rgba(90,180,255,0.12)', lw: 3, seed: 70 + i });
      ctx.save(); ctx.globalAlpha = 0.9; pollo(ctx, 560, 1080, 1.1 * pop(t, a, 0.4), t, {}); ctx.restore();
      // tronco del cerebro que quedó (brilla)
      const g = 0.5 + 0.5 * Math.sin(t * 6);
      if (t > ev.tronco - 0.2) { C.glow(ctx, 438, 900, 140, '255,120,160', 0.6 * g + 0.2); G.ellipse(ctx, 438, 905, 28, 46, { fill: '#FF8AB0', lw: 5, seed: 80 }); }
      if (t > ev.oreja - 0.2) G.ellipse(ctx, 486, 878, 16, 22, { fill: '#FFD0A0', lw: 4, seed: 81 });
      // hacha que pasa de largo
      const p = clamp((t - ev.hacha) / 0.5);
      if (t > ev.hacha && p < 1) { ctx.save(); ctx.translate(lerp(-100, 1200, p), 820); G.poly(ctx, [[0, -40], [70, -60], [70, 60], [0, 40]], { fill: '#C8CCD8', lw: 6, seed: 82 }); ctx.restore(); }
      C.pill(ctx, t, ev.oreja, 'una oreja', 760, 760, '#FFD0A0');
      C.pill(ctx, t, ev.tronco, 'tronco del cerebro', 760, 860, '#FF8AB0');
      BIG(ctx, t, ev.andando, '¡SIGUE!', 760, 1220, '#FFD22E', 90);
      return ['El hacha le erró', 'a casi todo el *cerebro*'];
    },
    function gotero(ctx, t, a) {
      granja(ctx, t, '#FFE0A8', '#FFF6E0');
      pollo(ctx, 520, 1060, 0.95 * pop(t, a, 0.4), t, {});
      const gx = 408, gy = lerp(560, 700, out(t, ev.gotero - 0.3, 0.5));
      ctx.save(); ctx.translate(gx, gy);
      G.rrect(ctx, -22, -160, 44, 150, 12, { fill: 'rgba(220,240,255,0.9)', lw: 5, seed: 90 }); G.ellipse(ctx, 0, -170, 34, 30, { fill: '#E8324A', lw: 5, seed: 91 });
      G.poly(ctx, [[-10, -12], [10, -12], [0, 40]], { fill: 'rgba(220,240,255,0.9)', lw: 4, seed: 92 }); ctx.restore();
      if (t > ev.gotero) for (let i = 0; i < 3; i++) { const p = ((t - ev.gotero) * 1.8 + i / 3) % 1; G.ellipse(ctx, gx, gy + 50 + p * (900 - gy - 50) * 0.25, 10, 14, { fill: '#F4F1EA', lw: 3, seed: 93 + i }); }
      C.pill(ctx, t, ev.cuello, 'directo al cuello', 780, 760, '#19B8B2');
      BIG(ctx, t, ev.enfermo, 'ENFERMO', 780, 1240, '#E8324A', 90);
      return ['Lo alimentaban', 'con un *gotero*'];
    },
    function gira(ctx, t, a) {
      C.bg(ctx, '#3A0A1A', '#12040A');
      G.poly(ctx, [[0, 520], [200, 520], [120, 1300], [0, 1300]], { fill: '#A0182A', lw: 6, seed: 100 });
      G.poly(ctx, [[1080, 520], [880, 520], [960, 1300], [1080, 1300]], { fill: '#A0182A', lw: 6, seed: 101 });
      G.rrect(ctx, 100, 1160, 880, 60, 8, { fill: '#7A4A22', lw: 6, seed: 102 });
      C.glow(ctx, CX, 1000, 380, '255,230,150', 0.4 + 0.1 * Math.sin(t * 3));
      pollo(ctx, CX + Math.sin(t * 2) * 60, 1000, 0.8 * pop(t, a, 0.4), t, { walk: true });
      for (let i = 0; i < 6; i++) G.ellipse(ctx, 120 + i * 170, 1330 + (i % 2) * 14, 70, 80, { fill: '#0A0408', lw: 4, seed: 103 + i });
      if (t > ev.pagaba) for (let i = 0; i < 12; i++) { const p = ((t - ev.pagaba) * 0.7 + i / 12) % 1; ctx.save(); ctx.translate((i * 131) % 1000 + 40, 540 + p * 700); ctx.rotate(t * 3 + i);
        G.ellipse(ctx, 0, 0, 28, 28, { fill: '#FFD22E', lw: 5, seed: 110 + i }); C.text(ctx, '$', 0, 12, { size: 34, color: '#7A5A00', shadow: false }); ctx.restore(); }
      C.pill(ctx, t, ev.gira, 'de gira', CX, 650, '#FFD22E');
      BIG(ctx, t, ev.fortuna, 'UNA FORTUNA', CX, 760, '#FFD22E', 90);
      return ['La gente pagaba', 'para verlo: *una fortuna*'];
    },
    function cacarea(ctx, t, a) {
      granja(ctx, t);
      const [sx, sy] = shake(t, ev.gorgoteo, 14, 0.8);
      ctx.save(); ctx.translate(sx, sy); pollo(ctx, 480, 1040, 1.0 * pop(t, a, 0.4), t, { glu: t > ev.gorgoteo - 0.2 }); ctx.restore();
      if (t > ev.cacarear) C.text(ctx, '¿KIKIRI…?', 760, 700, { size: 70 * pop(t, ev.cacarear, 0.3), color: '#fff', stroke: '#0b1030', strokeW: 10 });
      BIG(ctx, t, ev.gorgoteo, 'GLU GLU', 760, 820, '#5FB8FF', 90);
      return ['Intentaba cacarear:', 'le salía *glu glu*'];
    },
    function muere(ctx, t, a) {
      C.bg(ctx, '#1A1440', '#06061A');
      for (let i = 0; i < 40; i++) { ctx.globalAlpha = 0.4 + 0.4 * Math.sin(t * 2 + i); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc((i * 137) % 1080, 560 + (i * 71) % 300, 2, 0, 7); ctx.fill(); } ctx.globalAlpha = 1;
      const on = Math.sin(t * 7) > -0.6;
      G.rrect(ctx, 600, 640, 380, 150, 18, { fill: '#2A1030', lw: 7, seed: 120 });
      C.text(ctx, 'MOTEL', 790, 740, { size: 80, color: on ? '#FF4A9A' : '#5A2A40', stroke: '#2A1030', strokeW: 6, libre: false });
      G.rrect(ctx, 80, 1150, 920, 120, 10, { fill: '#5A4A6A', lw: 6, seed: 121 });
      pollo(ctx, 400, 1120, 0.7 * pop(t, a, 0.4), t, { lying: t > ev.atragantado, glu: t < ev.atragantado });
      if (t > ev.jeringa) { ctx.save(); ctx.translate(800, 1000); ctx.rotate(-0.4); G.rrect(ctx, -90, -18, 160, 36, 8, { fill: 'rgba(220,240,255,0.9)', lw: 5, seed: 122 }); G.line(ctx, [[70, 0], [130, 0]], { lw: 5, seed: 123 }); ctx.restore();
        const k = pop(t, ev.jeringa + 0.2, 0.3); G.line(ctx, [[700, 900], [900, 1100]], { color: '#E8324A', lw: 14 * k, seed: 124 }); G.line(ctx, [[900, 900], [700, 1100]], { color: '#E8324A', lw: 14 * k, seed: 125 }); }
      return ['Se olvidaron la jeringa', 'y se *atragantó*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFD0E0', '#FFF2D8');
      for (let i = 0; i < 24; i++) { const p = ((t - a) * 0.35 + i / 24) % 1; ctx.save(); ctx.translate((i * 151) % 1080, 520 + p * 900); ctx.rotate(t * 3 + i);
        G.rrect(ctx, -10, -5, 20, 10, 2, { fill: ['#FF4A9A', '#FFD22E', '#19B8B2', '#5FB8FF'][i % 4], lw: 0, seed: 130 + i }); ctx.restore(); }
      G.rrect(ctx, 140, 640, 800, 110, 16, { fill: '#E8324A', lw: 7, seed: 140 });
      C.text(ctx, 'FESTIVAL DE MIKE', CX, 718, { size: 64, color: '#fff', stroke: '#7A0A12', strokeW: 8, libre: false });
      const vs = t > ev.vos;
      pollo(ctx, vs ? 330 : CX, 1020, (vs ? 0.65 : 0.85) * pop(t, a, 0.4), t, { walk: true });
      if (vs) { C.person(ctx, 780, 1300, 0.85 * pop(t, ev.vos, 0.4), { eyes: 'normal', mouth: 'wavy', brows: 'worried', style: { shirt: '#19B8B2' } });
        if (t > ev.cumple) { G.rrect(ctx, 880, 1160, 90, 50, 8, { fill: '#F4D8A0', lw: 5, seed: 141 }); G.line(ctx, [[925, 1160], [925, 1120]], { color: '#5FB8FF', lw: 6, seed: 142 }); } }
      BIG(ctx, t, ev.anios, 'TODOS LOS AÑOS', CX, 860, '#FFD22E', 80);
      return ['Le hacen un festival', 'y a vos *ni el cumple*'];
    },
  ]);
})();
