// Hormiga zombi. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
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
    hongo: cue(0, 'hongo'), zombis: cue(0, 'zombis'), serie: cue(0, 'serie'),
    mete: cue(1, 'mete'), joystick: cue(1, 'joystick'), manda: cue(1, 'manda'),
    salir: cue(2, 'salir'), planta: cue(2, 'planta'), morder: cue(2, 'morder'), altura: cue(2, 'altura'),
    agarrada: cue(3, 'agarrada'), morirse: cue(3, 'morirse'), sueltan: cue(3, 'sueltan'),
    palito: cue(4, 'palito'), esporas: cue(4, 'esporas'), rociador: cue(4, 'rociador'),
    encontraron: cue(5, 'Encontraron'), cuarenta: cue(5, 'cuarenta'), zombifica: cue(5, 'zombifica'),
    humanos: cue(6, 'humanos'), ahora: cue(6, 'ahora'),
  };
  // hormiga de costado mirando a la derecha. o: { zombi 0-1, muerta, palo 0-1, camina, col }
  function hormiga(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    const z = o.zombi || 0, col = o.col || (z > 0.5 ? '#5A3A4A' : '#3A2A2A');
    ctx.save(); ctx.translate(x, y + (o.camina ? Math.abs(Math.sin(t * 10)) * -6 : 0)); ctx.scale(s * (o.flip ? -1 : 1), s); ctx.rotate(o.rot || 0);
    const w = o.muerta ? 0 : (o.camina ? t * 10 : t * 2);
    for (let i = 0; i < 3; i++) for (const d of [0, 1]) { const ph = w + i * 2 + d * Math.PI; G.limb(ctx, [[-20 + i * 30, 20], [-40 + i * 40 + Math.sin(ph) * 14, 70], [-50 + i * 45 + Math.sin(ph) * 24, 110]], { color: col, lw: 9, outline: '#000', seed: seed + i * 2 + d }); }
    G.ellipse(ctx, -110, 0, 80, 56, { fill: col, lw: 6, seed: seed + 10 });
    G.ellipse(ctx, 0, 0, 50, 34, { fill: col, lw: 6, seed: seed + 11 });
    ctx.save(); ctx.translate(90, -20 + Math.sin(t * 3) * 4 * (1 - z)); ctx.rotate(z * Math.sin(t * 7) * 0.15);
    G.ellipse(ctx, 0, 0, 52, 46, { fill: col, lw: 6, seed: seed + 12 });
    for (const d of [0, 1]) G.line(ctx, [[20, -30], [60 + d * 10, -90 + Math.sin(t * 4 + d) * 10], [100 + d * 20, -80]], { lw: 6, seed: seed + 13 + d });
    if (o.muerta) { G.line(ctx, [[10, -14], [30, 6]], { lw: 5, seed: seed + 15 }); G.line(ctx, [[30, -14], [10, 6]], { lw: 5, seed: seed + 16 }); }
    else if (z > 0.5) { G.ellipse(ctx, 20, -6, 14, 14, { fill: '#C8F040', lw: 4, seed: seed + 15 }); G.ellipse(ctx, 20 + Math.sin(t * 9) * 4, -6, 5, 5, { fill: '#111', lw: 0, seed: seed + 16 }); }
    else ojo(ctx, 20, -8, 12, t, seed + 15);
    // mandíbulas
    G.line(ctx, [[46, 10], [70, 26], [56, 34]], { lw: 6, seed: seed + 18 });
    if (o.palo > 0) { const L = 220 * o.palo; G.limb(ctx, [[-10, -40], [-30 + Math.sin(t) * 6, -40 - L * 0.5], [-10, -40 - L]], { color: '#D8B880', lw: 14, outline: '#5A4A2A', seed: seed + 20 });
      G.ellipse(ctx, -10, -40 - L, 26 * o.palo, 22 * o.palo, { fill: '#E8C890', lw: 5, seed: seed + 21 }); }
    ctx.restore();
    // hilos de hongo
    if (z > 0) { ctx.save(); ctx.globalAlpha = z * 0.8; for (let i = 0; i < 6; i++) G.line(ctx, [[-170 + i * 50, -20], [-160 + i * 50 + Math.sin(t * 2 + i) * 10, -50], [-150 + i * 50, -20]], { color: '#E8F0C0', lw: 4, seed: seed + 30 + i }); ctx.restore(); }
    ctx.restore();
  }
  function selva(ctx, t) {
    C.bg(ctx, '#2A5A3A', '#0A2010');
    for (let i = 0; i < 6; i++) G.limb(ctx, [[i * 200, 2000], [i * 200 + Math.sin(t * 0.5 + i) * 20, 900], [i * 200 + 60, 500]], { color: '#1A3A20', lw: 60, outline: '#0A1A0A', seed: 700 + i });
    piso(ctx, t, '#4A3A2A', 1300, 720);
  }
  function hojaGrande(ctx, x, y, s, t, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t) * 0.04);
    G.poly(ctx, [[-300, 0], [-100, -110], [200, -60], [320, 0], [200, 60], [-100, 110]], { fill: '#5AAA4A', lw: 6, seed });
    G.line(ctx, [[-300, 0], [320, 0]], { color: '#2A6A2A', lw: 8, seed: seed + 1 }); ctx.restore(); }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.zombis]);
      selva(ctx, t);
      const z = out(t, ev.zombis - 0.2, 0.6);
      hormiga(ctx, CX - 40 + Math.sin(t * 0.8) * 100, 1180, 1.3, t, 10, { zombi: z, camina: true });
      if (t > ev.hongo) for (let i = 0; i < 5; i++) { const k = pop(t, ev.hongo + i * 0.08, 0.4); ctx.save(); ctx.translate(160 + i * 190, 1300); ctx.scale(k * 0.6, k * 0.6);
        G.limb(ctx, [[0, 0], [0, -120]], { color: '#E8D8B0', lw: 24, outline: '#5A4A2A', seed: 20 + i }); G.ellipse(ctx, 0, -130, 70, 40, { fill: '#C86A3A', lw: 5, seed: 30 + i }); ctx.restore(); }
      C.cartel(ctx, t, ev.zombis, 'HORMIGAS ZOMBIS', CX, 680, { col: '#6A8A2A', size: 56 });
      C.pill(ctx, t, ev.serie, 'y no es una serie', CX, 1250, '#C8F040');
      return ['Un hongo convierte', 'hormigas en *zombis*'];
    },
    function controla(ctx, t) {
      punch(ctx, t, [ev.joystick]);
      C.bg(ctx, '#2A1A3A', '#0A0614');
      hormiga(ctx, CX, 1150, 1.2, t, 100, { zombi: 1, camina: true });
      // joystick
      const k = pop(t, ev.joystick - 0.2, 0.4);
      ctx.save(); ctx.translate(CX, 740); ctx.scale(k, k);
      G.rrect(ctx, -160, -40, 320, 120, 50, { fill: '#3A3A4A', lw: 6, seed: 110 });
      ctx.save(); ctx.translate(-70, 0); ctx.rotate(Math.sin(t * 5) * 0.5); G.line(ctx, [[0, 0], [0, -80]], { lw: 14, seed: 111 }); G.ellipse(ctx, 0, -90, 26, 26, { fill: '#D8303A', lw: 5, seed: 112 }); ctx.restore();
      for (let i = 0; i < 2; i++) G.ellipse(ctx, 60 + i * 50, 20 + (Math.sin(t * 8 + i) > 0 ? 4 : 0), 18, 18, { fill: ['#FFD22E', '#19B8B2'][i], lw: 4, seed: 113 + i });
      ctx.restore();
      for (let i = 0; i < 3; i++) G.line(ctx, [[CX - 70, 780], [CX - 70 + Math.sin(t * 3 + i) * 40, 950], [CX + 60, 1080]], { color: 'rgba(232,240,192,0.6)', lw: 4, seed: 120 + i });
      C.pill(ctx, t, ev.manda, 'ya no manda más', CX, 1290, '#C8F040');
      return ['Le maneja los músculos', 'como un *joystick*'];
    },
    function trepa(ctx, t) {
      punch(ctx, t, [ev.morder]);
      selva(ctx, t);
      G.limb(ctx, [[540, 1300], [560 + Math.sin(t) * 6, 1000], [540, 700]], { color: '#4A8A3A', lw: 24, outline: '#1A3A1A', seed: 200 });
      hojaGrande(ctx, 700, 760, 0.8, t, 210);
      const up = out(t, ev.planta - 0.3, 1.6);
      const hx = lerp(200, 560, out(t, ev.salir - 0.2, 0.8)), hy = lerp(1240, 760, up);
      hormiga(ctx, hx, hy, 0.6, t, 220, { zombi: 1, camina: up < 1, rot: up > 0 && up < 1 ? -1.4 : 0 });
      // regla de altura
      if (t > ev.altura) { const k = out(t, ev.altura, 0.5); G.line(ctx, [[880, 1300], [880, 1300 - 540 * k]], { color: '#FFD22E', lw: 8, seed: 230 }); C.text(ctx, '25 cm', 960, 1050, { size: 52, color: '#FFD22E', stroke: '#0b1030', strokeW: 8 }); }
      C.pill(ctx, t, ev.morder, 'muerde a la altura justa', CX, 640, '#C8F040');
      return ['La hace subir', 'y *morder una hoja*'];
    },
    function muerde(ctx, t) {
      punch(ctx, t, [ev.morirse]);
      C.bg(ctx, '#1A2A1A', '#060A06');
      hojaGrande(ctx, CX, 900, 1.3, t, 300);
      const m = t > ev.morirse;
      hormiga(ctx, CX - 60, 1050, 0.95, t, 310, { zombi: m ? 0 : 1, muerta: m, rot: 0.1, col: m ? '#4A4A4A' : undefined });
      if (m) { const k = pop(t, ev.morirse, 0.4); C.text(ctx, 'R.I.P.', CX + 200, 1220, { size: 70 * k, color: '#fff', stroke: '#0b1030', strokeW: 8 }); }
      C.pill(ctx, t, ev.agarrada, 'agarrada con los dientes', CX, 640, '#C8F040');
      C.pill(ctx, t, ev.sueltan, 'hasta morirse', CX, 1300, '#D8303A');
      return ['Se queda agarrada', 'hasta *morirse*'];
    },
    function cabeza(ctx, t) {
      punch(ctx, t, [ev.palito, ev.esporas]);
      selva(ctx, t);
      hojaGrande(ctx, CX, 760, 1.1, t, 400);
      hormiga(ctx, CX - 40, 860, 0.85, t, 410, { muerta: true, palo: out(t, ev.palito - 0.2, 1.0), col: '#4A4A4A' });
      for (let i = 0; i < 4; i++) hormiga(ctx, 160 + i * 250 + Math.sin(t * 0.7 + i) * 40, 1250, 0.45, t, 420 + i * 10, { camina: true, flip: i % 2 === 1 });
      if (t > ev.esporas) for (let i = 0; i < 40; i++) { const p = ((t - ev.esporas) * 0.6 + i / 40) % 1; G.ellipse(ctx, CX - 50 + Math.sin(i * 2.1) * 400 * p, 600 + p * 700, 7, 7, { fill: '#E8F0C0', lw: 0, seed: 450 + (i % 20), alpha: 1 - p * 0.6 }); }
      C.cartel(ctx, t, ev.rociador, 'ROCIADOR DE ZOMBIS', CX, 600, { col: '#6A8A2A', size: 50 });
      C.pill(ctx, t, ev.esporas, 'llueve esporas', CX, 1320, '#E8F0C0');
      return ['Le sale un palito', 'por la *cabeza*'];
    },
    function fosil(ctx, t) {
      punch(ctx, t, [ev.cuarenta]);
      C.bg(ctx, '#8A7A5A', '#3A2A1A');
      // piedra con hoja fósil
      G.rrect(ctx, 160, 760, 760, 480, 60, { fill: '#B8A888', lw: 8, seed: 500 });
      ctx.save(); ctx.globalAlpha = 0.6; hojaGrande(ctx, CX, 1000, 0.95, 0, 510); ctx.restore();
      for (let i = 0; i < 3; i++) G.ellipse(ctx, 420 + i * 120, 1000, 18, 26, { fill: '#5A4A3A', lw: 4, seed: 520 + i });
      if (t > ev.encontraron) { const k = pop(t, ev.encontraron, 0.4); ctx.save(); ctx.translate(820, 880 + Math.sin(t * 3) * 10); ctx.scale(k, k); ctx.rotate(0.3);
        G.ellipse(ctx, 0, 0, 80, 80, { fill: 'rgba(200,230,255,0.4)', lw: 10, seed: 530 }); G.line(ctx, [[56, 56], [130, 130]], { lw: 18, seed: 531 }); ctx.restore(); }
      C.count(ctx, t, ev.cuarenta - 0.1, 48000000, CX, 680, { size: 90, suf: '', dur: 1.2 });
      C.pill(ctx, t, ev.cuarenta + 0.6, 'años', CX, 780, '#FFD22E');
      C.pill(ctx, t, ev.zombifica, 'zombifica hace rato', CX, 1300, '#C8F040');
      return ['Mordidas fósiles de', '*48 millones* de años'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.ahora]);
      C.bg(ctx, '#3A2A4A', '#0A0614');
      C.person(ctx, CX, 1240, 1.0, { pose: 'stand', style: { shirt: '#3E6FB0' } });
      if (t > ev.ahora) { const k = out(t, ev.ahora, 0.6); ctx.save(); ctx.translate(CX + 20, 640 + 20 * (1 - k)); ctx.scale(k, k);
        G.limb(ctx, [[0, 140], [-10, 40], [0, 0]], { color: '#D8B880', lw: 16, outline: '#5A4A2A', seed: 600 }); G.ellipse(ctx, 0, -10, 40, 30, { fill: '#E8C890', lw: 5, seed: 601 }); ctx.restore();
        rays(ctx, t, '#C8F040', 0.15); }
      C.globo(ctx, t, ev.humanos, 'a nosotros no...', 300, 760, { size: 44, cola: 1 });
      C.cartel(ctx, t, ev.ahora, 'POR AHORA', 760, 860, { col: '#6A8A2A', size: 60 });
      return ['A los humanos', 'no nos agarra. *Por ahora*'];
    },
  ]);
})();
