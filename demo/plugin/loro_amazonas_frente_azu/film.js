// Loro amazonas frente azul (pedido de Frost). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    frost: cue(0, 'frost'), azul: cue(0, 'azul'), hablador: cue(0, 'hablador'), serio: cue(0, 'serio'),
    imita: cue(1, 'imita'), timbres: cue(1, 'timbres'), silbidos: cue(1, 'silbidos'), repite: cue(1, 'repite'), putea: cue(1, 'putea'), goma: cue(1, 'goma'),
    gramos: cue(2, 'gramos'), sesenta: cue(2, 'sesenta'), ochenta: cue(2, 'ochenta'), nacer: cue(2, 'nacer'), casarte: cue(2, 'casarte'), pelado: cue(2, 'pelado'),
    millones: cue(3, 'millones'), mascota: cue(3, 'mascota'), chaco: cue(3, 'chaco'), pichones: cue(3, 'pichones'), forro: cue(3, 'forro'),
    jaulas: cue(4, 'jaulas'), bandadas: cue(4, 'bandadas'), buenos: cue(4, 'buenos'), arboles: cue(4, 'árboles'), social: cue(4, 'social'),
    pedidazo: cue(5, 'pedidazo'), sorete: cue(5, 'sorete'), grita: cue(5, 'grita'),
  };
  const GR = '#3FAE4A', GD = '#1E6A28';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function jungle(ctx, t, top = '#2E7A5A', bot = '#0A2A1E') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 7; i++) { const x = (i * 173) % 1080, sw = Math.sin(t * 1.2 + i) * 14; ctx.save(); ctx.globalAlpha = 0.25;
      G.poly(ctx, [[x, 520], [x + 120 + sw, 700], [x + 30, 760]], { fill: '#5FC07A', lw: 0, seed: 50 + i }); ctx.restore(); }
  }
  function branch(ctx, y, seed = 1) { G.limb(ctx, [[-40, y + 30], [400, y], [1120, y + 20]], { color: '#7A4A2A', lw: 44, outline: '#3A2010', seed }); }
  // loro mirando a la derecha, parado; (x,y) = patas. o: { talk 0..1, dir, flap }
  function parrot(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const bob = Math.sin(t * 3 + (o.ph || 0)) * 6, tilt = Math.sin(t * 1.7 + (o.ph || 0)) * 0.08;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.dir || 1), s); ctx.rotate(tilt);
    G.poly(ctx, [[-40, -60], [-110, 120], [-60, 130], [-10, -40]], { fill: '#2F8A3A', lw: 5, seed: 300 }); // cola
    G.ellipse(ctx, 0, -130 + bob, 85, 120, { fill: GR, lw: 6, seed: 301 });
    const fl = o.flap ? Math.sin(t * 14) * 0.5 : Math.sin(t * 2) * 0.05;
    ctx.save(); ctx.translate(-20, -170 + bob); ctx.rotate(0.2 - fl);
    G.ellipse(ctx, -10, 60, 50, 100, { fill: GD, lw: 5, seed: 302 }); G.ellipse(ctx, -4, 0, 30, 24, { fill: '#E8343A', lw: 4, seed: 303 }); ctx.restore();
    // cabeza
    const hy = -270 + bob;
    G.ellipse(ctx, 30, hy, 70, 66, { fill: GR, lw: 6, seed: 304 });
    G.ellipse(ctx, 40, hy + 18, 50, 40, { fill: '#F2D23A', lw: 0, seed: 305, alpha: 0.95 }); // cara amarilla
    G.ellipse(ctx, 50, hy - 50, 40, 22, { fill: '#3EC8E8', lw: 4, seed: 306 }); // frente azul
    G.ellipse(ctx, 56, hy - 8, 14, 15, { fill: '#fff', lw: 3, seed: 307 }); G.ellipse(ctx, 60, hy - 6, 7, 8, { fill: '#111', lw: 0, seed: 308 });
    const m = clamp(o.talk || 0);
    G.poly(ctx, [[86, hy - 20], [130, hy - 4], [118, hy + 30], [92, hy + 10]], { fill: '#3A3A44', lw: 5, seed: 309 });
    G.poly(ctx, [[88, hy + 14 + 20 * m], [116, hy + 34 + 20 * m], [94, hy + 40 + 20 * m]], { fill: '#2A2A30', lw: 4, seed: 310 });
    // patas
    G.line(ctx, [[-20, -14], [-26, 0]], { color: '#5A5A60', lw: 9, seed: 311 }); G.line(ctx, [[24, -14], [30, 0]], { color: '#5A5A60', lw: 9, seed: 312 });
    ctx.restore();
  }
  function bubble(ctx, t, t0, txt, x, y, col = '#fff', size = 60) {
    if (t < t0) return; const s = pop(t, t0, 0.35); ctx.save(); ctx.translate(x, y + Math.sin(t * 4) * 6); ctx.scale(s, s);
    G.rrect(ctx, -150, -60, 300, 120, 50, { fill: col, lw: 6, seed: 320 }); G.poly(ctx, [[-90, 50], [-140, 110], [-40, 56]], { fill: col, lw: 5, seed: 321 });
    C.text(ctx, txt, 0, 22, { size, color: '#0b1030' }); ctx.restore();
  }
  const talkAt = (t) => Math.abs(Math.sin(t * 9));

  C.film([
    function hook(ctx, t, a) {
      jungle(ctx, t); branch(ctx, 1150, 2);
      parrot(ctx, lerp(-200, CX - 60, out(t, a, 0.8)), 1140, 1.35, t, { talk: talkAt(t), flap: t < a + 0.8 });
      C.pill(ctx, t, ev.frost, 'pedido de frost', CX, 640, '#3EC8E8');
      if (t > ev.azul - 0.1) { ctx.save(); ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 6); G.line(ctx, [[CX + 150, 690], [CX + 60, 770]], { color: '#3EC8E8', lw: 10, seed: 330 }); ctx.restore(); }
      if (t > ev.hablador - 0.1 && t < ev.serio) BIG(ctx, t, ev.hablador, 'LORO HABLADOR', CX, 760, '#fff', 90);
      if (t > ev.serio - 0.1) BIG(ctx, t, ev.serio, 'EN SERIO', CX, 760, '#FFD22E', 110);
      return ['Escuchame, cabeza de termo:', 'el loro de *frente azul*'];
    },
    function habla(ctx, t, a) {
      jungle(ctx, t, '#3A6A8A', '#0E2234'); branch(ctx, 1200, 3);
      parrot(ctx, 330, 1190, 1.2, t, { talk: talkAt(t) });
      bubble(ctx, t, ev.imita, '¡HOLA!', 740, 700);
      if (t > ev.timbres - 0.1) bubble(ctx, t, ev.timbres, '¡RING!', 790, 880, '#FFE04A');
      if (t > ev.silbidos - 0.1) bubble(ctx, t, ev.silbidos, 'FIU FIU', 740, 1060, '#BFF0FF', 54);
      if (t > ev.putea - 0.1) { ctx.save(); ctx.translate(Math.sin(t * 40) * 6, 0); bubble(ctx, t, ev.putea, '#@%&!', 760, 700, '#FF8A8A', 70); ctx.restore(); }
      C.pill(ctx, t, ev.repite, 'repite todo', 330, 640, '#FFD22E');
      return ['Imita voces,', '*timbres y silbidos*'];
    },
    function vive(ctx, t, a) {
      jungle(ctx, t, '#5A3A7A', '#1A0E30'); branch(ctx, 1220, 4);
      parrot(ctx, 220, 1210, 0.9, t, { talk: talkAt(t) * 0.5 });
      C.pill(ctx, t, ev.gramos, 'unos 400 gramos', 240, 1255, '#3EC8E8');
      if (t < ev.ochenta) C.count(ctx, t, ev.sesenta - 0.2, 60, 700, 720, { suf: ' AÑOS', size: 100 });
      else C.count(ctx, t, ev.ochenta - 0.2, 80, 700, 720, { suf: ' AÑOS', size: 110, color: '#FF8A8A' });
      // vos envejeciendo
      const heads = [[ev.nacer, 520, 'bebe'], [ev.casarte, 720, 'novio'], [ev.pelado, 920, 'viejo']];
      for (const [t0, hx, k] of heads) { if (t < t0 - 0.2) continue; const s = pop(t, t0 - 0.2, 0.4), y = 1000 + Math.sin(t * 3 + hx) * 6;
        ctx.save(); ctx.translate(hx, y); ctx.scale(s, s);
        G.ellipse(ctx, 0, 0, 70, 78, { fill: '#F2C6A4', lw: 6, seed: 340 + hx });
        G.ellipse(ctx, -22, -6, 7, 8, { fill: '#111', lw: 0, seed: 341 + hx }); G.ellipse(ctx, 22, -6, 7, 8, { fill: '#111', lw: 0, seed: 342 + hx });
        if (k === 'bebe') G.ellipse(ctx, 0, 34, 18, 14, { fill: '#FF9AC0', lw: 4, seed: 343 });
        if (k === 'novio') { G.poly(ctx, [[-90, -40], [0, -110], [90, -40]], { fill: '#5A3A20', lw: 5, seed: 344 }); G.poly(ctx, [[-30, 90], [0, 104], [30, 90], [30, 118], [0, 104], [-30, 118]], { fill: '#111', lw: 3, seed: 345 }); }
        if (k === 'viejo') { G.ellipse(ctx, -20, -50, 22, 10, { fill: '#fff', lw: 0, seed: 346, alpha: 0.8 }); G.line(ctx, [[-30, 30], [0, 22], [30, 30]], { color: '#ddd', lw: 10, seed: 347 }); }
        ctx.restore(); }
      if (t > ev.pelado - 0.1) C.pill(ctx, t, ev.pelado, 'y el loro sigue', 720, 1200, '#FFD22E');
      return ['Vive 60 años', 'y puede llegar a *80*'];
    },
    function trafico(ctx, t, a) {
      const nido = t > ev.chaco - 0.2;
      if (!nido) {
        C.bg(ctx, '#6A2A2A', '#1A0808');
        // jaula
        const sh = Math.sin(t * 20) * 4;
        ctx.save(); ctx.translate(CX + sh, 1000);
        parrot(ctx, 0, 180, 0.9, t, { talk: 0 });
        for (let i = 0; i < 9; i++) G.line(ctx, [[-220 + i * 55, -260], [-220 + i * 55, 200]], { color: '#C8C8D0', lw: 7, seed: 350 + i });
        G.ellipse(ctx, 0, -260, 230, 50, { fill: 'rgba(0,0,0,0)', lw: 7, seed: 360 }); G.line(ctx, [[-230, 200], [230, 200]], { color: '#C8C8D0', lw: 10, seed: 361 });
        ctx.restore();
        BIG(ctx, t, ev.millones - 0.1, 'MILLONES', CX, 690, '#FFD22E', 120);
        if (t > ev.mascota - 0.1) { C.pill(ctx, t, ev.mascota, 'vendidos de mascota', CX, 780, '#FF8A8A'); for (let i = 0; i < 6; i++) { const p = ((t - ev.mascota) * 0.6 + i / 6) % 1; C.text(ctx, '$', 120 + i * 170, 1300 - p * 600, { size: 70, color: '#7AE07A', alpha: 1 - p, stroke: '#0b1030', strokeW: 8 }); } }
        return ['Se llevaron', '*millones* de loros'];
      }
      jungle(ctx, t, '#8A6A3A', '#2A1A0A');
      G.rrect(ctx, 380, 560, 320, 900, 60, { fill: '#7A4A2A', lw: 7, seed: 370 });
      G.ellipse(ctx, 540, 900, 90, 110, { fill: '#2A1408', lw: 6, seed: 371 });
      const steal = t > ev.pichones ? out(t, ev.pichones, 1.2) : 0;
      for (let i = 0; i < 2; i++) { const px = 510 + i * 60 + steal * 400, py = 920 - steal * 120 + Math.sin(t * 8 + i) * 6;
        G.ellipse(ctx, px, py, 34, 30, { fill: '#9AD87A', lw: 4, seed: 372 + i }); G.ellipse(ctx, px + 10, py - 8, 5, 5, { fill: '#111', lw: 0, seed: 374 + i }); }
      if (t > ev.pichones - 0.2) { const hx = lerp(1200, 600, out(t, ev.pichones - 0.4, 0.4)) + steal * 400; G.limb(ctx, [[1300, 1000], [hx + 60, 930]], { color: '#F2C6A4', lw: 70, outline: '#7a4a2a', seed: 376 }); }
      C.pill(ctx, t, ev.chaco, 'el chaco', CX, 640, '#FFD22E');
      if (t > ev.forro - 0.1) BIG(ctx, t, ev.forro, 'NO TE HIZO NADA', CX, 1240, '#FF8A8A', 80);
      return ['Les roban', 'los *pichones*'];
    },
    function ciudad(ctx, t, a) {
      C.bg(ctx, '#1A2A5A', '#4A3A7A');
      for (let i = 0; i < 9; i++) { const h = 260 + (i * 137) % 300; G.rrect(ctx, i * 125 - 20, 1240 - h, 115, h + 300, 8, { fill: '#2A2A4A', lw: 5, seed: 380 + i });
        for (let w = 0; w < 4; w++) if ((i + w + Math.floor(t * 2)) % 3) G.rrect(ctx, i * 125 + 10 + (w % 2) * 45, 1270 - h + Math.floor(w / 2) * 70, 26, 34, 4, { fill: '#FFE08A', lw: 0, seed: 390 + i * 4 + w }); }
      // árbol con bandada
      G.rrect(ctx, 500, 1000, 80, 400, 30, { fill: '#5A3A20', lw: 6, seed: 400 });
      G.ellipse(ctx, 540, 900, 340, 220, { fill: '#2E7A3A', lw: 7, seed: 401 });
      const n = t > ev.bandadas ? Math.min(7, 1 + Math.floor((t - ev.bandadas) * 5)) : 1;
      const spots = [[420, 880], [560, 820], [680, 900], [480, 980], [620, 1000], [330, 960], [760, 980]];
      for (let i = 0; i < n; i++) parrot(ctx, spots[i][0], spots[i][1], 0.38, t, { ph: i, dir: i % 2 ? -1 : 1, talk: talkAt(t + i) * 0.4 });
      // uno que se escapa volando
      if (t < ev.bandadas) { const p = out(t, a, 1.2); parrot(ctx, lerp(1100, 700, p), lerp(560, 840, p), 0.4, t, { flap: true, dir: -1 }); }
      C.pill(ctx, t, ev.buenos, 'buenos aires', CX, 640, '#FFD22E');
      if (t > ev.social - 0.1) BIG(ctx, t, ev.social, 'MÁS AMIGOS QUE VOS', CX, 1250, '#fff', 70);
      return ['Bandadas libres', 'en *Buenos Aires*'];
    },
    function cierre(ctx, t, a) {
      jungle(ctx, t); branch(ctx, 1150, 5);
      const yell = t > ev.sorete - 0.1;
      ctx.save(); if (yell) ctx.translate(Math.sin(t * 30) * 5, 0);
      parrot(ctx, CX - 120, 1140, 1.3 * pop(t, a, 0.5), t, { talk: yell ? 1 : talkAt(t) * 0.5, flap: yell });
      ctx.restore();
      C.pill(ctx, t, ev.pedidazo, 'pedidazo, frost', CX, 640, '#3EC8E8');
      if (yell) bubble(ctx, t, ev.sorete, '¡S*RETE!', 780, 790, '#FFE04A', 64);
      return [yell ? 'Aprendió a decir' : 'Frost,', yell ? 'una *puteada*' : '*pedidazo*'];
    },
  ]);
})();
