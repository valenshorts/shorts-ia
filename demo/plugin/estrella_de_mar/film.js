// Estrella de mar. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const POO = '#7A4A22';
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.09 * e; sh += 14 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  const rays = (ctx, t, color, alpha = 0.12, cy = 960) => G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 });
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  function mar(ctx, t, top = '#1E7AAA', bot = '#06304F') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = 0.07; ctx.fillStyle = '#BFE9FF'; const x = i * 240 + Math.sin(t * 0.4 + i) * 40; ctx.beginPath(); ctx.moveTo(x, 480); ctx.lineTo(x + 80, 480); ctx.lineTo(x + 240, 1500); ctx.lineTo(x + 110, 1500); ctx.fill(); ctx.restore(); }
    for (let i = 0; i < 18; i++) { const x = (i * 131.7) % 1080, y = 1340 - ((i * 97 + t * 60) % 780); G.ellipse(ctx, x + Math.sin(t * 2 + i) * 8, y, 5 + i % 4, 5 + i % 4, { fill: 'rgba(220,245,255,0.25)', lw: 2, seed: 880 + i }); }
  }
  function piso(ctx, t, col = '#E8D8A8', y0 = 1290, seed = 950) {
    G.poly(ctx, [[-100, y0], [300, y0 - 20 + Math.sin(t * 0.5) * 4], [700, y0 + 10], [1180, y0 - 15], [1180, 2000], [-100, 2000]], { fill: col, lw: 6, seed });
  }
  function cielo(ctx, t, top = '#7AC8F0', bot = '#F4E8C0') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 3; i++) { const x = ((t * (20 + i * 8) + i * 400) % 1400) - 160, y = 620 + i * 90;
      G.ellipse(ctx, x, y, 110, 40, { fill: 'rgba(255,255,255,0.8)', lw: 4, seed: 860 + i }); G.ellipse(ctx, x + 60, y - 20, 70, 36, { fill: 'rgba(255,255,255,0.8)', lw: 4, seed: 864 + i }); }
  }
  function playa(ctx, t) {
    cielo(ctx, t, '#5AC0F0', '#BFE8F8');
    G.ellipse(ctx, 880, 640, 70 + Math.sin(t * 2) * 4, 70 + Math.sin(t * 2) * 4, { fill: '#FFD22E', lw: 6, seed: 801 });
    G.poly(ctx, [[-100, 1000], [1180, 1000], [1180, 1110], [-100, 1110]], { fill: '#2AA8C8', lw: 5, seed: 802 });
    for (let i = 0; i < 6; i++) { const x = ((i * 220 + t * 60) % 1300) - 100; G.line(ctx, [[x, 1040 + (i % 2) * 30], [x + 60, 1030 + (i % 2) * 30], [x + 120, 1040 + (i % 2) * 30]], { color: '#E8FAFF', lw: 6, seed: 803 + i }); }
    piso(ctx, t, '#F4E4B0', 1110, 810);
    for (let i = 0; i < 30; i++) G.ellipse(ctx, (i * 71) % 1080, 1150 + (i * 37) % 160, 4, 3, { fill: '#D8C080', lw: 0, seed: 820 + i });
  }
  function poo(ctx, x, y, s, seed, alpha = 1) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.globalAlpha = alpha;
    G.ellipse(ctx, 0, 0, 60, 26, { fill: POO, lw: 5, seed });
    G.ellipse(ctx, 0, -28, 44, 22, { fill: POO, lw: 5, seed: seed + 1 });
    G.ellipse(ctx, 0, -52, 28, 18, { fill: POO, lw: 5, seed: seed + 2 });
    ctx.restore();
  }
  function zzz(ctx, x, y, t) { for (let i = 0; i < 3; i++) { const p = (t * 0.6 + i / 3) % 1; C.text(ctx, 'Z', x + p * 90 + i * 10, y - p * 200, { size: 40 + 40 * p, color: '#fff', alpha: 1 - p, stroke: '#0b1030', strokeW: 6 }); } }
  const estrellitas = (ctx, t, t0, x, y, col = '#FFD22E') => { const d = t - t0; if (d < 0 || d > 0.8) return;
    for (let i = 0; i < 8; i++) G.star(ctx, x + Math.cos(i * 0.8) * 160 * d, y + Math.sin(i * 0.8) * 160 * d, 26 * (1 - d) + 1, { fill: col, rot: t + i }); };
  const ojo = (ctx, x, y, r, t, seed, o = {}) => { if (o.cerrado) { G.line(ctx, [[x - r, y], [x + r, y]], { lw: 6, seed }); return; }
    G.ellipse(ctx, x, y, r, r, { fill: '#fff', lw: 4, seed }); const dx = Math.sin(t * 1.3 + seed) * r * 0.25; G.ellipse(ctx, x + dx, y, r * 0.45, r * 0.45, { fill: '#111', lw: 0, seed: seed + 1 }); };
  const ev = {
    cerebro: cue(0, 'cerebro'), cero: cue(0, 'Cero'), vive: cue(0, 'vive'),
    sangre: cue(1, 'sangre'), agua: cue(1, 'agua'), listo: cue(1, 'listo'),
    comer: cue(2, 'comer'), estomago: cue(2, 'estómago'), escupe: cue(2, 'escupe'),
    almeja: cue(3, 'almeja'), derrite: cue(3, 'derrite'), delivery: cue(3, 'delivery'),
    ojo: cue(4, 'ojo'), punta: cue(4, 'punta'), patas: cue(4, 'patas'),
    cortas: cue(5, 'cortás'), crece: cue(5, 'crece'), entera: cue(5, 'entera'),
    foto: cue(6, 'foto'), menos: cue(6, 'menos'), dificil: cue(6, 'difícil'),
  };
  // estrella de mar de frente. o: { col, brazos (array de 5 escalas), estomago 0-1, ojos (en puntas), cara }
  function estrella(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    const col = o.col || '#FF8A3A', br = o.brazos || [1, 1, 1, 1, 1];
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 0.8 + seed) * 0.08 + (o.rot || 0));
    const pts = [];
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, arm = Math.floor(i / 2), r = i % 2 === 0 ? (60 + 160 * br[arm]) * (1 + Math.sin(t * 2 + i) * 0.04) : 70; pts.push([Math.cos(a) * r, Math.sin(a) * r]); }
    G.poly(ctx, pts, { fill: col, lw: 7, seed: seed + 1 });
    for (let i = 0; i < 5; i++) { if (br[i] < 0.3) continue; const a = -Math.PI / 2 + i * 2 * Math.PI / 5; for (let k = 1; k < 4; k++) G.ellipse(ctx, Math.cos(a) * (40 + k * 40 * br[i]), Math.sin(a) * (40 + k * 40 * br[i]), 9, 9, { fill: 'rgba(255,255,255,0.45)', lw: 0, seed: seed + 10 + i * 4 + k }); }
    if (o.ojos) for (let i = 0; i < 5; i++) { if (br[i] < 0.3) continue; const a = -Math.PI / 2 + i * 2 * Math.PI / 5, r = 60 + 160 * br[i] - 26; ojo(ctx, Math.cos(a) * r, Math.sin(a) * r, 16, t, seed + 40 + i * 2); }
    if (o.cara !== false) { for (const d of [-1, 1]) ojo(ctx, d * 26, -12, 16, t, seed + 60 + d, { cerrado: o.tonta && Math.sin(t * 3) > 0.8 }); G.line(ctx, [[-22, 30], [0, 40 + Math.sin(t * 3) * 4], [22, 30]], { lw: 6, seed: seed + 64 }); }
    if (o.estomago > 0) { const e = o.estomago; ctx.save(); ctx.globalAlpha = 0.9;
      G.ellipse(ctx, 0, 40 + 120 * e, 70 * e + 10, 50 * e + 8 + Math.sin(t * 5) * 6 * e, { fill: '#E8A0B0', lw: 6, seed: seed + 70 }); ctx.restore(); }
    ctx.restore();
  }
  function almeja(ctx, x, y, s, t, seed, ab = 0) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 30, 150, 60, { fill: '#6A6A8A', lw: 6, seed });
    ctx.save(); ctx.translate(-140, 20); ctx.rotate(-ab * 0.8); G.ellipse(ctx, 140, -20, 150, 60, { fill: '#8A8AAA', lw: 6, seed: seed + 1 }); ctx.restore();
    if (ab > 0.2) G.ellipse(ctx, 0, 10, 90, 26, { fill: '#F4C8A0', lw: 4, seed: seed + 2 });
    ctx.restore(); }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.cerebro, ev.cero]);
      mar(ctx, t, '#2A9ACA', '#0A3A5A'); piso(ctx, t, '#F4E4B0', 1270);
      estrella(ctx, CX, 1000, 1.5, t, 10, { tonta: true });
      if (t > ev.cerebro) { const k = pop(t, ev.cerebro, 0.4); ctx.save(); ctx.translate(CX, 690); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 110, 80, { fill: '#FF9AB8', lw: 6, seed: 20 }); for (let i = 0; i < 3; i++) G.line(ctx, [[-80 + i * 60, -50], [-60 + i * 60, 0], [-80 + i * 60, 50]], { lw: 4, seed: 21 + i });
        G.line(ctx, [[-150, -110], [150, 110]], { color: '#D8303A', lw: 18, seed: 25 }); ctx.restore(); }
      BIG(ctx, t, ev.cero, 'CERO', 820, 860, '#FFD22E', 110);
      C.pill(ctx, t, ev.vive, 'y vive igual', CX, 1250, '#FF8A3A');
      return ['La estrella de mar', 'no tiene *cerebro*'];
    },
    function sangre(ctx, t) {
      punch(ctx, t, [ev.agua]);
      mar(ctx, t, '#1E7AAA', '#06304F');
      const llen = out(t, ev.agua - 0.2, 1.4);
      estrella(ctx, CX, 1000, 1.4, t, 100, { col: llen > 0.5 ? '#5AC0E8' : '#FF8A3A' });
      if (t > ev.sangre) { const k = pop(t, ev.sangre, 0.4); ctx.save(); ctx.translate(240, 700); ctx.scale(k, k); G.poly(ctx, [[0, -60], [40, 10], [0, 50], [-40, 10]], { fill: '#D8303A', lw: 5, seed: 110 }); G.line(ctx, [[-70, -70], [70, 70]], { color: '#fff', lw: 12, seed: 111 }); ctx.restore(); }
      for (let i = 0; i < 12; i++) { const p = ((t - ev.agua) * 1.5 + i / 12) % 1; if (t < ev.agua) break; G.ellipse(ctx, CX + Math.cos(i * 0.52) * (500 - p * 380), 1000 + Math.sin(i * 0.52) * (400 - p * 300), 12, 12, { fill: '#BFE9FF', lw: 2, seed: 120 + i, alpha: 1 - p * 0.5 }); }
      C.pill(ctx, t, ev.agua, 'se llena de agua de mar', CX, 1250, '#5AC0E8');
      return ['No tiene sangre:', 'usa *agua de mar*'];
    },
    function estomago(ctx, t) {
      punch(ctx, t, [ev.estomago, ev.escupe]);
      C.bg(ctx, '#3A2A5A', '#100A20');
      rays(ctx, t, '#E8A0B0', 0.1);
      const e = out(t, ev.estomago - 0.1, 0.8);
      estrella(ctx, CX, 900, 1.4, t, 200, { estomago: e + Math.sin(t * 4) * 0.05 * e });
      C.cartel(ctx, t, ev.escupe, 'EL ESTÓMAGO AFUERA', CX, 660, { col: '#E85A8A', size: 52 });
      C.pill(ctx, t, ev.comer, 'lo saca por la boca', CX, 1250, '#E8A0B0');
      return ['Para comer saca', 'el *estómago*'];
    },
    function almejaEsc(ctx, t) {
      punch(ctx, t, [ev.derrite, ev.delivery]);
      mar(ctx, t, '#2A8ABA', '#08385A'); piso(ctx, t, '#E8D8A8', 1270);
      const ab = out(t, ev.almeja, 0.8);
      almeja(ctx, CX, 1180, 1.3, t, 300, ab);
      estrella(ctx, CX, 920, 1.1, t, 310, { estomago: t > ev.almeja ? 0.9 + Math.sin(t * 5) * 0.1 : 0 });
      if (t > ev.derrite) for (let i = 0; i < 6; i++) { const p = (t * 1.3 + i / 6) % 1; G.ellipse(ctx, CX - 100 + i * 40, 1160 - p * 80, 10, 10, { fill: '#F4C8A0', lw: 2, seed: 320 + i, alpha: 1 - p }); }
      if (t > ev.delivery) { const k = pop(t, ev.delivery, 0.4); ctx.save(); ctx.translate(820, 720); ctx.scale(k, k); ctx.rotate(-0.1);
        G.rrect(ctx, -90, -60, 180, 120, 14, { fill: '#D8303A', lw: 6, seed: 330 }); G.line(ctx, [[-90, -10], [90, -10]], { color: '#fff', lw: 6, seed: 331 }); ctx.restore(); }
      C.pill(ctx, t, ev.derrite, 'la derrite adentro', 300, 640, '#F4C8A0');
      C.pill(ctx, t, ev.delivery, 'delivery de mierda', CX, 1250, '#D8303A');
      return ['Le mete el estómago', 'a la *almeja*'];
    },
    function ojos(ctx, t) {
      punch(ctx, t, [ev.ojo, ev.patas]);
      mar(ctx, t, '#1E5A9A', '#06203F');
      estrella(ctx, CX, 980, 1.6, t, 400, { ojos: t > ev.ojo, cara: false, rot: t * 0.3 });
      if (t > ev.punta) for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + i * 2 * Math.PI / 5 + t * 0.3; estrellitas(ctx, t, ev.punta + i * 0.1, CX + Math.cos(a) * 300, 980 + Math.sin(a) * 300); }
      C.pill(ctx, t, ev.ojo, 'un ojo en cada brazo', CX, 640, '#FFD22E');
      C.pill(ctx, t, ev.patas, 've con las patas', CX, 1300, '#FF8A3A');
      return ['Tiene un ojo', 'en *cada brazo*'];
    },
    function brazo(ctx, t) {
      punch(ctx, t, [ev.cortas, ev.entera]);
      mar(ctx, t, '#2A9ACA', '#0A3A5A'); piso(ctx, t, '#F4E4B0', 1290);
      const c = out(t, ev.cortas, 0.3), g = out(t, ev.crece, 1.0);
      estrella(ctx, 360, 980, 1.0, t, 500, { brazos: [1, 1, 1, 1, c > 0.5 ? 0.2 + 0.8 * g : 1] });
      if (t > ev.cortas) { const k = out(t, ev.cortas, 0.6); ctx.save(); ctx.translate(lerp(300, 780, k), lerp(900, 1010, k)); ctx.rotate(k * 2);
        const e = out(t, ev.entera - 0.3, 1.2);
        if (e > 0.05) { ctx.restore(); estrella(ctx, 780, 1010, 0.4 + 0.6 * e, t, 510, { brazos: [1, 0.2 + 0.8 * e, 0.2 + 0.8 * e, 0.2 + 0.8 * e, 0.2 + 0.8 * e] }); }
        else { G.poly(ctx, [[-30, -20], [140, 0], [-30, 20]], { fill: '#FF8A3A', lw: 6, seed: 520 }); ctx.restore(); } }
      if (t > ev.cortas && t < ev.cortas + 0.4) G.line(ctx, [[460, 760], [240, 1080]], { color: '#fff', lw: 14, seed: 530 });
      C.pill(ctx, t, ev.crece, 'le crece otro', 360, 700, '#FFD22E');
      C.cartel(ctx, t, ev.entera, 'ESTRELLA NUEVA', 760, 720, { col: '#FF5A3A', size: 50 });
      return ['De un solo brazo', 'se arma *otra entera*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.menos, ev.dificil]);
      playa(ctx, t);
      estrella(ctx, 700, 1230, 0.6, t, 600, { tonta: true });
      C.person(ctx, 300, 1240, 0.9, { pose: 'stand', style: { shirt: '#FF8A3A' } });
      // celular con flash
      ctx.save(); ctx.translate(430, 960); ctx.rotate(0.2); G.rrect(ctx, -40, -70, 80, 140, 12, { fill: '#222', lw: 5, seed: 610 }); ctx.restore();
      if (t > ev.foto && (t - ev.foto) % 1.2 < 0.15) { ctx.save(); ctx.globalAlpha = 0.6; ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, 1080, 1920); ctx.restore(); }
      C.cartel(ctx, t, ev.menos, 'MENOS CEREBRO QUE VOS', CX, 680, { col: '#3A6AD8', size: 48 });
      C.pill(ctx, t, ev.dificil, 'y mirá que es difícil, gil', CX, 1300, '#FFD22E');
      return ['Tiene menos cerebro', 'que *vos*'];
    },
  ]);
})();
