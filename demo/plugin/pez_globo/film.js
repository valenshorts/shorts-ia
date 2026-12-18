// Pez globo (pedido de un seguidor que mandó regalos en TikTok). Termina en el chiste hacia el espectador (sin loop).
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530). Titulares con curvas de GSAP (C.film titular 'gsap').
// PEDIDO: el nombre del seguidor va SOLO en pantalla (la voz no lo dice), así se completa sin volver a pagar la voz.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const PEDIDO = '@____';   // ← poner acá el usuario del seguidor de los regalos (ej: '@juancruz') y volver a armar
  const ev = {
    venenoso: cue(0, 'venenoso'), comer: cue(0, 'comer', 0.9),
    asusta: cue(1, 'asusta'), traga: cue(1, 'traga'), boludo: cue(1, 'boludo'), infla: cue(1, 'infla'), pinches: cue(1, 'pinches'),
    tetro: cue(2, 'tetrodotoxina'), mil: cue(2, 'mil'), cianuro: cue(2, 'cianuro'), concha: cue(2, 'concha'),
    treinta: cue(3, 'treinta'), antidoto: cue(3, 'antídoto'),
    paraliza: cue(4, 'paraliza'), despierto: cue(4, 'despierto'), putear: cue(4, 'putear'),
    fugu: cue(5, 'fugu'), corta: cue(5, 'corta'), licencia: cue(5, 'licencia'),
    veneno: cue(6, 'veneno', 0.1), bacterias: cue(6, 'bacterias'), pecera: cue(6, 'pecera'), nadie: cue(6, 'nadie'), chanta: cue(6, 'chanta'),
    mina: cue(7, 'mina'), arena: cue(7, 'arena'), metros: cue(7, 'metros'), semana: cue(7, 'semana'), romantico: cue(7, 'romántico'),
    regalos: cue(8, 'regalos'), pescado: cue(8, 'pescado'), hola: cue(8, 'hola'), tres: cue(8, 'tres'), papafrita: cue(8, 'papafrita'),
  };
  const INK = '#0b1030', BODY = '#E8C860', BELLY = '#FFF2C8', SPOT = '#8A6A2A', SEA1 = '#1E6E9A', SEA2 = '#0A2848';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // fondo de mar con rayos de luz y burbujitas que suben siempre
  function mar(ctx, t, top = SEA1, bot = SEA2) {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 4; i++) { ctx.save(); ctx.globalAlpha = 0.07 + 0.04 * Math.sin(t * 0.8 + i); ctx.fillStyle = '#fff';
      const x = 120 + i * 260 + Math.sin(t * 0.4 + i) * 40; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 140, 0); ctx.lineTo(x + 330, 1920); ctx.lineTo(x + 190, 1920); ctx.fill(); ctx.restore(); }
    for (let i = 0; i < 12; i++) { const p = ((t * 0.18) + i / 12) % 1, x = 60 + (i * 83) % 960 + Math.sin(t * 2 + i) * 14, r = 7 + (i % 3) * 4;
      G.ellipse(ctx, x, 1420 - p * 900, r, r, { fill: 'rgba(255,255,255,0.25)', lw: 2, seed: 40 + i }); }
  }
  // arena del fondo
  const piso = (ctx, y = 1330) => G.poly(ctx, [[-100, y], [300, y - 26], [700, y + 10], [1180, y - 20], [1180, 2000], [-100, 2000]], { fill: '#E8D49A', lw: 7, seed: 30 });

  // el pez globo de costado, mira a la derecha (o.flip mira a la izquierda).
  // o.inf 0..1 inflado (los pinches salen al inflarse), o.mood: 'smug' | 'scared' | 'angry' | 'happy' | 'tired' | 'love', o.chew, o.mouth 0..1
  function pez(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const inf = clamp(o.inf || 0), sd = o.seed || 0;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s); ctx.rotate(Math.sin(t * 2 + sd) * 0.05);
    const rx = lerp(170, 235, inf), ry = lerp(115, 225, inf);
    // cola y aleta de arriba que se mueven siempre
    ctx.save(); ctx.translate(-rx + 10, 0); ctx.rotate(Math.sin(t * 8 + sd) * 0.25);
    G.poly(ctx, [[0, 0], [-95, -70], [-75, 0], [-95, 70]], { fill: o.col || BODY, lw: 7, seed: 60 + sd }); ctx.restore();
    ctx.save(); ctx.translate(-30, -ry + 12); ctx.rotate(Math.sin(t * 6 + sd) * 0.2);
    G.poly(ctx, [[0, 0], [-60, -55], [30, -8]], { fill: o.col || BODY, lw: 6, seed: 61 + sd }); ctx.restore();
    // pinches
    const sp = clamp((inf - 0.45) / 0.55);
    if (sp > 0) for (let i = 0; i < 18; i++) { const an = i / 18 * Math.PI * 2, L = 46 * sp;
      const bx = Math.cos(an) * rx * 0.97, by = Math.sin(an) * ry * 0.97, nx = Math.cos(an + 1.57) * 12, ny = Math.sin(an + 1.57) * 12;
      G.poly(ctx, [[bx + nx, by + ny], [bx + Math.cos(an) * L, by + Math.sin(an) * L], [bx - nx, by - ny]], { fill: '#F4E4A0', lw: 5, seed: 70 + i }); }
    // cuerpo, panza y manchitas
    G.ellipse(ctx, 0, 0, rx, ry, { fill: o.col || BODY, lw: 8, seed: 62 + sd });
    G.ellipse(ctx, 10, ry * 0.42, rx * 0.78, ry * 0.5, { fill: BELLY, lw: 0, seed: 63 + sd });
    for (let i = 0; i < 7; i++) G.ellipse(ctx, -rx * 0.6 + (i * 53) % (rx * 1.2), -ry * 0.55 + (i * 37) % (ry * 0.5), 10, 9, { fill: SPOT, lw: 0, seed: 64 + i });
    // aleta del costado
    ctx.save(); ctx.translate(30, 20); ctx.rotate(Math.sin(t * 9 + sd) * 0.4);
    G.ellipse(ctx, -18, 0, 34, 20, { fill: o.col || BODY, lw: 5, seed: 75 + sd }); ctx.restore();
    // ojo y cejas
    const ex = rx * 0.55, ey = -ry * 0.28, m = o.mood || 'smug';
    G.ellipse(ctx, ex, ey, 40, 42, { fill: '#fff', lw: 6, seed: 76 + sd });
    if (m === 'love') G.heart(ctx, ex + 4, ey, 0.45, { fill: '#E8324A' });
    else if (m === 'tired') G.line(ctx, [[ex - 30, ey + 4], [ex + 30, ey + 4]], { lw: 7, seed: 77 });
    else { const pr = m === 'scared' ? 10 : 18, look = m === 'scared' ? Math.sin(t * 20) * 6 : Math.sin(t * 1.3) * 5;
      G.ellipse(ctx, ex + 8 + look, ey + 2, pr, pr + 2, { fill: '#111', lw: 0, seed: 78 + sd }); }
    if (m === 'smug') G.line(ctx, [[ex - 38, ey - 30], [ex + 34, ey - 42]], { lw: 7, seed: 79 });
    if (m === 'angry') G.line(ctx, [[ex - 40, ey - 52], [ex + 34, ey - 30]], { lw: 9, seed: 80 });
    if (m === 'scared') G.line(ctx, [[ex - 36, ey - 46], [ex + 30, ey - 58]], { lw: 6, seed: 81 });
    // boca: piquito; abierta si traga o mastica
    const mo = o.mouth !== undefined ? o.mouth : (o.chew ? 0.5 + 0.5 * Math.abs(Math.sin(t * 8)) : 0);
    const bx = rx - 4, by = ry * 0.12;
    if (mo > 0.05) G.ellipse(ctx, bx, by, 18 + 10 * mo, 10 + 26 * mo, { fill: '#5A1A28', lw: 6, seed: 82 });
    else if (m === 'happy' || m === 'love') G.line(ctx, [[bx - 34, by - 8], [bx - 10, by + 10], [bx + 8, by - 4]], { lw: 7, seed: 83 });
    else G.line(ctx, [[bx - 26, by + 4], [bx + 6, by - 2]], { lw: 7, seed: 84 });
    if (m === 'tired') for (let k = 0; k < 2; k++) G.ellipse(ctx, ex - 40 - k * 12, ey - 60 + ((t * 40 + k * 20) % 40), 8, 12, { fill: '#9ADCFF', lw: 3, seed: 85 + k });
    ctx.restore();
  }
  // calaverita
  function calavera(ctx, x, y, s, col = '#F4F0E0') {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, -10, 60, 56, { fill: col, lw: 6, seed: 120 }); G.rrect(ctx, -32, 30, 64, 36, 10, { fill: col, lw: 6, seed: 121 });
    G.ellipse(ctx, -22, -12, 15, 17, { fill: '#111', lw: 0, seed: 122 }); G.ellipse(ctx, 22, -12, 15, 17, { fill: '#111', lw: 0, seed: 123 });
    for (const dx of [-14, 0, 14]) G.line(ctx, [[dx, 40], [dx, 64]], { lw: 4, seed: 124 + dx });
    ctx.restore();
  }
  // muñequito de persona (para contar 30)
  function monito(ctx, x, y, s, col, rot = 0) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.ellipse(ctx, 0, -46, 18, 18, { fill: col, lw: 4, seed: 130 }); G.rrect(ctx, -18, -26, 36, 50, 12, { fill: col, lw: 4, seed: 131 });
    G.line(ctx, [[-10, 24], [-12, 52]], { lw: 6, seed: 132 }); G.line(ctx, [[10, 24], [12, 52]], { lw: 6, seed: 133 });
    ctx.restore();
  }
  // bacteria (palito verde con cara)
  function bacteria(ctx, x, y, s, t, sd) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 3 + sd) * 0.4); ctx.scale(s, s);
    G.rrect(ctx, -34, -14, 68, 28, 14, { fill: '#7AD86A', lw: 4, seed: 140 + sd });
    G.ellipse(ctx, -8, -2, 4, 5, { fill: '#111', lw: 0, seed: 150 + sd }); G.ellipse(ctx, 8, -2, 4, 5, { fill: '#111', lw: 0, seed: 160 + sd });
    G.line(ctx, [[34, 0], [50, Math.sin(t * 12 + sd) * 8]], { lw: 3, seed: 170 + sd });
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      mar(ctx, t); piso(ctx);
      const [sx, sy] = shake(t, ev.venenoso, 18);
      ctx.save(); ctx.translate(sx, sy);
      // plato con cubiertos: el pez se sube solo al plato, canchero
      const ps = pop(t, ev.comer - 0.5, 0.4);
      if (ps > 0.01) { G.ellipse(ctx, CX, 1210, 380 * ps, 70 * ps, { fill: '#fff', lw: 7, seed: 200 }); G.ellipse(ctx, CX, 1205, 290 * ps, 44 * ps, { fill: '#F0F0F0', lw: 4, seed: 201 });
        G.line(ctx, [[CX - 440, 1060], [CX - 440, 1250]], { lw: 12, seed: 202 }); for (const d of [-16, 0, 16]) G.line(ctx, [[CX - 440 + d, 1010], [CX - 440 + d, 1070]], { lw: 6, seed: 203 + d });
        G.poly(ctx, [[CX + 430, 1000], [CX + 462, 1010], [CX + 452, 1250], [CX + 430, 1250]], { fill: '#D8D8E0', lw: 6, seed: 210 }); }
      const yy = lerp(960, 1080, out(t, ev.comer - 0.5, 0.6)) + Math.sin(t * 2.4) * 18;
      // aura de veneno
      if (t > ev.venenoso) C.glow(ctx, CX, yy, 420, '140,255,120', 0.22 + 0.08 * Math.sin(t * 6));
      pez(ctx, lerp(-200, CX, out(t, a, 0.9)), yy, 1.15, t, { mood: 'smug', inf: t > ev.venenoso ? 0.15 * Math.abs(Math.sin(t * 3)) : 0 });
      if (t > ev.venenoso) for (let i = 0; i < 3; i++) calavera(ctx, CX - 300 + i * 300, 700 + Math.sin(t * 3 + i) * 16, 0.6 * pop(t, ev.venenoso + i * 0.12, 0.35), '#B8F0A8');
      ctx.restore();
      return ['Pez globo', 'Este hijo de p#ta *te mata*'];
    },
    function inflado(ctx, t, a) {
      mar(ctx, t); piso(ctx);
      // un anzuelo baja y lo asusta; traga agua (chorritos a la boca) y se infla con pinches
      const hk = out(t, a, 0.8) - out(t, ev.infla + 0.4, 0.5), hy = lerp(-100, 820, hk);
      G.line(ctx, [[260, -20], [260, hy]], { color: '#222', lw: 4, seed: 300 });
      G.line(ctx, [[260, hy], [260, hy + 60], [230, hy + 45]], { color: '#8A8A98', lw: 9, seed: 301 });
      const inf = out(t, ev.infla, 0.9), scared = t > ev.asusta - 0.2;
      const [sx] = shake(t, ev.asusta, 16);
      const mouth = t > ev.traga && t < ev.infla + 0.6 ? 0.5 + 0.5 * Math.abs(Math.sin(t * 10)) : 0;
      pez(ctx, 600 + sx, 960 + Math.sin(t * 2) * 14, 1.1, t, { mood: scared ? 'scared' : 'smug', inf, mouth });
      if (t > ev.traga && t < ev.infla + 0.7) for (let i = 0; i < 6; i++) { const p = ((t - ev.traga) * 2.2 + i / 6) % 1;
        G.ellipse(ctx, lerp(1060, 800, p), 1010 + Math.sin(p * 9 + i) * 30, 14, 10, { fill: 'rgba(160,220,255,0.8)', lw: 3, seed: 310 + i }); }
      if (t > ev.boludo && t < ev.infla) C.globo(ctx, t, ev.boludo, '¡GLUP GLUP GLUP!', 640, 680, { size: 46 });
      BIG(ctx, t, ev.infla, '¡PELOTA!', CX, 700, '#FFD22E', 110);
      C.pill(ctx, t, ev.pinches, 'con pinches y todo', CX, 1325, '#E8324A');
      return ['Si se asusta...', 'se infla *como pelota*'];
    },
    function veneno(ctx, t, a) {
      // rayos X: el pez oscuro y adentro brilla el veneno; al lado, el frasquito de cianuro que se achica
      C.bg(ctx, '#0E1E2A', '#020A10');
      C.glow(ctx, 380, 980, 360, '120,255,140', 0.25 + 0.06 * Math.sin(t * 5));
      pez(ctx, 380, 980 + Math.sin(t * 2) * 12, 1.05, t, { mood: 'smug', col: '#2A4A5A', inf: 0.1 });
      const g = pop(t, ev.tetro - 0.3, 0.4);
      if (g > 0.01) for (let i = 0; i < 5; i++) { const an = t * 2 + i * 1.25; G.ellipse(ctx, 360 + Math.cos(an) * 70 * g, 990 + Math.sin(an) * 40 * g, 26 * g, 26 * g, { fill: '#8CFF7A', lw: 4, seed: 400 + i }); }
      if (t > ev.tetro) C.cartel(ctx, t, ev.tetro, 'TETRODOTOXINA', CX, 690, { col: '#2E9A4A', size: 54 });
      const fs = pop(t, ev.cianuro - 0.4, 0.4) * lerp(1, 0.55, out(t, ev.concha, 0.6));
      if (fs > 0.01) { ctx.save(); ctx.translate(820, 1060); ctx.scale(fs, fs);
        G.rrect(ctx, -70, -110, 140, 190, 24, { fill: '#C8E8F8', lw: 6, seed: 410 }); G.rrect(ctx, -34, -150, 68, 44, 8, { fill: '#8A5A3A', lw: 5, seed: 411 });
        C.text(ctx, 'CN', 0, 10, { size: 54, color: INK, shadow: false, libre: false }); ctx.restore();
        C.pill(ctx, t, ev.cianuro - 0.2, 'cianuro', 820, 1270, '#C8E8F8'); }
      if (t > ev.mil) C.count(ctx, t, ev.mil, 1200, CX, 880, { pre: '×', size: 120, dur: 0.8 });
      return ['Tetrodotoxina:', '*1.200 veces* peor que el cianuro'];
    },
    function treinta(ctx, t, a) {
      C.bg(ctx, '#FFE8B0', '#F4B860');
      // un pez chiquito arriba; abajo aparecen 30 monitos y en "antídoto" se caen todos
      pez(ctx, CX + Math.sin(t * 1.5) * 80, 690, 0.5 * pop(t, a, 0.4), t, { mood: 'smug', inf: 0.2 });
      const cols = ['#3E6FB0', '#E8324A', '#19B8B2', '#9A5AD0', '#F08A2A'];
      for (let i = 0; i < 30; i++) { const r = Math.floor(i / 6), c = i % 6, ap = ev.treinta - 0.5 + i * 0.03;
        if (t < ap) continue;
        const fall = out(t, ev.antidoto - 0.2 + (i % 7) * 0.05, 0.4);
        monito(ctx, 210 + c * 132, 930 + r * 80 + fall * 20, 0.78 * pop(t, ap, 0.25), cols[i % 5], fall * (i % 2 ? 1.5 : -1.5)); }
      BIG(ctx, t, ev.treinta + 0.3, '30 PERSONAS', CX, 850, '#E8324A', 84);
      if (t > ev.antidoto) C.cartel(ctx, t, ev.antidoto, 'SIN ANTÍDOTO', CX, 1290, { col: '#D8303A', size: 60 });
      return ['Un solo pez', 'mata a *30 personas*'];
    },
    function paralisis(ctx, t, a) {
      // vos tirado duro como tabla, con lagrimitas (despierto); todo se congela con escarcha azul
      const fr = out(t, ev.paraliza, 0.5);
      C.bg(ctx, '#E8F0FF', '#A8C0E8');
      G.rrect(ctx, 120, 1150, 840, 70, 20, { fill: '#8A9AC8', lw: 7, seed: 520 });
      ctx.save(); ctx.translate(CX - 40, 1080); ctx.rotate(-Math.PI / 2 + (1 - fr) * Math.sin(t * 20) * 0.05);
      C.person(ctx, 0, 300, 0.8 * pop(t, a, 0.4), { eyes: 'wide', mouth: 'flat', brows: 'worried', style: { shirt: '#19B8B2' } });
      ctx.restore();
      if (t > ev.despierto) for (let i = 0; i < 2; i++) { const p = ((t - ev.despierto) * 1.5 + i / 2) % 1; G.ellipse(ctx, 840 + i * 30, 1040 - p * 60, 8, 12, { fill: '#7FD4FF', lw: 2, seed: 500 + i }); }
      if (fr > 0) { ctx.save(); ctx.globalAlpha = 0.3 * fr; ctx.fillStyle = '#BFE6FF'; ctx.fillRect(-300, -300, 1680, 2520); ctx.restore();
        for (let i = 0; i < 10; i++) G.star(ctx, 120 + (i * 97) % 860, 620 + (i * 71) % 480, (14 + (i % 3) * 6) * fr, { fill: '#FFFFFF', rot: t * 0.5 + i, lw: 2, seed: 510 + i }); }
      BIG(ctx, t, ev.despierto, 'DESPIERTO', CX, 720, '#FFD22E', 100);
      if (t > ev.putear) C.globo(ctx, t, ev.putear - 0.1, '(…ni una puteada)', 640, 900, { size: 42 });
      return ['Te paraliza', 'pero *seguís despierto*'];
    },
    function fugu(ctx, t, a) {
      C.bg(ctx, '#FFF0DC', '#F4C8A0');
      // sol rojo de fondo, cocinero con vincha y la tabla
      C.glow(ctx, 820, 760, 260, '232,50,74', 0.25); G.ellipse(ctx, 820, 760, 110, 110, { fill: '#E8324A', lw: 6, seed: 600 });
      C.person(ctx, 270, 1320, 0.92 * pop(t, a, 0.4), { eyes: t > ev.licencia ? 'happy' : 'focus', mouth: 'flat', style: { shirt: '#FFFFFF', hair: '#222' } });
      G.rrect(ctx, 460, 1140, 560, 60, 14, { fill: '#C8955A', lw: 7, seed: 602 });
      // el pez en la tabla, cagado
      pez(ctx, 800, 1060, 0.55, t, { mood: t > ev.fugu ? 'scared' : 'smug', inf: t > ev.corta ? 0.35 : 0 });
      // cuchillo que pica
      const ch = t > ev.fugu ? Math.abs(Math.sin((t - ev.fugu) * 9)) : 0;
      ctx.save(); ctx.translate(500, 1040 - ch * 70); ctx.rotate(-0.2);
      G.poly(ctx, [[0, 0], [200, -10], [200, 26], [0, 30]], { fill: '#E0E4EC', lw: 6, seed: 603 }); G.rrect(ctx, -100, -4, 100, 36, 10, { fill: '#5A3A2A', lw: 5, seed: 604 }); ctx.restore();
      if (t > ev.fugu) C.cartel(ctx, t, ev.fugu, 'FUGU', CX, 640, { col: '#E8324A', size: 70 });
      C.pill(ctx, t, ev.licencia, 'cocinero con licencia', 640, 1270, '#FFD22E');
      return ['En Japón se lo comen:', 'se llama *fugu*'];
    },
    function chanta(ctx, t, a) {
      mar(ctx, t);
      const tank = out(t, ev.pecera - 0.3, 0.5);
      // primero: se morfa bacterias (el veneno es prestado)
      if (tank < 1) { ctx.save(); ctx.globalAlpha = 1 - tank;
        for (let i = 0; i < 8; i++) { const p = ((t - a) * 0.5 + i / 8) % 1; bacteria(ctx, lerp(1060, 620, p), 860 + (i * 61) % 360 + Math.sin(t * 2 + i) * 20, 0.9 * pop(t, ev.bacterias - 0.4 + i * 0.05, 0.3), t, i); }
        pez(ctx, 420, 1040, 1.0, t, { mood: 'smug', chew: t > ev.bacterias - 0.2, inf: 0.1 });
        if (t > ev.veneno) C.globo(ctx, t, ev.veneno + 0.1, 'PRESTADO', 380, 720, { size: 46 });
        ctx.restore(); }
      // después: en una pecera no mata a nadie, sonrisa de nene bueno
      if (tank > 0) { ctx.save(); ctx.globalAlpha = tank;
        G.rrect(ctx, 150, 760, 780, 520, 30, { fill: 'rgba(170,225,255,0.55)', lw: 9, seed: 700 });
        G.rrect(ctx, 150, 1210, 780, 70, 12, { fill: '#E8D49A', lw: 6, seed: 701 });
        for (let i = 0; i < 5; i++) { const p = ((t * 0.6) + i / 5) % 1; G.ellipse(ctx, 300 + i * 120, 1180 - p * 380, 10, 10, { fill: 'rgba(255,255,255,0.6)', lw: 2, seed: 702 + i }); }
        pez(ctx, 540 + Math.sin(t * 1.4) * 120, 1010, 0.8, t, { mood: 'happy', flip: Math.cos(t * 1.4) < 0 });
        ctx.restore(); C.pill(ctx, t, ev.nadie, 'criado en pecera: inofensivo', CX, 680, '#19B8B2'); }
      BIG(ctx, t, ev.chanta, 'CHANTA', CX, 860, '#FFD22E', 130);
      return ['El veneno', '*ni siquiera es suyo*'];
    },
    function circulo(ctx, t, a) {
      // vista desde arriba: arena, el macho da vueltas y el círculo se dibuja de a poco
      C.bg(ctx, '#F0DCA0', '#D8B870');
      for (let i = 0; i < 40; i++) G.ellipse(ctx, (i * 131) % 1080, 560 + (i * 97) % 840, 4, 3, { fill: '#C8A460', lw: 0, seed: 800 + i });
      const cx = CX, cy = 1000, R = 290, prog = out(t, ev.arena - 0.6, Math.max(1, ev.romantico - ev.arena + 0.2));
      const n = Math.floor(28 * prog);
      for (let i = 0; i < n; i++) { const an = i / 28 * Math.PI * 2 - Math.PI / 2;
        G.line(ctx, [[cx + Math.cos(an) * 120, cy + Math.sin(an) * 120], [cx + Math.cos(an) * R, cy + Math.sin(an) * R]], { color: '#A8844A', lw: 8, seed: 850 + i }); }
      if (prog > 0) { ctx.save(); ctx.strokeStyle = '#8A6A3A'; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + prog * Math.PI * 2); ctx.stroke();
        ctx.beginPath(); ctx.arc(cx, cy, 120, -Math.PI / 2, -Math.PI / 2 + prog * Math.PI * 2); ctx.stroke(); ctx.restore(); }
      // el macho laburando (va por el borde)
      const an = -Math.PI / 2 + Math.max(prog, 0.02) * Math.PI * 2 + Math.sin(t * 8) * 0.03;
      ctx.save(); ctx.translate(cx + Math.cos(an) * (R + 10), cy + Math.sin(an) * (R + 10)); ctx.rotate(an + Math.PI / 2);
      pez(ctx, 0, 0, 0.42, t, { mood: prog >= 1 ? 'love' : 'tired' }); ctx.restore();
      // la mina llega al final
      if (t > ev.romantico - 0.4) pez(ctx, lerp(1250, cx + 60, out(t, ev.romantico - 0.4, 0.8)), cy, 0.42, t, { flip: true, mood: 'love', col: '#F4D8A0', seed: 5 });
      if (t > ev.romantico) for (let i = 0; i < 5; i++) { const p = ((t - ev.romantico) * 0.8 + i / 5) % 1; G.heart(ctx, cx + Math.sin(i * 2.3 + t * 3) * 120, cy - 60 - p * 260, 0.5, { fill: `rgba(232,50,74,${1 - p})` }); }
      if (t > ev.metros) { G.line(ctx, [[cx - R, 1340], [cx + R, 1340]], { color: INK, lw: 6, seed: 890 }); C.pill(ctx, t, ev.metros, '2 metros', cx, 1340, '#FFD22E'); }
      if (t > ev.mina && t < ev.semana) C.pill(ctx, t, ev.mina, 'para levantarse una mina', cx, 545, '#E8324A');
      if (t > ev.semana) { const dia = Math.min(7, 1 + Math.floor((t - ev.semana) * 4)); C.cartel(ctx, t, ev.semana, `DÍA ${dia} DE 7`, cx, 545, { col: '#2E6EB0', size: 50, min: 360 }); }
      return ['Para levantar:', 'un *círculo de 2 metros*'];
    },
    function cierre(ctx, t, a) {
      // primero el regalo con el nombre del seguidor; después: el pez con su obra vs vos mandando "hola" a las 3 AM
      C.bg(ctx, '#1A1440', '#06041A');
      for (let i = 0; i < 20; i++) G.ellipse(ctx, (i * 151) % 1080, 580 + (i * 67) % 400, 3, 3, { fill: `rgba(255,255,255,${0.4 + 0.4 * Math.sin(t * 3 + i)})`, lw: 0, seed: 900 + i });
      const gift = 1 - out(t, ev.pescado - 0.2, 0.5);
      if (gift > 0.01) { const gs = pop(t, a, 0.4) * gift;
        ctx.save(); ctx.translate(CX, 1030 + Math.sin(t * 3) * 10); ctx.scale(gs, gs); ctx.rotate(Math.sin(t * 2) * 0.05);
        G.rrect(ctx, -170, -120, 340, 240, 18, { fill: '#E8324A', lw: 8, seed: 910 }); G.rrect(ctx, -30, -120, 60, 240, 4, { fill: '#FFD22E', lw: 5, seed: 911 });
        G.rrect(ctx, -190, -160, 380, 60, 14, { fill: '#D8202A', lw: 8, seed: 912 });
        G.ellipse(ctx, -40, -180, 46, 26, { fill: '#FFD22E', lw: 6, seed: 913 }); G.ellipse(ctx, 40, -180, 46, 26, { fill: '#FFD22E', lw: 6, seed: 914 }); ctx.restore();
        if (t > ev.regalos) C.cartel(ctx, t, ev.regalos, 'PARA ' + PEDIDO, CX, 700, { col: '#19B8B2', size: 58 }); }
      if (t > ev.pescado - 0.2) {
        const k = out(t, ev.pescado - 0.2, 0.5);
        ctx.save(); ctx.globalAlpha = k;
        // izquierda: el pez agotado con su círculo
        ctx.save(); ctx.strokeStyle = '#C8A870'; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(280, 1060, 170, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
        for (let i = 0; i < 16; i++) { const an = i / 16 * Math.PI * 2; G.line(ctx, [[280 + Math.cos(an) * 70, 1060 + Math.sin(an) * 70], [280 + Math.cos(an) * 170, 1060 + Math.sin(an) * 170]], { color: '#C8A870', lw: 5, seed: 920 + i }); }
        const enojo = t > ev.papafrita, [sx, sy] = shake(t, ev.papafrita, 20);
        pez(ctx, 280 + sx, 1060 + sy, 0.5, t, { mood: enojo ? 'angry' : 'tired', inf: enojo ? out(t, ev.papafrita, 0.4) : 0 });
        // derecha: vos en la cama con el celu
        G.rrect(ctx, 580, 1150, 420, 90, 20, { fill: '#5A6AB0', lw: 7, seed: 930 });
        C.glow(ctx, 800, 1000, 170, '160,200,255', 0.35);
        C.person(ctx, 790, 1200, 0.55, { eyes: 'normal', mouth: 'smile', gesture: 'phone', style: { shirt: '#9A5AD0' } });
        ctx.restore();
        C.pill(ctx, t, ev.pescado, '1 semana de laburo', 280, 1290, '#FFD22E');
        if (t > ev.hola) C.globo(ctx, t, ev.hola, 'hola', 820, 820, { size: 54, cola: 1 });
        if (t > ev.tres) C.text(ctx, '3:00 AM', 820, 660, { size: 64, color: '#7FD4FF', stroke: INK, strokeW: 10 });
        BIG(ctx, t, ev.papafrita, 'PAPAFRITA', CX, 500, '#FFD22E', 96);
      }
      return t < ev.pescado - 0.2 ? ['Pedido de un capo', 'que mandó *regalos*'] : ['Una semana de laburo', 'vs *un "hola"*', ev.pescado - 0.15];
    },
  ], { titular: 'gsap' });
})();
