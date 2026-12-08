// Koala. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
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
    caca: cue(0, 'caca'), peluche: cue(0, 'peluche'),
    papilla: cue(1, 'papilla'), yogur: cue(1, 'yogur'),
    bacterias: cue(2, 'bacterias'), eucalipto: cue(2, 'eucalipto'), venenoso: cue(2, 'venenoso'),
    energia: cue(3, 'energía'), duerme: cue(3, 'duerme'), veinte: cue(3, 'veinte'),
    huellas: cue(4, 'huellas'), afanar: cue(4, 'afanar'), culpen: cue(4, 'culpen'),
    macho: cue(5, 'macho'), rugido: cue(5, 'rugido'), chancho: cue(5, 'chancho'),
    abrazarlo: cue(6, 'abrazarlo'), comio: cue(6, 'comió'), zapallo: cue(6, 'zapallo'),
  };
  const GR = '#9AA0A8', GL = '#D8DCE0';
  // koala abrazado a una rama, de frente. o: { dormido, boca: 0-1, bebe, come }
  function koala(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 1.6 + seed) * 6); ctx.scale(s, s); ctx.rotate(Math.sin(t * 1.2 + seed) * 0.04);
    G.ellipse(ctx, 0, 120, 130, 150, { fill: GR, lw: 6, seed: seed + 1 });
    G.ellipse(ctx, 0, 150, 80, 100, { fill: GL, lw: 0, seed: seed + 2 });
    for (const d of [-1, 1]) G.limb(ctx, [[d * 90, 60], [d * 150, 140 + Math.sin(t * 2 + d) * 6], [d * 110, 210]], { color: GR, lw: 50, outline: '#333', seed: seed + 3 + d });
    for (const d of [-1, 1]) { G.ellipse(ctx, d * 120, -90, 70, 64, { fill: GR, lw: 6, seed: seed + 6 + d }); G.ellipse(ctx, d * 120, -90, 40, 36, { fill: '#F4E8F0', lw: 0, seed: seed + 8 + d }); }
    G.ellipse(ctx, 0, -40, 130, 110, { fill: GR, lw: 6, seed: seed + 10 });
    G.ellipse(ctx, 0, -10, 40, 54, { fill: '#2A2A30', lw: 5, seed: seed + 11 });
    for (const d of [-1, 1]) { if (o.dormido) G.line(ctx, [[d * 70 - 18, -60], [d * 70 + 18, -56]], { lw: 6, seed: seed + 12 + d }); else { G.ellipse(ctx, d * 66, -60, 14, 16, { fill: '#111', lw: 0, seed: seed + 12 + d }); G.ellipse(ctx, d * 62, -66, 4, 4, { fill: '#fff', lw: 0, seed: seed + 14 + d }); } }
    const b = o.boca || (o.come ? Math.abs(Math.sin(t * 8)) * 0.5 : 0);
    G.ellipse(ctx, 0, 52, 26, 6 + 28 * b, { fill: '#5A2A2A', lw: 4, seed: seed + 16 });
    if (o.bebe) { const p = Math.sin(t * 3); ctx.save(); ctx.translate(90, 160); ctx.scale(0.45, 0.45); ctx.rotate(p * 0.05);
      G.ellipse(ctx, 0, 0, 110, 100, { fill: GR, lw: 8, seed: seed + 20 }); for (const d of [-1, 1]) G.ellipse(ctx, d * 100, -70, 50, 46, { fill: GR, lw: 8, seed: seed + 21 + d });
      G.ellipse(ctx, 0, 10, 30, 40, { fill: '#2A2A30', lw: 6, seed: seed + 24 }); for (const d of [-1, 1]) G.ellipse(ctx, d * 50, -20, 12, 12, { fill: '#111', lw: 0, seed: seed + 25 + d }); ctx.restore(); }
    ctx.restore();
  }
  function arbol(ctx, t, x = CX) {
    G.limb(ctx, [[x, 2000], [x + Math.sin(t * 0.5) * 6, 1100], [x - 20, 500]], { color: '#8A6A4A', lw: 110, outline: '#3A2A1A', seed: 700 });
    for (let i = 0; i < 6; i++) { const a = i * 1.05 + Math.sin(t + i) * 0.05; G.ellipse(ctx, x + Math.cos(a) * 340, 620 + Math.sin(a) * 90, 150, 50, { fill: '#6A9A6A', lw: 5, seed: 710 + i }); }
  }
  function hoja(ctx, x, y, r, s, seed, col = '#7AAA6A') { ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
    G.poly(ctx, [[0, -60], [22, 0], [0, 60], [-22, 0]], { fill: col, lw: 4, seed }); G.line(ctx, [[0, -55], [0, 55]], { lw: 3, seed: seed + 1 }); ctx.restore(); }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.caca]);
      cielo(ctx, t, '#8AD0F0', '#E8F0D0'); arbol(ctx, t);
      koala(ctx, CX, 960, 1.15, t, 10, { bebe: true, boca: t > ev.caca ? 0.6 : 0 });
      if (t > ev.caca) poo(ctx, 760, 1250, pop(t, ev.caca, 0.4), 40);
      C.cartel(ctx, t, ev.caca, 'COME CACA', 300, 720, { col: '#7A4A22', size: 56 });
      C.pill(ctx, t, ev.peluche, 'y parece un peluche', CX, 1250, '#FF8AB8');
      return ['El koala de bebé', 'morfa *caca*'];
    },
    function papilla(ctx, t) {
      punch(ctx, t, [ev.papilla, ev.yogur]);
      C.bg(ctx, '#F8E0E8', '#E8B8C8');
      koala(ctx, 360, 1000, 1.0, t, 100, {});
      // bebé con cuchara
      koala(ctx, 800, 1130, 0.55, t, 110, { come: t > ev.yogur });
      const k = pop(t, ev.papilla - 0.2, 0.4);
      ctx.save(); ctx.translate(800, 820); ctx.scale(k, k);
      G.rrect(ctx, -90, -60, 180, 140, 30, { fill: '#F4F7FB', lw: 6, seed: 120 }); G.ellipse(ctx, 0, -50, 80, 20, { fill: POO, lw: 4, seed: 121 });
      C.text(ctx, 'YOGUR', 0, 40, { size: 34, color: '#D8303A', shadow: false }); ctx.restore();
      if (t > ev.yogur) { const p = (t * 1.2) % 1; ctx.save(); ctx.translate(lerp(800, 800, p), lerp(800, 1060, p)); G.ellipse(ctx, 0, 0, 30, 16, { fill: POO, lw: 4, seed: 130 }); ctx.restore(); }
      C.pill(ctx, t, ev.papilla, 'papilla de caca especial', CX, 640, '#C8A070');
      C.pill(ctx, t, ev.yogur, 'como si fuera un yogur', CX, 1250, '#FFD22E');
      return ['Mamá le hace', 'una *papilla de caca*'];
    },
    function bacterias(ctx, t) {
      punch(ctx, t, [ev.venenoso]);
      C.bg(ctx, '#2A4A3A', '#0A1A12');
      koala(ctx, CX, 1000, 1.1, t, 200, { come: true });
      for (let i = 0; i < 14; i++) { const a = i * 0.45 + t * 0.8, r = 300 + Math.sin(t * 2 + i) * 30; const k = pop(t, ev.bacterias + i * 0.05, 0.3);
        ctx.save(); ctx.translate(CX + Math.cos(a) * r, 1040 + Math.sin(a) * r * 0.6); ctx.scale(k, k); ctx.rotate(t * 2 + i);
        G.rrect(ctx, -30, -14, 60, 28, 14, { fill: ['#8ADA5A', '#5AC8D8', '#FFB03A'][i % 3], lw: 4, seed: 210 + i }); ctx.restore(); }
      if (t > ev.eucalipto) { hoja(ctx, 860, 700, t * 1.5, pop(t, ev.eucalipto), 230); }
      if (t > ev.venenoso) { C.cartel(ctx, t, ev.venenoso, 'VENENOSO', 300, 690, { col: '#6A2A8A', size: 52 }); }
      C.pill(ctx, t, ev.bacterias, 'se llena la panza de bacterias', CX, 1250, '#8ADA5A');
      return ['El eucalipto', 'es *venenoso*'];
    },
    function duerme(ctx, t) {
      punch(ctx, t, [ev.veinte]);
      C.bg(ctx, '#1A2050', '#060820');
      G.ellipse(ctx, 860, 650, 60, 60, { fill: '#F4EDC0', lw: 5, seed: 300 });
      for (let i = 0; i < 20; i++) G.star(ctx, (i * 137) % 1080, 580 + (i * 71) % 300, 6 + Math.sin(t * 3 + i) * 2, { fill: '#fff', rot: 0 });
      arbol(ctx, t, 300);
      koala(ctx, 320, 980, 0.95, t, 310, { dormido: true });
      zzz(ctx, 430, 820, t);
      // batería
      const lv = 1 - clamp((t - ev.energia) / 1.2) * 0.9;
      ctx.save(); ctx.translate(800, 860); G.rrect(ctx, -90, -50, 180, 100, 14, { fill: '#F4F7FB', lw: 6, seed: 320 }); G.rrect(ctx, 90, -18, 20, 36, 6, { fill: '#F4F7FB', lw: 5, seed: 321 });
      G.rrect(ctx, -78, -38, Math.max(6, 156 * lv), 76, 8, { fill: lv < 0.4 ? '#D8303A' : '#5AC85A', lw: 0, seed: 322 }); ctx.restore();
      C.count(ctx, t, ev.veinte - 0.1, 20, 800, 1100, { size: 120, suf: ' h', dur: 0.8 });
      C.pill(ctx, t, ev.veinte + 0.4, 'por día', 800, 1210, '#FFD22E');
      return ['Duerme hasta', '*20 horas* por día'];
    },
    function huellas(ctx, t) {
      punch(ctx, t, [ev.huellas, ev.culpen]);
      C.bg(ctx, '#E8E4D8', '#B8B0A0');
      const huella = (x, y, s, seed) => { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 110, 150, { fill: '#F4F0E8', lw: 5, seed });
        for (let i = 0; i < 8; i++) G.ellipse(ctx, 0, 10, 90 - i * 11, 130 - i * 16, { fill: 'rgba(0,0,0,0)', lw: 4, seed: seed + 1 + i }); ctx.restore(); };
      huella(320, 900, pop(t, ev.huellas - 0.1, 0.4), 400); huella(760, 900, pop(t, ev.huellas + 0.2, 0.4), 410);
      C.text(ctx, 'KOALA', 320, 1110, { size: 44, color: '#0b1030', shadow: false }); C.text(ctx, 'VOS', 760, 1110, { size: 44, color: '#0b1030', shadow: false });
      C.text(ctx, '=', CX, 920, { size: 120, color: '#D8303A', stroke: '#fff', strokeW: 8 });
      if (t > ev.afanar) { const k = out(t, ev.afanar, 0.6); koala(ctx, lerp(-200, 200, k), 1200, 0.45, t, 420, {}); ctx.save(); ctx.translate(lerp(-120, 280, k), 1180); G.rrect(ctx, -40, -30, 80, 60, 10, { fill: '#C8A050', lw: 5, seed: 430 }); C.text(ctx, '$', 0, 18, { size: 44, color: '#fff', shadow: false }); ctx.restore(); }
      C.cartel(ctx, t, ev.culpen, 'TE CULPAN A VOS', 700, 680, { col: '#D8303A', size: 52 });
      C.pill(ctx, t, ev.huellas, 'huellas casi iguales a las tuyas', CX, 1250, '#FFD22E');
      return ['Tiene tus', '*huellas digitales*'];
    },
    function grito(ctx, t) {
      punch(ctx, t, [ev.rugido, ev.chancho]);
      C.bg(ctx, '#4A2A1A', '#120806');
      rays(ctx, t, '#FFB03A', t > ev.rugido ? 0.2 : 0.06);
      const r = t > ev.rugido ? 0.9 : 0;
      koala(ctx, CX, 1000 + (r ? Math.sin(t * 40) * 6 : 0), 1.15, t, 500, { boca: r });
      if (r) for (let i = 0; i < 4; i++) { const p = (t * 1.5 + i / 4) % 1; ctx.save(); ctx.globalAlpha = 1 - p; G.ellipse(ctx, CX, 1060, 150 + p * 400, 90 + p * 240, { fill: 'rgba(0,0,0,0)', lw: 10, seed: 510 + i }); ctx.restore(); }
      C.cartel(ctx, t, ev.chancho, 'OINK BURP', CX, 680, { col: '#FF8AB8', size: 60 });
      C.pill(ctx, t, ev.macho, 'cuando quiere levantar', CX, 1250, '#FFB03A');
      return ['El macho ruge como', 'un *chancho eructando*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.comio, ev.zapallo]);
      cielo(ctx, t, '#F4B060', '#F8E0C0');
      for (let i = 0; i < 8; i++) G.heart(ctx, 120 + i * 120, 700 - ((t * 60 + i * 50) % 140), 3, { fill: '#FF5A7A', seed: 600 + i });
      C.person(ctx, 400, 1240, 0.9, { pose: 'stand', style: { shirt: '#FF5A7A' } });
      koala(ctx, 560, 1000, 0.7, t, 610, { boca: t > ev.comio ? 0.3 : 0 });
      if (t > ev.comio) poo(ctx, 760, 1260, pop(t, ev.comio), 620);
      C.cartel(ctx, t, ev.comio, 'COMIÓ CACA', 800, 680, { col: '#7A4A22', size: 56 });
      C.pill(ctx, t, ev.zapallo, 'bien ahí, zapallo', CX, 1250, '#FFD22E');
      return ['Y lo querés abrazar', '*comió caca*'];
    },
  ]);
})();
