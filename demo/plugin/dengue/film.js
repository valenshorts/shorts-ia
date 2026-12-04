// Dengue (pedido de Juan Cruz). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    mosquito: cue(0, 'mosquito'), mina: cue(0, 'mina'),
    hembra: cue(1, 'hembra'), sangre: cue(1, 'sangre'), huevos: cue(1, 'huevos'), delivery: cue(1, 'delivery'),
    dia: cue(2, 'día'), espiral: cue(2, 'espiral'), tarde: cue(2, 'tarde'),
    anio: cue(3, 'año'), balde: cue(3, 'balde'), lluvia: cue(3, 'lluvia'), patio: cue(3, 'patio'),
    casos: cue(4, 'casos'), record: cue(4, 'récord'), quebranta: cue(4, 'quebrantahuesos'),
    pidio: cue(5, 'pidió'), juan: cue(5, 'juan'), salame: cue(5, 'salame'),
  };
  // Aedes aegypti: negro con rayas blancas en el cuerpo y las patas. o.mina = moño rosa y pestañas.
  function aedes(ctx, x, y, s, t, seed, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s); ctx.rotate(Math.sin(t * 8 + seed) * 0.12);
    const w = Math.sin(t * 60 + seed) * 0.5;
    for (let k = 0; k < 3; k++) {
      G.line(ctx, [[-10 + k * 16, 8], [-28 + k * 20, 42], [-38 + k * 22, 70]], { color: '#1a1414', lw: 4, seed: seed + 6 + k });
      for (let j = 0; j < 2; j++) G.ellipse(ctx, -24 + k * 20 - j * 6, 40 + j * 16, 4, 3, { fill: '#fff', lw: 0, seed: seed + 20 + k * 3 + j });
    }
    G.ellipse(ctx, -30, -30 - 10 * w, 42, 16, { fill: 'rgba(220,240,255,0.7)', lw: 3, seed: seed + 1 });
    G.ellipse(ctx, 18, -32 + 10 * w, 42, 16, { fill: 'rgba(220,240,255,0.7)', lw: 3, seed: seed + 2 });
    G.ellipse(ctx, 0, 0, 48, 15, { fill: '#221a1a', lw: 4, seed: seed + 3 });
    for (let k = 0; k < 4; k++) G.line(ctx, [[-36 + k * 16, -10], [-34 + k * 16, 10]], { color: '#f4f4f4', lw: 4, seed: seed + 30 + k });
    G.ellipse(ctx, 52, -4, 17, 15, { fill: '#221a1a', lw: 3, seed: seed + 4 });
    G.ellipse(ctx, 57, -8, 6, 6, { fill: '#fff', lw: 0, seed: seed + 40 }); G.ellipse(ctx, 58, -8, 3, 3, { fill: '#111', lw: 0, seed: seed + 41 });
    G.line(ctx, [[66, -2], [108, 8]], { color: '#1a1414', lw: 4, seed: seed + 5 });
    if (o.mina) {
      const k = o.mina;
      ctx.save(); ctx.translate(46, -22); ctx.scale(k, k);
      G.poly(ctx, [[0, 0], [-22, -14], [-22, 14]], { fill: '#FF5FA8', lw: 3, seed: seed + 50 });
      G.poly(ctx, [[0, 0], [22, -14], [22, 14]], { fill: '#FF5FA8', lw: 3, seed: seed + 51 });
      G.ellipse(ctx, 0, 0, 7, 7, { fill: '#ff2f88', lw: 3, seed: seed + 52 });
      ctx.restore();
      for (let k2 = 0; k2 < 3; k2++) G.line(ctx, [[54 + k2 * 4, -14], [52 + k2 * 6, -22]], { color: '#111', lw: 2, seed: seed + 55 + k2, alpha: k });
    }
    ctx.restore();
  }
  const egg = (ctx, x, y, s, seed) => G.ellipse(ctx, x, y, 9 * s, 14 * s, { fill: '#2a2424', lw: 2, seed });
  const drop = (ctx, x, y, s, seed, fill = '#D8303A') => G.poly(ctx, [[x, y - 30 * s], [x + 18 * s, y], [x, y + 16 * s], [x - 18 * s, y]], { fill, lw: 3, seed });
  function bone(ctx, x, y, s, rot, seed) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.rrect(ctx, -60, -12, 120, 24, 12, { fill: '#F4EDE0', lw: 5, seed });
    for (const [bx, by] of [[-62, -12], [-62, 12], [62, -12], [62, 12]]) G.ellipse(ctx, bx, by, 17, 17, { fill: '#F4EDE0', lw: 5, seed: seed + bx + by });
    ctx.restore();
  }
  // golpe de cámara en cada palabra fuerte
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.09 * e; sh += 14 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  const rays = (ctx, t, color, alpha = 0.12, cy = 960) => G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 });
  // mosquito que cruza la pantalla zumbando
  const cruza = (ctx, t, t0, y, seed, dir = 1) => { const p = (t - t0) / 1.1; if (p < 0 || p > 1) return;
    aedes(ctx, dir > 0 ? lerp(-150, 1230, p) : lerp(1230, -150, p), y + Math.sin(p * 18) * 40, 0.8, t, seed, { flip: dir < 0 }); };
  // líneas de "crack"
  const crack = (ctx, x, y, k, seed) => { if (k <= 0) return; for (let i = 0; i < 5; i++) { const a = i * 1.25 + 0.3;
    G.line(ctx, [[x + Math.cos(a) * 30, y + Math.sin(a) * 30], [x + Math.cos(a) * (30 + 60 * k), y + Math.sin(a) * (30 + 60 * k)]], { color: '#FFD22E', lw: 6, seed: seed + i, alpha: k }); } };
  // confeti
  const confeti = (ctx, t, t0) => { if (t < t0) return; for (let i = 0; i < 40; i++) { const d = t - t0, x = (i * 97) % 1080 + Math.sin(t * 2 + i) * 30, y = 520 + ((d * (220 + (i % 5) * 60) + i * 37) % 900);
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 4 + i); ctx.fillStyle = ['#FFD22E', '#FF5FA8', '#19B8B2', '#ff5a3a'][i % 4]; ctx.fillRect(-10, -5, 20, 10); ctx.restore(); } };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.mosquito, ev.mina]);
      C.bg(ctx, '#3A0E2A', '#120618');
      rays(ctx, t, '#FF5FA8', 0.06 + 0.1 * fade(t, ev.mina));
      C.glow(ctx, CX, 950, 520, '255,95,168', 0.25 + 0.15 * fade(t, ev.mina));
      const k = out(t, ev.mosquito - 0.3, 0.7);
      for (let i = 0; i < 5; i++) { const a = i * 1.26 + t * 0.9; aedes(ctx, CX + Math.cos(a) * 380, 960 + Math.sin(a) * 260, 0.55, t, 100 + i * 9, { flip: Math.cos(a) < 0 }); }
      const s = 2.4 * k + 0.08 * Math.sin(t * 3);
      aedes(ctx, CX - 40 + Math.sin(t * 2) * 30, 950 + Math.cos(t * 2.6) * 25, s, t, 7, { mina: pop(t, ev.mina - 0.1, 0.4) });
      for (let i = 0; i < 6; i++) { const d = t - ev.mina - i * 0.12; if (d > 0 && d < 1.6) G.heart(ctx, CX + Math.cos(i * 1.1) * (120 + d * 220), 900 - d * 220 + Math.sin(i) * 60, 1.4 * (1 - d / 1.6) + 0.3, { fill: '#FF5FA8', lw: 3, seed: 60 + i }); }
      cruza(ctx, t, ev.mosquito - 0.6, 700, 70, 1);
      C.pill(ctx, t, ev.mina, 'es hembra', CX, 1230, '#FF5FA8');
      return ['Escuchame, forro:', 'te lo pega *una mina*'];
    },
    function dato1(ctx, t) {
      punch(ctx, t, [ev.hembra, ev.sangre, ev.delivery]);
      C.bg(ctx, '#3A0A12', '#1A0408');
      rays(ctx, t, '#D8303A', 0.08);
      // brazo
      G.limb(ctx, [[-60, 1150], [600, 1080], [1140, 1040]], { color: '#E9B48A', lw: 170, outline: '#7a4a30' });
      const bite = out(t, ev.sangre - 0.3, 0.5);
      const bx = 560, by = 980 - 60 * (1 - bite) + Math.sin(t * 5) * 6;
      aedes(ctx, bx - 70, by - 40, 1.6, t, 11, { mina: 1, flip: false });
      // la panza se llena de sangre
      const fill = clamp((t - ev.sangre) / 1.6);
      if (fill > 0) G.ellipse(ctx, bx - 70, by - 40, 60 * fill + 6, 22 * fill + 4, { fill: '#D8303A', lw: 3, seed: 12, alpha: 0.85 });
      for (let i = 0; i < 3; i++) { const p = ((t * 0.8 + i / 3) % 1); drop(ctx, 300 + i * 30, 900 - p * 200, 0.6, 13 + i, '#D8303A'); }
      // huevos
      for (let i = 0; i < 12; i++) { const p = pop(t, ev.huevos + i * 0.06, 0.3); if (p > 0) egg(ctx, 700 + (i % 6) * 48, 700 + Math.floor(i / 6) * 50 + Math.sin(t * 3 + i) * 4, p, 20 + i); }
      C.pill(ctx, t, ev.hembra, 'solo la hembra', 280, 640, '#FF5FA8');
      C.pill(ctx, t, ev.huevos, 'huevos', 820, 860, '#FFD22E');
      const dv = pop(t, ev.delivery - 0.1, 0.4);
      if (dv > 0) { ctx.save(); ctx.translate(260, 1000 + Math.sin(t * 6) * 8); ctx.rotate(-0.15 + Math.sin(t * 5) * 0.08); ctx.scale(dv, dv);
        G.rrect(ctx, -80, -70, 160, 140, 18, { fill: '#ff5a3a', lw: 6, seed: 25 }); C.text(ctx, 'DELIVERY', 0, 12, { size: 30, color: '#fff', shadow: false }); ctx.restore(); }
      C.pill(ctx, t, ev.delivery, 'vos = delivery', CX, 1250, '#D8303A');
      return ['Solo pica la hembra', 'quiere tu *sangre*'];
    },
    function dato2(ctx, t) {
      const d = out(t, ev.tarde - 0.2, 0.6);
      punch(ctx, t, [ev.dia, ev.espiral, ev.tarde]);
      C.bg(ctx, d > 0.5 ? '#FFB45A' : '#0A1240', d > 0.5 ? '#E2643A' : '#1A2A6A');
      // sol al principio, después noche, después tarde
      const sun = fade(t, ev.dia - 0.2) * (1 - fade(t, ev.espiral - 0.2)) + d;
      C.glow(ctx, 820, 700, 260, '255,210,80', 0.6 * sun);
      G.ellipse(ctx, 820, 700, 90 * clamp(sun), 90 * clamp(sun), { fill: '#FFD22E', lw: 5, seed: 30 });
      if (d < 0.5) { const m = fade(t, ev.espiral - 0.2); G.ellipse(ctx, 260, 690, 70 * m, 70 * m, { fill: '#EEF2F8', lw: 5, seed: 31 }); }
      // cama y persona durmiendo
      G.rrect(ctx, 140, 1140, 560, 90, 20, { fill: '#7A4A30', lw: 6, seed: 32 });
      G.rrect(ctx, 160, 1090, 520, 70, 20, { fill: '#F4F7FB', lw: 5, seed: 33 });
      const jump = Math.max(0, Math.sin(clamp((t - ev.tarde - 0.3) / 0.5) * Math.PI)) * 120;
      if (t > ev.tarde + 0.3) C.text(ctx, '!', 420, 860 - jump, { size: 120, color: '#FFD22E', stroke: '#0b1030', strokeW: 10 });
      C.person(ctx, 420, 1130 - jump, 0.7, { pose: 'floor', eyes: d > 0.5 ? 'wide' : 'sleep', mouth: d > 0.5 ? 'o' : 'sleep', style: { shirt: '#3E6FB0' } });
      // espiral humeando
      const sp = pop(t, ev.espiral - 0.2, 0.4);
      ctx.save(); ctx.translate(850, 1200); ctx.scale(sp, sp); ctx.rotate(t * 1.5);
      ctx.strokeStyle = '#3A6A3A'; ctx.lineWidth = 12; ctx.beginPath();
      for (let a = 0; a < 18; a += 0.2) { const r = 6 + a * 4; ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r * 0.5); } ctx.stroke(); ctx.restore();
      for (let i = 0; i < 4; i++) { const p = ((t * 0.6 + i / 4) % 1); G.ellipse(ctx, 850 + Math.sin(t * 2 + i) * 30, 1150 - p * 260, 20 + p * 30, 20 + p * 30, { fill: 'rgba(230,230,230,0.35)', lw: 2, seed: 34 + i, alpha: sp * (1 - p) }); }
      // el mosquito espera y ataca a la tarde
      const mx = lerp(900, 460, d), my = lerp(880, 1040, d) + Math.sin(t * 4) * 20;
      aedes(ctx, mx, my, 1.1, t, 40, { mina: 1, flip: true });
      cruza(ctx, t, ev.dia - 0.4, 620, 45, -1);
      C.pill(ctx, t, ev.dia, 'pica de día', 300, 880, '#FFD22E');
      C.pill(ctx, t, ev.tarde, 'a la tarde', 780, 920, '#ff5a3a');
      return ['El espiral de noche', 'pica de *día*'];
    },
    function dato3(ctx, t) {
      punch(ctx, t, [ev.balde, ev.lluvia, ev.patio]);
      C.bg(ctx, '#1E3A2A', '#0A1A12');
      // calendario que pasa los meses
      const m = Math.min(12, Math.floor(clamp((t - ev.anio + 0.2) / 1.4) * 12));
      G.rrect(ctx, 120, 600, 260, 240, 24, { fill: '#F4F7FB', lw: 6, seed: 50 });
      G.rrect(ctx, 120, 600, 260, 60, 20, { fill: '#D8303A', lw: 6, seed: 51 });
      C.text(ctx, t > ev.anio - 0.2 ? String(m) : '0', 250, 780, { size: 100, color: '#0b1030', shadow: false });
      C.text(ctx, 'MESES', 250, 645, { size: 30, color: '#fff', shadow: false });
      // balde
      const bk = pop(t, ev.balde - 0.2, 0.4);
      ctx.save(); ctx.translate(700, 1050); ctx.scale(bk, bk);
      G.poly(ctx, [[-170, -170], [170, -170], [130, 170], [-130, 170]], { fill: '#3E8FD8', lw: 7, seed: 52 });
      G.ellipse(ctx, 0, -170, 170, 34, { fill: '#2A6AA8', lw: 6, seed: 53 });
      for (let i = 0; i < 10; i++) egg(ctx, -120 + i * 26, -110 + Math.sin(i * 1.7) * 12, 0.8, 54 + i);
      // agua que sube con la lluvia
      const wl = out(t, ev.lluvia, 1.0);
      if (wl > 0) G.ellipse(ctx, 0, -100 + 40 * (1 - wl), 150 * wl, 26 * wl, { fill: 'rgba(120,200,255,0.8)', lw: 3, seed: 66 });
      ctx.restore();
      // lluvia
      const r = fade(t, ev.lluvia - 0.3);
      for (let i = 0; i < 18; i++) { const p = ((t * 1.4 + i * 0.137) % 1); drop(ctx, 420 + (i * 53) % 560, 560 + p * 400, 0.4, 70 + i, `rgba(140,200,255,${0.8 * r})`); }
      // nacen los mosquitos
      const zp = out(t, ev.patio - 0.1, 0.8);
      for (let i = 0; i < 4; i++) { const k = out(t, ev.lluvia + 0.6 + i * 0.25, 0.8); if (k > 0) aedes(ctx, lerp(700 + (i - 1.5) * 90, CX + (i - 1.5) * 260, zp) + Math.sin(t * 3 + i) * 30, lerp(860 - k * 260, 900, zp), 0.55 + 0.6 * zp, t, 80 + i * 7, { flip: i % 2 === 0 }); }
      C.pill(ctx, t, ev.anio, 'hasta un año secos', 270, 920, '#FFD22E');
      C.pill(ctx, t, ev.patio, 'criado en tu patio', CX, 1260, '#ff5a3a');
      return ['Huevos secos que', 'aguantan *un año*'];
    },
    function dato4(ctx, t) {
      punch(ctx, t, [ev.casos, ev.record, ev.quebranta, ev.quebranta + 0.35]);
      C.bg(ctx, '#3A1A0E', '#1A0A04');
      rays(ctx, t, '#ff5a3a', 0.08, 760);
      C.glow(ctx, CX, 760, 420, '255,90,60', 0.3 + 0.1 * Math.sin(t * 4));
      C.count(ctx, t, ev.casos - 0.3, 580000, CX, 760, { size: 150, dur: 1.2, pre: '+' });
      C.pill(ctx, t, ev.casos, 'casos en una temporada', CX, 850, '#ff5a3a');
      const rk = pop(t, ev.record - 0.1, 0.4);
      if (rk > 0) { ctx.save(); ctx.translate(820, 620); ctx.rotate(0.2); ctx.scale(rk, rk);
        G.rrect(ctx, -130, -40, 260, 80, 16, { fill: '#D8303A', lw: 6, seed: 90 }); C.text(ctx, 'RÉCORD', 0, 18, { size: 50, color: '#fff', shadow: false }); ctx.restore(); }
      // persona tirada con huesos que se parten
      C.person(ctx, CX - 120, 1300, 0.85, { pose: 'floor', eyes: 'worried', mouth: 'wavy', brows: 'worried', style: { shirt: '#FFD22E' } });
      const qb = out(t, ev.quebranta - 0.2, 0.5);
      for (let i = 0; i < 2; i++) { const sx = 780 + i * 150, j = Math.sin(t * 20 + i) * 3 * qb;
        bone(ctx, sx - 30 * qb + j, 1130 - i * 40, 0.8, -0.4 * qb, 91 + i * 10); bone(ctx, sx + 30 * qb + j, 1130 - i * 40, 0.8, 0.4 * qb, 95 + i * 10); crack(ctx, sx, 1130 - i * 40, qb * (1 - clamp((t - ev.quebranta - 0.6) / 0.8)), 97 + i * 10); }
      C.pill(ctx, t, ev.quebranta, 'quebrantahuesos', 820, 1230, '#FFD22E');
      return ['Argentina 2023-24', '*580 mil* casos'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.juan, ev.salame]);
      C.bg(ctx, '#1A4A3A', '#0A1A12');
      rays(ctx, t, '#FFD22E', 0.1 + 0.08 * fade(t, ev.salame));
      // cartel con el nombre
      const ck = pop(t, ev.juan - 0.15, 0.4);
      ctx.save(); ctx.translate(CX, 680); ctx.scale(ck, ck); ctx.rotate(Math.sin(t * 2.5) * 0.04);
      G.rrect(ctx, -320, -80, 640, 160, 28, { fill: '#F4F7FB', lw: 7, seed: 110 });
      C.text(ctx, 'JUAN CRUZ', 0, 26, { size: 76, color: '#0b1030', shadow: false });
      ctx.restore();
      // salame con birrete que salta
      const s = pop(t, ev.salame - 0.15, 0.45), hop = Math.abs(Math.sin(t * 5)) * 50;
      ctx.save(); ctx.translate(CX, 1150 - hop * s); ctx.rotate(Math.sin(t * 5) * 0.12); ctx.scale(1.3 * s, 1.3 * s * (1 - 0.06 * Math.cos(t * 10)));
      G.ellipse(ctx, 0, 0, 70, 160, { fill: '#B8404A', lw: 7, seed: 120 });
      for (let i = 0; i < 9; i++) G.ellipse(ctx, Math.sin(i * 2.3) * 36, -110 + i * 26, 10, 8, { fill: '#F4D8C8', lw: 0, seed: 121 + i });
      G.ellipse(ctx, -22, -60, 9, 11, { fill: '#111', lw: 0, seed: 131 }); G.ellipse(ctx, 22, -60, 9, 11, { fill: '#111', lw: 0, seed: 132 });
      G.line(ctx, [[-20, -24], [0, -14], [22, -26]], { lw: 5, seed: 133 });
      G.poly(ctx, [[-70, -170], [0, -200], [70, -170], [0, -140]], { fill: '#111', lw: 4, seed: 134 });
      ctx.restore();
      for (let i = 0; i < 3; i++) { const a = t * 1.8 + i * 2.1; aedes(ctx, CX + Math.cos(a) * 330, 1060 + Math.sin(a) * 160, 0.6, t, 150 + i * 9, { mina: 1, flip: Math.cos(a) > 0 }); }
      confeti(ctx, t, ev.salame);
      return ['Me lo pidió Juan Cruz', 'que es un *salame*'];
    },
  ]);
})();
