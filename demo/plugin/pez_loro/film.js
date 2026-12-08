// Pez loro. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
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
    arena: cue(0, 'arena'), caca: cue(0, 'caca'),
    pico: cue(1, 'pico'), coral: cue(1, 'coral'), sorete: cue(1, 'sorete'),
    traga: cue(2, 'traga'), muele: cue(2, 'muele'), caga: cue(2, 'caga'),
    cientos: cue(3, 'cientos'), fabrica: cue(3, 'fábrica'),
    noche: cue(4, 'noche'), moco: cue(4, 'moco'), bolsa: cue(4, 'bolsa'),
    hembra: cue(5, 'hembra'), machos: cue(5, 'machos'), chanta: cue(5, 'chanta'),
    castillitos: cue(6, 'castillitos'), caca6: cue(6, 'caca'), gil: cue(6, 'gil'),
  };
  // pez loro mirando a la derecha. o: { col, muerde, caga (0-1), dormido, flip }
  function pez(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    const col = o.col || '#2EC4B6', fin = '#1A8A9A';
    ctx.save(); ctx.translate(x, y + Math.sin(t * 2 + seed) * 10); ctx.scale(s * (o.flip ? -1 : 1), s); ctx.rotate(Math.sin(t * 1.5 + seed) * 0.05);
    const tw = Math.sin(t * 8 + seed) * 0.35;
    ctx.save(); ctx.translate(-150, 0); ctx.rotate(tw);
    G.poly(ctx, [[0, 0], [-110, -80], [-80, 0], [-110, 80]], { fill: fin, lw: 6, seed: seed + 1 }); ctx.restore();
    if (o.caga > 0) for (let k = 0; k < 14; k++) { const p = (t * 1.2 + k / 14) % 1; G.ellipse(ctx, -150 - p * 60 + Math.sin(k * 3) * 20, 40 + p * 420 * o.caga, 9, 7, { fill: '#FFF8E0', lw: 2, seed: seed + 60 + k, alpha: 1 - p * 0.3 }); }
    G.poly(ctx, [[-40, -80], [40, -150 + Math.sin(t * 5) * 8], [80, -70]], { fill: fin, lw: 5, seed: seed + 2 });
    G.ellipse(ctx, 0, 0, 160, 100, { fill: col, lw: 6, seed: seed + 3 });
    for (let i = 0; i < 6; i++) G.line(ctx, [[-90 + i * 30, -60], [-70 + i * 30, 0], [-90 + i * 30, 60]], { color: 'rgba(0,0,0,0.18)', lw: 5, seed: seed + 10 + i });
    G.poly(ctx, [[20, 40], [60, 90 + Math.sin(t * 6) * 10], [90, 40]], { fill: fin, lw: 4, seed: seed + 4 });
    // pico
    const m = o.muerde ? Math.abs(Math.sin(t * 9)) * 0.4 : 0.08;
    ctx.save(); ctx.translate(140, 20);
    ctx.save(); ctx.rotate(-m); G.poly(ctx, [[0, -40], [70, -10], [0, 0]], { fill: '#F4F7FB', lw: 5, seed: seed + 5 }); ctx.restore();
    ctx.save(); ctx.rotate(m); G.poly(ctx, [[0, 0], [62, 6], [0, 30]], { fill: '#E8E0D0', lw: 5, seed: seed + 6 }); ctx.restore();
    ctx.restore();
    ojo(ctx, 90, -30, 22, t, seed + 7, { cerrado: o.dormido });
    G.ellipse(ctx, 40, 30, 50, 14, { fill: 'rgba(255,120,160,0.5)', lw: 0, seed: seed + 8 });
    ctx.restore();
  }
  function coral(ctx, x, y, s, t, seed, col = '#FF7A5A', roto = 0) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (let i = 0; i < 5; i++) { const a = -1.2 + i * 0.6, sw = Math.sin(t * 1.5 + i) * 10, L = 220 - (i % 2) * 60 - roto * 80 * (i === 4 ? 1 : 0);
      G.limb(ctx, [[0, 0], [Math.cos(a - 1.57) * L * 0.5 + sw, -L * 0.55], [Math.cos(a - 1.57) * L + sw, -L]], { color: col, lw: 30, outline: '#0b1030', seed: seed + i }); }
    ctx.restore();
  }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.caca]);
      playa(ctx, t);
      // sombrilla y persona tomando sol
      G.line(ctx, [[260, 1260], [300, 860]], { color: '#5A3A1A', lw: 12, seed: 20 });
      G.poly(ctx, [[120, 900], [300, 800 + Math.sin(t * 2) * 6], [480, 900]], { fill: '#FF5A6A', lw: 6, seed: 21 });
      G.rrect(ctx, 360, 1190, 460, 70, 20, { fill: '#19B8B2', lw: 5, seed: 22 });
      C.person(ctx, 590, 1230, 0.7, { pose: 'floor', style: { shirt: '#FFD22E' } });
      if (t > ev.caca) { for (let i = 0; i < 6; i++) poo(ctx, 150 + i * 160, 1300 + (i % 2) * 40, 0.8 * pop(t, ev.caca + i * 0.08, 0.35), 40 + i * 3); estrellitas(ctx, t, ev.caca, CX, 1000, '#7A4A22'); }
      C.pill(ctx, t, ev.arena, 'la arena del caribe', CX, 640, '#FFD22E');
      C.cartel(ctx, t, ev.caca, 'ES CACA DE PEZ', CX, 760, { col: '#7A4A22', size: 60 });
      return ['La arena blanquita', 'es *caca de pez*'];
    },
    function picoEsc(ctx, t) {
      punch(ctx, t, [ev.coral, ev.sorete]);
      mar(ctx, t); piso(ctx, t, '#F4E4B0', 1270);
      const roto = out(t, ev.coral, 0.5);
      coral(ctx, 760, 1280, 1.3, t, 100, '#FF7A5A', roto); coral(ctx, 950, 1290, 0.8, t, 110, '#FFB03A');
      pez(ctx, lerp(200, 440, out(t, ev.pico - 0.5, 0.8)), 960, 1.15, t, 120, { muerde: t > ev.coral - 0.2 });
      if (t > ev.coral) for (let i = 0; i < 10; i++) { const p = ((t - ev.coral) * 1.4 + i / 10) % 1; G.ellipse(ctx, 640 + Math.cos(i * 1.7) * 120 * p, 960 + Math.sin(i * 1.7) * 120 * p, 10 * (1 - p) + 2, 8 * (1 - p) + 2, { fill: '#FF9A7A', lw: 2, seed: 130 + i }); }
      if (t > ev.coral) BIG(ctx, t, ev.coral, 'CRUNCH', 760, 720, '#FF7A5A', 90);
      C.pill(ctx, t, ev.pico, 'dientes pegados como pico', CX, 1250, '#2EC4B6');
      return ['El pez loro', 'muerde *coral*'];
    },
    function muele(ctx, t) {
      punch(ctx, t, [ev.caga]);
      mar(ctx, t, '#2A8ABA', '#08385A'); piso(ctx, t, '#F4E4B0', 1300);
      const pile = out(t, ev.caga - 0.2, 2.5);
      G.ellipse(ctx, 300, 1300, 60 + 200 * pile, 20 + 110 * pile, { fill: '#FFF8E0', lw: 6, seed: 200 });
      pez(ctx, 620, 820, 1.1, t, 210, { muerde: t > ev.muele && t < ev.caga, caga: t > ev.caga - 0.2 ? 1 : 0 });
      if (t > ev.muele && t < ev.caga + 0.5) { ctx.save(); ctx.translate(700, 650); ctx.rotate(t * 8); G.star(ctx, 0, 0, 30, { fill: '#FFD22E', rot: 0 }); ctx.restore(); C.text(ctx, 'ÑACA ÑACA', 760, 600, { size: 50, color: '#fff', stroke: '#0b1030', strokeW: 8 }); }
      C.pill(ctx, t, ev.caga, 'lo caga hecho arena', CX, 1250, '#FFF8E0');
      return ['Lo muele y lo caga', 'hecho *arena*'];
    },
    function kilos(ctx, t) {
      punch(ctx, t, [ev.cientos, ev.fabrica]);
      playa(ctx, t);
      const g = out(t, ev.cientos, 2.0);
      G.ellipse(ctx, CX, 1200, 200 + 250 * g, 60 + 200 * g, { fill: '#FFF8E0', lw: 7, seed: 300 });
      pez(ctx, CX + Math.sin(t * 1.5) * 200, 760, 0.7, t, 310, { caga: 0.6, flip: Math.cos(t * 1.5) < 0 });
      C.count(ctx, t, ev.cientos - 0.1, 300, CX, 1010, { size: 120, suf: ' kg', dur: 1.2 });
      C.cartel(ctx, t, ev.fabrica, 'FÁBRICA DE PLAYA', CX, 640, { col: '#19B8B2', size: 52 });
      C.pill(ctx, t, ev.cientos + 0.5, 'por año', CX, 1250, '#FFD22E');
      return ['Cientos de kilos', 'de arena *por año*'];
    },
    function moco(ctx, t) {
      punch(ctx, t, [ev.moco]);
      mar(ctx, t, '#0E2A4A', '#020814');
      G.ellipse(ctx, 860, 640, 50, 50, { fill: '#F4EDC0', lw: 5, seed: 400 });
      piso(ctx, t, '#8A7A5A', 1290);
      coral(ctx, 180, 1300, 0.9, t, 410, '#7A4A6A');
      pez(ctx, CX, 1000, 0.9, t, 420, { dormido: t > ev.noche });
      const b = out(t, ev.moco - 0.2, 0.8);
      if (b > 0) { const r = 260 * b; ctx.save(); ctx.globalAlpha = 0.45;
        G.ellipse(ctx, CX + Math.sin(t * 2) * 6, 1000, r * 1.25 + Math.sin(t * 3) * 10, r * 0.95 + Math.cos(t * 3) * 10, { fill: '#B8F0A0', lw: 8, seed: 430 }); ctx.restore();
        for (let i = 0; i < 4; i++) G.ellipse(ctx, CX - 200 + i * 120, 1000 + r * 0.9 + ((t * 40 + i * 30) % 80), 10, 18, { fill: '#B8F0A0', lw: 3, seed: 440 + i, alpha: 0.7 }); }
      if (t > ev.noche) zzz(ctx, CX + 120, 820, t);
      C.pill(ctx, t, ev.bolsa, 'bolsa de dormir de moco', CX, 1250, '#B8F0A0');
      return ['Duerme adentro de', 'una *bolsa de moco*'];
    },
    function sexo(ctx, t) {
      punch(ctx, t, [ev.machos]);
      mar(ctx, t, '#2A6ABA', '#0A2050');
      rays(ctx, t, '#fff', 0.1);
      const k = out(t, ev.machos - 0.3, 0.8);
      const col = k < 0.5 ? '#FF8AB8' : '#3A8AF0';
      pez(ctx, CX, 980, 1.2 + 0.1 * Math.sin(k * Math.PI), t, 500, { col });
      if (k > 0 && k < 1) for (let i = 0; i < 12; i++) G.star(ctx, CX + Math.cos(i + t * 5) * 300, 980 + Math.sin(i + t * 5) * 200, 20, { fill: '#FFD22E', rot: t * 3 + i });
      C.cartel(ctx, t, ev.hembra, k < 0.5 ? 'HEMBRA' : 'MACHO', CX, 680, { col: k < 0.5 ? '#FF5FA8' : '#3A6AD8', size: 64 });
      C.pill(ctx, t, ev.chanta, 'hace lo que se le canta', CX, 1250, '#FFD22E');
      return ['Nace hembra', 'y se vuelve *macho*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.caca6, ev.gil]);
      playa(ctx, t);
      // castillo de arena
      const c = pop(t, ev.castillitos - 0.2, 0.5);
      ctx.save(); ctx.translate(640, 1220); ctx.scale(c, c);
      G.rrect(ctx, -140, -120, 280, 120, 10, { fill: '#F4E0A0', lw: 6, seed: 600 });
      for (const dx of [-110, 0, 110]) { G.rrect(ctx, dx - 40, -220, 80, 110, 6, { fill: '#F4E0A0', lw: 6, seed: 601 + dx }); G.poly(ctx, [[dx - 50, -220], [dx, -280], [dx + 50, -220]], { fill: '#E8C870', lw: 6, seed: 605 + dx }); }
      G.line(ctx, [[0, -280], [0, -340]], { lw: 5, seed: 609 }); G.poly(ctx, [[0, -340], [50 + Math.sin(t * 6) * 8, -325], [0, -310]], { fill: '#D8303A', lw: 4, seed: 610 });
      ctx.restore();
      C.person(ctx, 260, 1240, 0.8, { pose: 'sit', style: { shirt: '#FF5A6A' } });
      pez(ctx, 860, 1060 - Math.abs(Math.sin(t * 2.5)) * 160, 0.5, t, 620, { flip: true });
      if (t > ev.caca6) for (let i = 0; i < 3; i++) poo(ctx, 520 + i * 120, 1330, 0.6 * pop(t, ev.caca6 + i * 0.1), 630 + i * 3);
      C.cartel(ctx, t, ev.caca6, 'ES CACA', 640, 720, { col: '#7A4A22', size: 64 });
      C.pill(ctx, t, ev.gil, 'gil de goma', CX, 1250, '#FFD22E');
      return ['Tus castillitos', 'son de *caca*'];
    },
  ]);
})();
