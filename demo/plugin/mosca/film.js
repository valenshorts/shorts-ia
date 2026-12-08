// Mosca. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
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
    masticar: cue(0, 'masticar'), vomita: cue(0, 'vomita'),
    escupe: cue(1, 'escupe'), derrite: cue(1, 'derrite'), sopa: cue(1, 'sopa'),
    gusto: cue(2, 'gusto'), patas: cue(2, 'patas'), asado: cue(2, 'asado'), pies: cue(2, 'pies'),
    frota: cue(3, 'frota'), tramando: cue(3, 'tramando'), limpiando: cue(3, 'limpiando'),
    matar: cue(4, 'matar'), lenta: cue(4, 'lenta'), manotazo: cue(4, 'manotazo'),
    sola: cue(5, 'sola'), quinientos: cue(5, 'quinientos'),
    comida: cue(6, 'comida'), vomito: cue(6, 'vomitó'), provecho: cue(6, 'provecho'), saludo: cue(6, 'saludo'), regalos: cue(6, 'regalos'),
  };
  // mosca de frente/costado. o: { vomita (0-1), frota, ojos }
  function mosca(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 6 + seed) * 6); ctx.scale(s, s);
    // alas que zumban
    const a = o.quieta ? 0.2 : Math.sin(t * 60) * 0.5;
    for (const d of [-1, 1]) { ctx.save(); ctx.rotate(d * (0.5 + a)); ctx.globalAlpha = 0.55;
      G.ellipse(ctx, d * 110, -90, 110, 50, { fill: '#DFF4FF', lw: 5, seed: seed + 1 + d }); ctx.restore(); }
    // patas
    const fr = o.frota ? Math.sin(t * 14) * 18 : 0;
    for (const d of [-1, 1]) for (let i = 0; i < 3; i++) {
      if (i === 0 && o.frota) { G.limb(ctx, [[d * 30, 20], [d * 60, 90], [d * (8 + fr * d * 0.5), 120 + fr]], { color: '#222', lw: 9, outline: '#000', seed: seed + 10 + i }); continue; }
      G.limb(ctx, [[d * 40, 30 + i * 30], [d * (110 + i * 10), 80 + i * 30], [d * (130 + i * 10), 150 + i * 20]], { color: '#222', lw: 9, outline: '#000', seed: seed + 10 + i + d * 3 }); }
    G.ellipse(ctx, 0, 110, 70, 100, { fill: '#3A4A3A', lw: 6, seed: seed + 20 });
    for (let i = 0; i < 3; i++) G.line(ctx, [[-60, 90 + i * 40], [60, 90 + i * 40]], { color: '#6A7A5A', lw: 6, seed: seed + 21 + i });
    G.ellipse(ctx, 0, 0, 90, 70, { fill: '#2A3A2A', lw: 6, seed: seed + 30 });
    // ojazos rojos
    for (const d of [-1, 1]) { G.ellipse(ctx, d * 62, -40, 58, 64, { fill: '#C8302A', lw: 6, seed: seed + 40 + d });
      for (let i = 0; i < 4; i++) G.ellipse(ctx, d * 62 + (i % 2) * 18 - 9, -60 + Math.floor(i / 2) * 30, 6, 6, { fill: 'rgba(255,255,255,0.35)', lw: 0, seed: seed + 44 + i }); }
    // trompa
    G.limb(ctx, [[0, 30], [0, 70]], { color: '#4A3A2A', lw: 16, outline: '#000', seed: seed + 50 });
    G.ellipse(ctx, 0, 76, 24, 12, { fill: '#6A5A4A', lw: 4, seed: seed + 51 });
    if (o.vomita > 0) for (let k = 0; k < 10; k++) { const p = (t * 1.6 + k / 10) % 1; G.ellipse(ctx, Math.sin(k * 2.3) * 40 * p, 80 + p * 260 * o.vomita, 16 * (1 - p * 0.5), 12, { fill: '#B8D040', lw: 3, seed: seed + 60 + k }); }
    ctx.restore();
  }
  function sanguche(ctx, x, y, s, t, seed, derr = 0) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s * (1 - derr * 0.4));
    G.rrect(ctx, -220, 30, 440, 60, 30, { fill: '#E8B060', lw: 6, seed });
    G.poly(ctx, [[-230, 20], [-150, 0 + Math.sin(t * 3) * 6], [0, 20], [150, 0], [230, 20], [210, 40], [-210, 40]], { fill: '#6AC04A', lw: 5, seed: seed + 1 });
    G.rrect(ctx, -210, -20, 420, 40, 10, { fill: '#E8606A', lw: 5, seed: seed + 2 });
    G.rrect(ctx, -220, -100, 440, 90, 50, { fill: '#F0C070', lw: 6, seed: seed + 3 });
    if (derr > 0) { ctx.globalAlpha = 0.7 * derr; G.ellipse(ctx, 0, -40, 200 * derr + 20, 50 * derr + 10, { fill: '#B8D040', lw: 4, seed: seed + 4 }); }
    ctx.restore();
  }
  const confeti = (ctx, t, t0) => { if (t < t0) return; for (let i = 0; i < 40; i++) { const d = t - t0, x = (i * 97) % 1080 + Math.sin(t * 2 + i) * 30, y = 520 + ((d * (220 + (i % 5) * 60) + i * 37) % 900);
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 4 + i); ctx.fillStyle = ['#FFD22E', '#FF5FA8', '#19B8B2', '#ff5a3a'][i % 4]; ctx.fillRect(-10, -5, 20, 10); ctx.restore(); } };
  function cocina(ctx, t) { C.bg(ctx, '#F4E8D0', '#D8C0A0'); G.rrect(ctx, -40, 1180, 1160, 400, 0, { fill: '#B07A4A', lw: 6, seed: 900 });
    for (let i = 0; i < 6; i++) G.rrect(ctx, i * 190 - 20, 560, 150, 150, 10, { fill: 'rgba(255,255,255,0.35)', lw: 3, seed: 905 + i }); }
  function mano(ctx, x, y, s, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 110, 130, { fill: '#E9B48A', lw: 6, seed });
    for (let i = 0; i < 4; i++) G.rrect(ctx, -90 + i * 50, -210, 40, 110, 20, { fill: '#E9B48A', lw: 5, seed: seed + 1 + i });
    G.rrect(ctx, 80, -60, 110, 40, 20, { fill: '#E9B48A', lw: 5, seed: seed + 6 }); ctx.restore(); }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.vomita]);
      cocina(ctx, t);
      sanguche(ctx, CX, 1150, 1.1, t, 20);
      mosca(ctx, CX + Math.sin(t * 1.5) * 40, 820, 1.0, t, 30, { vomita: t > ev.vomita - 0.1 ? 1 : 0 });
      C.cartel(ctx, t, ev.masticar, 'NO PUEDE MASTICAR', CX, 640, { col: '#3A4A3A', size: 50 });
      C.pill(ctx, t, ev.vomita, 'te vomita la comida', CX, 1250, '#B8D040');
      return ['La mosca', 'te *vomita* la comida'];
    },
    function sopa(ctx, t) {
      punch(ctx, t, [ev.derrite, ev.sopa]);
      cocina(ctx, t);
      const dr = out(t, ev.derrite - 0.2, 1.2);
      sanguche(ctx, CX, 1150, 1.1, t, 120, dr);
      mosca(ctx, CX, 860 - Math.sin(t * 2) * 20, 0.9, t, 130, { vomita: t > ev.escupe && t < ev.sopa ? 0.8 : 0 });
      if (t > ev.sopa) { const k = pop(t, ev.sopa, 0.4); ctx.save(); ctx.translate(840, 760); ctx.scale(k, k); G.rrect(ctx, -60, -10, 120, 70, 30, { fill: '#F4F7FB', lw: 6, seed: 140 });
        for (let i = 0; i < 3; i++) { const p = (t * 0.8 + i / 3) % 1; G.line(ctx, [[-30 + i * 30, -20 - p * 80], [-20 + i * 30, -40 - p * 80], [-30 + i * 30, -60 - p * 80]], { color: '#fff', lw: 6, seed: 141 + i }); } ctx.restore(); }
      C.pill(ctx, t, ev.derrite, 'te derrite el sánguche', CX, 640, '#B8D040');
      C.pill(ctx, t, ev.sopa, 'y se lo chupa como sopa', CX, 1250, '#FFD22E');
      return ['Lo derrite y', 'se lo toma de *sopa*'];
    },
    function patas(ctx, t) {
      punch(ctx, t, [ev.patas, ev.pies]);
      C.bg(ctx, '#3A2A1A', '#120A06');
      // parrilla con asado
      for (let i = 0; i < 8; i++) G.line(ctx, [[120 + i * 120, 1120], [120 + i * 120, 1300]], { color: '#555', lw: 8, seed: 200 + i });
      G.rrect(ctx, 100, 1150, 880, 40, 10, { fill: '#444', lw: 5, seed: 210 });
      G.rrect(ctx, 280, 1060, 520, 110, 40, { fill: '#A8402A', lw: 6, seed: 211 });
      for (let i = 0; i < 6; i++) { const p = (t * 0.7 + i / 6) % 1; G.ellipse(ctx, 300 + i * 90, 1050 - p * 200, 20 + p * 30, 14 + p * 20, { fill: 'rgba(200,200,200,0.25)', lw: 0, seed: 220 + i }); }
      const tap = Math.abs(Math.sin(t * 7)) * 20;
      mosca(ctx, CX, 860 + tap * 0.5, 1.0, t, 230, { quieta: t > ev.asado });
      if (t > ev.patas) for (const d of [-1, 1]) { const k = pop(t, ev.patas, 0.4); ctx.save(); ctx.translate(CX + d * 170, 1030); ctx.scale(k, k); G.ellipse(ctx, 0, 0, 40, 40, { fill: 'rgba(255,210,46,0.4)', lw: 5, seed: 240 + d }); ctx.restore(); }
      C.globo(ctx, t, ev.pies, 'mmm... rico', 760, 660, { size: 46 });
      C.pill(ctx, t, ev.gusto, 'el gusto lo siente con las patas', CX, 1250, '#FFD22E');
      return ['Prueba la comida', 'con los *pies*'];
    },
    function frota(ctx, t) {
      punch(ctx, t, [ev.limpiando]);
      C.bg(ctx, '#5A2A6A', '#1A0A24');
      rays(ctx, t, '#fff', 0.08);
      mosca(ctx, CX, 960, 1.4, t, 300, { frota: true, quieta: true });
      if (t > ev.tramando - 0.1 && t < ev.limpiando) C.globo(ctx, t, ev.tramando - 0.1, 'je je je', 760, 640, { size: 46, col: '#FF5FA8', color: '#fff' });
      if (t > ev.limpiando) for (let i = 0; i < 8; i++) { const p = ((t - ev.limpiando) * 1.2 + i / 8) % 1; G.ellipse(ctx, CX + Math.cos(i) * 60 + Math.sin(i * 3) * 80 * p, 1150 + p * 160, 8, 8, { fill: '#7A5A3A', lw: 2, seed: 310 + i, alpha: 1 - p }); }
      C.cartel(ctx, t, ev.limpiando, 'SE LIMPIA LA MUGRE', CX, 660, { col: '#3A8A5A', size: 50 });
      C.pill(ctx, t, ev.frota, 'no está tramando nada', CX, 1250, '#FF5FA8');
      return ['Se frota las patas', 'para *limpiarse*'];
    },
    function lenta(ctx, t) {
      punch(ctx, t, [ev.lenta]);
      C.bg(ctx, '#1A3A5A', '#06121E');
      const slow = t > ev.lenta;
      const mt = slow ? 0.15 : 1;
      const ph = ((t - ev.matar) * mt * 1.2) % 1;
      const my = lerp(560, 1080, Math.max(0, ph));
      mano(ctx, CX - 40, my, 1.1, 400);
      mosca(ctx, CX + (slow ? 260 * out(t, ev.manotazo, 0.6) : 0), 1120, 0.8, t, 410, {});
      if (slow) { ctx.save(); ctx.globalAlpha = 0.3; for (let i = 1; i < 4; i++) mano(ctx, CX - 40, my - i * 40, 1.1, 400); ctx.restore(); C.text(ctx, 'CÁMARA LENTA', CX, 680, { size: 70, color: '#FFD22E', stroke: '#0b1030', strokeW: 10 }); }
      C.pill(ctx, t, ev.manotazo, 'tu manotazo es una tortuga', CX, 1250, '#FFD22E');
      return ['Ve todo', 'en *cámara lenta*'];
    },
    function huevos(ctx, t) {
      punch(ctx, t, [ev.quinientos]);
      C.bg(ctx, '#4A6A2A', '#1A2A0A');
      mosca(ctx, 240, 780, 0.6, t, 500, {});
      const n = Math.floor(clamp((t - ev.quinientos + 0.2) / 1.8) * 120);
      for (let i = 0; i < n; i++) { const c = i % 15, r = Math.floor(i / 15); G.ellipse(ctx, 130 + c * 60 + (r % 2) * 30, 1290 - r * 34 + Math.sin(t * 3 + i) * 2, 22, 14, { fill: '#F4F0E0', lw: 3, seed: 510 + (i % 30) }); }
      C.count(ctx, t, ev.quinientos - 0.1, 500, 680, 780, { size: 130, suf: '', dur: 1.2 });
      C.pill(ctx, t, ev.quinientos, 'huevos en su vida', 680, 900, '#FFD22E');
      return ['Una sola hembra', 'pone *500 huevos*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.vomito, ev.provecho]);
      cocina(ctx, t);
      sanguche(ctx, CX, 1150, 1.1, t, 600, t > ev.vomito ? 0.4 : 0);
      mosca(ctx, CX + 60, 980, 0.6, t, 610, { quieta: true, frota: true });
      C.person(ctx, 180, 1240, 0.85, { pose: 'stand', style: { shirt: '#3E6FB0' } });
      C.globo(ctx, t, ev.comida, 'ñam...', 220, 700, { size: 46, cola: 1 });
      const sal = t > ev.saludo - 0.1;
      if (!sal) C.cartel(ctx, t, ev.provecho, 'BUEN PROVECHO', 680, 720, { col: '#B8D040', color: '#0b1030', size: 58 });
      else { confeti(ctx, t, ev.saludo); C.cartel(ctx, t, ev.saludo - 0.1, 'SALUDO A BENI.CAB', CX, 700, { col: '#FF5FA8', size: 56 });
        const k = pop(t, ev.regalos, 0.4); ctx.save(); ctx.translate(860, 900 + Math.sin(t * 4) * 10); ctx.scale(k, k); ctx.rotate(Math.sin(t * 3) * 0.1);
        G.rrect(ctx, -70, -60, 140, 120, 10, { fill: '#19B8B2', lw: 6, seed: 640 }); G.rrect(ctx, -12, -60, 24, 120, 0, { fill: '#FFD22E', lw: 3, seed: 641 });
        G.ellipse(ctx, -24, -74, 26, 16, { fill: '#FFD22E', lw: 4, seed: 642 }); G.ellipse(ctx, 24, -74, 26, 16, { fill: '#FFD22E', lw: 4, seed: 643 }); ctx.restore(); }
      C.pill(ctx, t, sal ? ev.regalos : ev.vomito, sal ? 'gracias por los regalos' : 'ya le vomitó encima', CX, 1250, sal ? '#FF5FA8' : '#B8D040');
      return sal ? ['Saludo especial', 'a *beni.cab*'] : ['Si se te paró ahí', '*ya le vomitó*'];
    },
  ]);
})();
