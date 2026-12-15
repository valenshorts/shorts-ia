// El pez payaso — LOOP (15/12): el cierre se funde con la escena 0 dibujada con el reloj t - T.
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    mentiroso: cue(0, 'mentiroso'), nemo0: cue(0, 'nemo'),
    machos: cue(1, 'machos'), todos: cue(1, 'todos'),
    anemona: cue(2, 'anémona'), hembra: cue(2, 'hembra'), jefa: cue(2, 'jefa'),
    muere: cue(3, 'muere'), llora: cue(3, 'llora'), convierte: cue(3, 'convierte'), jefa2: cue(3, 'jefa'),
    nemo: cue(4, 'nemo'), matan: cue(4, 'matan'), papa: cue(4, 'papá'), mama: cue(4, 'mamá'),
    tentaculos: cue(5, 'tentáculos'), venenosos: cue(5, 'venenosos'), baba: cue(5, 'baba'),
    macho: cue(6, 'macho'), huevos: cue(6, 'huevos'), ventila: cue(6, 'ventila'), feos: cue(6, 'feos'),
    nemo2: cue(7, 'nemo'), papa2: cue(7, 'papá'), mama2: cue(7, 'mamá'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  const OR = '#FF7A1A', WH = '#FFFFFF', BK = '#1A1A22';
  function arrecife(ctx, t, top = '#38C2E0', bot = '#0A4A78') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 14; i++) { const p = ((t * (0.08 + (i % 3) * 0.03) + i * 0.17) % 1 + 1) % 1;
      G.ellipse(ctx, (i * 211) % 1080 + Math.sin(t * 2 + i) * 14, 1450 - p * 1000, 7 + (i % 3) * 4, 7 + (i % 3) * 4, { fill: 'rgba(230,250,255,0.35)', lw: 3, seed: 30 + i }); }
    G.poly(ctx, [[-60, 1340], [200, 1300], [500, 1330], [800, 1295], [1140, 1320], [1140, 2000], [-60, 2000]], { fill: '#E8D49A', lw: 6, seed: 20 });
    for (let i = 0; i < 4; i++) { const x = 60 + i * 320; G.ellipse(ctx, x, 1320, 60, 40, { fill: ['#FF8AB0', '#B08AFF', '#FFB86A', '#7AD88A'][i], lw: 5, seed: 21 + i }); }
  }
  function anemona(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 40, 220, 70, { fill: '#B04A8A', lw: 6, seed: 60 });
    for (let i = 0; i < 15; i++) { const bx = -200 + i * 28.5, pts = [];
      for (let k = 0; k <= 5; k++) pts.push([bx + Math.sin(t * 1.8 + i * 0.7 + k * 0.6) * (6 + k * 7), 30 - k * 55]);
      G.line(ctx, pts, { color: i % 2 ? '#FF8AD0' : '#FFB0E0', lw: 22, seed: 61 + i });
      G.ellipse(ctx, pts[5][0], pts[5][1], 14, 14, { fill: '#FFD0F0', lw: 4, seed: 80 + i }); }
    ctx.restore();
  }
  // pez payaso de costado. o: { mood, fem (moño y pestañas), bigote, crown, flip, dead, fan }
  function payaso(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s); ctx.rotate(Math.sin(t * 2.6) * 0.05);
    const tw = Math.sin(t * 9) * 0.25;
    ctx.save(); ctx.translate(150, 0); ctx.rotate(tw);
    G.poly(ctx, [[0, 0], [110, -80], [90, 0], [110, 80]], { fill: OR, lw: 7, seed: 100 }); ctx.restore();
    G.poly(ctx, [[-40, -100], [40, -150], [100, -90]], { fill: OR, lw: 6, seed: 101 });
    G.ellipse(ctx, 0, 0, 170, 105, { fill: OR, lw: 7, seed: 102 });
    // franjas blancas con borde negro
    for (const [bx, w] of [[-95, 34], [10, 40], [120, 26]]) {
      ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 166, 101, 0, 0, Math.PI * 2); ctx.clip();
      G.rrect(ctx, bx - w / 2, -120, w, 240, 14, { fill: WH, lw: 6, seed: 103 + bx }); ctx.restore(); }
    const fan = o.fan ? Math.sin(t * 14) * 0.5 : Math.sin(t * 5) * 0.2;
    ctx.save(); ctx.translate(20, 40); ctx.rotate(0.5 + fan); G.ellipse(ctx, 0, 40, 26, 50, { fill: '#FF9A4A', lw: 5, seed: 110 }); ctx.restore();
    // cara
    if (o.dead) { G.line(ctx, [[-130, -40], [-90, 0]], { lw: 7, seed: 111 }); G.line(ctx, [[-130, 0], [-90, -40]], { lw: 7, seed: 112 }); }
    else { G.ellipse(ctx, -110, -22, 30, 32, { fill: WH, lw: 5, seed: 113 }); G.ellipse(ctx, -116 + Math.sin(t * 1.4) * 4, -20, 14, 16, { fill: BK, lw: 0, seed: 114 });
      if (o.fem) for (let k = 0; k < 3; k++) G.line(ctx, [[-130 + k * 14, -52], [-138 + k * 16, -72]], { lw: 5, seed: 115 + k }); }
    const m = o.mood || 'smug';
    if (m === 'smug') G.line(ctx, [[-168, 30], [-140, 40], [-118, 24]], { lw: 6, seed: 120 });
    else if (m === 'o') G.ellipse(ctx, -150, 34, 14, 18, { fill: '#7A1A2A', lw: 4, seed: 121 });
    else G.line(ctx, [[-168, 24], [-142, 44], [-116, 28]], { lw: 6, seed: 122 });
    if (o.fem) { G.ellipse(ctx, -150, 34, 14, 9, { fill: '#E8324A', lw: 3, seed: 123 });
      ctx.save(); ctx.translate(-40, -110); G.poly(ctx, [[0, 0], [-50, -34], [-50, 34]], { fill: '#FF4A9A', lw: 5, seed: 124 }); G.poly(ctx, [[0, 0], [50, -34], [50, 34]], { fill: '#FF4A9A', lw: 5, seed: 125 }); G.ellipse(ctx, 0, 0, 14, 14, { fill: '#FF8AC0', lw: 4, seed: 126 }); ctx.restore(); }
    if (o.bigote) { G.line(ctx, [[-170, 14], [-140, 6], [-110, 16]], { color: '#3A2A1A', lw: 12, seed: 127 }); }
    if (o.crown) { ctx.save(); ctx.translate(-20, -140); G.poly(ctx, [[-60, 20], [-60, -40], [-30, -10], [0, -50], [30, -10], [60, -40], [60, 20]], { fill: '#FFD22E', lw: 6, seed: 128 }); ctx.restore(); }
    ctx.restore();
  }
  function huevitos(ctx, x, y, t, n, feo) {
    for (let i = 0; i < n; i++) { const gx = x + (i % 5) * 34 - 70 + (Math.floor(i / 5) % 2) * 17, gy = y - Math.floor(i / 5) * 30;
      const isFeo = feo && i === 7;
      G.ellipse(ctx, gx, gy + Math.sin(t * 3 + i) * 2, 15, 13, { fill: isFeo ? '#8A9A4A' : '#FFB04A', lw: 4, seed: 200 + i });
      if (!isFeo) G.ellipse(ctx, gx - 3, gy - 3, 4, 4, { fill: BK, lw: 0, seed: 220 + i }); }
  }
  function hookDibujo(ctx, t) {
    arrecife(ctx, t);
    anemona(ctx, CX, 1300, 1.2, t);
    G.rays(ctx, CX, 950, { n: 14, r0: 260, r1: 1100, color: '#FFF2C0', lw: 10, alpha: 0.18, spin: t * 0.3 });
    const [sx, sy] = shake(t, ev.mentiroso, 22);
    payaso(ctx, CX + Math.sin(t * 1.1) * 60 + sx, 930 + Math.sin(t * 1.7) * 30 + sy, 1.35, t, { mood: 'smug' });
  }
  const HEAD = ['El más mentiroso del mar', 'Este hijo de p#ta *nos mintió*'];
  C.film([
    function hook(ctx, t) {
      hookDibujo(ctx, t);
      BIG(ctx, t, ev.mentiroso, 'MENTIROSO', CX, 650, '#FFD22E', 115);
      return ['El más mentiroso del mar', 'Este hijo de p#ta *nos mintió*', -5];
    },
    function machos(ctx, t, a) {
      arrecife(ctx, t);
      for (let i = 0; i < 5; i++) { const t0 = a + 0.15 + i * 0.2, x = 180 + i * 180, y = 960 + (i % 2) * 150;
        payaso(ctx, x + Math.sin(t + i) * 14, y, 0.42 * pop(t, t0, 0.4), t + i, { mood: 'happy', bigote: true });
        if (t > ev.machos) C.text(ctx, '♂', x, y - 90, { size: 70 * pop(t, ev.machos + i * 0.08, 0.3), color: '#5FB8FF', stroke: '#0b1030', strokeW: 8, libre: false }); }
      BIG(ctx, t, ev.todos, 'TODOS MACHOS', CX, 700, '#5FB8FF', 95);
      return ['Al nacer:', 'todos *machos*'];
    },
    function jefa(ctx, t, a) {
      arrecife(ctx, t);
      anemona(ctx, CX, 1310, 1.0, t);
      payaso(ctx, CX + Math.sin(t * 0.9) * 40, 900, 0.9 * pop(t, ev.hembra - 0.2, 0.5), t, { mood: 'smug', fem: true, crown: t > ev.jefa });
      for (let i = 0; i < 3; i++) payaso(ctx, 180 + i * 360, 1180 - (i % 2) * 60, 0.35 * pop(t, a + i * 0.15, 0.4), t + i * 2, { mood: 'happy', bigote: true, flip: i === 2 });
      if (t > ev.jefa) C.pill(ctx, t, ev.jefa, 'la jefa', CX, 680, '#FF4A9A');
      return ['Manda la más grande:', 'la *hembra*'];
    },
    function cambia(ctx, t, a) {
      arrecife(ctx, t, '#5AA8C8', '#183A5A');
      const up = out(t, ev.muere, 1.4);
      payaso(ctx, 300, lerp(900, 640, up), 0.55, t, { dead: t > ev.muere, fem: true, mood: 'o' });
      ctx.save(); ctx.globalAlpha = 1; const spin = out(t, ev.convierte - 0.1, 0.7);
      ctx.translate(700, 1050); ctx.rotate(spin * Math.PI * 4); ctx.translate(-700, -1050);
      payaso(ctx, 700, 1050, 0.8 * pop(t, a, 0.4), t, { mood: spin > 0.5 ? 'happy' : 'smug', fem: spin > 0.5, bigote: spin <= 0.5, crown: t > ev.jefa2 });
      ctx.restore();
      if (spin > 0 && spin < 1) for (let i = 0; i < 8; i++) G.star(ctx, 700 + Math.cos(i * 0.8 + t * 5) * 230, 1050 + Math.sin(i * 0.8 + t * 5) * 200, 22, { fill: '#FFD22E', rot: t * 4 });
      if (t > ev.llora && t < ev.convierte) C.pill(ctx, t, ev.llora, 'no llora', 700, 820, '#5FB8FF');
      BIG(ctx, t, ev.convierte + 0.4, 'AHORA ES HEMBRA', CX, 1270, '#FF4A9A', 80);
      return ['Si se muere la hembra,', 'el macho se *convierte*'];
    },
    function nemo(ctx, t, a) {
      C.bg(ctx, '#12162A', '#05060F');
      // pantalla de cine
      G.rrect(ctx, 90, 640, 900, 620, 16, { fill: '#2A9CC8', lw: 10, seed: 300 });
      for (let i = 0; i < 6; i++) G.ellipse(ctx, 160 + i * 150, 1240, 40, 22, { fill: '#E8D49A', lw: 4, seed: 301 + i });
      const sw = out(t, ev.mama - 0.2, 0.6);
      ctx.save(); ctx.beginPath(); ctx.rect(90, 640, 900, 620); ctx.clip();
      payaso(ctx, CX, 950, 0.95 * pop(t, a, 0.4), t, { mood: sw > 0.5 ? 'happy' : 'o', bigote: sw < 0.5, fem: sw >= 0.5, flip: true });
      ctx.restore();
      for (let i = 0; i < 7; i++) G.ellipse(ctx, 80 + i * 155, 1340 + (i % 2) * 10, 60, 70, { fill: '#0A0C18', lw: 4, seed: 320 + i });
      if (t > ev.papa && t < ev.mama - 0.2) C.pill(ctx, t, ev.papa, 'papá', CX, 700, '#5FB8FF');
      BIG(ctx, t, ev.mama, '¡MAMÁ!', CX, 720, '#FF4A9A', 120);
      return ['En Nemo el papá', 'tendría que ser *la mamá*'];
    },
    function anemona_(ctx, t, a) {
      arrecife(ctx, t, '#2AA8C8', '#0A3A68');
      anemona(ctx, CX, 1300, 1.35, t);
      payaso(ctx, CX + Math.sin(t * 1.4) * 90, 1000 + Math.sin(t * 2.1) * 30, 0.6 * pop(t, a, 0.4), t, { mood: 'smug' });
      if (t > ev.baba) for (let i = 0; i < 10; i++) { const an = i * 0.63 + t * 2; G.ellipse(ctx, CX + Math.sin(t * 1.4) * 90 + Math.cos(an) * 170, 1000 + Math.sin(an) * 110, 10, 10, { fill: 'rgba(180,255,200,0.7)', lw: 3, seed: 400 + i }); }
      // otro pez que se acerca y se electrocuta
      const zx = lerp(1250, 830, out(t, ev.tentaculos, 0.8)), zap = t > ev.venenosos;
      ctx.save(); ctx.translate(zx, 820); ctx.scale(-0.4, 0.4); G.ellipse(ctx, 0, 0, 150, 90, { fill: '#7AA8FF', lw: 7, seed: 410 }); G.ellipse(ctx, -90, -20, 22, 22, { fill: '#fff', lw: 4, seed: 411 }); ctx.restore();
      if (zap) for (let i = 0; i < 3; i++) G.line(ctx, [[zx - 40 + i * 40, 740], [zx - 20 + i * 40, 790], [zx - 50 + i * 40, 810], [zx - 10 + i * 40, 880]], { color: '#FFE040', lw: 7, seed: 420 + i + Math.floor(t * 10) });
      C.pill(ctx, t, ev.baba, 'baba protectora', CX, 680, '#7AD88A');
      return ['Vive entre tentáculos', '*venenosos*'];
    },
    function huevos(ctx, t, a) {
      arrecife(ctx, t);
      G.ellipse(ctx, 700, 1240, 200, 60, { fill: '#8A8A9A', lw: 6, seed: 500 });
      const comido = t > ev.feos + 0.3;
      huevitos(ctx, 700, 1200, t, comido ? 7 : 8, true);
      const ir = out(t, ev.feos - 0.2, 0.4), back = out(t, ev.feos + 0.4, 0.5);
      payaso(ctx, lerp(360, 600, ir * (1 - back)), lerp(980, 1080, ir * (1 - back)), 0.65 * pop(t, a, 0.4), t, { mood: ir > 0.5 && !back ? 'o' : 'happy', bigote: true, fan: t > ev.ventila, flip: true });
      if (t > ev.ventila) for (let i = 0; i < 5; i++) { const p = ((t * 1.5 + i / 5) % 1); G.line(ctx, [[480 + p * 160, 1000 + i * 30], [540 + p * 160, 1000 + i * 30]], { color: 'rgba(255,255,255,0.7)', lw: 5, seed: 510 + i }); }
      C.pill(ctx, t, ev.macho, 'papá niñero', 360, 760, '#5FB8FF');
      if (t > ev.feos) C.pill(ctx, t, ev.feos, 'los feos: al buche', 700, 880, '#8A9A4A');
      return ['El macho cuida', 'los *huevos*'];
    },
    function cierre(ctx, t, a, b) {
      arrecife(ctx, t, '#5A8AC8', '#18285A');
      payaso(ctx, CX + Math.sin(t * 1.2) * 40, 960, 0.95 * pop(t, a, 0.4), t, { mood: 'happy', bigote: true, fem: t > ev.mama2 });
      if (t > ev.papa2) C.text(ctx, 'PAPÁ = MAMÁ', CX, 700, { size: 90 * pop(t, ev.papa2, 0.35), color: '#FF4A9A', stroke: '#0b1030', strokeW: 14 });
      const k = ease.inOutQuad(clamp((t - (b - 0.9)) / 0.85));
      if (k > 0) { ctx.save(); ctx.globalAlpha = k; hookDibujo(ctx, t - b); ctx.restore(); }
      return [HEAD[0], HEAD[1]];
    },
  ], { loop: true });
})();
