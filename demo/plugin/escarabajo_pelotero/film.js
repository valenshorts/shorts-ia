// El escarabajo pelotero. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    bolas: cue(0, 'bolas'), caca: cue(0, 'caca'), fuerte: cue(0, 'fuerte'),
    mil: cue(1, 'mil'), peso: cue(1, 'peso'), seis: cue(1, 'seis'), colectivos: cue(1, 'colectivos'), flojo: cue(1, 'flojo'),
    grandes: cue(2, 'grandes'), rueda: cue(2, 'rueda'), recta: cue(2, 'recta'), chorros: cue(2, 'chorros'),
    noche: cue(3, 'noche'), via: cue(3, 'Vía'), estrellas: cue(3, 'estrellas'),
    quema: cue(4, 'quema'), sube: cue(4, 'sube'), banquito: cue(4, 'banquito'),
    hembra: cue(5, 'hembra'), huevo: cue(5, 'huevo'), cria: cue(5, 'cría'), desayuno: cue(5, 'Desayuno'),
    egipcios: cue(6, 'egipcios'), dios: cue(6, 'dios'), juega: cue(6, 'juega'),
    laburo: cue(7, 'laburo'), literal: cue(7, 'literal'), lloron: cue(7, 'llorón'),
  };
  const BT = '#2A3A2A', BTL = '#4A7A5A', POO = '#7A5030', POOD = '#4A2E18';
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
  // escarabajo de costado mirando a la izquierda (empuja para atrás con las patas de atrás). o.walk, o.ojos, o.oro
  function bicho(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s); ctx.rotate(o.rot || 0);
    const w = (o.walk ? t * 12 : t * 2) + seed;
    for (let k = 0; k < 3; k++) for (const d of [0, 1]) { const lx = -50 + k * 55, sw = Math.sin(w + k * 2 + d * 3) * 14;
      G.line(ctx, [[lx, 20], [lx + (k - 1) * 30 + sw, 60], [lx + (k - 1) * 40 + sw * 1.4, 95]], { color: d ? '#1A2A1A' : BT, lw: 10, seed: seed + k * 2 + d }); }
    const col = o.oro ? '#E8B830' : BT, coll = o.oro ? '#FFE88A' : BTL;
    G.ellipse(ctx, 30, 0, 95, 62, { fill: col, lw: 6, seed: seed + 10 });
    G.line(ctx, [[30, -60], [30, 60]], { color: o.oro ? '#A87810' : '#1A2A1A', lw: 4, seed: seed + 11 });
    G.ellipse(ctx, 0, -28, 34, 14, { fill: coll, lw: 0, seed: seed + 12, alpha: 0.6 });
    // cabeza con pala
    G.ellipse(ctx, -75, 10, 42, 34, { fill: col, lw: 6, seed: seed + 13 });
    G.poly(ctx, [[-110, 0], [-140, 20], [-110, 34]], { fill: col, lw: 5, seed: seed + 14 });
    G.line(ctx, [[-80, -20], [-96, -50 + Math.sin(t * 5) * 6]], { color: col, lw: 6, seed: seed + 15 });
    ojo(ctx, -88, 0, 9, t, seed + 16, { cerrado: o.ojos === 'sleep' });
    ctx.restore();
  }
  function bola(ctx, x, y, r, t, rot, seed = 500) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    G.ellipse(ctx, 0, 0, r, r, { fill: POO, lw: 7, seed });
    for (let k = 0; k < 7; k++) { const a = k * 0.9, rr = r * (0.3 + (k % 3) * 0.2); G.ellipse(ctx, Math.cos(a) * rr, Math.sin(a) * rr, r * 0.12, r * 0.08, { fill: POOD, lw: 0, seed: seed + 1 + k }); }
    for (let k = 0; k < 3; k++) G.line(ctx, [[Math.cos(k * 2) * r * 0.5, Math.sin(k * 2) * r * 0.5], [Math.cos(k * 2) * r * 0.5 + 16, Math.sin(k * 2) * r * 0.5 - 8]], { color: '#C8A050', lw: 4, seed: seed + 9 + k });
    ctx.restore();
  }
  // escarabajo empujando la bola: bola a la derecha, bicho de cabeza a la izquierda con patas en la bola
  function empuja(ctx, x, y, s, t, seed, r = 120, spd = 1) {
    const rot = t * spd * 1.2;
    bola(ctx, x + 60 * s, y - r * s + 30 * s, r * s, t, rot, seed + 50);
    bicho(ctx, x - (r + 40) * s, y - 40 * s, s * 0.9, t, seed, { walk: true, rot: -0.5 });
  }
  const desierto = (ctx, t, top = '#F4B860', bot = '#F4D8A0') => { cielo(ctx, t, top, bot); fondo(ctx, t, '#D8A860', 1240); };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.caca, ev.fuerte]);
      desierto(ctx, t);
      rays(ctx, t, '#FFD22E', 0.04 + 0.1 * fade(t, ev.fuerte));
      empuja(ctx, CX + 40 + Math.sin(t * 0.8) * 30, 1240, 1.3 * pop(t, -0.1, 0.5), t, 10);
      C.pill(ctx, t, ev.bolas, 'bolas de caca', CX, 640, '#C8A050');
      cartel(ctx, t, ev.fuerte, 'EL MÁS FUERTE', CX, 790, '#D8303A', 440, 54);
      return ['El escarabajo pelotero', 'el más *fuerte* del mundo'];
    },
    function fuerza(ctx, t) {
      punch(ctx, t, [ev.mil, ev.colectivos]);
      C.bg(ctx, '#3A5A8A', '#0E1A30');
      G.poly(ctx, [[-100, 1220], [1180, 1220], [1180, 2000], [-100, 2000]], { fill: '#4A4E5A', lw: 6, seed: 40 });
      C.count(ctx, t, ev.mil - 0.3, 1141, CX, 700, { size: 130, pre: 'x', dur: 1.0 });
      // persona arrastrando colectivos
      const ck = out(t, ev.seis - 0.3, 0.8);
      if (ck > 0) for (let i = 0; i < 6; i++) { const bx = 420 + i * 190 - (t * 15) % 190 * 0 + (1 - ck) * 900; if (bx > 1200) continue;
        G.rrect(ctx, bx - 85, 1060, 170, 150, 18, { fill: ['#F2C230', '#3E6FD8', '#5AC07A'][i % 3], lw: 6, seed: 50 + i });
        G.rrect(ctx, bx - 70, 1080, 60, 40, 6, { fill: '#BFE6FF', lw: 3, seed: 56 + i }); G.rrect(ctx, bx + 5, 1080, 60, 40, 6, { fill: '#BFE6FF', lw: 3, seed: 62 + i });
        G.ellipse(ctx, bx - 50, 1210, 22, 22, { fill: '#2A2A30', lw: 4, seed: 68 + i }); G.ellipse(ctx, bx + 50, 1210, 22, 22, { fill: '#2A2A30', lw: 4, seed: 74 + i }); }
      if (ck > 0) { G.line(ctx, [[240, 1000], [340, 1130]], { color: '#8A5A2A', lw: 8, seed: 80 }); C.person(ctx, 200, 1210, 0.8, { pose: 'stand', style: { shirt: '#D8303A' } });
        for (let i = 0; i < 3; i++) { const p = (t * 1.5 + i / 3) % 1; G.ellipse(ctx, 170 + i * 30, 900 - p * 30, 7, 10, { fill: '#7FD4FF', lw: 2, seed: 82 + i, alpha: 1 - p }); } }
      if (t < ev.seis) bicho(ctx, CX, 1150, 1.4, t, 30, { flip: true });
      C.pill(ctx, t, ev.peso, 'su propio peso', CX, 840, '#FFD22E');
      C.pill(ctx, t, ev.colectivos, 'como 6 colectivos llenos', CX, 1250, '#F2C230');
      return ['Tira más de mil veces', 'su *propio peso*'];
    },
    function bolaEsc(ctx, t) {
      punch(ctx, t, [ev.grandes, ev.chorros]);
      desierto(ctx, t);
      const x = 200 + ((t - ev.rueda) > 0 ? (t - ev.rueda) * 120 : 0);
      empuja(ctx, Math.min(x + 300, 820), 1240, 1.0, t, 100, 150);
      G.line(ctx, [[60, 1260], [Math.min(x + 300, 820) - 200, 1260]], { color: '#B88A50', lw: 6, seed: 110 });
      // chorros acechando
      if (t > ev.chorros - 0.3) for (let i = 0; i < 2; i++) { const k = pop(t, ev.chorros - 0.3 + i * 0.15, 0.4);
        ctx.save(); ctx.translate(980 - i * 130, 1180 - i * 20); ctx.scale(k, k); bicho(ctx, 0, 0, 0.6, t + i, 120 + i * 9, { flip: true });
        G.rrect(ctx, -60, -40, 80, 20, 8, { fill: '#111', lw: 0, seed: 130 + i }); ctx.restore(); }
      C.pill(ctx, t, ev.grandes, 'más grandes que él', CX, 640, '#C8A050');
      C.pill(ctx, t, ev.recta, 'en línea recta', 300, 760, '#19B8B2');
      return ['La rueda', 'en *línea recta*'];
    },
    function estrellas(ctx, t) {
      punch(ctx, t, [ev.via, ev.estrellas]);
      C.space(ctx, t, '#05081f', '#1A1A4A');
      const vk = fade(t, ev.via - 0.3, 0.8);
      ctx.save(); ctx.globalAlpha = 0.3 * vk; ctx.translate(CX, 760); ctx.rotate(-0.4);
      for (let i = 0; i < 60; i++) G.ellipse(ctx, -600 + i * 20, Math.sin(i * 7.7) * 60, 3 + (i % 3) * 2, 3 + (i % 3) * 2, { fill: '#FFF8E0', lw: 0, seed: 150 + i });
      G.ellipse(ctx, 0, 0, 560, 70, { fill: 'rgba(200,200,255,0.4)', lw: 0, seed: 149 }); ctx.restore();
      for (let i = 0; i < 25; i++) G.star(ctx, (i * 173) % 1080, 580 + (i * 67) % 480, 6 + 4 * Math.abs(Math.sin(t * 2 + i)), { fill: '#FFF8E0', rot: i });
      G.poly(ctx, [[-100, 1200], [1180, 1180], [1180, 2000], [-100, 2000]], { fill: '#2A2418', lw: 6, seed: 220 });
      empuja(ctx, CX + 80, 1210, 0.9, t, 160);
      if (t > ev.estrellas) G.line(ctx, [[CX - 100, 1060], [700, 760]], { color: 'rgba(255,248,200,0.6)', lw: 6, seed: 230 });
      C.pill(ctx, t, ev.via, 'se guía con la Vía Láctea', CX, 1250, '#BFC8FF');
      return ['De noche', 'navega con la *Vía Láctea*'];
    },
    function banquito(ctx, t) {
      punch(ctx, t, [ev.quema, ev.banquito]);
      desierto(ctx, t, '#F48A40', '#F4C080');
      for (let i = 0; i < 6; i++) { const p = (t * 0.8 + i / 6) % 1; G.line(ctx, [[120 + i * 160, 1240 - p * 80], [140 + i * 160 + Math.sin(t * 5 + i) * 15, 1200 - p * 80]], { color: 'rgba(255,120,60,0.6)', lw: 6, seed: 240 + i, alpha: 1 - p }); }
      const up = out(t, ev.sube - 0.2, 0.6);
      bola(ctx, CX, 1100, 150, t, 0.2 * Math.sin(t), 260);
      bicho(ctx, lerp(CX - 300, CX, up), lerp(1200, 900, up) - Math.abs(Math.sin(t * 3)) * 6 * up, 1.0, t, 270, { walk: up < 1 });
      if (up >= 1) for (let i = 0; i < 3; i++) { const p = (t * 1.2 + i / 3) % 1; G.line(ctx, [[CX - 40 + i * 40, 960 + p * 30], [CX - 30 + i * 40, 990 + p * 30]], { color: '#7FD4FF', lw: 6, seed: 280 + i, alpha: 1 - p }); }
      C.pill(ctx, t, ev.quema, 'la arena quema', CX, 640, '#F48A40');
      cartel(ctx, t, ev.banquito, 'BANQUITO DE CACA', CX, 760, '#7A5030', 520, 50);
      return ['Se sube a la bola', 'para *enfriarse*'];
    },
    function cria(ctx, t) {
      punch(ctx, t, [ev.huevo, ev.desayuno]);
      C.bg(ctx, '#6A4028', '#22120A');
      // corte de la bola bajo tierra
      ctx.save(); ctx.translate(CX, 1000);
      G.ellipse(ctx, 0, 0, 230, 230, { fill: POO, lw: 8, seed: 300 });
      G.ellipse(ctx, 0, 0, 110, 110, { fill: '#5A3A20', lw: 6, seed: 301 });
      const hk = pop(t, ev.huevo - 0.2, 0.4);
      if (t < ev.cria && hk > 0) G.ellipse(ctx, 0, 0, 40 * hk, 52 * hk, { fill: '#F4EDE0', lw: 5, seed: 302 });
      if (t >= ev.cria) { const k = pop(t, ev.cria, 0.4); ctx.save(); ctx.scale(k, k); ctx.rotate(Math.sin(t * 3) * 0.1);
        G.ellipse(ctx, 0, 10, 70, 44, { fill: '#F4EDE0', lw: 5, seed: 303 }); for (let i = 0; i < 4; i++) G.line(ctx, [[-50 + i * 30, -20], [-46 + i * 30, 40]], { color: '#D8C8B0', lw: 4, seed: 304 + i });
        G.ellipse(ctx, 60, 0, 26, 24, { fill: '#C8A050', lw: 4, seed: 309 }); G.ellipse(ctx, 80, 6, 8, 6 + 5 * Math.abs(Math.sin(t * 10)), { fill: '#3A1A10', lw: 0, seed: 310 }); ctx.restore(); }
      ctx.restore();
      bicho(ctx, 260, 760, 0.8, t, 320, {});
      C.pill(ctx, t, ev.hembra, 'pone el huevo en la bola', CX, 640, '#F4EDE0');
      cartel(ctx, t, ev.desayuno, 'DESAYUNO DE CAMPEONES', CX, 1250, '#D8303A', 660, 44);
      return ['La cría nace', 'comiendo *caca*'];
    },
    function egipto(ctx, t) {
      punch(ctx, t, [ev.dios, ev.juega]);
      cielo(ctx, t, '#F4A050', '#F4E0A0');
      G.poly(ctx, [[600, 1200], [860, 820], [1120, 1200]], { fill: '#D8B060', lw: 6, seed: 340 });
      G.poly(ctx, [[-60, 1200], [180, 880], [420, 1200]], { fill: '#C8A050', lw: 6, seed: 341 });
      fondo(ctx, t, '#E8C080', 1200);
      rays(ctx, t, '#FFD22E', 0.12, 900);
      const k = pop(t, ev.egipcios - 0.2, 0.5);
      bicho(ctx, CX, 900 + Math.sin(t * 2) * 15, 1.5 * k, t, 350, { oro: true });
      G.ellipse(ctx, CX - 40, 760, 300, 40, { fill: 'rgba(0,0,0,0)', lw: 8, seed: 360, alpha: fade(t, ev.dios) });
      if (t > ev.juega) bola(ctx, CX + 260, 1100, 70, t, t * 2, 370);
      C.pill(ctx, t, ev.dios, 'lo adoraban como un dios', CX, 640, '#FFD22E');
      return ['Los egipcios', 'lo adoraban como un *dios*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.literal, ev.lloron]);
      C.bg(ctx, '#2A1A4A', '#0A0618');
      rays(ctx, t, '#FFD22E', 0.12);
      // escritorio con oficinista llorón
      C.person(ctx, 260, 1220, 0.9, { pose: 'stand', style: { shirt: '#9AA0AA' } });
      if (t > ev.lloron - 0.3) for (let i = 0; i < 2; i++) { const p = (t * 1.4 + i / 2) % 1; G.ellipse(ctx, 230 + i * 60, 930 + p * 80, 8, 12, { fill: '#7FD4FF', lw: 2, seed: 390 + i, alpha: 1 - p }); }
      empuja(ctx, 800, 1230, 0.9, t, 400);
      // casco de obrero en el escarabajo
      cartel(ctx, t, ev.literal, 'LITERAL', 760, 760, '#7A5030', 320, 58);
      C.pill(ctx, t, ev.laburo, '"mi laburo es una mierda"', 300, 660, '#9AA0AA');
      return ['Este lo hace literal', 'y *no se queja*'];
    },
  ]);
})();
