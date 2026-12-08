// Formato "consejo absurdo" (aprobado 08/12): tu almohada te cobra alquiler. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C, Ch = globalThis.Ch;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    almohada: cue(0, 'almohada'), alquiler: cue(0, 'alquiler'), dormir: cue(0, 'dormir'), drama: cue(0, 'drama'),
    mayoria: cue(1, 'mayoría'), piso1: cue(1, 'piso'), perro: cue(1, 'perro'), pelandrunes: cue(1, 'pelandrunes'),
    esto: cue(2, 'esto'), error: cue(2, 'error'),
    primero: cue(3, 'primero'), dinosaurio: cue(3, 'dinosaurio'), placard: cue(3, 'placard'), luz: cue(3, 'luz'),
    segundo: cue(4, 'segundo'), sapo: cue(4, 'sapo'), expensas: cue(4, 'expensas'),
    tercero: cue(5, 'tercero'), medias: cue(5, 'medias'), luna: cue(5, 'luna'), galera: cue(5, 'galera'),
    listo: cue(6, 'listo'), cama: cue(6, 'cama'), piso: cue(6, 'piso'), gil: cue(6, 'gil'),
  };
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.08 * e; sh += 12 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  const rays = (ctx, t, color, alpha = 0.1, cy = 960) => G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 });
  const cartel = (ctx, t, t0, txt, x, y, col = '#D8303A', w = 460, size = 52) => { if (t < t0) return; const k = pop(t, t0, 0.35);
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.06 + Math.sin(t * 4) * 0.03); ctx.scale(k, k);
    G.rrect(ctx, -w / 2, -60, w, 120, 20, { fill: col, lw: 7, seed: 890 }); C.text(ctx, txt, 0, 20, { size, color: '#fff', shadow: false }); ctx.restore(); };
  const corazones = (ctx, t, x, y, n = 5) => { for (let i = 0; i < n; i++) { const p = (t * 0.6 + i / n) % 1;
    ctx.save(); ctx.globalAlpha = 1 - p; G.heart(ctx, x + Math.sin(t * 2 + i * 2) * 60, y - p * 260, 0.7 + 0.25 * (i % 2), { fill: '#FF5FA8', seed: 950 + i }); ctx.restore(); } };
  // número de paso grande, estilo manual de instrucciones
  const paso = (ctx, t, t0, n) => { if (t < t0 - 0.1) return; const k = pop(t, t0 - 0.1, 0.4);
    ctx.save(); ctx.translate(190, 700); ctx.scale(k, k); ctx.rotate(Math.sin(t * 2) * 0.05);
    G.ellipse(ctx, 0, 0, 90, 90, { fill: '#FFD22E', lw: 8, seed: 900 + n }); C.text(ctx, String(n), 0, 40, { size: 120, color: '#0b1030', shadow: false }); ctx.restore(); };
  // living / cocina de fondo, con polvito que flota
  function living(ctx, t, top = '#F3E2C2', bot = '#E2C79A', piso = '#C9A26E') {
    C.bg(ctx, top, bot);
    G.rrect(ctx, 700, 600, 260, 220, 14, { fill: '#BFE6FF', lw: 6, seed: 410 }); G.line(ctx, [[830, 600], [830, 820]], { lw: 5, seed: 411 }); G.line(ctx, [[700, 710], [960, 710]], { lw: 5, seed: 412 });
    G.poly(ctx, [[-60, 1250], [1140, 1250], [1140, 2000], [-60, 2000]], { fill: piso, lw: 6, seed: 413 });
    for (let i = 0; i < 16; i++) { const x = (i * 157) % 1080 + Math.sin(t + i) * 30, y = 600 + ((i * 97 + t * 30) % 650);
      ctx.save(); ctx.globalAlpha = 0.25; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, 3 + (i % 3), 0, 7); ctx.fill(); ctx.restore(); }
  }
  const YO = { shirt: '#3E6FB0' };
  // pieza de noche con estrellitas por la ventana
  function pieza(ctx, t, top = '#2A2F5A', bot = '#4A4F7A', piso = '#5A4A6A') {
    C.bg(ctx, top, bot);
    G.rrect(ctx, 700, 600, 260, 220, 14, { fill: '#1A1F4A', lw: 6, seed: 410 });
    for (let i = 0; i < 5; i++) G.star(ctx, 730 + (i * 53) % 200, 630 + (i * 37) % 160, 8 + 4 * Math.sin(t * 3 + i), { fill: '#FFF0A0', rot: t + i });
    G.line(ctx, [[830, 600], [830, 820]], { lw: 5, seed: 411 }); G.line(ctx, [[700, 710], [960, 710]], { lw: 5, seed: 412 });
    G.poly(ctx, [[-60, 1250], [1140, 1250], [1140, 2000], [-60, 2000]], { fill: piso, lw: 6, seed: 413 });
    for (let i = 0; i < 14; i++) { const x = (i * 157) % 1080 + Math.sin(t + i) * 30, y = 600 + ((i * 97 + t * 30) % 650);
      ctx.save(); ctx.globalAlpha = 0.2; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, 3 + (i % 3), 0, 7); ctx.fill(); ctx.restore(); }
  }
  // cama vista de costado. origen = piso, centro
  function cama(ctx, x, y, s, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.rrect(ctx, -300, -150, 600, 90, 16, { fill: '#8A5A3A', lw: 7, seed }); G.rrect(ctx, -300, -260, 40, 260, 10, { fill: '#8A5A3A', lw: 6, seed: seed + 1 });
    G.rrect(ctx, 260, -200, 40, 200, 10, { fill: '#8A5A3A', lw: 6, seed: seed + 2 }); G.rrect(ctx, -270, -200, 540, 60, 20, { fill: '#F4F4F8', lw: 6, seed: seed + 3 });
    ctx.restore(); }
  // almohada con cara canchera. o.lentes, o.gorro (duerme)
  function almohada(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2 + seed) * 0.05);
    G.rrect(ctx, -150, -90, 300, 180, 70, { fill: '#F8F8FF', lw: 7, seed: seed + 1 });
    for (const d of [-1, 1]) G.line(ctx, [[d * 150, -70], [d * 175, -95]], { lw: 6, seed: seed + 2 + d });
    if (o.duerme) { for (const ex of [-45, 45]) G.line(ctx, [[ex - 20, -10], [ex, 0], [ex + 20, -10]], { lw: 6, seed: seed + 5 + ex });
      for (let i = 0; i < 3; i++) { const p = (t * 0.6 + i / 3) % 1; C.text(ctx, 'z', 140 + p * 80, -100 - p * 140, { size: 50 + i * 10, color: '#fff', alpha: 1 - p }); } }
    else { for (const ex of [-45, 45]) { G.ellipse(ctx, ex, -15, 20, 14, { fill: '#fff', lw: 4, seed: seed + 6 + ex }); G.ellipse(ctx, ex + 5, -12, 8, 8, { fill: '#111', lw: 0, seed: seed + 7 + ex }); }
      G.line(ctx, [[-70, -45], [-25, -35]], { lw: 6, seed: seed + 8 }); G.line(ctx, [[70, -45], [25, -35]], { lw: 6, seed: seed + 9 }); }
    G.line(ctx, [[-30, 40], [0, o.duerme ? 45 : 30], [35, 40]], { lw: 6, seed: seed + 10 });
    if (o.lentes) { for (const ex of [-45, 45]) G.rrect(ctx, ex - 34, -36, 68, 42, 12, { fill: '#111', lw: 3, seed: seed + 11 + ex }); G.line(ctx, [[-11, -18], [11, -18]], { lw: 5, seed: seed + 13 }); }
    ctx.restore();
  }
  function placard(ctx, x, y, s, t, ab, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.rrect(ctx, -200, -560, 400, 560, 10, { fill: '#A07040', lw: 7, seed });
    G.rrect(ctx, -185, -545, 370, 530, 6, { fill: '#1A1210', lw: 4, seed: seed + 1 });
    ctx.save(); ctx.translate(-185, 0); ctx.scale(1 - 0.8 * ab, 1); G.rrect(ctx, 0, -545, 185, 530, 6, { fill: '#B88050', lw: 5, seed: seed + 2 }); ctx.restore();
    G.rrect(ctx, 0, -545, 185, 530, 6, { fill: '#B88050', lw: 5, seed: seed + 3 });
    G.ellipse(ctx, 20, -280, 9, 9, { fill: '#F2C230', lw: 3, seed: seed + 4 });
    ctx.restore(); }
  function dino(ctx, x, y, s, t, seed) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const col = '#4FAF5A', dk = '#1F5A28', bob = Math.sin(t * 3) * 8;
    G.limb(ctx, [[130, -50], [180, -200 + bob], [190, -330 + bob]], { color: col, lw: 64, ink: dk, outline: 5, seed });
    G.ellipse(ctx, 230, -350 + bob, 100, 62, { fill: col, lw: 6, seed: seed + 1 });
    G.ellipse(ctx, 250, -375 + bob, 16, 16, { fill: '#fff', lw: 3, seed: seed + 2 }); G.ellipse(ctx, 254, -372 + bob, 7, 7, { fill: '#111', lw: 0, seed: seed + 3 });
    for (let k = 0; k < 4; k++) G.poly(ctx, [[180 + k * 30, -320 + bob], [192 + k * 30, -300 + bob], [204 + k * 30, -320 + bob]], { fill: '#fff', lw: 2, seed: seed + 4 + k });
    ctx.restore(); }
  function sapo(ctx, x, y, s, t, seed, o = {}) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const sq = 1 + 0.05 * Math.sin(t * 4); ctx.scale(1, sq);
    for (const d of [-1, 1]) G.ellipse(ctx, d * 110, -20, 60, 30, { fill: '#5AA84A', lw: 5, seed: seed + d });
    G.ellipse(ctx, 0, -80, 150, 90, { fill: '#6ABA5A', lw: 6, seed: seed + 3 });
    G.ellipse(ctx, 0, -50, 90, 40, { fill: '#C8E0A0', lw: 0, seed: seed + 4 });
    for (const d of [-1, 1]) { G.ellipse(ctx, d * 60, -170, 44, 44, { fill: '#6ABA5A', lw: 6, seed: seed + 5 + d }); G.ellipse(ctx, d * 60, -170, 28, 28, { fill: '#fff', lw: 3, seed: seed + 7 + d });
      G.ellipse(ctx, d * 60, -168, o.sudor ? 8 : 13, o.sudor ? 8 : 13, { fill: '#111', lw: 0, seed: seed + 9 + d }); }
    G.line(ctx, [[-60, -100], [0, -90], [60, -100]], { lw: 6, seed: seed + 11 });
    if (o.sudor) for (let i = 0; i < 2; i++) { const p = (t * 1.5 + i / 2) % 1; G.ellipse(ctx, 120 + i * 20, -190 + p * 80, 10, 14, { fill: '#8FD8FF', lw: 3, seed: seed + 12 + i }); }
    ctx.restore(); }
  function moneda(ctx, x, y, r, t, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(Math.abs(Math.cos(t * 5 + seed)) * 0.8 + 0.2, 1); G.ellipse(ctx, 0, 0, r, r, { fill: '#F2C230', lw: 5, seed }); C.text(ctx, '$', 0, r * 0.38, { size: r * 1.1, color: '#A07010', shadow: false }); ctx.restore(); }
  function media(ctx, x, y, s, rot, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(rot);
    G.limb(ctx, [[0, -90], [0, 30], [50, 50]], { color: '#F4F4F8', lw: 50, ink: '#111', outline: 5, seed }); G.rrect(ctx, -26, -110, 52, 30, 8, { fill: '#D8303A', lw: 4, seed: seed + 1 }); ctx.restore(); }
  function galera(ctx, x, y, s, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); G.rrect(ctx, -70, -10, 140, 22, 10, { fill: '#111', lw: 4, seed }); G.rrect(ctx, -45, -120, 90, 112, 8, { fill: '#111', lw: 4, seed: seed + 1 }); G.rrect(ctx, -45, -40, 90, 16, 4, { fill: '#D8303A', lw: 0, seed: seed + 2 }); ctx.restore(); }
  function luna(ctx, x, y, r, t) { C.glow(ctx, x, y, r * 1.5, '230,230,255', 0.25); G.ellipse(ctx, x, y, r, r, { fill: '#D8D8E0', lw: 6, seed: 800 });
    [[-0.3, -0.2, 0.22], [0.25, 0.1, 0.16], [-0.05, 0.38, 0.12], [0.35, -0.35, 0.1]].forEach(([dx, dy, rr], i) => G.ellipse(ctx, x + dx * r, y + dy * r, rr * r, rr * r, { fill: '#B8B8C4', lw: 3, seed: 801 + i })); }
  C.film([
    function problema(ctx, t) {
      punch(ctx, t, [ev.almohada, ev.alquiler]);
      pieza(ctx, t);
      cama(ctx, 560, 1260, 1.0, 20);
      almohada(ctx, 400, 1020 - 40 * out(t, ev.alquiler - 0.3, 0.4), 0.8, t, 30, { lentes: t > ev.alquiler - 0.2 });
      // factura que sale
      if (t > ev.alquiler - 0.1) { const k = pop(t, ev.alquiler - 0.1, 0.4); ctx.save(); ctx.translate(640, 760); ctx.scale(k, k); ctx.rotate(0.05 + Math.sin(t * 3) * 0.03);
        G.rrect(ctx, -160, -100, 320, 200, 12, { fill: '#FFFDF4', lw: 6, seed: 40 }); C.text(ctx, 'ALQUILER', 0, -40, { size: 40, color: '#0b1030', shadow: false }); C.text(ctx, '$ 80.000', 0, 40, { size: 56, color: '#D8303A', shadow: false }); ctx.restore(); }
      C.person(ctx, 900, 1270, 0.8, { pose: 'stand', eyes: t > ev.alquiler ? 'wide' : 'sleep', mouth: t > ev.alquiler ? 'o' : 'sleep', style: Object.assign({}, YO, { outfit: 'tee' }) });
      C.pill(ctx, t, ev.drama, 'sin drama', 560, 1250, '#FFD22E');
      return ['Si tu almohada', 'te cobra *alquiler*'];
    },
    function mayoria(ctx, t) {
      punch(ctx, t, [ev.pelandrunes]);
      pieza(ctx, t);
      cama(ctx, 760, 1260, 0.75, 60);
      almohada(ctx, 640, 1080, 0.55, t, 70, { lentes: true });
      // personas durmiendo en el piso, enroscadas como perro
      for (let i = 0; i < 2; i++) { ctx.save(); ctx.translate(70 + i * 190, 1240 - Math.abs(Math.sin(t * 1.5 + i)) * 4); ctx.rotate(Math.PI / 2);
        C.person(ctx, 0, 0, 0.55 * pop(t, ev.mayoria - 0.2 + i * 0.15, 0.4), { pose: 'stand', eyes: 'sleep', mouth: 'sleep', style: { shirt: ['#3E6FB0', '#E8A030'][i] } }); ctx.restore(); }
      Ch.dog(ctx, { x: 470, y: 1250, s: 0.6 * pop(t, ev.perro - 0.3, 0.4), color: '#C8904A', t, pose: 'sit', look: -1, bark: t > ev.perro && t < ev.perro + 0.6 });
      for (let i = 0; i < 3; i++) { const p = (t * 0.6 + i / 3) % 1; C.text(ctx, 'z', 260 + p * 60, 1050 - p * 140, { size: 50, color: '#fff', alpha: 1 - p }); }
      cartel(ctx, t, ev.pelandrunes, 'PELANDRUNES', CX, 720, '#D8303A', 500, 58);
      return ['La mayoría', 'duerme en el *piso*'];
    },
    function error(ctx, t, a, b, d) {
      C.bg(ctx, '#1A1A2A', '#06060E');
      rays(ctx, t, '#FFD22E', 0.06 + 0.05 * fade(t, ev.error, 0.3));
      const z = 1 + 0.18 * d;
      ctx.save(); ctx.translate(CX, 1000); ctx.scale(z, z); ctx.translate(-CX, -1000);
      C.person(ctx, CX, 2050, 2.3, { pose: 'stand', eyes: 'normal', look: 0, lookY: 0, brows: 'determined', mouth: 'flat', headRot: Math.sin(t * 1.5) * 0.02, style: { shirt: '#2A2A3A', outfit: 'suit', robe: '#2A2A3A' } });
      ctx.restore();
      if (t > ev.error) for (const [wx, ph] of [[200, 0], [880, 2]]) { const k = pop(t, ev.error, 0.35); ctx.save(); ctx.translate(wx, 760 + Math.sin(t * 5 + ph) * 10); ctx.scale(k, k);
        G.poly(ctx, [[0, -80], [80, 60], [-80, 60]], { fill: '#FFD22E', lw: 7, seed: 280 + ph }); C.text(ctx, '!', 0, 46, { size: 90, color: '#0b1030', shadow: false }); ctx.restore(); }
      return ['Atención:', '*Esto es un error*'];
    },
    function paso1(ctx, t) {
      punch(ctx, t, [ev.dinosaurio, ev.luz]);
      pieza(ctx, t, '#6A6A9A', '#8A8AB0', '#7A6A8A');
      paso(ctx, t, ev.primero, 1);
      const ab = t < ev.placard ? out(t, ev.dinosaurio - 0.3, 0.4) : 1 - out(t, ev.placard, 0.3);
      placard(ctx, 700, 1260, 1.0, t, ab, 130);
      if (ab > 0.05) { ctx.save(); ctx.beginPath(); ctx.rect(515, 700, 370, 560); ctx.clip(); dino(ctx, 430, 1260, 1.0, t, 140); ctx.restore(); }
      C.person(ctx, 260, 1270, 0.8, { pose: 'stand', handR: [380, 960], mouth: 'flat', brows: 'determined', style: YO });
      // se apaga la luz: quedan los ojos
      const osc = out(t, ev.luz - 0.1, 0.25);
      if (osc > 0) { ctx.fillStyle = `rgba(4,4,14,${0.85 * osc})`; ctx.fillRect(-300, -300, 1700, 2600);
        for (const ex of [650, 720]) { G.ellipse(ctx, ex, 820 + Math.sin(t * 2) * 6, 16, 12, { fill: '#F2E040', lw: 0, seed: 160 + ex }); }
        for (const ex of [240, 285]) G.ellipse(ctx, ex, 930, 9, 9, { fill: '#fff', lw: 0, seed: 170 + ex }); }
      C.pill(ctx, t, ev.placard, 'en el placard', 700, 1250, '#19B8B2');
      return ['Paso 1:', 'un *dinosaurio* en el placard'];
    },
    function paso2(ctx, t) {
      punch(ctx, t, [ev.sapo, ev.expensas]);
      C.bg(ctx, '#BEE6F8', '#F8E8B8');
      G.poly(ctx, [[-100, 1240], [1180, 1230], [1180, 2000], [-100, 2000]], { fill: '#8AB85A', lw: 6, seed: 220 });
      paso(ctx, t, ev.segundo, 2);
      C.person(ctx, 260, 1270, 0.85, { pose: 'stand', eyes: 'wide', look: 1, brows: 'determined', mouth: 'flat', style: YO });
      // línea de la mirada
      ctx.save(); ctx.globalAlpha = 0.4 + 0.3 * Math.sin(t * 8); ctx.setLineDash([18, 14]); G.line(ctx, [[330, 1010], [660, 1110]], { color: '#D8303A', lw: 6, seed: 240 }); ctx.restore();
      sapo(ctx, 720, 1250, 1.0 * pop(t, ev.sapo - 0.3, 0.4), t, 250, { sudor: t > ev.sapo + 0.3 });
      if (t > ev.expensas - 0.2) for (let i = 0; i < 5; i++) { const p = ((t - ev.expensas + 0.2) * 1.3 + i / 5) % 1; moneda(ctx, lerp(700, 330, p), 1050 - Math.sin(p * Math.PI) * 220, 34, t, 260 + i); }
      C.pill(ctx, t, ev.expensas, 'te paga las expensas', 720, 1250, '#FFD22E');
      return ['Paso 2:', 'mirá fijo a un *sapo*'];
    },
    function paso3(ctx, t) {
      punch(ctx, t, [ev.luna, ev.galera]);
      C.bg(ctx, '#05061A', '#1A1A3A');
      for (let i = 0; i < 24; i++) G.star(ctx, (i * 151) % 1080, 580 + (i * 89) % 700, 5 + 3 * Math.sin(t * 3 + i), { fill: '#FFF0A0', rot: i });
      paso(ctx, t, ev.tercero, 3);
      // suelo lunar
      G.poly(ctx, [[-100, 1230], [400, 1210], [1180, 1240], [1180, 2000], [-100, 2000]], { fill: '#C8C8D0', lw: 6, seed: 320 });
      for (const [cx, r] of [[200, 40], [700, 60], [950, 30]]) G.ellipse(ctx, cx, 1280, r, r * 0.35, { fill: '#A8A8B4', lw: 3, seed: 321 + cx });
      ctx.save(); ctx.globalAlpha = 0.8; G.ellipse(ctx, 880, 720, 70, 70, { fill: '#5FA8E8', lw: 5, seed: 330 }); G.ellipse(ctx, 860, 700, 30, 22, { fill: '#5AA84A', lw: 0, seed: 331 }); ctx.restore();
      // atril y subastador
      G.rrect(ctx, 520, 1060, 160, 180, 8, { fill: '#8A5A3A', lw: 6, seed: 340 });
      const px = 420, bob = Math.abs(Math.sin(t * 2)) * 18;
      C.person(ctx, px, 1250 - bob, 0.8, { pose: 'stand', gesture: 'pointUp', mouth: { open: Math.abs(Math.sin(t * 9)), talking: true }, brows: 'up', style: Object.assign({}, YO, { outfit: 'suit', robe: '#1A1A2A' }) });
      if (t > ev.galera - 0.3) galera(ctx, px, 1250 - bob - 0.8 * 395, 0.8 * pop(t, ev.galera - 0.3, 0.4), 350);
      media(ctx, 600, 980 + Math.sin(t * 3) * 10, 0.8 * pop(t, ev.medias - 0.3, 0.4), Math.sin(t * 2) * 0.2, 360);
      cartel(ctx, t, ev.galera + 0.25, '¡VENDIDA!', 760, 680, '#D8303A', 360, 60);
      C.pill(ctx, t, ev.luna, 'subasta en la luna', CX, 1250, '#FFD22E');
      return ['Paso 3:', 'subastá tus *medias*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.cama, ev.piso]);
      pieza(ctx, t);
      cama(ctx, 620, 1260, 1.0, 420);
      // la almohada se mete en la cama y duerme
      const k = out(t, ev.cama - 0.4, 0.5);
      almohada(ctx, lerp(900, 470, k), lerp(820, 1010, k), 0.7, t, 430, { duerme: k > 0.8, lentes: k <= 0.8 });
      if (k > 0.8) G.rrect(ctx, 520, 1020, 380, 70, 26, { fill: '#5A8AE0', lw: 6, seed: 440 });
      // vos en el piso
      const fl = out(t, ev.piso - 0.3, 0.4);
      ctx.save(); ctx.translate(120, 1250); ctx.rotate(Math.PI / 2 * fl);
      C.person(ctx, 0, 0, 0.75, { pose: 'stand', eyes: fl > 0.5 ? 'closed' : 'normal', mouth: fl > 0.5 ? 'wavy' : 'smile', style: YO }); ctx.restore();
      cartel(ctx, t, ev.listo, 'NO COBRA MÁS', 600, 690, '#19B8B2', 460, 54);
      C.pill(ctx, t, ev.piso, 'el que duerme en el piso sos vos', CX, 1250, '#FF5FA8');
      return ['Listo:', 'ahora el piso *es tuyo*'];
    },
  ]);
})();
