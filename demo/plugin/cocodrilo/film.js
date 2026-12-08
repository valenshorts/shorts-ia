// El cocodrilo (pedido de Andrés Marote). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    mordida: cue(0, 'mordida'), planeta: cue(0, 'planeta'), lengua: cue(0, 'lengua'),
    salada: cue(1, 'salada'), tonelada: cue(1, 'tonelada'), concha: cue(1, 'concha'),
    musculos: cue(2, 'músculos'), flojos: cue(2, 'flojos'), cinta: cue(2, 'cinta'), patovica: cue(2, 'patovica'),
    lengua3: cue(3, 'lengua'), pegada: cue(3, 'pegada'), burlarse: cue(3, 'burlarse'),
    piedras: cue(4, 'piedras'), moler: cue(4, 'moler'), hundirse: cue(4, 'hundirse'),
    entero: cue(5, 'entero'), huesos: cue(5, 'huesos'), acido: cue(5, 'ácido'),
    llora: cue(6, 'llora'), lagrimas: cue(6, 'lágrimas'), chanta: cue(6, 'chanta'),
    pidio: cue(7, 'pidió'), pierna: cue(7, 'pierna'), callas: cue(7, 'callás'), bocon: cue(7, 'bocón'),
  };
  const SK = '#4E7A3A', SKD = '#2A4A1E', BEL = '#C8C890';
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
  // cocodrilo de costado mirando a la derecha. o.boca 0-1, o.cinta 0-1, o.lengua, o.llora, o.panza ('piedras'|'huesos'|'ambos'), o.acido 0-1
  function coco(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 1.5 + seed) * 6); ctx.scale(s, s);
    const sw = Math.sin(t * 2 + seed);
    // cola que se mueve
    G.limb(ctx, [[-180, 10], [-330, 20 + sw * 25], [-470, -10 + sw * 45]], { color: SK, lw: 70, ink: SKD, outline: 5, seed: seed + 1 });
    for (let k = 0; k < 6; k++) { const px = -220 - k * 45, py = -18 + sw * (8 + k * 5);
      G.poly(ctx, [[px - 14, py], [px, py - 26], [px + 14, py]], { fill: SKD, lw: 3, seed: seed + 2 + k }); }
    // patas
    for (const [lx, ph] of [[-120, 0], [-60, 2], [80, 1], [140, 3]]) G.limb(ctx, [[lx, 40], [lx + 20 + Math.sin(t * 3 + ph) * 10, 110]], { color: ph % 2 ? SKD : SK, lw: 40, ink: SKD, outline: 4, seed: seed + 10 + ph });
    // cuerpo
    G.ellipse(ctx, 0, 0, 220, 80, { fill: SK, lw: 7, seed: seed + 20 });
    G.poly(ctx, [[-200, 30], [200, 30], [170, 70], [-170, 70]], { fill: BEL, lw: 5, seed: seed + 21 });
    for (let k = 0; k < 7; k++) G.poly(ctx, [[-170 + k * 55, -62], [-150 + k * 55, -92], [-130 + k * 55, -62]], { fill: SKD, lw: 4, seed: seed + 22 + k });
    // panza con ventana
    if (o.panza) { G.ellipse(ctx, -10, 10, 120, 55, { fill: '#F2C8B0', lw: 5, seed: seed + 30 });
      const ac = o.acido || 0;
      if (ac > 0) G.ellipse(ctx, -10, 30, 110 * ac, 25 * ac, { fill: '#9BE05A', lw: 3, seed: seed + 31 });
      if (o.panza !== 'huesos') for (let k = 0; k < 5; k++) G.ellipse(ctx, -70 + k * 30, 20 + Math.sin(t * 6 + k) * 6, 16, 12, { fill: '#9AA0AA', lw: 3, seed: seed + 32 + k });
      if (o.panza !== 'piedras') for (let k = 0; k < 3; k++) { const bx = -50 + k * 45, by = 0 + Math.sin(t * 3 + k) * 5; ctx.save(); ctx.globalAlpha = 1 - ac * 0.8; ctx.translate(bx, by); ctx.rotate(t * (k % 2 ? 1 : -1));
        G.rrect(ctx, -26, -6, 52, 12, 6, { fill: '#F4EDE0', lw: 3, seed: seed + 40 + k }); G.ellipse(ctx, -26, 0, 10, 10, { fill: '#F4EDE0', lw: 3, seed: seed + 43 + k }); G.ellipse(ctx, 26, 0, 10, 10, { fill: '#F4EDE0', lw: 3, seed: seed + 46 + k }); ctx.restore(); } }
    // cabeza: mandíbulas largas
    const b = clamp(o.boca || 0);
    ctx.save(); ctx.translate(200, -20);
    // mandíbula de abajo
    ctx.save(); ctx.rotate(0.55 * b);
    G.poly(ctx, [[-20, 0], [260, 10], [270, 30], [-20, 45]], { fill: SK, lw: 6, seed: seed + 50 });
    for (let k = 0; k < 8; k++) G.poly(ctx, [[20 + k * 30, 6], [32 + k * 30, -14], [44 + k * 30, 8]], { fill: '#fff', lw: 3, seed: seed + 51 + k });
    if (o.lengua) { G.poly(ctx, [[10, 6], [200, 10], [190, 26], [10, 30]], { fill: '#E46A7A', lw: 4, seed: seed + 60 });
      if (o.lengua > 1) for (let k = 0; k < 4; k++) G.line(ctx, [[30 + k * 45, 4], [40 + k * 45, 30]], { color: '#FFD22E', lw: 5, seed: seed + 61 + k }); }
    ctx.restore();
    // mandíbula de arriba
    ctx.save(); ctx.rotate(-0.3 * b);
    G.poly(ctx, [[-30, -70], [80, -50], [270, -20], [285, 5], [-20, 5]], { fill: SK, lw: 6, seed: seed + 70 });
    for (let k = 0; k < 8; k++) G.poly(ctx, [[25 + k * 30, 0], [37 + k * 30, 22], [49 + k * 30, 0]], { fill: '#fff', lw: 3, seed: seed + 71 + k });
    G.ellipse(ctx, 260, -14, 8, 5, { fill: SKD, lw: 0, seed: seed + 80 });
    G.ellipse(ctx, 40, -70, 30, 24, { fill: SK, lw: 5, seed: seed + 81 });
    ojo(ctx, 44, -74, 15, t, seed + 82, { fill: '#E8D23A', cerrado: o.ojos === 'sleep' });
    if (o.llora) for (let k = 0; k < 3; k++) { const p = (t * 1.3 + k / 3) % 1; G.ellipse(ctx, 60 + p * 10, -50 + p * 140, 9, 13, { fill: '#7FD4FF', lw: 3, seed: seed + 85 + k, alpha: 1 - p }); }
    ctx.restore();
    // cinta de embalar alrededor del hocico
    const ci = o.cinta || 0;
    if (ci > 0) for (let k = 0; k < 2; k++) { const cx = 150 + k * 70, sx = 1 + (1 - ci) * 3;
      ctx.save(); ctx.globalAlpha = Math.min(1, ci * 1.5); G.rrect(ctx, cx - 22, -60 * (2 - ci), 44, 110 + 60 * (1 - ci), 6, { fill: '#C9A060', lw: 4, seed: seed + 90 + k }); ctx.restore(); }
    ctx.restore();
    ctx.restore();
  }
  function pantano(ctx, t) {
    C.bg(ctx, '#3A6A4A', '#0E2418');
    for (let i = 0; i < 7; i++) G.line(ctx, [[60 + i * 160, 1340], [60 + i * 160 + Math.sin(t * 1.8 + i) * 30, 1180], [70 + i * 160 + Math.sin(t * 2 + i) * 40, 1080]], { color: '#2E6A3A', lw: 14, seed: 960 + i });
    G.poly(ctx, [[-100, 1230], [1180, 1210], [1180, 2000], [-100, 2000]], { fill: 'rgba(40,90,90,0.75)', lw: 5, seed: 970 });
    for (let i = 0; i < 5; i++) G.line(ctx, [[i * 240 + ((t * 40) % 240), 1240 + (i % 2) * 20], [i * 240 + 80 + ((t * 40) % 240), 1240 + (i % 2) * 20]], { color: 'rgba(200,255,240,0.5)', lw: 5, seed: 975 + i });
  }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.mordida, ev.lengua]);
      pantano(ctx, t);
      rays(ctx, t, '#FFD22E', 0.05 + 0.08 * fade(t, ev.mordida));
      const k = pop(t, -0.1, 0.5), bo = t < ev.lengua ? 0.3 + 0.7 * Math.abs(Math.sin(t * 3)) : 0.85;
      coco(ctx, CX - 160, 1040, 1.25 * k, t, 10, { boca: bo, lengua: t > ev.lengua ? 2 : 1 });
      C.pill(ctx, t, ev.planeta, 'la mordida más fuerte', CX, 640, '#FFD22E');
      C.pill(ctx, t, ev.lengua, 'pero no saca la lengua', CX, 1250, '#E46A7A');
      return ['El cocodrilo', 'no puede sacar la *lengua*'];
    },
    function mordida(ctx, t) {
      punch(ctx, t, [ev.tonelada, ev.tonelada + 0.4]);
      pantano(ctx, t);
      const cl = t > ev.tonelada ? clamp(1 - (t - ev.tonelada) / 0.15) : 0.9;
      coco(ctx, 300, 1060, 1.15, t, 40, { boca: cl });
      // pesa de una tonelada que cae arriba
      const dk = out(t, ev.salada - 0.2, 0.8);
      ctx.save(); ctx.translate(780, lerp(380, 900, dk) + Math.sin(t * 3) * 6);
      G.poly(ctx, [[-130, 120], [130, 120], [90, -60], [-90, -60]], { fill: '#4A4E5A', lw: 7, seed: 100 }); G.rrect(ctx, -40, -110, 80, 60, 20, { fill: 'rgba(0,0,0,0)', lw: 10, seed: 101 });
      C.text(ctx, '1,5 t', 0, 60, { size: 64, color: '#fff', shadow: false }); ctx.restore();
      estrellitas(ctx, t, ev.tonelada, 600, 980);
      if (t > ev.tonelada) C.text(ctx, '¡CRACK!', 520, 760, { size: 110 * pop(t, ev.tonelada, 0.3), color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      C.pill(ctx, t, ev.salada, 'cocodrilo de agua salada', CX, 640, '#19B8B2');
      return ['Muerde con la fuerza', 'de una *tonelada y media*'];
    },
    function cinta(ctx, t) {
      punch(ctx, t, [ev.cinta]);
      C.bg(ctx, '#E8D8B8', '#B89868');
      fondo(ctx, t, '#9A7A4A', 1270);
      const bo = t < ev.cinta ? 0.15 + 0.12 * Math.sin(t * 6) : 0;
      coco(ctx, 380, 1060, 1.1, t, 70, { boca: bo, cinta: out(t, ev.cinta, 0.6) });
      // rollo de cinta que gira
      const rk = pop(t, ev.flojos, 0.4);
      if (rk > 0) { ctx.save(); ctx.translate(850, 800 + Math.sin(t * 3) * 10); ctx.rotate(t * 2); ctx.scale(rk, rk);
        G.ellipse(ctx, 0, 0, 90, 90, { fill: '#C9A060', lw: 7, seed: 140 }); G.ellipse(ctx, 0, 0, 45, 45, { fill: '#E8D8B8', lw: 5, seed: 141 }); ctx.restore(); }
      // brazo chiquito del cocodrilo flexionando sin fuerza
      if (t > ev.patovica - 0.2) { const k = pop(t, ev.patovica - 0.2, 0.4); ctx.save(); ctx.translate(820, 1100); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 40 + 6 * Math.sin(t * 8), 30, { fill: '#7AAA5A', lw: 5, seed: 150 }); for (let i = 0; i < 3; i++) { const p = (t * 1.5 + i / 3) % 1; G.ellipse(ctx, -30 + i * 30, -50 - p * 50, 8, 12, { fill: '#7FD4FF', lw: 2, seed: 151 + i, alpha: 1 - p }); } ctx.restore(); }
      C.pill(ctx, t, ev.musculos, 'músculos de abrir: flojísimos', CX, 640, '#C9A060');
      C.pill(ctx, t, ev.patovica, 'mandíbula de goma', CX, 1250, '#FF5FA8');
      return ['Se la cerrás', 'con *cinta de embalar*'];
    },
    function lengua(ctx, t) {
      punch(ctx, t, [ev.pegada]);
      pantano(ctx, t);
      coco(ctx, 230, 1000, 1.45, t, 90, { boca: 0.9 + 0.05 * Math.sin(t * 2), lengua: t > ev.pegada ? 2 : 1 });
      cartel(ctx, t, ev.pegada, 'PEGADA', 760, 760, '#E46A7A', 360, 60);
      // carita burlona intentando sacar la lengua
      if (t > ev.burlarse - 0.2) { const k = pop(t, ev.burlarse - 0.2, 0.4); ctx.save(); ctx.translate(820, 1100 + Math.sin(t * 4) * 8); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 80, 80, { fill: '#FFD22E', lw: 6, seed: 170 }); G.ellipse(ctx, -26, -14, 9, 12, { fill: '#111', lw: 0, seed: 171 }); G.ellipse(ctx, 26, -14, 9, 12, { fill: '#111', lw: 0, seed: 172 });
        G.line(ctx, [[-30, 30], [30, 30]], { lw: 6, seed: 173 }); C.text(ctx, '?', 70, -60, { size: 70, color: '#fff' }); ctx.restore(); }
      C.pill(ctx, t, ev.lengua3, 'lengua pegada al piso', CX, 640, '#E46A7A');
      return ['La lengua', 'pegada al *piso de la boca*'];
    },
    function piedras(ctx, t) {
      punch(ctx, t, [ev.piedras, ev.hundirse]);
      sea(ctx, t, '#2A6A6A', '#082422');
      const hk = out(t, ev.hundirse, 1.0);
      coco(ctx, CX - 40, lerp(950, 1080, hk), 1.1, t, 110, { boca: 0.1, panza: 'piedras' });
      // piedras que caen en la boca
      for (let i = 0; i < 4; i++) { const p = clamp((t - ev.piedras - i * 0.25) / 0.6); if (p <= 0 || p >= 1) continue;
        G.ellipse(ctx, 780 - 20 * p, 600 + p * 300, 24, 18, { fill: '#9AA0AA', lw: 4, seed: 190 + i }); }
      // engranajes de moler
      if (t > ev.moler) { ctx.save(); ctx.translate(250, 720); ctx.rotate(t * 2); const k = pop(t, ev.moler, 0.4); ctx.scale(k, k);
        for (let i = 0; i < 8; i++) { ctx.save(); ctx.rotate(i * Math.PI / 4); G.rrect(ctx, -12, -70, 24, 30, 4, { fill: '#C9CED8', lw: 4, seed: 200 + i }); ctx.restore(); }
        G.ellipse(ctx, 0, 0, 50, 50, { fill: '#C9CED8', lw: 5, seed: 209 }); ctx.restore(); }
      C.pill(ctx, t, ev.piedras, 'traga piedras', CX, 640, '#9AA0AA');
      C.pill(ctx, t, ev.hundirse, 'y se hunde mejor', CX, 1250, '#19B8B2');
      return ['Traga piedras', 'a *propósito*'];
    },
    function huesos(ctx, t) {
      punch(ctx, t, [ev.huesos, ev.acido]);
      C.bg(ctx, '#5A2A2A', '#1A0A0A');
      rays(ctx, t, '#9BE05A', 0.04 + 0.1 * fade(t, ev.acido));
      coco(ctx, CX - 40, 1000, 1.3, t, 130, { boca: 0.1 + 0.08 * Math.sin(t * 7), panza: 'huesos', acido: out(t, ev.acido - 0.2, 0.8) });
      for (let i = 0; i < 6; i++) { const p = (t * 0.6 + i / 6) % 1; if (t > ev.acido) G.ellipse(ctx, 400 + i * 50, 1040 - p * 140, 8, 8, { fill: '#C8FF8A', lw: 2, seed: 230 + i, alpha: 1 - p }); }
      C.pill(ctx, t, ev.entero, 'entero, con huesos', CX, 640, '#F4EDE0');
      C.pill(ctx, t, ev.acido, 'ácido que disuelve todo', CX, 1250, '#9BE05A');
      return ['Lo disuelve', 'con *ácido*'];
    },
    function llora(ctx, t) {
      punch(ctx, t, [ev.lagrimas]);
      pantano(ctx, t);
      coco(ctx, 260, 1020, 1.4, t, 150, { boca: 0.3 + 0.25 * Math.abs(Math.sin(t * 4)), llora: t > ev.llora - 0.3 });
      // pancho/presa que se come (pata de pollo)
      ctx.save(); ctx.translate(780, 900 + Math.sin(t * 5) * 6); ctx.rotate(Math.sin(t * 3) * 0.2);
      G.ellipse(ctx, 0, 0, 70, 50, { fill: '#D88A4A', lw: 5, seed: 250 }); G.rrect(ctx, 50, -10, 90, 20, 10, { fill: '#F4EDE0', lw: 4, seed: 251 }); ctx.restore();
      cartel(ctx, t, ev.chanta, 'CHANTA', 760, 700, '#7AA8E8', 320, 58);
      C.pill(ctx, t, ev.lagrimas, 'las lágrimas existen', CX, 1250, '#7FD4FF');
      return ['Llora', '*mientras come*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.pidio, ev.callas]);
      C.bg(ctx, '#2A1A4A', '#0A0618');
      rays(ctx, t, '#FFD22E', 0.12);
      const ck = pop(t, ev.pidio - 0.2, 0.4);
      ctx.save(); ctx.translate(CX, 660); ctx.scale(ck, ck); ctx.rotate(Math.sin(t * 2.5) * 0.04);
      G.rrect(ctx, -330, -76, 660, 152, 28, { fill: '#F4F7FB', lw: 7, seed: 300 });
      C.text(ctx, 'ANDRÉS MAROTE', 0, 26, { size: 70, color: '#0b1030', shadow: false }); ctx.restore();
      confeti(ctx, t, ev.pidio);
      coco(ctx, CX - 120, 1100, 0.95, t, 320, { boca: t < ev.callas ? 0.5 + 0.4 * Math.sin(t * 6) : 0, cinta: out(t, ev.callas, 0.5) });
      if (t > ev.pierna && t < ev.callas) { const k = pop(t, ev.pierna, 0.3); ctx.save(); ctx.translate(860, 950); ctx.rotate(Math.sin(t * 6) * 0.3); ctx.scale(k, k); G.limb(ctx, [[0, -90], [10, 40], [60, 70]], { color: '#E9B48A', lw: 50, outline: '#7a4a30' }); G.rrect(ctx, -30, -130, 60, 50, 10, { fill: '#3E6FB0', lw: 5, seed: 330 }); ctx.restore(); }
      C.pill(ctx, t, ev.bocon, 'callado con cinta', CX, 1250, '#C9A060');
      return ['Me lo pidió Andrés', 'y lo callé con *cinta*'];
    },
  ]);
})();
