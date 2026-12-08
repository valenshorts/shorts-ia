// El pepino de mar. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    asusta: cue(0, 'asusta'), tripas: cue(0, 'tripas'), defiende: cue(0, 'defiende'),
    masticando: cue(1, 'masticando'), raja: cue(1, 'raja'), semanas: cue(1, 'semanas'), crecer: cue(1, 'crecer'),
    respira: cue(2, 'respira'), chupa: cue(2, 'chupa'), larga: cue(2, 'larga'),
    pez: cue(3, 'pez'), cola: cue(3, 'cola'), noche: cue(3, 'noche'), inquilino: cue(3, 'inquilino'),
    cerebro: cue(4, 'cerebro'), termo: cue(4, 'termo'), vive: cue(4, 'vive'),
    arena: cue(5, 'arena'), limpita: cue(5, 'limpita'), aspiradora: cue(5, 'aspiradora'),
    agarras: cue(6, 'agarrás'), duro: cue(6, 'duro'), blando: cue(6, 'blando'),
    asia: cue(7, 'Asia'), fortunas: cue(7, 'fortunas'), guiso: cue(7, 'guiso'),
  };
  const PB = '#8A5A3A', PD = '#5A3A22', PL = '#B88A5A';
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.09 * e; sh += 14 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  const rays = (ctx, t, color, alpha = 0.12, cy = 960) => G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 });
  const confeti = (ctx, t, t0) => { if (t < t0) return; for (let i = 0; i < 40; i++) { const d = t - t0, x = (i * 97) % 1080 + Math.sin(t * 2 + i) * 30, y = 520 + ((d * (220 + (i % 5) * 60) + i * 37) % 900);
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 4 + i); ctx.fillStyle = ['#FFD22E', '#FF5FA8', '#19B8B2', '#ff5a3a'][i % 4]; ctx.fillRect(-10, -5, 20, 10); ctx.restore(); } };
  function sea(ctx, t, top = '#1E5A9A', bot = '#06203F') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = 0.06; ctx.fillStyle = '#BFE9FF'; const x = i * 240 + Math.sin(t * 0.4 + i) * 40; ctx.beginPath(); ctx.moveTo(x, 480); ctx.lineTo(x + 80, 480); ctx.lineTo(x + 240, 1500); ctx.lineTo(x + 110, 1500); ctx.fill(); ctx.restore(); }
    for (let i = 0; i < 20; i++) { const x = (i * 131.7) % 1080, y = 1340 - ((i * 97 + t * 60) % 780); G.ellipse(ctx, x + Math.sin(t * 2 + i) * 8, y, 5 + i % 4, 5 + i % 4, { fill: 'rgba(220,245,255,0.25)', lw: 2, seed: 880 + i }); }
  }
  function fondo(ctx, t, col = '#C8A05A', y0 = 1290, seed = 950) {
    G.poly(ctx, [[-100, y0], [300, y0 - 20 + Math.sin(t * 0.5) * 4], [700, y0 + 10], [1180, y0 - 15], [1180, 2000], [-100, 2000]], { fill: col, lw: 6, seed });
  }
  function cielo(ctx, t, top = '#7AC8F0', bot = '#F4D8A0') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 3; i++) { const x = ((t * (20 + i * 8) + i * 400) % 1400) - 160, y = 620 + i * 90;
      G.ellipse(ctx, x, y, 110, 40, { fill: 'rgba(255,255,255,0.75)', lw: 4, seed: 860 + i }); G.ellipse(ctx, x + 60, y - 20, 70, 36, { fill: 'rgba(255,255,255,0.75)', lw: 4, seed: 864 + i }); }
  }
  // líneas de olor verdes que suben
  function olor(ctx, t, x, y, n = 3, col = '#8ACB3A', h = 160, alpha = 1) {
    for (let i = 0; i < n; i++) { const p = (t * 0.7 + i / n) % 1, ox = x + (i - (n - 1) / 2) * 50;
      ctx.save(); ctx.globalAlpha = alpha * (1 - p) * 0.9;
      G.line(ctx, [[ox, y - p * h], [ox + 20 + Math.sin(t * 4 + i) * 10, y - p * h - 40], [ox - 10, y - p * h - 80], [ox + 15, y - p * h - 120]], { color: col, lw: 9, seed: 870 + i });
      ctx.restore(); }
  }
  const estrellitas = (ctx, t, t0, x, y, col = '#FFD22E') => { const d = t - t0; if (d < 0 || d > 0.8) return;
    for (let i = 0; i < 8; i++) G.star(ctx, x + Math.cos(i * 0.8) * 160 * d, y + Math.sin(i * 0.8) * 160 * d, 26 * (1 - d), { fill: col, rot: t + i }); };
  const cartel = (ctx, t, t0, txt, x, y, col = '#D8303A', w = 460, size = 52) => { if (t < t0) return; const k = pop(t, t0, 0.35);
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.06 + Math.sin(t * 4) * 0.03); ctx.scale(k, k);
    G.rrect(ctx, -w / 2, -60, w, 120, 20, { fill: col, lw: 7, seed: 890 }); C.text(ctx, txt, 0, 20, { size, color: '#fff', shadow: false }); ctx.restore(); };
  const ojo = (ctx, x, y, r, t, seed, o = {}) => { if (o.cerrado) { G.line(ctx, [[x - r, y], [x + r, y]], { lw: 6, seed }); return; }
    G.ellipse(ctx, x, y, r, r, { fill: o.fill || '#fff', lw: 4, seed }); const dx = Math.sin(t * 1.3 + seed) * r * 0.25; G.ellipse(ctx, x + dx + (o.mira || 0) * r * 0.3, y, r * 0.45, r * 0.45, { fill: '#111', lw: 0, seed: seed + 1 }); };
  // pepino de mar de costado, boca a la derecha, culo a la izquierda. o.tripas 0-1, o.blando 0-1, o.duro 0-1, o.respira, o.pez 0-1, o.susto
  function pepino(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const bl = o.blando || 0, du = o.duro || 0;
    const wob = Math.sin(t * 2.2 + seed) * 0.04 + bl * Math.sin(t * 9) * 0.18;
    ctx.save(); ctx.scale(1 + wob - du * 0.05, 1 - wob - bl * 0.35 + du * 0.05); ctx.translate(0, bl * 60);
    // tripas que salen por atrás
    const tr = o.tripas || 0;
    if (tr > 0) for (let k = 0; k < 4; k++) { const L = 260 * tr, ph = k * 1.3;
      const pts = []; for (let i = 0; i <= 8; i++) { const u = i / 8; pts.push([-250 - u * L, 10 + k * 10 + Math.sin(u * 8 + t * 4 + ph) * 40 * u]); }
      G.line(ctx, pts, { color: ['#E46A7A', '#F29AA8', '#C8506A', '#F4C0A0'][k], lw: 16, seed: seed + 40 + k }); }
    // agua que entra y sale por atrás
    if (o.respira) { const ph = (t * 1.2) % 2, inn = ph < 1;
      for (let i = 0; i < 5; i++) { const p = (ph % 1 + i / 5) % 1, d = inn ? 1 - p : p; G.ellipse(ctx, -260 - d * 200, 10 + Math.sin(i * 2 + t * 3) * 30, 10, 10, { fill: 'rgba(200,240,255,0.6)', lw: 3, seed: seed + 50 + i }); }
      const ax = inn ? -1 : 1; G.line(ctx, [[-380 - 40 * ax, -80], [-380 + 40 * ax, -80]], { color: '#BFF0FF', lw: 10, seed: seed + 56 }); G.poly(ctx, [[-380 + 60 * ax, -80], [-380 + 30 * ax, -100], [-380 + 30 * ax, -60]], { fill: '#BFF0FF', lw: 3, seed: seed + 57 }); }
    // cuerpo con bultitos
    G.rrect(ctx, -260, -90, 520, 180, 90, { fill: du > 0.5 ? '#6A4A30' : PB, lw: 7, seed: seed });
    G.rrect(ctx, -230, 30, 460, 50, 25, { fill: PL, lw: 0, seed: seed + 1 });
    for (let k = 0; k < 11; k++) { const bx = -210 + k * 42, by = -70 + (k % 2) * 16; G.ellipse(ctx, bx, by, 14 + du * 4, 12, { fill: PD, lw: 3, seed: seed + 2 + k }); }
    // tentáculos de la boca adelante
    for (let k = 0; k < 6; k++) { const a = -0.8 + k * 0.32 + Math.sin(t * 3 + k) * 0.15; G.line(ctx, [[250, 0], [250 + Math.cos(a) * 50, Math.sin(a) * 50], [250 + Math.cos(a) * 85, Math.sin(a) * 85 + Math.sin(t * 4 + k) * 8]], { color: '#E8C89A', lw: 10, seed: seed + 20 + k }); }
    // ojitos de dibujo (licencia artística)
    ojo(ctx, 170, -30, 16, t, seed + 30, { cerrado: o.ojos === 'sleep' });
    if (o.susto) { G.ellipse(ctx, 200, 20, 18, 24, { fill: '#3A1A10', lw: 4, seed: seed + 33 }); }
    // pez saliendo del culo
    const pz = o.pez || 0;
    if (pz > 0) { ctx.save(); ctx.translate(-250 - 90 * pz, 0); ctx.rotate(Math.sin(t * 5) * 0.1);
      G.ellipse(ctx, 0, 0, 80, 22, { fill: '#E8EEF4', lw: 4, seed: seed + 60 }); G.ellipse(ctx, -55, -4, 7, 7, { fill: '#111', lw: 0, seed: seed + 61 }); ctx.restore(); }
    ctx.restore();
    ctx.restore();
  }
  function cangrejo(ctx, x, y, s, t, mastica) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (let k = 0; k < 3; k++) for (const d of [-1, 1]) G.line(ctx, [[d * 40, 10 + k * 15], [d * 110, 30 + k * 18 + Math.sin(t * 8 + k) * 6]], { color: '#C8402A', lw: 9, seed: 400 + k + (d > 0 ? 3 : 0) });
    G.ellipse(ctx, 0, 0, 90, 60, { fill: '#E85A3A', lw: 6, seed: 410 });
    for (const d of [-1, 1]) { G.line(ctx, [[d * 70, -20], [d * 120, -80]], { color: '#C8402A', lw: 12, seed: 411 + d }); const cl = Math.abs(Math.sin(t * (mastica ? 10 : 2)));
      G.ellipse(ctx, d * 130, -100, 34, 26 - 8 * cl, { fill: '#E85A3A', lw: 5, seed: 414 + d }); }
    for (const d of [-1, 1]) { G.line(ctx, [[d * 20, -55], [d * 26, -85]], { lw: 5, seed: 417 + d }); G.ellipse(ctx, d * 26, -92, 10, 10, { fill: '#fff', lw: 3, seed: 419 + d }); G.ellipse(ctx, d * 27, -92, 4, 4, { fill: '#111', lw: 0, seed: 421 + d }); }
    ctx.restore();
  }
  const fondoMar = (ctx, t) => { sea(ctx, t, '#1E6A8A', '#06223A'); fondo(ctx, t, '#D8C08A', 1250); };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.asusta, ev.tripas]);
      fondoMar(ctx, t);
      rays(ctx, t, '#E46A7A', 0.03 + 0.1 * fade(t, ev.tripas));
      pepino(ctx, CX + 120, 1000, 1.25 * pop(t, -0.1, 0.5), t, 10, { susto: t > ev.asusta, tripas: out(t, ev.tripas, 0.8) });
      C.pill(ctx, t, ev.asusta, 'se asusta', CX, 640, '#19B8B2');
      C.pill(ctx, t, ev.tripas, 'tira las tripas por el culo', CX, 1250, '#E46A7A');
      return ['El pepino de mar', 'te tira las *tripas*'];
    },
    function dato1(ctx, t) {
      punch(ctx, t, [ev.raja, ev.crecer]);
      fondoMar(ctx, t);
      // tripas sueltas que mastica el cangrejo
      for (let k = 0; k < 3; k++) { const pts = []; for (let i = 0; i <= 6; i++) pts.push([220 + i * 30, 1060 + Math.sin(i + t * 5 + k) * 30 + k * 12]); G.line(ctx, pts, { color: ['#E46A7A', '#F29AA8', '#C8506A'][k], lw: 14, seed: 60 + k }); }
      cangrejo(ctx, 300, 1120, 0.9, t, true);
      const rk = out(t, ev.raja, 0.9);
      pepino(ctx, lerp(760, 1300, rk), 960, 0.75, t, 40, {});
      if (t > ev.semanas) { const k = pop(t, ev.semanas, 0.4); ctx.save(); ctx.translate(780, 720); ctx.scale(k, k);
        G.rrect(ctx, -130, -100, 260, 200, 20, { fill: '#F4F7FB', lw: 6, seed: 80 }); G.rrect(ctx, -130, -100, 260, 50, 20, { fill: '#D8303A', lw: 6, seed: 81 });
        for (let i = 0; i < 4; i++) G.line(ctx, [[-90 + i * 60, -30], [-70 + i * 60, 50]], { color: i < ((t - ev.semanas) * 3) % 5 ? '#19B8B2' : '#C9CED8', lw: 10, seed: 82 + i }); ctx.restore(); }
      C.pill(ctx, t, ev.crecer, 'le vuelven a crecer', CX, 1250, '#5AC07A');
      return ['Se raja y en semanas', 'le *vuelven a crecer*'];
    },
    function respira(ctx, t) {
      punch(ctx, t, [ev.respira]);
      fondoMar(ctx, t);
      pepino(ctx, CX + 160, 990, 1.2, t, 70, { respira: true });
      cartel(ctx, t, ev.respira, 'RESPIRA POR EL CULO', CX, 700, '#19B8B2', 640, 50);
      C.pill(ctx, t, ev.chupa, 'chupa por atrás', 300, 1250, '#7FD4FF');
      C.pill(ctx, t, ev.larga, 'larga por atrás', 780, 1250, '#7FD4FF');
      return ['Respira', 'por el *culo*'];
    },
    function inquilino(ctx, t) {
      punch(ctx, t, [ev.pez, ev.inquilino]);
      const night = fade(t, ev.noche - 0.2, 0.6);
      sea(ctx, t, night ? '#0A1A3A' : '#1E6A8A', '#03101E'); fondo(ctx, t, '#C8B080', 1250);
      if (night > 0) G.ellipse(ctx, 880, 640, 60, 60, { fill: '#F4EDC0', lw: 5, seed: 100, alpha: night });
      const pz = t < ev.cola ? out(t, ev.pez - 0.2, 0.6) : t < ev.noche ? 1 - out(t, ev.cola, 0.6) : out(t, ev.noche, 0.8);
      pepino(ctx, CX + 150, 1000, 1.15, t, 90, { pez: pz, ojos: night > 0.5 ? 'sleep' : undefined });
      if (t > ev.inquilino) { const k = pop(t, ev.inquilino, 0.4); ctx.save(); ctx.translate(260, 760); ctx.scale(k, k); ctx.rotate(Math.sin(t * 3) * 0.05);
        G.rrect(ctx, -130, -60, 260, 120, 10, { fill: '#F4EDE0', lw: 6, seed: 110 }); C.text(ctx, 'SE ALQUILA', 0, 15, { size: 40, color: '#D8303A', shadow: false }); ctx.restore(); }
      C.pill(ctx, t, ev.pez, 'un pez vive en su culo', CX, 640, '#E8EEF4');
      return ['Un pez', 'le vive en el *culo*'];
    },
    function cerebro(ctx, t) {
      punch(ctx, t, [ev.cerebro, ev.termo]);
      C.bg(ctx, '#3A2A5A', '#100820');
      rays(ctx, t, '#FF9AB4', 0.08);
      pepino(ctx, CX, 1020, 1.2, t, 120, {});
      // cerebro tachado
      const k = pop(t, ev.cerebro - 0.1, 0.4);
      if (k > 0) { ctx.save(); ctx.translate(CX, 740 + Math.sin(t * 2) * 10); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 120, 80, { fill: '#FF9AB4', lw: 6, seed: 130 }); for (let i = 0; i < 4; i++) G.line(ctx, [[-80 + i * 50, -50], [-70 + i * 50, 40]], { color: '#C8607A', lw: 5, seed: 131 + i });
        const x = out(t, ev.cerebro + 0.3, 0.3); G.line(ctx, [[-150, -100], [-150 + 300 * x, -100 + 200 * x]], { color: '#D8303A', lw: 18, seed: 136 }); G.line(ctx, [[150, -100], [150 - 300 * x, -100 + 200 * x]], { color: '#D8303A', lw: 18, seed: 137 }); ctx.restore(); }
      if (t > ev.termo) { const tk = pop(t, ev.termo, 0.4); ctx.save(); ctx.translate(880, 1050); ctx.scale(tk, tk); ctx.rotate(Math.sin(t * 3) * 0.1);
        G.rrect(ctx, -40, -120, 80, 240, 20, { fill: '#C9CED8', lw: 6, seed: 140 }); G.rrect(ctx, -30, -150, 60, 40, 10, { fill: '#3A3E4A', lw: 5, seed: 141 }); ctx.restore(); }
      C.pill(ctx, t, ev.vive, 'y vive igual', CX, 1250, '#FF9AB4');
      return ['No tiene', '*cerebro*'];
    },
    function arena(ctx, t) {
      punch(ctx, t, [ev.arena, ev.aspiradora]);
      fondoMar(ctx, t);
      pepino(ctx, CX, 1050, 1.05, t, 150, {});
      // arena sucia entra por adelante, sale limpia por atrás
      for (let i = 0; i < 8; i++) { const p = (t * 0.8 + i / 8) % 1;
        G.ellipse(ctx, 900 - p * 110, 1150 - p * 90, 10, 8, { fill: '#7A6A4A', lw: 2, seed: 160 + i, alpha: 1 - p });
        G.ellipse(ctx, 260 - p * 180, 1060 + p * 150, 10, 8, { fill: '#F4E8C0', lw: 2, seed: 170 + i, alpha: 1 - p }); }
      if (t > ev.limpita) for (let i = 0; i < 3; i++) G.star(ctx, 130 + i * 60, 1180 - Math.abs(Math.sin(t * 3 + i)) * 40, 18, { fill: '#FFF8C0', rot: t + i });
      cartel(ctx, t, ev.aspiradora, 'ASPIRADORA CON ANO', CX, 720, '#7A5AD8', 620, 48);
      C.pill(ctx, t, ev.arena, 'traga arena', 860, 1250, '#C8A05A');
      C.pill(ctx, t, ev.limpita, 'la caga limpita', 260, 1250, '#F4E8C0');
      return ['Traga arena', 'y la caga *limpita*'];
    },
    function blando(ctx, t) {
      punch(ctx, t, [ev.duro, ev.blando]);
      fondoMar(ctx, t);
      const du = t > ev.duro && t < ev.blando ? 1 : 0, bl = t > ev.blando ? out(t, ev.blando, 0.4) : 0;
      pepino(ctx, CX, 1020, 1.1, t, 180, { duro: du, blando: bl });
      // mano que lo agarra
      const hk = out(t, ev.agarras - 0.2, 0.5);
      G.limb(ctx, [[CX + 60, lerp(400, 720, hk) - 300], [CX, lerp(400, 720, hk) + 90]], { color: '#E9B48A', lw: 90, outline: '#7a4a30' });
      if (du) cartel(ctx, t, ev.duro, 'DURO COMO UN PALO', CX, 640, '#6A4A30', 560, 46);
      if (bl > 0) cartel(ctx, t, ev.blando, 'BLANDO COMO UN MOCO', CX, 640, '#5AC07A', 600, 46);
      return ['Duro como un palo', 'o *blando como un moco*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.fortunas, ev.guiso]);
      C.bg(ctx, '#5A1A1A', '#1A0606');
      rays(ctx, t, '#FFD22E', 0.12);
      // plato caro con pepino
      ctx.save(); ctx.translate(CX, 1000);
      G.ellipse(ctx, 0, 80, 360, 70, { fill: '#F4F7FB', lw: 7, seed: 200 });
      ctx.restore();
      pepino(ctx, CX, 1020, 0.7, t, 210, { ojos: 'sleep' });
      for (let i = 0; i < 6; i++) { const k = pop(t, ev.fortunas + i * 0.1, 0.4); if (k <= 0) continue; const p = ((t - ev.fortunas) * 0.5 + i / 6) % 1;
        C.text(ctx, '$', 150 + i * 160, 600 + p * 500, { size: 90 * k, color: '#5AC07A', stroke: '#0b1030', strokeW: 8 }); }
      // olla de guiso
      if (t > ev.guiso - 0.2) { const k = pop(t, ev.guiso - 0.2, 0.4); ctx.save(); ctx.translate(860, 1200); ctx.scale(k, k);
        G.rrect(ctx, -90, -60, 180, 110, 20, { fill: '#5A5E6A', lw: 6, seed: 220 }); ctx.restore(); olor(ctx, t, 860, 1130, 3, '#FFFFFF', 120, k * 0.7); }
      C.pill(ctx, t, ev.asia, 'carísimo en Asia', CX, 640, '#FFD22E');
      return ['Y vos te quejás', 'del *guiso*'];
    },
  ]);
})();
