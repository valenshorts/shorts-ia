// La rata topo desnuda. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    fea: cue(0, 'fea'), inmortal: cue(0, 'inmortal'), forra: cue(0, 'forra'),
    comun: cue(1, 'común'), tres: cue(1, 'tres'), treinta: cue(1, 'treinta'),
    cancer: cue(2, 'cáncer'), cientificos: cue(2, 'científicos'), tesoro: cue(2, 'tesoro'), salchicha: cue(2, 'salchicha'),
    dieciocho: cue(3, 'dieciocho'), oxigeno: cue(3, 'oxígeno'), escalera: cue(3, 'escalera'),
    acido: cue(4, 'ácido'), aji: cue(4, 'ají'), mosquea: cue(4, 'mosquea'),
    cava: cue(5, 'Cava'), afuera: cue(5, 'afuera'), labios: cue(5, 'labios'), tierra: cue(5, 'tierra'),
    abejas: cue(6, 'abejas'), reina: cue(6, 'reina'), laburando: cue(6, 'laburando'),
    pelada: cue(7, 'Pelada'), inmortal7: cue(7, 'inmortal'), lindo: cue(7, 'lindo'),
  };
  const SKN = '#F2B0A8', SKD = '#C8786E';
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
  // rata topo de costado mirando a la derecha. o.corona, o.casco, o.cava (dientes moviéndose), o.boca, o.ojos, o.calor 0-1 (cara roja)
  function rata(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s);
    const w = o.walk ? t * 9 : t * 2;
    for (const [lx, ph] of [[-90, 0], [-50, 2], [60, 1], [100, 3]]) G.limb(ctx, [[lx, 40], [lx + Math.sin(w + ph) * 12, 85]], { color: SKD, lw: 22, outline: '#8A4A40' });
    G.line(ctx, [[-150, 20], [-200, 30 + Math.sin(t * 4) * 10]], { color: SKD, lw: 10, seed: seed + 1 });
    // cuerpo arrugado
    ctx.save(); const br = Math.sin(t * 2.5 + seed) * 0.03; ctx.scale(1 + br, 1 - br);
    G.ellipse(ctx, 0, 0, 160, 70, { fill: SKN, lw: 6, seed });
    for (let k = 0; k < 8; k++) G.line(ctx, [[-120 + k * 32, -50 + (k % 2) * 10], [-110 + k * 32, -20 + (k % 2) * 10], [-120 + k * 32, 10]], { color: SKD, lw: 4, seed: seed + 2 + k });
    ctx.restore();
    // cabeza
    ctx.save(); ctx.translate(150, -10 + Math.sin(t * 3 + seed) * 4);
    G.ellipse(ctx, 0, 0, 70, 52, { fill: o.calor ? `rgb(${240},${lerp(176, 90, o.calor) | 0},${lerp(168, 80, o.calor) | 0})` : SKN, lw: 6, seed: seed + 20 });
    for (let k = 0; k < 3; k++) G.line(ctx, [[-40 + k * 15, -40], [-30 + k * 15, -20]], { color: SKD, lw: 3, seed: seed + 21 + k });
    G.ellipse(ctx, 62, 0, 14, 10, { fill: '#E88A8A', lw: 3, seed: seed + 25 });
    if (o.ojos === 'sleep') G.line(ctx, [[14, -20], [28, -20]], { lw: 4, seed: seed + 26 }); else G.ellipse(ctx, 20, -20, 4, 4, { fill: '#111', lw: 0, seed: seed + 26 });
    // dientones afuera
    const cv = o.cava ? Math.sin(t * 14) * 0.25 : 0;
    ctx.save(); ctx.translate(55, 20); ctx.rotate(cv);
    G.rrect(ctx, -6, 0, 14, 44, 4, { fill: '#F4E8B0', lw: 3, seed: seed + 27 }); G.rrect(ctx, 8, 0, 14, 44, 4, { fill: '#F4E8B0', lw: 3, seed: seed + 28 });
    ctx.restore();
    ctx.save(); ctx.translate(55, 30); ctx.rotate(-cv);
    G.rrect(ctx, -2, 20, 12, 36, 4, { fill: '#F4E8B0', lw: 3, seed: seed + 29 }); G.rrect(ctx, 10, 20, 12, 36, 4, { fill: '#F4E8B0', lw: 3, seed: seed + 30 });
    ctx.restore();
    if (o.labios) G.line(ctx, [[30, 18], [44, 40], [30, 58]], { color: '#C8506A', lw: 7, seed: seed + 31 });
    if (o.corona) { const k = o.corona; ctx.save(); ctx.translate(-10, -50); ctx.scale(k, k); ctx.rotate(-0.15);
      G.poly(ctx, [[-50, 0], [-50, -50], [-25, -25], [0, -60], [25, -25], [50, -50], [50, 0]], { fill: '#FFD22E', lw: 5, seed: seed + 35 }); ctx.restore(); }
    if (o.casco) { G.ellipse(ctx, -10, -40, 64, 34, { fill: '#F2C230', lw: 5, seed: seed + 36 }); G.rrect(ctx, -6, -86, 14, 18, 4, { fill: '#FFF8C0', lw: 3, seed: seed + 37 }); }
    ctx.restore();
    ctx.restore();
  }
  function tierra(ctx, t, top = '#7A5030', bot = '#2A160A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 30; i++) G.ellipse(ctx, (i * 137) % 1080, 560 + (i * 89) % 780, 6 + i % 5, 5, { fill: 'rgba(0,0,0,0.18)', lw: 0, seed: 900 + i });
    // túnel
    G.poly(ctx, [[-100, 1000], [1180, 980], [1180, 1240], [-100, 1260]], { fill: '#4A2E18', lw: 6, seed: 960 });
    for (let i = 0; i < 5; i++) { const x = ((i * 260 - t * 30) % 1300 + 1300) % 1300 - 100; G.line(ctx, [[x, 1010], [x + 20, 1060 + Math.sin(t * 2 + i) * 10]], { color: '#8ACB3A', lw: 6, seed: 965 + i }); }
  }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.fea, ev.inmortal]);
      tierra(ctx, t);
      rays(ctx, t, '#FFD22E', 0.04 + 0.1 * fade(t, ev.inmortal));
      rata(ctx, CX - 80, 1120, 1.5 * pop(t, -0.1, 0.5), t, 10, {});
      if (t > ev.inmortal) { const k = pop(t, ev.inmortal, 0.4); ctx.save(); ctx.translate(CX - 30, 880 + Math.sin(t * 3) * 8); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 90, 22, { fill: 'rgba(0,0,0,0)', lw: 9, seed: 30 }); ctx.restore(); }
      C.pill(ctx, t, ev.fea, 'fea como la puta madre', CX, 640, '#F2B0A8');
      C.pill(ctx, t, ev.inmortal, 'casi inmortal', CX, 1250, '#FFD22E');
      return ['La rata topo desnuda', 'es casi *inmortal*'];
    },
    function anios(ctx, t) {
      punch(ctx, t, [ev.treinta]);
      C.bg(ctx, '#2A4A6A', '#0A1420');
      // rata común gris con lápida
      const g = out(t, ev.tres, 0.6);
      ctx.save(); ctx.translate(290, 1060);
      if (g < 1) { ctx.save(); ctx.globalAlpha = 1 - g; G.ellipse(ctx, 0, 0, 110, 60, { fill: '#9AA0AA', lw: 5, seed: 50 }); G.ellipse(ctx, 100, -20, 50, 40, { fill: '#9AA0AA', lw: 5, seed: 51 }); G.ellipse(ctx, 120, -30, 5, 5, { fill: '#111', lw: 0, seed: 52 }); ctx.restore(); }
      if (g > 0) { ctx.save(); ctx.globalAlpha = g; G.rrect(ctx, -80, -150 + 40 * (1 - g), 160, 200, 70, { fill: '#9AA0AA', lw: 6, seed: 53 }); C.text(ctx, 'RIP', 0, -40, { size: 54, color: '#3A3E4A', shadow: false }); ctx.restore(); }
      ctx.restore();
      C.count(ctx, t, ev.comun, 3, 290, 760, { size: 120, suf: ' años', dur: 0.5 });
      rata(ctx, 760, 1080, 0.85, t, 60, { walk: true });
      C.count(ctx, t, ev.treinta - 0.2, 30, 780, 760, { size: 140, pre: '+', suf: ' años', dur: 1.0 });
      C.pill(ctx, t, ev.comun, 'rata común', 290, 1250, '#9AA0AA');
      C.pill(ctx, t, ev.treinta, 'rata topo', 780, 1250, '#F2B0A8');
      return ['Una rata vive 3 años', 'esta pasa los *30*'];
    },
    function cancer(ctx, t) {
      punch(ctx, t, [ev.cancer, ev.tesoro]);
      C.bg(ctx, '#E8F4F8', '#A8C8D8');
      // laboratorio: lupa sobre la rata
      G.rrect(ctx, 80, 1180, 920, 40, 10, { fill: '#C9CED8', lw: 6, seed: 80 });
      rata(ctx, CX - 40, 1110, 1.05, t, 90, { ojos: t > ev.salchicha ? 'sleep' : undefined });
      for (let i = 0; i < 4; i++) { const k = pop(t, ev.tesoro + i * 0.1, 0.35); if (k > 0) G.star(ctx, 300 + i * 160, 820 + Math.sin(t * 3 + i) * 20, 30 * k, { fill: '#FFD22E', rot: t + i }); }
      const lk = out(t, ev.cientificos - 0.2, 0.6);
      ctx.save(); ctx.translate(lerp(1200, 760, lk) + Math.sin(t * 1.5) * 30, 920);
      G.ellipse(ctx, 0, 0, 100, 100, { fill: 'rgba(191,240,255,0.35)', lw: 10, seed: 100 }); G.line(ctx, [[70, 70], [170, 170]], { color: '#5A3A22', lw: 22, seed: 101 }); ctx.restore();
      cartel(ctx, t, ev.cancer, 'CASI NUNCA CÁNCER', CX, 660, '#19B8B2', 560, 46);
      C.pill(ctx, t, ev.salchicha, 'salchicha arrugada', CX, 1250, '#F2B0A8');
      return ['Casi nunca', 'le agarra *cáncer*'];
    },
    function oxigeno(ctx, t) {
      punch(ctx, t, [ev.dieciocho, ev.escalera]);
      tierra(ctx, t, '#4A3020', '#1A0C06');
      rata(ctx, 300, 1120, 1.0, t, 120, { ojos: 'sleep' });
      // reloj
      ctx.save(); ctx.translate(300, 820); const ck = pop(t, ev.dieciocho - 0.3, 0.4); ctx.scale(ck, ck);
      G.ellipse(ctx, 0, 0, 110, 110, { fill: '#F4F7FB', lw: 8, seed: 130 }); G.line(ctx, [[0, 0], [Math.sin(t * 3) * 85, -Math.cos(t * 3) * 85]], { color: '#D8303A', lw: 8, seed: 131 });
      C.text(ctx, '18 min', 0, 170, { size: 56, color: '#FFD22E', stroke: '#0b1030', strokeW: 8 }); ctx.restore();
      cartel(ctx, t, ev.oxigeno, 'SIN OXÍGENO', 300, 640, '#3E6FD8', 380, 50);
      // gordo en la escalera
      if (t > ev.escalera - 0.3) { const k = pop(t, ev.escalera - 0.3, 0.4); ctx.save(); ctx.translate(800, 0); ctx.scale(k, 1);
        for (let i = 0; i < 5; i++) G.rrect(ctx, -120 + i * 50, 1240 - i * 60, 260 - i * 50, 60, 4, { fill: '#C9CED8', lw: 4, seed: 140 + i }); ctx.restore();
        C.person(ctx, 760, 1150 - Math.abs(Math.sin(t * 2)) * 10, 0.9 * k, { pose: 'stand', style: { shirt: '#D8303A' } });
        for (let i = 0; i < 3; i++) { const p = (t * 1.5 + i / 3) % 1; G.ellipse(ctx, 700 + i * 40, 880 - p * 40, 7, 10, { fill: '#7FD4FF', lw: 2, seed: 150 + i, alpha: (1 - p) * k }); } }
      return ['Aguanta 18 minutos', 'sin *oxígeno*'];
    },
    function picante(ctx, t) {
      punch(ctx, t, [ev.aji, ev.mosquea]);
      C.bg(ctx, '#D8503A', '#5A1408');
      rays(ctx, t, '#FFD22E', 0.1);
      rata(ctx, CX - 120, 1100, 1.2, t, 160, { ojos: t > ev.mosquea ? 'sleep' : undefined });
      // ají que entra en la jeta
      const ak = out(t, ev.aji - 0.3, 0.5);
      ctx.save(); ctx.translate(lerp(1200, 780, ak), 1070 + Math.sin(t * 4) * 6); ctx.rotate(-0.4);
      G.poly(ctx, [[-90, -10], [60, -30], [100, 0], [60, 30], [-90, 10]], { fill: '#E82A2A', lw: 5, seed: 170 }); G.line(ctx, [[-90, 0], [-130, -30]], { color: '#3AA05A', lw: 12, seed: 171 }); ctx.restore();
      // gotita de ácido
      if (t > ev.acido - 0.2) { const k = pop(t, ev.acido - 0.2, 0.4); ctx.save(); ctx.translate(780, 760); ctx.scale(k, k);
        G.rrect(ctx, -40, -90, 80, 150, 16, { fill: 'rgba(155,224,90,0.8)', lw: 6, seed: 180 }); C.text(ctx, 'ÁCIDO', 0, 110, { size: 40, color: '#fff', stroke: '#0b1030', strokeW: 6 }); ctx.restore(); }
      cartel(ctx, t, ev.mosquea, 'NI SE MOSQUEA', 360, 700, '#1A1A2A', 420, 48);
      return ['No siente', 'ni el *picante*'];
    },
    function dientes(ctx, t) {
      punch(ctx, t, [ev.afuera, ev.tierra]);
      tierra(ctx, t);
      const dx = ((t * 40) % 400);
      rata(ctx, 420 + Math.sin(t * 2) * 20, 1110, 1.45, t, 190, { cava: true, labios: t > ev.labios - 0.2 });
      for (let i = 0; i < 8; i++) { const p = (t * 1.6 + i / 8) % 1; G.ellipse(ctx, 700 + p * 260, 1100 - Math.sin(p * 3) * 100 + i * 8, 14, 11, { fill: '#7A5030', lw: 3, seed: 200 + i, alpha: 1 - p }); }
      C.pill(ctx, t, ev.afuera, 'dientes por afuera', CX, 640, '#F4E8B0');
      C.pill(ctx, t, ev.labios, 'labios atrás: cero tierra', CX, 1250, '#C8506A');
      return ['Cava', 'con los *dientes*'];
    },
    function reina(ctx, t) {
      punch(ctx, t, [ev.reina, ev.laburando]);
      tierra(ctx, t, '#6A4028', '#22120A');
      rays(ctx, t, '#FFD22E', 0.06 + 0.08 * fade(t, ev.reina), 760);
      rata(ctx, CX - 40, 800, 1.1, t, 220, { corona: pop(t, ev.reina - 0.1, 0.4), ojos: 'sleep' });
      for (let i = 0; i < 4; i++) { const k = pop(t, ev.laburando + i * 0.12, 0.35); if (k <= 0) continue;
        rata(ctx, 160 + ((i * 230 + t * 80) % 900), 1160, 0.5 * k, t + i, 230 + i * 7, { walk: true, casco: true, cava: true }); }
      if (t > ev.abejas - 0.2) { for (let i = 0; i < 3; i++) { const a = t * 2 + i * 2; const bx = CX + Math.cos(a) * 300, by = 660 + Math.sin(a) * 40;
        G.ellipse(ctx, bx, by, 26, 18, { fill: '#FFD22E', lw: 4, seed: 260 + i }); G.line(ctx, [[bx - 6, by - 16], [bx - 6, by + 16]], { color: '#111', lw: 5, seed: 263 + i }); } }
      C.pill(ctx, t, ev.laburando, 'los demás laburan para ella', CX, 1250, '#F2C230');
      return ['Vive como las abejas', 'con una *reina*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.inmortal7, ev.lindo]);
      C.bg(ctx, '#2A1A4A', '#0A0618');
      rays(ctx, t, '#FFD22E', 0.12);
      rata(ctx, CX - 60, 1060, 1.35, t, 300, { corona: 1 });
      const words = ['PELADA', 'ARRUGADA', 'DIENTUDA', 'CASI INMORTAL'];
      for (let i = 0; i < 4; i++) { const t0 = ev.pelada + i * 0.55; if (t > t0) C.text(ctx, words[i], i % 2 ? 760 : 320, 640 + i * 70, { size: 56 * pop(t, t0, 0.3), color: i === 3 ? '#FFD22E' : '#fff', stroke: '#0b1030', strokeW: 8 }); }
      cartel(ctx, t, ev.lindo, 'SER LINDO: AL PEDO', CX, 1240, '#D8303A', 560, 46);
      return ['Ser lindo', 'no sirve para *nada*'];
    },
  ]);
})();
