// Bagre v2 (pedido de tinchoo): bigote de cana que es una lengua, saborea con el orto, hotel de parásitos,
// el primo candirú y el remate: te saborea la mano. Termina en el chiste (sin loop).
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530). Titulares con curvas de GSAP (C.film titular 'gsap').
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    asqueroso: cue(0, 'asqueroso'), bigote: cue(0, 'bigote'), cana: cue(0, 'cana'), ochenta: cue(0, 'ochenta'),
    mierda: cue(1, 'mierda'), facha: cue(1, 'facha'), lengua: cue(1, 'lengua'), barro: cue(1, 'barro'),
    cien: cue(2, 'cien'), vos: cue(2, 'vos'), diez: cue(2, 'diez'), aletas: cue(2, 'aletas'),
    cola: cue(3, 'cola'), pizza: cue(3, 'pizza'), orto: cue(3, 'orto'),
    hotel: cue(4, 'hotel'), parana: cue(4, 'paraná'), cincuenta: cue(4, 'cincuenta'),
    gusanos: cue(5, 'gusanos'), piojos: cue(5, 'piojos'), papafrita: cue(5, 'papafrita'), mosquea: cue(5, 'mosquea'),
    candiru: cue(6, 'candirú'), agallas: cue(6, 'agallas'), chupa: cue(6, 'chupa'), vampiro: cue(6, 'vampiro'),
    pito: cue(7, 'pito'), verso: cue(7, 'verso'),
    agarras: cue(8, 'agarrás'), mano: cue(8, 'mano'), asco: cue(8, 'asqueroso'), tinchoo: cue(8, 'tinchoo'),
  };
  const INK = '#0b1030', BODY = '#B89A58', DARK = '#7A6232', BELLY = '#EAD9AE', PINK = '#FF6A8A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // río marrón turbio: rayos de luz, mugre que flota, plantas y fondo de barro
  function rio(ctx, t, top = '#86743E', bot = '#261A0A') {
    C.bg(ctx, top, bot);
    ctx.save(); ctx.globalAlpha = 0.08;
    for (let i = 0; i < 5; i++) G.poly(ctx, [[120 + i * 230 + Math.sin(t + i) * 30, 420], [200 + i * 230 + Math.sin(t + i) * 30, 420], [60 + i * 260, 1400], [-40 + i * 260, 1400]], { fill: '#FFF4C0', lw: 0, seed: 290 + i });
    ctx.restore();
    for (let i = 0; i < 22; i++) { const p = ((t * (0.04 + (i % 4) * 0.02) + i * 0.13) % 1 + 1) % 1;
      G.ellipse(ctx, ((i * 197 + t * 26 * (i % 2 ? 1 : -1)) % 1180 + 1180) % 1180 - 50, 560 + p * 820, 4 + (i % 3) * 4, 3 + (i % 2) * 3, { fill: 'rgba(50,34,12,0.4)', lw: 0, seed: 300 + i }); }
    G.ellipse(ctx, CX, 1430, 780, 140, { fill: '#4A3618', lw: 6, seed: 320 });
    for (let i = 0; i < 6; i++) G.ellipse(ctx, 110 + i * 175, 1335 + (i % 2) * 14, 38, 12, { fill: '#5E4622', lw: 3, seed: 321 + i });
    for (let i = 0; i < 4; i++) { const x = 90 + i * 300, sw = Math.sin(t * 1.6 + i) * 18; G.line(ctx, [[x, 1360], [x + sw, 1240], [x + sw * 1.6, 1150]], { color: '#4E6A2A', lw: 12, seed: 330 + i }); }
  }

  // EL bagre de costado mirando a la derecha. (x,y) centro del cuerpo.
  // o: { talk, lengua 0-1 (bigote rosa con papilas), papilas 0-1, mood: smug|chill|scared|lick,
  //      gorra 0-1 (gorra de cana), lentes 0-1, xray (panza con gusanos), piojos, ventanas (hotel) 0-1, rot }
  function bagre(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot !== undefined ? o.rot : Math.sin(t * 1.8) * 0.03);
    ctx.save(); ctx.translate(-300, 0); ctx.rotate(Math.sin(t * 6) * 0.18);
    G.poly(ctx, [[10, 0], [-160, -130], [-118, 0], [-160, 120]], { fill: DARK, lw: 7, seed: 400 }); ctx.restore();
    G.poly(ctx, [[-10, -82], [50, -220 + Math.sin(t * 3) * 8], [120, -82]], { fill: DARK, lw: 6, seed: 401 });
    G.line(ctx, [[-10, -82], [45, -225 + Math.sin(t * 3) * 8]], { lw: 8, seed: 402 });
    G.ellipse(ctx, -190, -82, 62, 22, { fill: DARK, lw: 5, seed: 403 });
    G.poly(ctx, [[-70, 80], [-130, 160 + Math.sin(t * 4) * 12], [-10, 92]], { fill: DARK, lw: 5, seed: 404 });
    G.ellipse(ctx, -70, 0, 280, 95, { fill: BODY, lw: 7, seed: 405 });
    G.ellipse(ctx, 165, 6, 170, 112, { fill: BODY, lw: 7, seed: 406 });
    G.ellipse(ctx, -10, 54, 270, 34, { fill: BELLY, lw: 0, seed: 407 });
    for (let i = 0; i < 11; i++) G.ellipse(ctx, -300 + i * 48, -34 + (i % 3) * 20, 10, 8, { fill: DARK, lw: 0, seed: 408 + i });
    // ventanitas de hotel en el cuerpo, con gusanos asomando
    const vn = o.ventanas || 0;
    if (vn > 0) for (let k = 0; k < 6; k++) { const wx = -300 + k * 72, wy = -10, sp = clamp(vn * 6 - k);
      if (sp <= 0) continue;
      G.rrect(ctx, wx - 26, wy - 30, 52, 60, 8, { fill: '#FFE89A', lw: 4, seed: 470 + k });
      const pts = []; for (let i = 0; i <= 5; i++) { const u = i / 5; pts.push([wx + Math.sin(u * 4 + t * 6 + k) * 8, wy + 22 - u * 58 * sp]); }
      G.line(ctx, pts, { color: ['#F4E0D0', '#C8E06A', '#F4B0C0'][k % 3], lw: 14, seed: 480 + k });
      G.ellipse(ctx, pts[5][0] - 4, pts[5][1] - 2, 3, 3, { fill: '#111', lw: 0, seed: 490 + k }); G.ellipse(ctx, pts[5][0] + 4, pts[5][1] - 2, 3, 3, { fill: '#111', lw: 0, seed: 496 + k }); }
    // papilas que se prenden por todo el cuerpo (cola incluida)
    const pp = o.papilas || 0;
    if (pp > 0) for (let i = 0; i < 90; i++) { if (i / 90 > pp) break;
      const px = -400 + ((i * 97) % 700), py = -72 + ((i * 53) % 144), tw = 0.6 + 0.4 * Math.sin(t * 6 + i);
      G.ellipse(ctx, px, py, 7 * tw, 7 * tw, { fill: PINK, lw: 2, seed: 430 + (i % 40) }); }
    // panza a rayos X con gusanos
    if (o.xray) { G.ellipse(ctx, -70, 18, 170, 58, { fill: 'rgba(255,225,205,0.65)', lw: 5, seed: 510 });
      for (let k = 0; k < 5; k++) { const pts = []; for (let i = 0; i <= 6; i++) { const u = i / 6; pts.push([-190 + k * 50 + u * 70, 4 + (k % 2) * 26 + Math.sin(u * 7 + t * 7 + k) * 12]); }
        G.line(ctx, pts, { color: '#F6F0E2', lw: 9, seed: 511 + k }); G.ellipse(ctx, pts[6][0], pts[6][1], 4, 4, { fill: '#111', lw: 0, seed: 517 + k }); } }
    // agallas (con piojos)
    G.line(ctx, [[82, -76], [60, 0], [82, 76]], { color: DARK, lw: 8, seed: 520 });
    if (o.piojos) for (let i = 0; i < 5; i++) { const a = t * 2.4 + i * 1.3; const lx = 64 + Math.cos(a) * 16, ly = -52 + i * 26 + Math.sin(a) * 6;
      G.ellipse(ctx, lx, ly, 13, 9, { fill: '#4A6A3A', lw: 3, seed: 521 + i });
      for (let j = -1; j <= 1; j += 2) G.line(ctx, [[lx - 6, ly + j * 6], [lx - 12, ly + j * 14 + Math.sin(t * 20 + i) * 3]], { lw: 2, seed: 526 + i }); }
    // ojo con ceja
    const ex = 245, ey = -46, sc = o.mood === 'scared';
    G.ellipse(ctx, ex, ey, 28, 26, { fill: '#fff', lw: 5, seed: 530 });
    G.ellipse(ctx, ex + 6, ey + 2, sc ? 7 : 12, sc ? 7 : 12, { fill: '#111', lw: 0, seed: 531 });
    G.ellipse(ctx, ex + 10, ey - 4, 4, 4, { fill: '#fff', lw: 0, seed: 532 });
    if (o.mood === 'smug' || o.mood === 'lick') G.line(ctx, [[ex - 34, ey - 34], [ex + 30, ey - 18]], { lw: 8, seed: 533 });
    if (sc) G.line(ctx, [[ex - 30, ey - 28], [ex + 28, ey - 40]], { lw: 7, seed: 535 });
    // lentes de los 80 y gorra de cana
    const le = o.lentes || 0;
    if (le > 0.01) { ctx.save(); ctx.translate(0, (1 - le) * -120); ctx.globalAlpha = clamp(le * 2);
      G.poly(ctx, [[ex - 46, ey - 22], [ex + 44, ey - 22], [ex + 36, ey + 20], [ex - 38, ey + 20]], { fill: '#1A1A2A', lw: 5, seed: 536 });
      G.line(ctx, [[ex - 46, ey - 18], [100, ey - 30]], { lw: 6, seed: 537 });
      G.line(ctx, [[ex - 30, ey - 12], [ex - 10, ey - 12]], { color: 'rgba(255,255,255,0.6)', lw: 4, seed: 538 }); ctx.restore(); }
    const go = o.gorra || 0;
    if (go > 0.01) { ctx.save(); ctx.translate(175, -112 - (1 - go) * 260); ctx.rotate(-0.12);
      G.rrect(ctx, -90, -70, 180, 74, 24, { fill: '#1E3A7A', lw: 6, seed: 540 });
      G.poly(ctx, [[-10, 0], [150, 0], [120, 24], [-10, 22]], { fill: '#10224A', lw: 5, seed: 541 });
      G.ellipse(ctx, 0, -36, 20, 20, { fill: '#FFD22E', lw: 4, seed: 542 }); ctx.restore(); }
    // boca que habla
    const tk = o.talk ? 0.5 + 0.5 * Math.abs(Math.sin(t * 11)) : 0.15;
    G.ellipse(ctx, 300, 46, 34, 22 * tk + 4, { fill: '#4A1A10', lw: 6, seed: 545 });
    // bigotes: el par de arriba en manubrio (bigote de cana) y dos pares abajo
    const lg = o.lengua || 0, col = lg > 0.5 ? PINK : '#3A2A12', w = 11 + lg * 9;
    const curva = (x0, y0, pts0, ph, seed) => { const pts = pts0.map(([a, b], i) => [x0 + a + Math.sin(t * 3 + ph + i) * 5 * i, y0 + b + Math.cos(t * 2.5 + ph + i) * 6 * i]); G.line(ctx, pts, { color: col, lw: w, seed }); return pts; };
    const b1 = curva(300, 22, [[0, 0], [-40, 18], [-110, 26], [-170, 10], [-190, -24]], 0, 550);
    const b2 = curva(300, 22, [[0, 0], [50, 22], [130, 40], [190, 28], [214, -8]], 1.3, 551);
    curva(300, 62, [[0, 0], [10, 50], [-6, 110], [16, 160]], 2.2, 552);
    curva(290, 64, [[0, 0], [-30, 46], [-56, 90], [-50, 130]], 3.1, 553);
    if (lg > 0.5) for (const p of [b1, b2]) for (let i = 1; i < p.length; i++) G.ellipse(ctx, p[i][0], p[i][1], 5, 5, { fill: '#fff', lw: 0, seed: 560 + i });
    if (o.mood === 'lick') { const L = 60 + 30 * Math.abs(Math.sin(t * 7)); G.ellipse(ctx, 330 + L * 0.4, 52, L * 0.5, 16, { fill: PINK, lw: 5, seed: 570 }); }
    ctx.restore();
  }

  // candirú: finito, transparente, con colmillitos de vampiro. Mira a la derecha
  function candiru(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    const pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push([-180 + u * 360, Math.sin(u * 5 - t * 12) * 12 * (1 - u)]); }
    G.line(ctx, pts, { color: o.lleno ? 'rgba(200,30,50,0.8)' : 'rgba(255,225,225,0.85)', lw: 44, seed: 600 });
    G.line(ctx, pts, { color: 'rgba(120,60,60,0.55)', lw: 4, seed: 601 });
    G.ellipse(ctx, 140, -10, 13, 13, { fill: '#fff', lw: 4, seed: 602 }); G.ellipse(ctx, 143, -10, 6, 6, { fill: '#111', lw: 0, seed: 603 });
    G.line(ctx, [[120, -30], [160, -20]], { lw: 6, seed: 604 });
    if (o.colmillos) { G.poly(ctx, [[168, 6], [176, 30], [182, 6]], { fill: '#fff', lw: 3, seed: 605 }); G.poly(ctx, [[150, 8], [157, 28], [163, 8]], { fill: '#fff', lw: 3, seed: 606 }); }
    G.line(ctx, [[178, 4], [210, 22]], { lw: 4, seed: 607 }); G.line(ctx, [[178, 10], [204, 32]], { lw: 4, seed: 608 });
    ctx.restore();
  }
  // pez grande de costado (víctima), mira a la izquierda
  function pezGrande(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2) * 0.04 + (o.sacude ? Math.sin(t * 30) * 0.05 : 0));
    ctx.save(); ctx.translate(200, 0); ctx.rotate(Math.sin(t * 7) * 0.2); G.poly(ctx, [[0, 0], [130, -110], [100, 0], [130, 110]], { fill: '#4A8AB8', lw: 7, seed: 620 }); ctx.restore();
    G.ellipse(ctx, 0, 0, 230, 130, { fill: '#6AAAD8', lw: 7, seed: 621 });
    G.line(ctx, [[-80, -95], [-55, 0], [-80, 95]], { color: o.sangra ? '#C8102A' : '#2A5A88', lw: 10, seed: 622 });
    G.ellipse(ctx, -150, -40, 30, 30, { fill: '#fff', lw: 5, seed: 623 }); G.ellipse(ctx, -150, -40, o.miedo ? 8 : 13, o.miedo ? 8 : 13, { fill: '#111', lw: 0, seed: 624 });
    if (o.miedo) { G.line(ctx, [[-180, -82], [-120, -72]], { lw: 6, seed: 626 }); G.ellipse(ctx, -205, 30, 18, 22, { fill: '#3A1A10', lw: 4, seed: 627 }); }
    else G.line(ctx, [[-230, 20], [-190, 34]], { lw: 6, seed: 625 });
    ctx.restore();
  }
  function pizza(ctx, x, y, s, seed) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 330, 90, { fill: '#C88A3A', lw: 7, seed });
    G.ellipse(ctx, 0, -6, 290, 70, { fill: '#F4C04A', lw: 4, seed: seed + 1 });
    for (let i = 0; i < 7; i++) G.ellipse(ctx, -220 + i * 74, -23 + (i % 2) * 26, 30, 14, { fill: '#C83A2A', lw: 4, seed: seed + 2 + i });
    ctx.restore();
  }
  function mosca(ctx, x, y, t, seed) {
    G.ellipse(ctx, x, y, 16, 12, { fill: '#2A2A2A', lw: 3, seed });
    const a = Math.sin(t * 60) * 0.5;
    G.ellipse(ctx, x - 6, y - 14 - a * 4, 12, 7, { fill: 'rgba(220,240,255,0.8)', lw: 2, seed: seed + 1 });
    G.ellipse(ctx, x + 6, y - 14 + a * 4, 12, 7, { fill: 'rgba(220,240,255,0.8)', lw: 2, seed: seed + 2 });
    G.ellipse(ctx, x + 12, y, 5, 5, { fill: '#C81A1A', lw: 0, seed: seed + 3 });
  }
  function mano(ctx, x, y, s, t, mojada) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.limb(ctx, [[260, 160], [60, 40]], { color: '#F2BE9A', lw: 120, outline: INK });
    G.ellipse(ctx, 0, 0, 120, 100, { fill: '#F2BE9A', lw: 7, seed: 650 });
    for (let i = 0; i < 4; i++) G.limb(ctx, [[-40 - i * 10, -70 + i * 45], [-150, -90 + i * 50]], { color: '#F2BE9A', lw: 40, outline: INK });
    if (mojada) for (let i = 0; i < 4; i++) { const p = ((t * 0.8 + i / 4) % 1); G.ellipse(ctx, -60 - i * 30, 60 + p * 140, 8, 12, { fill: 'rgba(200,230,140,0.85)', lw: 2, seed: 655 + i }); }
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      rio(ctx, t);
      const [sx, sy] = shake(t, ev.asqueroso, 26);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.asqueroso - 0.1) G.rays(ctx, CX - 40, 1000, { n: 16, r0: 320, r1: 1200, color: '#C8E06A', lw: 10, alpha: 0.16, spin: t * 0.4 });
      const z = 0.84 + 0.06 * out(t, a, 3);
      bagre(ctx, CX - 10 + Math.sin(t * 1.3) * 16, 1030, z * pop(t, a - 0.05, 0.4), t, { mood: 'smug', talk: true, gorra: out(t, ev.cana - 0.15, 0.35), lentes: out(t, ev.ochenta - 0.15, 0.35) });
      ctx.restore();
      BIG(ctx, t, ev.asqueroso, 'ASQUEROSO', CX, 690, '#C8E06A', 110);
      C.pill(ctx, t, ev.ochenta, 'bigote de cana de los 80', CX, 1262, '#FFD22E');
      return ['El bicho más hdp #5', 'Este hijo de p#ta *tiene bigote*'];
    },
    function lengua(ctx, t, a) {
      rio(ctx, t, '#7A683A', '#221608');
      const z = lerp(1.05, 1.25, out(t, a, 2.5));
      const lg = t > ev.lengua ? 1 : 0;
      const bp = pop(t, ev.barro - 0.2, 0.4);
      if (bp > 0.01) G.ellipse(ctx, 860, 1130, 130 * bp, 56 * bp + Math.sin(t * 6) * 4, { fill: '#5A3E1A', lw: 6, seed: 140 });
      bagre(ctx, 560 - 300 * z + 120, 960, z, t, { lengua: lg, mood: t > ev.barro ? 'lick' : 'smug', talk: true });
      if (t > ev.facha && t < ev.lengua) { const x = 800, y = 800; G.line(ctx, [[x - 90, y - 60], [x + 90, y + 60]], { color: '#E8324A', lw: 16, seed: 150 }); G.line(ctx, [[x + 90, y - 60], [x - 90, y + 60]], { color: '#E8324A', lw: 16, seed: 151 }); C.pill(ctx, t, ev.facha, 'no es facha', x, 670, '#E8324A'); }
      BIG(ctx, t, ev.lengua, 'ES UNA LENGUA', CX, 680, PINK, 95);
      C.pill(ctx, t, ev.barro, 'saborea el barro', 820, 1262, '#C8A060');
      return ['Ese bigote', 'no es *facha*'];
    },
    function papilas(ctx, t, a) {
      rio(ctx, t);
      const pp = clamp((t - ev.cien + 0.1) / 1.2);
      bagre(ctx, 640, 900, 0.76 * pop(t, a, 0.4), t, { papilas: pp, lengua: 1, mood: 'smug', talk: true });
      const pv = pop(t, ev.vos - 0.1, 0.4);
      C.person(ctx, 170, 1310, 0.62 * pv, { eyes: t > ev.diez ? 'wide' : 'normal', mouth: t > ev.diez ? 'open' : 'smile', brows: t > ev.diez ? 'up' : undefined, style: { shirt: '#19B8B2' } });
      if (t > ev.diez) C.pill(ctx, t, ev.diez, 'vos: 10.000', 420, 1110, '#19B8B2');
      BIG(ctx, t, ev.aletas, 'LENGUA CON ALETAS', CX, 690, PINK, 80);
      return ['Papilas gustativas', '*100.000* contra tus 10.000'];
    },
    function orto(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F4C890');
      for (let i = 0; i < 6; i++) if (i % 2) G.rrect(ctx, 0, 560 + i * 150, 1080, 75, 0, { fill: 'rgba(232,50,74,0.08)', lw: 0, seed: 159 + i });
      G.rrect(ctx, 40, 1250, 1000, 40, 12, { fill: '#B07A4A', lw: 6, seed: 160 });
      pizza(ctx, 470, 1170, 1.0, 161);
      const baja = out(t, ev.pizza - 0.25, 0.55);
      const [sx, sy] = shake(t, ev.orto, 22, 0.7);
      ctx.save(); ctx.translate(sx, sy);
      bagre(ctx, 600, lerp(780, 950, baja), 0.7 * pop(t, a, 0.4), t, { rot: -0.5, papilas: 1, mood: 'smug', talk: true });
      ctx.restore();
      if (t > ev.orto) { const k = clamp((t - ev.orto) / 1.2);
        for (let i = 0; i < 3; i++) G.ellipse(ctx, 330 - i * 50 - k * 80, 1110 - i * 30 - k * 60, (40 + i * 16) * (0.6 + k), (30 + i * 10) * (0.6 + k), { fill: `rgba(170,200,80,${0.55 * (1 - k * 0.6)})`, lw: 0, seed: 165 + i }); }
      BIG(ctx, t, ev.orto + 0.1, '¡ÑAM!', 230, 860, '#E8324A', 90);
      C.pill(ctx, t, ev.cola, 'hasta en la cola', 270, 660, '#E8324A');
      return ['Saborea la pizza', 'con el *o#to*'];
    },
    function hotel(ctx, t, a) {
      rio(ctx, t, '#6A7A3A', '#1A200C');
      const vn = clamp((t - ev.hotel) / 1.4);
      bagre(ctx, CX + 20, 1020, 1.0 * pop(t, a, 0.4), t, { ventanas: vn, mood: 'smug', talk: true });
      C.cartel(ctx, t, ev.hotel, 'HOTEL BAGRE', CX, 700, { col: '#FFD22E', size: 64 });
      C.pill(ctx, t, ev.parana, 'bagres del Paraná', 300, 1262, '#19B8B2');
      BIG(ctx, t, ev.cincuenta, '≈50 TIPOS', 760, 830, '#C8E06A', 80);
      return ['Hotel de parásitos', 'casi *50 tipos*'];
    },
    function bichos(ctx, t, a) {
      rio(ctx, t);
      bagre(ctx, CX - 30, 1010, 1.0 * pop(t, a, 0.4), t, { xray: t > ev.gusanos - 0.1, piojos: t > ev.piojos - 0.1, lentes: out(t, ev.papafrita - 0.1, 0.4), mood: 'smug', talk: true });
      if (t > ev.mosquea - 0.3) { const k = t * 3.2; mosca(ctx, 780 + Math.cos(k) * 120, 860 + Math.sin(k * 1.7) * 50, t, 700); }
      C.pill(ctx, t, ev.gusanos, 'gusanos en la panza', 330, 650, '#F4E0D0');
      C.pill(ctx, t, ev.piojos, 'piojos en las agallas', 760, 760, '#7AD88A');
      BIG(ctx, t, ev.mosquea, 'NI SE MOSQUEA', CX, 1290, '#FFD22E', 80);
      return ['Lleno de bichos', 'y ni se *mosquea*'];
    },
    function candiru_(ctx, t, a) {
      rio(ctx, t, '#4A6A5A', '#10201A');
      const chupa = t > ev.chupa;
      pezGrande(ctx, 700, 1000, 1.1 * pop(t, a, 0.4), t, { sangra: chupa, miedo: t > ev.agallas, sacude: chupa });
      const p = out(t, ev.agallas - 0.5, 1.0);
      candiru(ctx, lerp(110, 520, p), lerp(1250, 1075, p), lerp(0.9, 0.55, p), t, { rot: lerp(-0.4, -0.3, p), lleno: chupa, colmillos: t > ev.vampiro - 0.2 });
      if (chupa) for (let i = 0; i < 7; i++) { const q = ((t * 1.2 + i / 7) % 1); G.ellipse(ctx, 610 + i * 14, 1050 + q * 210, 9, 13, { fill: '#C8102A', lw: 2, seed: 640 + i, alpha: 1 - q }); }
      C.pill(ctx, t, ev.candiru, 'el primo: candirú', 320, 650, '#F4B0C0');
      BIG(ctx, t, ev.vampiro, 'VAMPIRO', CX, 790, '#E8324A', 110);
      C.pill(ctx, t, ev.agallas, 'se mete en las agallas', 680, 1262, '#E8324A');
      return ['Su primo, el candirú,', 'les chupa la *sangre*'];
    },
    function pito(ctx, t, a) {
      C.bg(ctx, '#A8D8F0', '#E8F4FF');
      G.ellipse(ctx, CX, 1340, 780, 210, { fill: '#7A6A3A', lw: 7, seed: 170 });
      for (let i = 0; i < 5; i++) G.line(ctx, [[460 + i * 110 + Math.sin(t * 2 + i) * 20, 1230 + (i % 2) * 30], [520 + i * 110 + Math.sin(t * 2 + i) * 20, 1230 + (i % 2) * 30]], { color: '#9A8A5A', lw: 5, seed: 171 + i });
      G.rrect(ctx, -20, 1150, 380, 260, 30, { fill: '#6AB04A', lw: 7, seed: 177 });
      const miedo = t > ev.pito;
      C.person(ctx, 210, 1160, 0.75 * pop(t, a, 0.4), { eyes: miedo ? 'wide' : 'normal', mouth: miedo ? 'wavy' : 'smile', brows: miedo ? 'up' : undefined, sweat: miedo, style: { shirt: '#E8A23A' } });
      const salta = t > ev.pito ? Math.abs(Math.sin((t - ev.pito) * 3)) * 140 : 0;
      candiru(ctx, 760 + Math.sin(t * 2) * 30, 1250 - salta, 0.6, t, { rot: Math.PI + Math.sin(t * 3) * 0.3, colmillos: true });
      if (t > ev.pito && t < ev.verso) C.text(ctx, '?', 600, 1000, { size: 150 * pop(t, ev.pito, 0.35), color: '#E8324A', stroke: INK, strokeW: 12, libre: false });
      if (t > ev.verso) { ctx.save(); ctx.translate(680, 790); ctx.rotate(-0.16); const s = pop(t, ev.verso, 0.3); ctx.scale(s, s);
        C.text(ctx, 'VERSO', 0, 40, { size: 140, color: '#E8324A', stroke: '#fff', strokeW: 12, libre: false }); ctx.restore();
        C.pill(ctx, t, ev.verso + 0.3, 'casi seguro', 680, 950, '#FFD22E'); }
      return ['¿Se te mete por el pito?', '*casi seguro verso*'];
    },
    function cierre(ctx, t, a) {
      rio(ctx, t, '#9A8A4A', '#2A1E0C');
      const [sx, sy] = shake(t, ev.asco, 24);
      ctx.save(); ctx.translate(sx, sy);
      const lame = t > ev.mano - 0.2;
      bagre(ctx, 430, 1060, 0.78 * pop(t, a, 0.4), t, { mood: lame ? 'lick' : 'smug', lengua: lame ? 1 : 0, talk: true });
      mano(ctx, 900, 1020, 0.85 * pop(t, ev.agarras - 0.2, 0.4), t, lame);
      ctx.restore();
      BIG(ctx, t, ev.asco, 'EL ASQUEROSO', CX, 680, '#C8E06A', 90);
      BIG(ctx, t, ev.asco + 0.3, 'SOS VOS', CX, 800, '#FFD22E', 110);
      C.pill(ctx, t, ev.tinchoo, 'y vos también, tinchoo', CX, 1262, '#FFD22E');
      return ['Y si lo agarrás…', 'te saborea la *mano*'];
    },
  ], { titular: 'gsap' });
})();
