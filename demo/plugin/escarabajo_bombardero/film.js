// El escarabajo bombardero: chorro a casi 100 °C por la cola. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    chorro: cue(0, 'chorro'), hirviendo: cue(0, 'hirviendo'), orto: cue(0, 'orto'),
    quimicos: cue(1, 'químicos'), molestas: cue(1, 'molestás'), mezcla: cue(1, 'mezcla'),
    explota: cue(2, 'explota'), cien: cue(2, 'cien'), pava: cue(2, 'pava'),
    chorro2: cue(3, 'chorro'), cientos: cue(3, 'cientos'), segundo: cue(3, 'segundo'), ametralladora: cue(3, 'ametralladora'),
    apunta: cue(4, 'apunta'), gira: cue(4, 'gira'), cara: cue(4, 'cara'),
    sapos: cue(5, 'sapos'), tragan: cue(5, 'tragan'), explota2: cue(5, 'explota'), vomita: cue(5, 'vomita'),
    sale: cue(6, 'sale'), vivo: cue(6, 'vivo'), horas: cue(6, 'horas'),
    gana: cue(7, 'gana'), pedos: cue(7, 'pedos'), chinchon: cue(7, 'chinchón'), abuela: cue(7, 'abuela'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  function suelo(ctx, t, top = '#FFE2A8', bot = '#F4C878') {
    C.bg(ctx, top, bot);
    G.poly(ctx, [[-60, 1230], [1140, 1215], [1140, 2000], [-60, 2000]], { fill: '#B8864A', lw: 6, seed: 10 });
    for (let i = 0; i < 9; i++) G.ellipse(ctx, 60 + i * 125, 1270 + (i % 3) * 20, 16, 10, { fill: '#8A6A3A', lw: 3, seed: 11 + i });
    for (let i = 0; i < 5; i++) { const x = 80 + i * 240; G.line(ctx, [[x, 1225], [x - 20, 1100], [x - 10, 1060]], { color: '#5A9A3A', lw: 8, seed: 20 + i }); G.line(ctx, [[x, 1225], [x + 30, 1120]], { color: '#5A9A3A', lw: 8, seed: 25 + i }); }
  }
  // escarabajo de costado mirando a la izquierda; la cola (derecha) gira con o.aim (radianes)
  function bicho(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const w = o.walk ? Math.sin(t * 14) : 0;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    for (let i = 0; i < 3; i++) { const lx = -60 + i * 60, ph = (i % 2 ? 1 : -1) * w;
      G.line(ctx, [[lx, 30], [lx - 30 + ph * 20, 90], [lx - 50 + ph * 20, 100]], { lw: 8, seed: 30 + i }); }
    ctx.save(); ctx.translate(110, 0); ctx.rotate(o.aim || 0);
    G.ellipse(ctx, 40, 0, 110, 75, { fill: '#2A3A6A', lw: 7, seed: 40 });
    G.line(ctx, [[-30, -60], [-30, 60]], { color: '#1A2448', lw: 5, seed: 41 });
    G.ellipse(ctx, 145, 0, 18, 22, { fill: '#E8803A', lw: 5, seed: 42 });
    ctx.restore();
    G.ellipse(ctx, -40, -5, 80, 62, { fill: '#E8803A', lw: 7, seed: 43 });
    G.ellipse(ctx, -130, 0, 48, 42, { fill: '#C8602A', lw: 6, seed: 44 });
    G.line(ctx, [[-160, -30], [-210, -90 + Math.sin(t * 6) * 10]], { lw: 5, seed: 45 }); G.line(ctx, [[-150, -35], [-180, -100 + Math.sin(t * 6 + 1) * 10]], { lw: 5, seed: 46 });
    G.ellipse(ctx, -145, -10, 14, 16, { fill: '#fff', lw: 4, seed: 47 }); G.ellipse(ctx, -150, -8, 7, 8, { fill: '#111', lw: 0, seed: 48 });
    if (o.mood === 'smug') G.line(ctx, [[-165, -30], [-130, -24]], { lw: 5, seed: 49 });
    ctx.restore();
  }
  // chorro caliente desde (x,y) en dirección ang; pulsos = gotitas separadas
  function chorro(ctx, x, y, ang, t, len = 600, pulsos = false) {
    const n = 18;
    for (let i = 0; i < n; i++) { let p = ((t * 2.4 + i / n) % 1); if (pulsos) p = Math.floor(p * 9) / 9;
      const d = p * len, sp = Math.sin(i * 7.3) * 0.12 * p;
      const px = x + Math.cos(ang + sp) * d, py = y + Math.sin(ang + sp) * d;
      G.ellipse(ctx, px, py, 10 + p * 18, 10 + p * 18, { fill: i % 3 ? 'rgba(255,240,200,0.8)' : 'rgba(255,170,60,0.8)', lw: 3, seed: 60 + i, alpha: 1 - p * 0.6 }); }
    for (let i = 0; i < 5; i++) { const p = ((t * 0.8 + i / 5) % 1); C.glow(ctx, x + Math.cos(ang) * len * 0.6 + Math.sin(i) * 60, y - p * 200, 90, '255,255,255', 0.25 * (1 - p)); }
  }
  function sapo(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const puff = o.puff ? 1 + 0.12 * Math.abs(Math.sin(t * 18)) : 1;
    G.ellipse(ctx, 0, 0, 230 * puff, 160 * puff, { fill: '#7AA84A', lw: 8, seed: 80 });
    for (let i = 0; i < 6; i++) G.ellipse(ctx, -120 + i * 50, -40 + (i % 2) * 60, 16, 12, { fill: '#5A8A3A', lw: 0, seed: 81 + i });
    G.ellipse(ctx, -110, -150, 55, 55, { fill: '#7AA84A', lw: 7, seed: 90 }); G.ellipse(ctx, 110, -150, 55, 55, { fill: '#7AA84A', lw: 7, seed: 91 });
    G.ellipse(ctx, -110, -150, 30, 30, { fill: '#fff', lw: 4, seed: 92 }); G.ellipse(ctx, 110, -150, 30, 30, { fill: '#fff', lw: 4, seed: 93 });
    const eyeR = o.sick ? 6 : 14;
    G.ellipse(ctx, -110, -150, eyeR, eyeR, { fill: '#111', lw: 0, seed: 94 }); G.ellipse(ctx, 110, -150, eyeR, eyeR, { fill: '#111', lw: 0, seed: 95 });
    const mo = o.mouth || 0;
    G.ellipse(ctx, 0, 40, 160, 20 + 90 * mo, { fill: '#5A1A2A', lw: 6, seed: 96 });
    if (o.sick) G.ellipse(ctx, -60, -60, 50, 20, { fill: '#B8D84A', lw: 0, seed: 97, alpha: 0.6 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      suelo(ctx, t);
      const [sx, sy] = shake(t, ev.hirviendo, 26);
      ctx.save(); ctx.translate(sx, sy);
      bicho(ctx, 330, 1050, 1.25, t, { aim: -0.5, mood: 'smug' });
      chorro(ctx, 330 + 1.25 * 290, 1050 - 1.25 * 90, -0.55, t, 560);
      ctx.restore();
      BIG(ctx, t, ev.hirviendo, '100°', 760, 700, '#E8324A', 160);
      return ['Por la cola, ojo', 'Este s#rete *tira agua hirviendo*'];
    },
    function quimicos(ctx, t, a) {
      C.bg(ctx, '#1A2448', '#0A1028');
      bicho(ctx, CX, 1020, 1.7 * pop(t, a, 0.4), t, {});
      const m = out(t, ev.mezcla, 0.8);
      const ax = lerp(CX + 110, CX + 220, m), bx = lerp(CX + 330, CX + 220, m);
      G.ellipse(ctx, ax, 1010, 46, 46, { fill: '#5FB8FF', lw: 5, seed: 100, alpha: 1 - m * 0.5 });
      G.ellipse(ctx, bx, 1010, 46, 46, { fill: '#7AD88A', lw: 5, seed: 101, alpha: 1 - m * 0.5 });
      if (m > 0.9) { C.glow(ctx, CX + 220, 1010, 180 + 30 * Math.sin(t * 20), '255,150,60', 0.7); }
      if (t > ev.quimicos) { C.text(ctx, 'A', CX + 110, 880, { size: 70, color: '#5FB8FF', stroke: '#0b1030', strokeW: 8, libre: false }); C.text(ctx, 'B', CX + 330, 880, { size: 70, color: '#7AD88A', stroke: '#0b1030', strokeW: 8, libre: false }); }
      C.pill(ctx, t, ev.quimicos, 'dos químicos separados', CX, 680, '#5FB8FF');
      BIG(ctx, t, ev.mezcla, 'LOS MEZCLA', CX, 1250, '#FFB020', 90);
      return ['Dos químicos en la cola', 'y cuando lo jodés, *los mezcla*'];
    },
    function cien(ctx, t, a) {
      suelo(ctx, t, '#FFD0A0', '#FF9A6A');
      // termómetro
      const lvl = out(t, ev.explota, 1.4);
      G.rrect(ctx, 150, 640, 90, 540, 45, { fill: '#fff', lw: 7, seed: 110 }); G.ellipse(ctx, 195, 1190, 75, 75, { fill: '#E8324A', lw: 7, seed: 111 });
      if (lvl > 0.01) G.rrect(ctx, 172, 1170 - 500 * lvl, 46, 500 * lvl, 23, { fill: '#E8324A', lw: 0, seed: 112 });
      C.count(ctx, t, ev.cien - 0.6, 100, 470, 760, { suf: '°', size: 130, color: '#E8324A' });
      // pava hirviendo
      ctx.save(); ctx.translate(700, 1080); const jig = t > ev.pava ? Math.sin(t * 40) * 4 : 0; ctx.translate(jig, 0);
      G.ellipse(ctx, 0, 0, 170, 130, { fill: '#C8CCD8', lw: 7, seed: 120 }); G.poly(ctx, [[150, -20], [270, -110], [250, -70], [160, 30]], { fill: '#C8CCD8', lw: 6, seed: 121 });
      G.line(ctx, [[-110, -100], [-60, -190], [60, -190], [110, -100]], { lw: 10, seed: 122 }); ctx.restore();
      if (t > ev.pava) for (let i = 0; i < 5; i++) { const p = ((t * 1.2 + i / 5) % 1); C.glow(ctx, 970 - p * 40, 960 - p * 260, 70, '255,255,255', 0.5 * (1 - p)); }
      if (t > ev.pava) C.text(ctx, '¡FIIIU!', 760, 870, { size: 70 * pop(t, ev.pava, 0.3), color: '#fff', stroke: '#0b1030', strokeW: 10 });
      return ['Sale a casi', '*cien grados*'];
    },
    function ametralladora(ctx, t, a) {
      suelo(ctx, t);
      const [sx, sy] = shake(t, ev.ametralladora, 10, 2.0);
      ctx.save(); ctx.translate(sx * 0.5, sy * 0.5);
      bicho(ctx, 300, 1060, 1.1 * pop(t, a, 0.4), t, { aim: -0.2 });
      if (t > ev.chorro2) chorro(ctx, 300 + 1.1 * 290, 1060 - 1.1 * 30, -0.22, t * 2.5, 620, true);
      ctx.restore();
      if (t > ev.cientos) C.text(ctx, 'PA PA PA PA', CX, 820, { size: 80 * pop(t, ev.cientos, 0.3), color: '#FFB020', stroke: '#0b1030', strokeW: 12 });
      C.pill(ctx, t, ev.segundo, 'cientos por segundo', CX, 680, '#E8324A');
      return ['No es un chorro:', 'es una *ametralladora*'];
    },
    function apunta(ctx, t, a) {
      suelo(ctx, t);
      const ang = t < ev.gira ? -0.4 : -0.4 + Math.sin((t - ev.gira) * 2.2) * 1.3;
      const aimFinal = t > ev.cara - 0.3 ? -0.9 : ang;
      bicho(ctx, 330, 1100, 1.0 * pop(t, a, 0.4), t, { aim: aimFinal, mood: 'smug' });
      const ox = 330 + 110 + Math.cos(aimFinal) * 185, oy = 1100 + Math.sin(aimFinal) * 185;
      chorro(ctx, ox, oy, aimFinal - 0.1, t, 480);
      const hit = t > ev.cara;
      C.person(ctx, 820, 1330, 0.85 * pop(t, a + 0.2, 0.4), { eyes: hit ? 'closed' : 'normal', mouth: hit ? 'open' : 'smile', sweat: hit, blush: hit ? 1 : 0, style: { shirt: '#19B8B2' } });
      if (hit) C.glow(ctx, 820, 830, 160, '255,170,60', 0.6);
      C.pill(ctx, t, ev.apunta, 'apunta', 330, 700, '#FFD22E');
      BIG(ctx, t, ev.cara, '¡EN LA CARA!', CX, 700, '#E8324A', 90);
      return ['Gira la cola', 'y *apunta*'];
    },
    function sapo_(ctx, t, a) {
      suelo(ctx, t, '#C8E8B8', '#8AC07A');
      const tragado = t > ev.tragan + 0.3, vom = t > ev.vomita;
      const mo = !tragado ? clamp((t - ev.tragan + 0.3) / 0.3) : vom ? 0.5 + 0.5 * Math.abs(Math.sin(t * 8)) : 0.05;
      sapo(ctx, 600, 1050, 1.15 * pop(t, a, 0.4), t, { mouth: mo, puff: tragado && !vom, sick: t > ev.explota2 });
      if (!tragado) bicho(ctx, lerp(300, 560, clamp((t - ev.tragan) / 0.3)), 1120, 0.4, t, { walk: true });
      if (tragado && !vom) for (let i = 0; i < 4; i++) { const p = ((t * 3 + i / 4) % 1); C.glow(ctx, 600 + Math.sin(i * 2) * 120, 1050 + Math.cos(i * 3) * 60, 60 + p * 60, '255,200,80', 0.6 * (1 - p)); }
      if (vom) { const p = clamp((t - ev.vomita) / 0.6); bicho(ctx, lerp(600, 260, p), lerp(1100, 1180, p) - Math.sin(p * Math.PI) * 120, 0.4, t, {}); }
      C.pill(ctx, t, ev.sapos, 'el sapo se lo traga', CX, 680, '#7AA84A');
      BIG(ctx, t, ev.explota2, 'BUM BUM', 300, 820, '#FFB020', 90);
      BIG(ctx, t, ev.vomita, 'BLAAAH', 820, 820, '#7AD88A', 80);
      return ['Explota adentro', 'hasta que *lo vomita*'];
    },
    function vivo(ctx, t, a) {
      suelo(ctx, t);
      sapo(ctx, 800, 1080, 0.7, t, { mouth: 0.15, sick: true });
      bicho(ctx, lerp(560, 200, out(t, ev.sale, 2.0)), 1150, 0.75 * pop(t, a, 0.4), t, { walk: true, mood: 'smug' });
      // reloj
      const h = out(t, ev.horas - 0.8, 1.2);
      ctx.save(); ctx.translate(300, 820); G.ellipse(ctx, 0, 0, 120, 120, { fill: '#fff', lw: 8, seed: 130 });
      ctx.rotate(h * Math.PI * 2 * 2 * 0.9); G.line(ctx, [[0, 0], [0, -95]], { lw: 8, seed: 131 }); ctx.restore();
      ctx.save(); ctx.translate(300, 820); ctx.rotate(h * Math.PI * 0.6); G.line(ctx, [[0, 0], [0, -60]], { lw: 10, seed: 132 }); ctx.restore();
      if (t > ev.horas) C.text(ctx, 'CASI 2 HORAS', 300, 1000, { size: 56 * pop(t, ev.horas, 0.3), color: '#FFD22E', stroke: '#0b1030', strokeW: 10 });
      BIG(ctx, t, ev.vivo, '¡VIVO!', 760, 700, '#7AD88A', 110);
      return ['Sale caminando,', '*vivo*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE6C8', '#F4C8A0');
      G.rrect(ctx, 80, 1120, 920, 50, 12, { fill: '#2A7A4A', lw: 7, seed: 140 });
      const vs = t > ev.chinchon - 0.2;
      if (!vs) { sapo(ctx, 720, 1040, 0.55, t, { mouth: 0.1, sick: true }); bicho(ctx, 330, 1060, 0.8 * pop(t, a, 0.4), t, { aim: -0.3, mood: 'smug' }); BIG(ctx, t, ev.gana, 'GANA', 330, 760, '#FFD22E', 100); }
      else {
        C.person(ctx, 300, 1300, 0.85 * pop(t, ev.chinchon - 0.2, 0.4), { eyes: 'normal', mouth: 'wavy', brows: 'worried', style: { shirt: '#19B8B2' } });
        C.person(ctx, 780, 1300, 0.85 * pop(t, ev.abuela - 0.2, 0.4), { eyes: 'happy', mouth: 'grin', style: { shirt: '#C8A0E0', hair: '#E6E6E6', hairStyle: 'bun' } });
        for (let i = 0; i < 5; i++) { ctx.save(); ctx.translate(680 + i * 40, 1050); ctx.rotate(-0.4 + i * 0.2); G.rrect(ctx, -30, -45, 60, 90, 8, { fill: '#fff', lw: 4, seed: 150 + i }); ctx.restore(); }
        BIG(ctx, t, ev.abuela, 'TU ABUELA: 1 · VOS: 0', CX, 720, '#FFD22E', 64);
      }
      return ['Le gana a un sapo', 'con *pedos*'];
    },
  ]);
})();
