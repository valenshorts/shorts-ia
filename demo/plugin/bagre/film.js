// Bagre (pedido de tinchoo): bigote que es lengua, saborea con el orto, hotel de parásitos, el primo candirú.
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    asqueroso: cue(0, 'asqueroso'), bigote: cue(0, 'bigote'), ochenta: cue(0, 'ochenta'),
    facha: cue(1, 'facha'), lengua: cue(1, 'lengua'), barro: cue(1, 'barro'),
    cien: cue(2, 'cien'), cuerpo: cue(2, 'cuerpo'), vos: cue(2, 'vos'), diez: cue(2, 'diez'),
    cola: cue(3, 'cola'), pizza: cue(3, 'pizza'), orto: cue(3, 'orto'),
    hotel: cue(4, 'hotel'), parana: cue(4, 'paraná'), cincuenta: cue(4, 'cincuenta'),
    gusanos: cue(5, 'gusanos'), piojos: cue(5, 'piojos'), mosquea: cue(5, 'mosquea'),
    candiru: cue(6, 'candirú'), agallas: cue(6, 'agallas'), sangre: cue(6, 'sangre'), vampiro: cue(6, 'vampiro'),
    pito: cue(7, 'pito'), rio: cue(7, 'río'), verso: cue(7, 'verso'), mees: cue(7, 'mees'),
    tinchoo: cue(8, 'tinchoo'), sabe: cue(8, 'sabe'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // río marrón con mugre flotando y fondo de barro
  function rio(ctx, t, top = '#7A6A3A', bot = '#2A1E0C') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 18; i++) { const p = ((t * (0.05 + (i % 4) * 0.02) + i * 0.13) % 1 + 1) % 1;
      G.ellipse(ctx, ((i * 197 + t * 30 * (i % 2 ? 1 : -1)) % 1180 + 1180) % 1180 - 50, 600 + p * 800, 5 + (i % 3) * 4, 4 + (i % 2) * 3, { fill: 'rgba(60,40,15,0.35)', lw: 0, seed: 300 + i }); }
    G.ellipse(ctx, CX, 1420, 760, 130, { fill: '#4A3618', lw: 6, seed: 320 });
    for (let i = 0; i < 6; i++) G.ellipse(ctx, 120 + i * 170, 1330 + (i % 2) * 14, 36, 12, { fill: '#5E4622', lw: 3, seed: 321 + i });
  }

  // bagre de costado mirando a la derecha. (x,y) centro del cuerpo. o: { lengua 0-1, papilas 0-1, mood, lentes, gusanos, piojos, chupa, brillo }
  function bagre(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 1.8) * 0.03);
    const BODY = '#B89A58', DARK = '#7A6232', BELLY = '#E8D6A8';
    // cola bifurcada que se mueve
    ctx.save(); ctx.translate(-300, 0); ctx.rotate(Math.sin(t * 6) * 0.18);
    G.poly(ctx, [[10, 0], [-150, -120], [-110, 0], [-150, 110]], { fill: DARK, lw: 7, seed: 400 }); ctx.restore();
    // aletas
    G.poly(ctx, [[0, -80], [60, -210 + Math.sin(t * 3) * 8], [120, -80]], { fill: DARK, lw: 6, seed: 401 });
    G.line(ctx, [[0, -80], [55, -215 + Math.sin(t * 3) * 8]], { lw: 7, seed: 402 }); // espina
    G.ellipse(ctx, -180, -82, 60, 22, { fill: DARK, lw: 5, seed: 403 }); // adiposa
    G.poly(ctx, [[-60, 80], [-110, 150 + Math.sin(t * 4) * 10], [-10, 90]], { fill: DARK, lw: 5, seed: 404 });
    // cuerpo + cabeza ancha y chata
    G.ellipse(ctx, -60, 0, 270, 92, { fill: BODY, lw: 7, seed: 405 });
    G.ellipse(ctx, 170, 8, 160, 104, { fill: BODY, lw: 7, seed: 406 });
    G.ellipse(ctx, 0, 52, 260, 34, { fill: BELLY, lw: 0, seed: 407 });
    for (let i = 0; i < 9; i++) G.ellipse(ctx, -260 + i * 52, -30 + (i % 3) * 22, 9, 7, { fill: DARK, lw: 0, seed: 408 + i });
    // papilas gustativas que se prenden por todo el cuerpo
    const pp = o.papilas || 0;
    if (pp > 0) for (let i = 0; i < 70; i++) { const u = i / 70; if (u > pp) break;
      const px = -330 + ((i * 97) % 620), py = -70 + ((i * 53) % 140), tw = 0.6 + 0.4 * Math.sin(t * 6 + i);
      G.ellipse(ctx, px, py, 7 * tw, 7 * tw, { fill: '#FF6A8A', lw: 2, seed: 430 + i }); }
    // panza transparente con gusanos
    if (o.gusanos) { G.ellipse(ctx, -60, 20, 150, 55, { fill: 'rgba(255,220,200,0.55)', lw: 4, seed: 510 });
      for (let k = 0; k < 4; k++) { const pts = []; for (let i = 0; i <= 6; i++) { const u = i / 6; pts.push([-150 + k * 50 + u * 70, 10 + (k % 2) * 25 + Math.sin(u * 7 + t * 7 + k) * 12]); }
        G.line(ctx, pts, { color: '#F4F0E0', lw: 8, seed: 511 + k }); } }
    // agallas
    G.line(ctx, [[90, -70], [70, 0], [90, 70]], { color: DARK, lw: 7, seed: 520 });
    if (o.piojos) for (let i = 0; i < 5; i++) { const a = t * 2 + i * 1.3; G.ellipse(ctx, 75 + Math.cos(a) * 18, -40 + i * 20 + Math.sin(a) * 6, 11, 8, { fill: '#3A5A3A', lw: 3, seed: 521 + i }); }
    // ojo chiquito
    G.ellipse(ctx, 250, -42, 18, 16, { fill: '#fff', lw: 4, seed: 530 });
    G.ellipse(ctx, 254, -42, 8, 8, { fill: '#111', lw: 0, seed: 531 });
    if (o.mood === 'smug') G.line(ctx, [[225, -76], [278, -62]], { lw: 6, seed: 532 });
    if (o.mood === 'scared') G.ellipse(ctx, 300, 40, 16, 20, { fill: '#3A1A10', lw: 4, seed: 533 });
    if (o.lentes) { G.rrect(ctx, 220, -66, 70, 40, 12, { fill: '#111', lw: 4, seed: 534 }); G.line(ctx, [[220, -52], [150, -60]], { lw: 5, seed: 535 }); }
    // boca ancha
    G.line(ctx, [[322, 26], [280, 46], [230, 44]], { lw: 7, seed: 536 });
    // bigotes (barbillas): 1 par largo de arriba y 2 de abajo, ondulan siempre
    const lg = o.lengua || 0;
    const col = lg > 0.5 ? '#FF6A8A' : '#3A2A12';
    const wid = 9 + lg * 6;
    const bar = (x0, y0, L, dir, ph, seed) => { const pts = []; for (let i = 0; i <= 8; i++) { const u = i / 8;
      pts.push([x0 + dir[0] * L * u + Math.sin(u * 4 + t * 3 + ph) * 14 * u, y0 + dir[1] * L * u + Math.cos(u * 3 + t * 2.6 + ph) * 22 * u]); }
      G.line(ctx, pts, { color: col, lw: wid * (1 - 0) , seed }); };
    bar(300, 12, 330, [-0.35, 0.95], 0, 540); bar(300, 12, 360, [0.75, 0.6], 1.5, 541);
    bar(290, 48, 170, [0.4, 1], 2.5, 542); bar(270, 52, 150, [-0.2, 1], 3.3, 543);
    if (lg > 0.5) for (let i = 0; i < 6; i++) G.ellipse(ctx, 330 + i * 30 + Math.sin(t * 3) * 8, 70 + i * 26, 5, 5, { fill: '#fff', lw: 0, seed: 544 + i });
    ctx.restore();
  }

  // candirú: finito, transparente, con espinitas. mira a la derecha
  function candiru(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    const pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push([-180 + u * 360, Math.sin(u * 5 - t * 10) * 10 * (1 - u)]); }
    G.line(ctx, pts, { color: o.lleno ? 'rgba(200,30,50,0.75)' : 'rgba(255,220,220,0.75)', lw: 40, seed: 600 });
    G.line(ctx, pts, { color: 'rgba(120,60,60,0.5)', lw: 4, seed: 601 });
    G.ellipse(ctx, 150, -8, 7, 7, { fill: '#111', lw: 0, seed: 602 });
    G.line(ctx, [[175, 6], [205, 22]], { lw: 4, seed: 603 }); G.line(ctx, [[175, 10], [200, 30]], { lw: 4, seed: 604 });
    if (o.mood === 'smug') G.line(ctx, [[136, -26], [166, -18]], { lw: 5, seed: 605 });
    ctx.restore();
  }
  // pez grande de costado (víctima), mira a la izquierda
  function pezGrande(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2) * 0.04);
    ctx.save(); ctx.translate(200, 0); ctx.rotate(Math.sin(t * 7) * 0.2); G.poly(ctx, [[0, 0], [130, -110], [100, 0], [130, 110]], { fill: '#4A8AB8', lw: 7, seed: 620 }); ctx.restore();
    G.ellipse(ctx, 0, 0, 230, 130, { fill: '#6AAAD8', lw: 7, seed: 621 });
    G.line(ctx, [[-80, -95], [-55, 0], [-80, 95]], { color: o.sangra ? '#C8102A' : '#2A5A88', lw: 10, seed: 622 });
    G.ellipse(ctx, -150, -40, 28, 28, { fill: '#fff', lw: 5, seed: 623 }); G.ellipse(ctx, -150, -40, o.miedo ? 9 : 13, o.miedo ? 9 : 13, { fill: '#111', lw: 0, seed: 624 });
    G.line(ctx, [[-230, 20], [-190, o.miedo ? 44 : 34]], { lw: 6, seed: 625 });
    ctx.restore();
  }
  function pizza(ctx, x, y, s, seed) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.poly(ctx, [[-260, -60], [260, -60], [0, 140]], { fill: '#F4C04A', lw: 7, seed });
    G.rrect(ctx, -280, -90, 560, 46, 22, { fill: '#C88A3A', lw: 6, seed: seed + 1 });
    for (let i = 0; i < 5; i++) G.ellipse(ctx, -140 + i * 70, -20 + (i % 2) * 40, 26, 26, { fill: '#C83A2A', lw: 4, seed: seed + 2 + i });
    ctx.restore();
  }
  function edificioHotel(ctx, t, x, y) {
    G.rrect(ctx, x - 300, y - 300, 600, 420, 18, { fill: '#C8B088', lw: 7, seed: 700 });
    G.poly(ctx, [[x - 340, y - 300], [x, y - 420], [x + 340, y - 300]], { fill: '#8A3A2A', lw: 7, seed: 701 });
    for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { const wx = x - 200 + c * 200, wy = y - 200 + r * 170;
      G.rrect(ctx, wx - 60, wy - 55, 120, 110, 10, { fill: '#FFE89A', lw: 5, seed: 702 + r * 3 + c }); }
  }
  // gusanito que asoma por una ventana
  function gusano(ctx, x, y, s, t, seed, col = '#F4E0D0') {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const pts = []; for (let i = 0; i <= 6; i++) { const u = i / 6; pts.push([Math.sin(u * 4 + t * 6 + seed) * 14, 40 - u * 80]); }
    G.line(ctx, pts, { color: col, lw: 24, seed });
    G.ellipse(ctx, pts[6][0] - 6, -44, 4, 4, { fill: '#111', lw: 0, seed: seed + 1 }); G.ellipse(ctx, pts[6][0] + 6, -44, 4, 4, { fill: '#111', lw: 0, seed: seed + 2 });
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      rio(ctx, t);
      const [sx, sy] = shake(t, ev.asqueroso, 24);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.asqueroso - 0.1) G.rays(ctx, CX, 1000, { n: 16, r0: 300, r1: 1200, color: '#C8E06A', lw: 10, alpha: 0.18, spin: t * 0.4 });
      bagre(ctx, CX - 60 + Math.sin(t * 1.3) * 20, 1010, 1.05 * pop(t, a - 0.05, 0.4), t, { mood: 'smug' });
      ctx.restore();
      BIG(ctx, t, ev.asqueroso, 'ASQUEROSO', CX, 680, '#C8E06A', 110);
      C.pill(ctx, t, ev.ochenta, 'bigote de cana de los 80', CX, 1260, '#FFD22E');
      return ['El bicho más hdp #4', 'Este hijo de p#ta *tiene bigote*'];
    },
    function lengua(ctx, t, a) {
      rio(ctx, t, '#6A5A30', '#24180A');
      const lg = t > ev.lengua ? 1 : 0;
      const z = lerp(1.0, 1.45, out(t, a, 1.2));
      bagre(ctx, CX - 250 * z + 120, 960, z, t, { lengua: lg, mood: 'smug' });
      if (t > ev.facha && t < ev.lengua) { const x = 720, y = 760; G.line(ctx, [[x - 90, y - 60], [x + 90, y + 60]], { color: '#E8324A', lw: 14, seed: 150 }); G.line(ctx, [[x + 90, y - 60], [x - 90, y + 60]], { color: '#E8324A', lw: 14, seed: 151 }); C.pill(ctx, t, ev.facha, 'no es facha', x, 660, '#E8324A'); }
      BIG(ctx, t, ev.lengua, 'ES UNA LENGUA', CX, 680, '#FF6A8A', 95);
      C.pill(ctx, t, ev.barro, 'saborea el barro', 760, 1260, '#C8A060');
      return ['Ese bigote', 'es una *lengua*'];
    },
    function papilas(ctx, t, a) {
      rio(ctx, t);
      const pp = clamp((t - ev.cien + 0.2) / 1.6);
      bagre(ctx, 600, 900, 0.85 * pop(t, a, 0.4), t, { papilas: pp, lengua: 1 });
      BIG(ctx, t, ev.cien, '+100.000', 560, 700, '#FF6A8A', 120);
      const pv = pop(t, ev.vos - 0.1, 0.4);
      C.person(ctx, 180, 1300, 0.6 * pv, { eyes: t > ev.diez ? 'wide' : 'normal', mouth: t > ev.diez ? 'open' : 'smile', style: { shirt: '#19B8B2' } });
      if (t > ev.diez) C.text(ctx, '10.000', 400, 1180, { size: 70 * pop(t, ev.diez, 0.35), color: '#fff', stroke: '#0b1030', strokeW: 10 });
      return ['Papilas gustativas', '*100.000* contra tus 10.000'];
    },
    function orto(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F4C890');
      G.rrect(ctx, 60, 1240, 960, 40, 12, { fill: '#B07A4A', lw: 6, seed: 160 });
      pizza(ctx, 470, 1130, 1.0, 161);
      const baja = out(t, ev.pizza - 0.2, 0.6);
      const [sx, sy] = shake(t, ev.orto, 20, 0.7);
      ctx.save(); ctx.translate(sx, sy);
      bagre(ctx, 620, lerp(800, 1000, baja), 0.8 * pop(t, a, 0.4), t, { mood: t > ev.orto ? 'smug' : undefined, papilas: 1 });
      ctx.restore();
      if (t > ev.orto) G.rays(ctx, 330, 1000, { n: 10, r0: 60, r1: 200, color: '#FF6A8A', lw: 8, alpha: 0.6, spin: t * 2 });
      if (t > ev.orto) for (let i = 0; i < 3; i++) C.text(ctx, '¡ÑAM!', 180 + i * 10, 900 - i * 90 - ((t * 60) % 30), { size: 46, color: '#E8324A', stroke: '#fff', strokeW: 8, libre: false, alpha: i === 0 ? 1 : 0.5 / i });
      C.pill(ctx, t, ev.cola, 'hasta en la cola', 760, 660, '#E8324A');
      return ['Saborea la pizza', 'con el *o#to*'];
    },
    function hotel(ctx, t, a) {
      rio(ctx, t, '#5A6A3A', '#1A200C');
      const hx = CX, hy = 1060;
      edificioHotel(ctx, t, hx, hy);
      for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { const k = r * 3 + c; const wx = hx - 200 + c * 200, wy = hy - 190 + r * 170;
        gusano(ctx, wx, wy, 0.9 * pop(t, ev.hotel + 0.15 * k, 0.35), t, 720 + k * 4, ['#F4E0D0', '#C8E06A', '#F4B0C0'][k % 3]); }
      bagre(ctx, CX, 1250, 0.42, t, { mood: 'smug' });
      C.cartel(ctx, t, ev.hotel, 'HOTEL BAGRE', CX, 640, { col: '#FFD22E', size: 64 });
      C.pill(ctx, t, ev.parana, 'río Paraná', 230, 760, '#19B8B2');
      if (t > ev.cincuenta) C.text(ctx, '≈50 TIPOS', 800, 780, { size: 80 * pop(t, ev.cincuenta, 0.35), color: '#C8E06A', stroke: '#0b1030', strokeW: 12 });
      return ['Hotel de parásitos', 'casi *50 tipos*'];
    },
    function bichos(ctx, t, a) {
      rio(ctx, t);
      bagre(ctx, CX - 40, 1000, 1.05 * pop(t, a, 0.4), t, { gusanos: t > ev.gusanos - 0.1, piojos: t > ev.piojos - 0.1, lentes: t > ev.mosquea - 0.2, mood: 'smug' });
      C.pill(ctx, t, ev.gusanos, 'gusanos en la panza', 330, 660, '#F4E0D0');
      C.pill(ctx, t, ev.piojos, 'piojos en las agallas', 760, 760, '#7AD88A');
      BIG(ctx, t, ev.mosquea, 'NI SE MOSQUEA', CX, 1290, '#FFD22E', 80);
      return ['Lleno de bichos', 'y ni se *mosquea*'];
    },
    function candiru_(ctx, t, a) {
      rio(ctx, t, '#4A6A5A', '#10201A');
      const sang = t > ev.sangre;
      pezGrande(ctx, 680, 1000, 1.1 * pop(t, a, 0.4), t, { sangra: sang, miedo: t > ev.agallas });
      const p = out(t, ev.agallas - 0.4, 1.0);
      candiru(ctx, lerp(120, 520, p), lerp(800, 990, p), lerp(0.9, 0.55, p), t, { rot: lerp(0.3, 0.1, p), lleno: sang, mood: 'smug' });
      if (sang) for (let i = 0; i < 6; i++) { const q = ((t * 1.2 + i / 6) % 1); G.ellipse(ctx, 600 + i * 14, 1040 + q * 220, 9, 13, { fill: '#C8102A', lw: 2, seed: 640 + i, alpha: 1 - q }); }
      C.pill(ctx, t, ev.candiru, 'el primo: candirú', 330, 660, '#F4B0C0');
      BIG(ctx, t, ev.vampiro, 'VAMPIRO', CX, 790, '#E8324A', 110);
      C.pill(ctx, t, ev.agallas, 'se mete en las agallas', 680, 1260, '#E8324A');
      return ['Su primo, el candirú,', 'les chupa la *sangre*'];
    },
    function pito(ctx, t, a) {
      C.bg(ctx, '#A8D8F0', '#E8F4FF');
      G.ellipse(ctx, CX, 1330, 760, 200, { fill: '#7A6A3A', lw: 7, seed: 170 });
      G.rrect(ctx, -20, 1150, 400, 260, 30, { fill: '#6AB04A', lw: 7, seed: 171 });
      const miedo = t > ev.pito;
      C.person(ctx, 220, 1160, 0.75 * pop(t, a, 0.4), { eyes: miedo ? 'wide' : 'normal', mouth: miedo ? 'wavy' : 'smile', brows: miedo ? 'up' : undefined, sweat: miedo, style: { shirt: '#E8A23A' } });
      candiru(ctx, 760 + Math.sin(t * 2) * 30, 1270, 0.6, t, { rot: Math.PI, mood: 'smug' });
      if (t > ev.pito && t < ev.verso) C.text(ctx, '?', 600, 1000, { size: 140 * pop(t, ev.pito, 0.35), color: '#E8324A', stroke: '#0b1030', strokeW: 12, libre: false });
      BIG(ctx, t, ev.verso, 'VERSO', 680, 700, '#E8324A', 130);
      if (t > ev.verso) C.pill(ctx, t, ev.verso + 0.3, 'casi seguro', 680, 820, '#FFD22E');
      C.pill(ctx, t, ev.mees, 'igual no mees en el río', 640, 1000, '#19B8B2');
      return ['¿Se te mete por el pito?', '*casi seguro verso*'];
    },
    function cierre(ctx, t, a) {
      rio(ctx, t);
      bagre(ctx, CX - 60 + Math.sin(t * 1.3) * 20, 1010, 1.05 * pop(t, a - 0.05, 0.4), t, { mood: 'smug' });
      C.pill(ctx, t, ev.tinchoo, 'pedido de tinchoo', CX, 680, '#FFD22E');
      return ['Pedido de tinchoo', 'porque el bagre es *un hdp*'];
    },
  ]);
})();
