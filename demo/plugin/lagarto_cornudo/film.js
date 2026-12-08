// El lagarto cornudo. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    dispara: cue(0, 'dispara'), ojos: cue(0, 'ojos'), apunta: cue(0, 'apunta'),
    coyote: cue(1, 'coyote'), hinchan: cue(1, 'hinchan'), chorro: cue(1, 'chorro'), metro: cue(1, 'metro'),
    gusto: cue(2, 'gusto'), corriendo: cue(2, 'corriendo'), escupiendo: cue(2, 'escupiendo'),
    infla: cue(3, 'infla'), pinches: cue(3, 'pinches'), tragar: cue(3, 'tragar'), chizito: cue(3, 'chizito'),
    espalda: cue(4, 'espalda'), canalitos: cue(4, 'canalitos'), lluvia: cue(4, 'lluvia'), pajita: cue(4, 'Pajita'),
    hormigas: cue(5, 'hormigas'), pican: cue(5, 'pican'), atras: cue(5, 'atrás'),
    chiquito: cue(6, 'chiquito'), mano: cue(6, 'mano'), dinosaurio: cue(6, 'dinosaurio'),
    examen: cue(7, 'examen'), sangre: cue(7, 'sangre'), deporte: cue(7, 'deporte'), flojito: cue(7, 'flojito'),
  };
  const LZ = '#C8A068', LZD = '#8A6A3A', LZL = '#E8C890';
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
  // lagarto cornudo de costado mirando a la derecha. o.infla 0-1, o.sangre 0-1 (largo del chorro), o.lengua, o.canales 0-1, o.ojos
  function lagarto(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s);
    const inf = o.infla || 0, br = Math.sin(t * 2.4 + seed) * 0.03;
    for (const [lx, ph] of [[-90, 0], [-40, 2], [60, 1], [110, 3]]) G.limb(ctx, [[lx, 30], [lx + 15 + Math.sin(t * 3 + ph) * (o.walk ? 14 : 3), 90 + inf * 20]], { color: LZD, lw: 26, outline: '#5A4020' });
    G.limb(ctx, [[-140, 20], [-230, 50 + Math.sin(t * 3) * 10]], { color: LZ, lw: 26, outline: '#5A4020' });
    ctx.save(); ctx.scale(1 + inf * 0.35 + br, 1 + inf * 0.8 - br);
    G.ellipse(ctx, 0, 0, 150, 70, { fill: LZ, lw: 6, seed });
    for (let k = 0; k < 10; k++) { const a = Math.PI + k / 9 * Math.PI, px = Math.cos(a) * 150, py = Math.sin(a) * 70;
      G.poly(ctx, [[px - 10, py], [px + Math.cos(a) * (14 + inf * 16), py + Math.sin(a) * (14 + inf * 16)], [px + 10, py]], { fill: LZD, lw: 3, seed: seed + 1 + k }); }
    for (let k = 0; k < 6; k++) G.ellipse(ctx, -100 + k * 40, -20 + (k % 2) * 20, 12, 8, { fill: '#6A4A2A', lw: 0, seed: seed + 12 + k });
    if (o.canales) { ctx.save(); ctx.globalAlpha = o.canales; for (let k = 0; k < 5; k++) G.line(ctx, [[-110 + k * 40, -50], [-60 + k * 40, -30], [60, -10], [140, -10]], { color: '#5AC8F0', lw: 5, seed: seed + 20 + k }); ctx.restore(); }
    ctx.restore();
    // cabeza con corona de cuernos
    ctx.save(); ctx.translate(150, -20 - inf * 30 + Math.sin(t * 2 + seed) * 3);
    G.ellipse(ctx, 0, 0, 60, 42, { fill: LZL, lw: 6, seed: seed + 30 });
    for (let k = 0; k < 5; k++) { const a = -2.6 + k * 0.35; G.poly(ctx, [[Math.cos(a) * 45 - 8, Math.sin(a) * 35], [Math.cos(a) * 90, Math.sin(a) * 75], [Math.cos(a) * 45 + 8, Math.sin(a) * 35]], { fill: LZD, lw: 4, seed: seed + 31 + k }); }
    const hin = o.sangre ? 1.4 : 1;
    ojo(ctx, 18, -10, 11 * hin, t, seed + 40, { cerrado: o.ojos === 'sleep', fill: o.sangre ? '#FFC8C8' : '#fff' });
    G.line(ctx, [[30, 18], [58, 14]], { lw: 5, seed: seed + 42 });
    if (o.lengua) { const l = Math.max(0, Math.sin(t * 9)) * 70; G.line(ctx, [[56, 14], [56 + l, 14 + l * 0.1]], { color: '#E46A7A', lw: 8, seed: seed + 43 }); G.ellipse(ctx, 56 + l, 14 + l * 0.1, 9, 9, { fill: '#E46A7A', lw: 2, seed: seed + 44 }); }
    const sg = o.sangre || 0;
    if (sg > 0) { const L = 520 * sg, pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push([22 + u * L, -12 - Math.sin(u * Math.PI) * 120 * sg + u * u * 60]); }
      G.line(ctx, pts, { color: '#D8303A', lw: 14, seed: seed + 45 });
      for (let k = 0; k < 6; k++) { const p = (t * 2 + k / 6) % 1; G.ellipse(ctx, 22 + p * L, -12 - Math.sin(p * Math.PI) * 120 * sg + p * p * 60 + Math.sin(k) * 10, 7, 7, { fill: '#E8404A', lw: 0, seed: seed + 46 + k }); } }
    ctx.restore();
    ctx.restore();
  }
  function coyote(ctx, x, y, s, t, seed, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s);
    const run = o.corre ? t * 14 : t * 2;
    for (const [lx, ph] of [[-90, 0], [-50, 2], [60, 1], [100, 3]]) G.limb(ctx, [[lx, 30], [lx + Math.sin(run + ph) * 25, 120]], { color: '#8A7A6A', lw: 24, outline: '#4A3A2A' });
    G.limb(ctx, [[-130, 0], [-220, -30 + Math.sin(t * 6) * 15]], { color: '#9A8A7A', lw: 34, outline: '#4A3A2A' });
    G.ellipse(ctx, 0, 0, 140, 60, { fill: '#A89A88', lw: 6, seed });
    ctx.save(); ctx.translate(140, -50);
    G.ellipse(ctx, 0, 0, 56, 46, { fill: '#A89A88', lw: 6, seed: seed + 1 });
    G.poly(ctx, [[30, -10], [110, 10], [30, 30]], { fill: '#A89A88', lw: 5, seed: seed + 2 }); G.ellipse(ctx, 108, 10, 9, 8, { fill: '#111', lw: 0, seed: seed + 3 });
    G.poly(ctx, [[-30, -30], [-20, -90], [0, -36]], { fill: '#8A7A6A', lw: 5, seed: seed + 4 });
    if (o.asco) { G.line(ctx, [[0, -16], [16, -10]], { lw: 5, seed: seed + 5 }); G.line(ctx, [[0, -4], [16, -10]], { lw: 5, seed: seed + 6 });
      for (let k = 0; k < 4; k++) { const p = (t * 2 + k / 4) % 1; G.ellipse(ctx, 110 + p * 120, 30 + p * p * 80, 8, 6, { fill: '#D8303A', lw: 0, seed: seed + 7 + k, alpha: 1 - p }); } }
    else ojo(ctx, 10, -10, 9, t, seed + 8);
    ctx.restore();
    ctx.restore();
  }
  const desierto = (ctx, t, top = '#F4A050', bot = '#F4D8A0') => { cielo(ctx, t, top, bot);
    for (let i = 0; i < 2; i++) { const cx = 140 + i * 820; G.rrect(ctx, cx - 26, 980, 52, 240, 26, { fill: '#5A9A4A', lw: 6, seed: 980 + i }); G.limb(ctx, [[cx, 1080], [cx + (i ? -70 : 70), 1060], [cx + (i ? -70 : 70), 1000 + Math.sin(t + i) * 4]], { color: '#5A9A4A', lw: 34, outline: '#2A5A2A' }); }
    fondo(ctx, t, '#D8A860', 1230); };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.dispara, ev.apunta]);
      desierto(ctx, t);
      rays(ctx, t, '#D8303A', 0.03 + 0.08 * fade(t, ev.dispara));
      lagarto(ctx, 330, 1120, 1.4 * pop(t, -0.1, 0.5), t, 10, { sangre: out(t, ev.dispara - 0.1, 0.4) });
      // diana
      if (t > ev.apunta - 0.2) { const k = pop(t, ev.apunta - 0.2, 0.4); ctx.save(); ctx.translate(880, 900); ctx.scale(k, k);
        for (let i = 0; i < 3; i++) G.ellipse(ctx, 0, 0, 100 - i * 32, 100 - i * 32, { fill: i % 2 ? '#F4F7FB' : '#D8303A', lw: 5, seed: 20 + i }); ctx.restore(); }
      C.pill(ctx, t, ev.ojos, 'sangre por los ojos', CX, 640, '#D8303A');
      C.pill(ctx, t, ev.apunta, 'y apunta', 880, 1250, '#FFD22E');
      return ['Dispara sangre', 'por los *ojos*'];
    },
    function chorro(ctx, t) {
      punch(ctx, t, [ev.chorro, ev.metro]);
      desierto(ctx, t);
      coyote(ctx, 820, 1120, 0.9, t, 40, { flip: true, asco: t > ev.chorro + 0.3 });
      lagarto(ctx, 240, 1150, 1.0, t, 50, { sangre: t > ev.chorro ? out(t, ev.chorro, 0.4) : 0, infla: 0 });
      // regla de un metro
      if (t > ev.metro - 0.2) { const k = out(t, ev.metro - 0.2, 0.5); G.rrect(ctx, 260, 1260, 520 * k, 30, 6, { fill: '#F2C230', lw: 5, seed: 60 });
        for (let i = 0; i < 10; i++) if (i / 10 < k) G.line(ctx, [[260 + i * 52, 1260], [260 + i * 52, 1275]], { lw: 3, seed: 61 + i }); }
      C.pill(ctx, t, ev.hinchan, 'se le hinchan los ojos', CX, 640, '#FFC8C8');
      C.pill(ctx, t, ev.metro, 'más de un metro', CX, 760, '#D8303A');
      return ['Un chorro', 'de más de *un metro*'];
    },
    function gusto(ctx, t) {
      punch(ctx, t, [ev.gusto, ev.corriendo]);
      desierto(ctx, t);
      const rk = out(t, ev.corriendo - 0.1, 1.4);
      coyote(ctx, lerp(700, 1400, rk), 1130, 0.85, t, 80, { asco: true, corre: rk > 0 });
      // perro también
      C.text(ctx, 'PUAJ', lerp(720, 1300, rk), 860, { size: 80 * pop(t, ev.gusto, 0.3), color: '#9BE05A', stroke: '#0b1030', strokeW: 10 });
      lagarto(ctx, 300, 1150, 1.0, t, 90, { ojos: t > ev.escupiendo ? 'sleep' : undefined });
      C.pill(ctx, t, ev.gusto, 'gusto asqueroso', CX, 640, '#9BE05A');
      C.pill(ctx, t, ev.escupiendo, 'salen escupiendo', CX, 1250, '#A89A88');
      return ['Tiene un gusto', '*asqueroso*'];
    },
    function globo(ctx, t) {
      punch(ctx, t, [ev.infla, ev.chizito]);
      C.bg(ctx, '#F48A40', '#8A3A1A');
      rays(ctx, t, '#FFD22E', 0.1);
      lagarto(ctx, CX - 40, 1040, 1.3, t, 110, { infla: out(t, ev.infla - 0.1, 0.6) * (0.9 + 0.1 * Math.sin(t * 4)) });
      // boca de serpiente que no puede tragar
      if (t > ev.tragar - 0.3) { const k = pop(t, ev.tragar - 0.3, 0.4); ctx.save(); ctx.translate(900, 820); ctx.scale(k, k);
        G.poly(ctx, [[-120, -40], [80, -80], [80, 0]], { fill: '#5A9A4A', lw: 6, seed: 120 }); G.poly(ctx, [[-120, 40], [80, 80], [80, 0]], { fill: '#5A9A4A', lw: 6, seed: 121 });
        G.ellipse(ctx, 40, -50, 10, 10, { fill: '#111', lw: 0, seed: 122 }); C.text(ctx, '?', -40, -80, { size: 70, color: '#fff' }); ctx.restore(); }
      cartel(ctx, t, ev.chizito, 'CHIZITO CON CUERNOS', CX, 660, '#F2C230', 600, 48);
      C.pill(ctx, t, ev.pinches, 'un globo de pinches', CX, 1250, '#C8A068');
      return ['Se infla', 'como un *globo de pinches*'];
    },
    function agua(ctx, t) {
      punch(ctx, t, [ev.lluvia, ev.pajita]);
      C.bg(ctx, '#5A6A8A', '#2A3048'); fondo(ctx, t, '#B88A5A', 1230);
      for (let i = 0; i < 30; i++) { const p = (t * 1.6 + i * 0.137) % 1; G.line(ctx, [[(i * 53) % 1080, 520 + p * 760], [(i * 53) % 1080 - 6, 560 + p * 760]], { color: '#BFE6FF', lw: 4, seed: 140 + i, alpha: fade(t, ev.lluvia - 0.5, 0.5) }); }
      lagarto(ctx, CX - 80, 1080, 1.5, t, 170, { canales: fade(t, ev.canalitos - 0.2, 0.5) });
      for (let i = 0; i < 4; i++) { if (t < ev.canalitos) break; const p = (t * 0.9 + i / 4) % 1; G.ellipse(ctx, lerp(CX - 200, CX + 170, p), lerp(990, 1020, p) - Math.sin(p * 3) * 20, 8, 8, { fill: '#5AC8F0', lw: 2, seed: 180 + i }); }
      cartel(ctx, t, ev.pajita, 'PAJITA INCORPORADA', CX, 680, '#19B8B2', 560, 48);
      C.pill(ctx, t, ev.espalda, 'toma agua con la espalda', CX, 1250, '#5AC8F0');
      return ['Toma agua', 'con la *espalda*'];
    },
    function hormigas(ctx, t) {
      punch(ctx, t, [ev.hormigas, ev.pican]);
      desierto(ctx, t);
      lagarto(ctx, 330, 1130, 1.15, t, 200, { lengua: true });
      // fila de hormigas
      for (let i = 0; i < 9; i++) { const x = 1100 - ((t * 120 + i * 90) % 650); if (x < 520) continue;
        ctx.save(); ctx.translate(x, 1150 + Math.sin(t * 10 + i) * 3);
        G.ellipse(ctx, -14, 0, 10, 8, { fill: '#8A1A1A', lw: 2, seed: 210 + i }); G.ellipse(ctx, 0, 0, 7, 6, { fill: '#8A1A1A', lw: 2, seed: 220 + i }); G.ellipse(ctx, 12, -2, 8, 7, { fill: '#8A1A1A', lw: 2, seed: 230 + i });
        for (let k = 0; k < 3; k++) G.line(ctx, [[-4 + k * 6, 4], [-8 + k * 8, 14]], { color: '#5A1010', lw: 2, seed: 240 + k }); ctx.restore(); }
      C.count(ctx, t, ev.atras - 0.4, 100, 820, 860, { size: 90, pre: '+', dur: 1.2 });
      C.pill(ctx, t, ev.pican, 'hormigas que pican', CX, 640, '#D8303A');
      return ['Come hormigas', '*una atrás de otra*'];
    },
    function chiquito(ctx, t) {
      punch(ctx, t, [ev.mano, ev.dinosaurio]);
      C.bg(ctx, '#3A6A4A', '#0E2418');
      // mano abierta
      const mk = pop(t, ev.mano - 0.3, 0.5);
      ctx.save(); ctx.translate(CX, 1160); ctx.scale(mk, mk);
      G.ellipse(ctx, 0, 0, 220, 110, { fill: '#E9B48A', lw: 7, seed: 260 });
      for (let i = 0; i < 4; i++) G.limb(ctx, [[-150 + i * 95, -60], [-160 + i * 100, -170 + Math.abs(i - 1.5) * 25]], { color: '#E9B48A', lw: 54, outline: '#7a4a30' });
      G.limb(ctx, [[200, 0], [300, -60]], { color: '#E9B48A', lw: 54, outline: '#7a4a30' });
      ctx.restore();
      lagarto(ctx, CX - 10, 1060, 0.7, t, 270, {});
      // sombra de dinosaurio atrás
      if (t > ev.dinosaurio - 0.2) { const k = fade(t, ev.dinosaurio - 0.2, 0.5); ctx.save(); ctx.globalAlpha = 0.35 * k;
        G.ellipse(ctx, 780, 760, 160, 90, { fill: '#0b1030', lw: 0, seed: 280 }); G.limb(ctx, [[880, 720], [960, 600]], { color: '#0b1030', lw: 70 }); G.ellipse(ctx, 990, 580, 70, 46, { fill: '#0b1030', lw: 0, seed: 281 }); ctx.restore(); }
      C.pill(ctx, t, ev.chiquito, 'chiquito como tu mano', CX, 640, '#E9B48A');
      C.pill(ctx, t, ev.dinosaurio, 'cara de dinosaurio', CX, 1250, '#5AC07A');
      return ['Chiquito', 'con cara de *dinosaurio*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.sangre, ev.flojito]);
      C.bg(ctx, '#2A1A4A', '#0A0618');
      rays(ctx, t, '#FFD22E', 0.12);
      // pibe llorando con el examen
      C.person(ctx, 280, 1220, 0.9, { pose: 'stand', style: { shirt: '#3E6FB0' } });
      if (t > ev.examen - 0.2) { G.rrect(ctx, 330, 1000, 110, 140, 6, { fill: '#F4F7FB', lw: 5, seed: 300 }); C.text(ctx, '2', 385, 1100, { size: 80, color: '#D8303A', shadow: false });
        for (let i = 0; i < 2; i++) { const p = (t * 1.4 + i / 2) % 1; G.ellipse(ctx, 250 + i * 60, 930 + p * 80, 8, 12, { fill: '#7FD4FF', lw: 2, seed: 310 + i, alpha: 1 - p }); } }
      lagarto(ctx, 720, 1150, 0.9, t, 320, { sangre: t > ev.sangre ? 0.5 + 0.2 * Math.sin(t * 3) : 0 });
      cartel(ctx, t, ev.deporte, 'POR DEPORTE', 740, 760, '#D8303A', 400, 54);
      C.pill(ctx, t, ev.flojito, 'flojito', 300, 660, '#7FD4FF');
      return ['Llora sangre', 'por *deporte*'];
    },
  ]);
})();
