// Langosta. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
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
    pis: cue(0, 'pis'), cara: cue(0, 'cara'), jeta: cue(0, 'jeta'),
    pelea: cue(1, 'pelea'), mea: cue(1, 'mea'), manda: cue(1, 'manda'), barra: cue(1, 'barra'),
    hembra: cue(2, 'hembra'), pis2: cue(2, 'pis'), romanticismo: cue(2, 'romanticismo'),
    mastica: cue(3, 'Mastica'), dientes: cue(3, 'dientes'), panza: cue(3, 'panza'),
    azul: cue(4, 'azul'), princesa: cue(4, 'princesa'), mea4: cue(4, 'mea'),
    siglos: cue(5, 'siglos'), pobres: cue(5, 'pobres'), presos: cue(5, 'presos'), quejaban: cue(5, 'quejaban'),
    carisima: cue(6, 'carísima'), fortuna: cue(6, 'fortuna'), papafrita: cue(6, 'papafrita'),
  };
  // langosta de costado mirando a la derecha. o: { col, pis (0-1, chorro desde la cara), corona, pinza, flip }
  function langosta(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    const col = o.col || '#C8402A', dk = '#8A2A1A';
    ctx.save(); ctx.translate(x, y + Math.sin(t * 2 + seed) * 6); ctx.scale(s * (o.flip ? -1 : 1), s);
    // cola segmentada
    for (let i = 0; i < 5; i++) G.ellipse(ctx, -120 - i * 52, 10 + Math.sin(t * 3 + i) * 4, 44 - i * 4, 40 - i * 4, { fill: col, lw: 6, seed: seed + i });
    G.poly(ctx, [[-370, 10], [-450, -40 + Math.sin(t * 4) * 8], [-430, 10], [-450, 60 - Math.sin(t * 4) * 8]], { fill: dk, lw: 5, seed: seed + 6 });
    for (let i = 0; i < 4; i++) G.limb(ctx, [[-40 + i * 40, 40], [-60 + i * 40, 100], [-30 + i * 40 + Math.sin(t * 6 + i) * 10, 140]], { color: dk, lw: 10, outline: '#000', seed: seed + 10 + i });
    G.ellipse(ctx, 0, 0, 130, 70, { fill: col, lw: 6, seed: seed + 20 });
    // pinzas
    const pz = o.pinza ? Math.abs(Math.sin(t * 7)) * 0.4 : 0.1;
    for (const d of [-1, 1]) { ctx.save(); ctx.translate(100, 30 + d * 10); ctx.rotate(d * 0.2 + Math.sin(t * 2 + d) * 0.1);
      G.limb(ctx, [[0, 0], [80, 50 * d], [170, 30 * d]], { color: col, lw: 24, outline: '#000', seed: seed + 22 + d });
      ctx.translate(190, 30 * d); G.ellipse(ctx, 20, 0, 50, 30, { fill: col, lw: 5, seed: seed + 25 + d });
      ctx.save(); ctx.rotate(-pz); G.poly(ctx, [[50, -10], [110, -20], [60, 6]], { fill: col, lw: 5, seed: seed + 27 + d }); ctx.restore();
      ctx.save(); ctx.rotate(pz); G.poly(ctx, [[50, 10], [110, 20], [60, -6]], { fill: col, lw: 5, seed: seed + 29 + d }); ctx.restore(); ctx.restore(); }
    // cabeza y antenas
    G.ellipse(ctx, 140, -20, 60, 46, { fill: col, lw: 6, seed: seed + 31 });
    for (const d of [0, 1]) G.line(ctx, [[170, -50], [260 + d * 40, -200 + Math.sin(t * 3 + d) * 30], [380 + d * 60, -260 + Math.cos(t * 2 + d) * 40]], { color: dk, lw: 6, seed: seed + 32 + d });
    ojo(ctx, 165, -48, 14, t, seed + 35);
    if (o.pis > 0) { const L = 420 * o.pis, pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push([190 + u * L, -40 - Math.sin(u * Math.PI) * 90 * o.pis + Math.sin(u * 12 + t * 12) * 6]); }
      ctx.save(); ctx.globalAlpha = 0.85; G.line(ctx, pts, { color: '#F4E040', lw: 18, seed: seed + 40 }); ctx.restore();
      for (let k = 0; k < 6; k++) { const p = (t * 2.5 + k / 6) % 1; G.ellipse(ctx, 190 + p * L, -40 - Math.sin(p * Math.PI) * 90 * o.pis, 10, 8, { fill: '#FFF070', lw: 0, seed: seed + 41 + k }); } }
    if (o.corona) { ctx.save(); ctx.translate(140, -80); G.poly(ctx, [[-50, 0], [-50, -50], [-25, -20], [0, -60], [25, -20], [50, -50], [50, 0]], { fill: '#FFD22E', lw: 5, seed: seed + 50 }); ctx.restore(); }
    ctx.restore();
  }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.pis, ev.jeta]);
      mar(ctx, t); piso(ctx, t, '#C8B08A', 1270);
      langosta(ctx, 380, 1080, 0.9, t, 10, { pis: t > ev.pis - 0.1 ? out(t, ev.pis - 0.1, 0.4) : 0 });
      langosta(ctx, 900, 1110, 0.7, t, 60, { flip: true, col: '#A8503A' });
      if (t > ev.jeta) estrellitas(ctx, t, ev.jeta, 860, 920, '#F4E040');
      C.cartel(ctx, t, ev.pis, 'HACE PIS POR LA CARA', CX, 680, { col: '#C8A020', size: 50 });
      C.pill(ctx, t, ev.jeta, 'te lo tira en la jeta', CX, 1250, '#F4E040');
      return ['La langosta', 'mea por la *cara*'];
    },
    function pelea(ctx, t) {
      punch(ctx, t, [ev.mea, ev.barra]);
      C.bg(ctx, '#3A1A1A', '#120606'); rays(ctx, t, '#F4E040', 0.1);
      langosta(ctx, 330, 1060, 0.85, t, 100, { pinza: true, pis: t > ev.mea ? 0.9 : 0 });
      langosta(ctx, 830, 1090, 0.75, t, 150, { flip: true, pinza: t < ev.mea, col: '#A8503A' });
      C.cartel(ctx, t, ev.manda, '¿QUIÉN MANDA?', CX, 680, { col: '#D8303A', size: 56 });
      C.pill(ctx, t, ev.barra, 'barra brava de mar', CX, 1250, '#FFD22E');
      return ['Para pelear le mea', 'la cara al *rival*'];
    },
    function levante(ctx, t) {
      punch(ctx, t, [ev.pis2]);
      C.bg(ctx, '#5A2A5A', '#1A0A1A');
      for (let i = 0; i < 10; i++) G.heart(ctx, 100 + i * 100, 1300 - ((t * 80 + i * 70) % 700), 3, { fill: '#FF5A7A', seed: 200 + i });
      langosta(ctx, 330, 1060, 0.85, t, 210, { pis: t > ev.pis2 - 0.1 ? out(t, ev.pis2 - 0.1, 0.4) : 0 });
      langosta(ctx, 830, 1090, 0.75, t, 250, { flip: true, col: '#E86A5A' });
      C.globo(ctx, t, ev.hembra, 'hola, bebé', 360, 700, { size: 46 });
      C.pill(ctx, t, ev.romanticismo, 'el romanticismo', CX, 1250, '#FF5FA8');
      return ['Para levantar', 'también le *mea la cara*'];
    },
    function estomago(ctx, t) {
      punch(ctx, t, [ev.dientes]);
      C.bg(ctx, '#2A3A5A', '#0A1020');
      langosta(ctx, 560, 1120, 0.75, t, 300, {});
      // rayos X de la panza con dientes
      const k = pop(t, ev.mastica - 0.1, 0.4);
      ctx.save(); ctx.translate(CX, 760); ctx.scale(k, k);
      G.ellipse(ctx, 0, 0, 200, 130, { fill: '#F4D0C0', lw: 7, seed: 310 });
      const m = Math.abs(Math.sin(t * 6)) * 30;
      for (let i = 0; i < 5; i++) { G.poly(ctx, [[-120 + i * 60, -40 + m], [-90 + i * 60, 20 + m], [-60 + i * 60, -40 + m]], { fill: '#fff', lw: 4, seed: 320 + i }); G.poly(ctx, [[-120 + i * 60, 60 - m], [-90 + i * 60, 0 - m], [-60 + i * 60, 60 - m]], { fill: '#fff', lw: 4, seed: 330 + i }); }
      ctx.restore();
      C.pill(ctx, t, ev.panza, 'dientes en la panza', CX, 1250, '#F4D0C0');
      return ['Mastica con', 'el *estómago*'];
    },
    function sangre(ctx, t) {
      punch(ctx, t, [ev.azul, ev.mea4]);
      C.bg(ctx, '#2A4AA8', '#0A1440');
      for (let i = 0; i < 16; i++) G.star(ctx, (i * 137) % 1080, 580 + (i * 71) % 700, 10 + Math.sin(t * 3 + i) * 4, { fill: '#BFE0FF', rot: t + i });
      langosta(ctx, 480, 1060, 0.95, t, 400, { col: t > ev.azul ? '#3A6AD8' : '#C8402A', corona: t > ev.princesa, pis: t > ev.mea4 ? 0.8 : 0 });
      if (t > ev.azul) { const k = pop(t, ev.azul, 0.4); ctx.save(); ctx.translate(240, 720); ctx.scale(k, k); G.poly(ctx, [[0, -60], [40, 10], [0, 50], [-40, 10]], { fill: '#3A6AD8', lw: 5, seed: 410 }); ctx.restore(); }
      C.cartel(ctx, t, ev.princesa, 'PRINCESA MEONA', 720, 700, { col: '#FF5FA8', size: 52 });
      C.pill(ctx, t, ev.azul, 'sangre azul', CX, 1250, '#5A8AF0');
      return ['Tiene la sangre', '*azul*'];
    },
    function pobres(ctx, t) {
      punch(ctx, t, [ev.presos]);
      C.bg(ctx, '#C8A878', '#7A5A38');
      // rejas
      for (let i = 0; i < 9; i++) G.line(ctx, [[60 + i * 120, 560], [60 + i * 120 + Math.sin(t + i) * 2, 1340]], { color: '#3A3A3A', lw: 16, seed: 500 + i });
      C.person(ctx, 360, 1240, 0.85, { pose: 'sit', style: { shirt: '#F4F4EC' } });
      for (let i = 0; i < 3; i++) langosta(ctx, 700 + (i % 2) * 120, 1260 - i * 70, 0.3, t, 510 + i * 10, {});
      C.globo(ctx, t, ev.quejaban, '¿OTRA VEZ LANGOSTA?', 380, 720, { size: 44, cola: 1 });
      C.pill(ctx, t, ev.pobres, 'comida de pobres', CX, 640, '#FFD22E');
      C.pill(ctx, t, ev.presos, 'se la daban a los presos', CX, 1300, '#D8303A');
      return ['Era comida', 'de *presos*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.fortuna, ev.papafrita]);
      C.bg(ctx, '#2A1A1A', '#0A0606');
      G.ellipse(ctx, CX, 1180, 380, 90, { fill: '#F4F7FB', lw: 7, seed: 600 });
      langosta(ctx, CX + 60, 1130, 0.55, t, 610, { pis: (t % 2) < 0.6 ? 0.6 : 0 });
      C.person(ctx, 170, 1260, 0.8, { pose: 'stand', style: { shirt: '#3E6FB0' } });
      if (t > ev.carisima) for (let i = 0; i < 8; i++) { const p = ((t - ev.carisima) * 0.8 + i / 8) % 1; C.text(ctx, '$', 160 + i * 110, 600 + p * 500, { size: 70, color: '#5AC85A', alpha: 1 - p, stroke: '#0b1030', strokeW: 6 }); }
      C.count(ctx, t, ev.carisima, 90000, 760, 760, { size: 100, suf: ' $', dur: 1.0 });
      C.pill(ctx, t, ev.papafrita, 'papafrita', CX, 1300, '#FFD22E');
      return ['Pagaste una fortuna', 'por un bicho *meón*'];
    },
  ]);
})();
