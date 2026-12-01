// El kiwi (el pájaro), versión re puteada. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    almendra: cue(0, 'almendra'), nuez: cue(0, 'nuez'), fruta: cue(0, 'fruta'), pajaro: cue(0, 'pájaro'),
    vuela: cue(1, 'vuela'), tres: cue(1, 'tres'), plumas: cue(1, 'plumas'), reunion: cue(1, 'reunión'),
    nariz: cue(2, 'nariz'), pico: cue(2, 'pico'), lombrices: cue(2, 'lombrices'), medias: cue(2, 'medias'),
    huevo: cue(3, 'huevo'), quinto: cue(3, 'quinto'), nene: cue(3, 'nene'),
    macho: cue(4, 'macho'), meses: cue(4, 'meses'), gimnasio: cue(4, 'gimnasio'),
    tenes: cue(5, 'almendra'), bicho: cue(5, 'bicho'), compartilo: cue(5, 'compartilo'), video: cue(5, 'video'),
  };
  const BR = '#8A6440', BD = '#5C4028', BL = '#B08A5E';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  // noche en el bosque de Nueva Zelanda
  function forest(ctx, t, top = '#173A2E', bot = '#06140F') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 6; i++) { const x = i * 200 + 40; ctx.save(); ctx.globalAlpha = 0.25; G.poly(ctx, [[x - 90, 1340], [x, 560 + (i % 3) * 60], [x + 90, 1340]], { fill: '#0E2A1F', lw: 0, seed: 400 + i }); ctx.restore(); }
    G.rrect(ctx, -20, 1300, 1120, 260, 0, { fill: '#2E2216', lw: 0, seed: 410 });
    for (let i = 0; i < 18; i++) { const x = (i * 71.3) % 1080; G.line(ctx, [[x, 1302], [x + 8, 1270 - (i % 3) * 10]], { color: '#3E7A4A', lw: 5, seed: 411 + i }); }
    for (let i = 0; i < 14; i++) { const x = (i * 157.9) % 1080, y = 600 + (i * 83) % 500; ctx.save(); ctx.globalAlpha = 0.25 + 0.25 * Math.sin(t * 2 + i); ctx.fillStyle = '#FFF6C8'; ctx.beginPath(); ctx.arc(x, y, 3, 0, 7); ctx.fill(); ctx.restore(); }
  }
  // kiwi mirando a la derecha; (x,y) = pies en el piso
  function kiwi(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    const hop = o.hop || 0; ctx.translate(0, -hop);
    const step = o.walk ? Math.sin(t * 10) * 14 : 0;
    if (!o.sit) {
      G.limb(ctx, [[-30, -60], [-34 + step, -24], [-30 + step, 0]], { color: '#C8A27A', lw: 12, ink: '#5A4028', outline: 3, seed: 420 });
      G.limb(ctx, [[25, -60], [28 - step, -24], [34 - step, 0]], { color: '#C8A27A', lw: 12, ink: '#5A4028', outline: 3, seed: 421 });
      for (const fx of [-30 + step, 34 - step]) G.line(ctx, [[fx - 20, 2], [fx, -4], [fx + 22, 2]], { color: '#5A4028', lw: 5, seed: 422 });
    }
    // cuerpo peludo
    G.ellipse(ctx, 0, -150, 150, 115, { fill: BR, lw: 7, seed: 430 });
    for (let k = 0; k < 22; k++) { const a = -2.6 + k * 0.24, r = 120 + (k % 3) * 12; G.line(ctx, [[Math.cos(a) * (r - 30), -150 + Math.sin(a) * (r - 40) * 0.8], [Math.cos(a) * r, -150 + Math.sin(a) * r * 0.78]], { color: k % 2 ? BD : BL, lw: 4, seed: 431 + k }); }
    if (o.wing) { const w = o.wing; C.glow(ctx, -10, -150, 70 * w, '255,210,46', 0.5 * w); G.poly(ctx, [[-30, -160], [10, -175], [12 * w + 6, -145], [-24, -140]], { fill: '#E8C890', lw: 4, seed: 455 }); }
    // cabeza y pico largo
    const nod = o.peck ? Math.max(0, Math.sin(t * 6)) * 0.5 : 0;
    ctx.save(); ctx.translate(120, -200); ctx.rotate(nod);
    G.ellipse(ctx, 0, 0, 62, 56, { fill: BR, lw: 6, seed: 460 });
    for (let k = 0; k < 4; k++) G.line(ctx, [[48, 18 + k * 6], [100, 4 + k * 14]], { color: '#2A1E12', lw: 2, seed: 461 + k });
    G.poly(ctx, [[46, -6], [230, 70], [236, 82], [228, 86], [44, 22]], { fill: '#E2C79A', lw: 5, seed: 466 });
    if (o.nose) { const n = o.nose; C.glow(ctx, 232, 80, 60 * n, '255,240,120', 0.8 * n); G.ellipse(ctx, 228, 78, 9 * n, 6 * n, { fill: '#FFD22E', lw: 2, seed: 467 }); }
    const m = o.mood || 'chill';
    G.ellipse(ctx, 18, -12, 9, m === 'shock' ? 13 : 9, { fill: '#111', lw: 2, seed: 468 });
    if (m === 'angry') G.line(ctx, [[2, -32], [38, -22]], { lw: 5, seed: 469 });
    if (m === 'proud') G.line(ctx, [[4, -26], [34, -30]], { lw: 5, seed: 470 });
    ctx.restore();
    if (o.sweat) for (let k = 0; k < 3; k++) { const p = (t * 1.2 + k / 3) % 1; ctx.save(); ctx.globalAlpha = 1 - p; G.ellipse(ctx, 160 + k * 20, -260 + p * 60, 7, 11, { fill: '#7FD4FF', lw: 2, seed: 471 + k }); ctx.restore(); }
    ctx.restore();
  }
  function kiwiFruit(ctx, x, y, s, cut) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 90, 70, { fill: '#7A5A34', lw: 6, seed: 480 });
    if (cut) { G.ellipse(ctx, 0, 0, 72, 54, { fill: '#7CC242', lw: 3, seed: 481 }); G.ellipse(ctx, 0, 0, 26, 18, { fill: '#F2F6D8', lw: 2, seed: 482 });
      for (let k = 0; k < 12; k++) { const a = k * 0.52; G.ellipse(ctx, Math.cos(a) * 40, Math.sin(a) * 30, 4, 4, { fill: '#111', lw: 0, seed: 483 + k }); } }
    else for (let k = 0; k < 14; k++) { const a = k * 0.45; G.line(ctx, [[Math.cos(a) * 80, Math.sin(a) * 60], [Math.cos(a) * 94, Math.sin(a) * 72]], { color: '#4A3420', lw: 3, seed: 500 + k }); }
    ctx.restore();
  }
  function egg(ctx, x, y, s, t) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 3) * 0.03);
    G.ellipse(ctx, 0, -130, 100, 130, { fill: '#F6F1E2', lw: 7, seed: 520 });
    G.ellipse(ctx, -35, -190, 18, 30, { fill: '#FFFFFF', lw: 0, seed: 521 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      C.bg(ctx, '#2A3A5A', '#0E1630');
      const fr = t > ev.fruta - 0.2, bird = t > ev.pajaro - 0.15;
      // almendra ofendida (pedido de Almendra)
      const ak = fr ? 1 - out(t, ev.fruta - 0.2, 0.3) : 1;
      if (ak > 0.01) { ctx.save(); ctx.globalAlpha = ak; ctx.translate(CX, 1090); const s = 1.4 * pop(t, a, 0.5); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2) * 0.06);
        G.poly(ctx, [[0, -230], [70, -180], [120, -60], [125, 60], [90, 170], [0, 215], [-90, 170], [-125, 60], [-120, -60], [-70, -180]], { fill: '#C68A52', lw: 7, seed: 700 });
        for (let k = 0; k < 6; k++) G.line(ctx, [[-60 + k * 24, -150 + (k % 2) * 30], [-50 + k * 22, 120 - (k % 3) * 20]], { color: '#9A6434', lw: 4, seed: 701 + k });
        const angry = t > ev.nuez - 0.1;
        G.ellipse(ctx, -40, -20, 13, angry ? 16 : 13, { fill: '#111', lw: 2, seed: 710 }); G.ellipse(ctx, 40, -20, 13, angry ? 16 : 13, { fill: '#111', lw: 2, seed: 711 });
        if (angry) { G.line(ctx, [[-66, -58], [-20, -42]], { lw: 6, seed: 712 }); G.line(ctx, [[66, -58], [20, -42]], { lw: 6, seed: 713 }); G.ellipse(ctx, 0, 50, 26, 18, { fill: '#2A1020', lw: 5, seed: 714 }); }
        else G.line(ctx, [[-24, 50], [0, 60], [24, 50]], { lw: 5, seed: 715 });
        ctx.restore();
        C.pill(ctx, t, ev.almendra, 'pedido de almendra', CX, 660, '#FFD22E');
        BIG(ctx, t, ev.nuez, '¿NUEZ?', CX, 770, '#FF8A8A', 110); }
      // las frutas
      const fk = bird ? 1 - out(t, ev.pajaro - 0.15, 0.3) : 1;
      if (fr && fk > 0.01) { ctx.save(); ctx.globalAlpha = fk;
        kiwiFruit(ctx, 400, 1020, 1.5 * pop(t, ev.fruta - 0.2, 0.4), false);
        kiwiFruit(ctx, 690, 1040, 1.5 * pop(t, ev.fruta, 0.4), true);
        C.pill(ctx, t, ev.fruta, 'fruta peluda', CX, 760, '#8FD45A');
        ctx.restore(); }
      if (bird) { G.rays(ctx, CX, 1050, { n: 16, r0: 250, r1: 1200, color: '#FFD22E', lw: 10, alpha: 0.18, spin: t * 0.4 });
        kiwi(ctx, 470, 1300, 1.5 * pop(t, ev.pajaro - 0.15, 0.5), t, { mood: 'angry' });
        BIG(ctx, t, ev.pajaro, 'ES UN PÁJARO', CX, 720, '#fff', 104); }
      return [t < ev.fruta - 0.2 ? 'Pedido de Almendra' : 'El kiwi', t < ev.fruta - 0.2 ? 'la que se llama como una *nuez*' : 'no es solo una *fruta*'];
    },
    function alas(ctx, t, a) {
      forest(ctx, t);
      const fail = t > ev.vuela - 0.3 && t < ev.tres;
      const hop = fail ? Math.abs(Math.sin((t - ev.vuela) * 7)) * 60 : 0;
      kiwi(ctx, 280, 1300, 1.15, t, { hop, mood: fail ? 'shock' : 'angry', wing: t > ev.tres - 0.2 ? pop(t, ev.tres - 0.2, 0.4) : 0 });
      if (t > ev.vuela - 0.1 && t < ev.tres) BIG(ctx, t, ev.vuela - 0.1, 'NO VUELA', 760, 760, '#FF8A8A', 90);
      if (t > ev.tres - 0.2) {
        // regla de 3 cm
        const k = out(t, ev.tres - 0.2, 0.5);
        G.rrect(ctx, 600, 760, 400 * k, 60, 8, { fill: '#F4E39A', lw: 5, seed: 560 });
        for (let i = 0; i <= 3; i++) if (k > i / 3) G.line(ctx, [[600 + i * 130, 760], [600 + i * 130, 795]], { lw: 4, seed: 561 + i });
        C.count(ctx, t, ev.tres - 0.2, 3, 800, 720, { suf: ' CM', size: 100 });
      }
      C.pill(ctx, t, ev.plumas, 'alas escondidas', 800, 890, '#FFD22E');
      BIG(ctx, t, ev.reunion, 'AL PEDO', 780, 1040, '#FFD22E', 90);
      return ['Un pájaro que', '*no vuela* ni a palos'];
    },
    function nariz(ctx, t, a) {
      forest(ctx, t);
      // corte del suelo con lombrices
      G.rrect(ctx, -20, 1180, 1120, 170, 0, { fill: '#4A3420', lw: 0, seed: 580 });
      const wk = pop(t, ev.lombrices - 0.3, 0.5);
      for (let i = 0; i < 3; i++) { if (wk <= 0.01) break; const wx = 560 + i * 170, wy = 1250 + (i % 2) * 40; ctx.save(); ctx.translate(wx, wy); ctx.scale(wk, wk);
        G.limb(ctx, [[-50, 0], [-15, Math.sin(t * 5 + i) * 14], [20, -Math.sin(t * 5 + i) * 14], [55, 0]], { color: '#E48A9A', lw: 18, ink: '#7A3040', outline: 3, seed: 590 + i }); ctx.restore(); }
      kiwi(ctx, 330, 1180, 1.05, t, { peck: t > ev.lombrices, nose: t > ev.nariz - 0.2 ? pop(t, ev.nariz - 0.2, 0.4) : 0, mood: 'proud' });
      if (t > ev.pico) { ctx.save(); ctx.globalAlpha = clamp((t - ev.pico) / 0.3); ctx.strokeStyle = '#FFD22E'; ctx.lineWidth = 6; ctx.setLineDash([14, 12]); ctx.beginPath(); ctx.moveTo(620, 960); ctx.quadraticCurveTo(700, 860, 760, 830); ctx.stroke(); ctx.restore(); }
      C.pill(ctx, t, ev.pico, 'nariz en la punta', 790, 780, '#FFD22E');
      if (t > ev.medias - 0.2) { ctx.save(); ctx.translate(850, 650); const s = pop(t, ev.medias - 0.2, 0.4); ctx.scale(s, s); ctx.rotate(-0.2);
        G.poly(ctx, [[-30, -80], [30, -80], [30, 20], [70, 40], [70, 80], [-30, 80]], { fill: '#E8E8E0', lw: 5, seed: 600 });
        for (let k = 0; k < 3; k++) G.line(ctx, [[-60 + k * 30, -100 - k * 6], [-50 + k * 30 + Math.sin(t * 5 + k) * 8, -150 - k * 6]], { color: '#8FD45A', lw: 6, seed: 601 + k }); ctx.restore();
        C.pill(ctx, t, ev.medias, 'tus medias', 600, 650, '#8FD45A'); }
      return ['El único pájaro con', 'la *nariz* en el pico'];
    },
    function huevo(ctx, t, a) {
      forest(ctx, t, '#2A2440', '#0C0A1C');
      const ek = pop(t, ev.huevo - 0.2, 0.6);
      egg(ctx, 730, 1300, 1.55 * ek, t);
      kiwi(ctx, 220, 1300, 0.9, t, { mood: t > ev.huevo ? 'shock' : 'chill', sweat: t > ev.quinto });
      C.count(ctx, t, ev.quinto - 0.3, 20, 700, 760, { suf: '% DE SU PESO', size: 76 });
      if (t > ev.nene - 0.2) { const s = pop(t, ev.nene - 0.2, 0.4); C.person(ctx, 940, 1300, 0.75 * s, { pose: 'stand' }); C.pill(ctx, t, ev.nene, 'un nene de 3 años', 700, 860, '#FF9AB4'); }
      return ['La hembra pone', 'un *huevo gigante*'];
    },
    function macho(ctx, t, a) {
      forest(ctx, t);
      // nido
      G.ellipse(ctx, 340, 1290, 230, 50, { fill: '#6A4A2A', lw: 6, seed: 620 });
      egg(ctx, 340, 1280, 0.7, t);
      kiwi(ctx, 310, 1230, 1.0, t, { sit: true, mood: 'proud' });
      // calendario arrancando hojas
      const days = Math.floor(clamp((t - ev.meses + 0.3) / 1.6) * 90);
      if (t > ev.meses - 0.3) { ctx.save(); ctx.translate(810, 820); const s = pop(t, ev.meses - 0.3, 0.4); ctx.scale(s, s);
        G.rrect(ctx, -110, -120, 220, 240, 18, { fill: '#FFFFFF', lw: 6, seed: 630 }); G.rrect(ctx, -110, -120, 220, 60, 18, { fill: '#E24A4A', lw: 6, seed: 631 });
        C.text(ctx, String(days), 0, 70, { size: 96, color: '#1A1A2A', shadow: false }); C.text(ctx, 'DÍAS', 0, -76, { size: 34, color: '#fff', shadow: false }); ctx.restore(); }
      C.pill(ctx, t, ev.macho, 'el macho empolla', 360, 940, '#7FD4FF');
      if (t > ev.gimnasio - 0.2) { ctx.save(); ctx.translate(860, 1190); const s = pop(t, ev.gimnasio - 0.2, 0.4); ctx.scale(s, s);
        G.rrect(ctx, -90, -10, 180, 20, 8, { fill: '#8A8A9A', lw: 4, seed: 640 }); G.rrect(ctx, -120, -45, 40, 90, 8, { fill: '#3A3A4A', lw: 4, seed: 641 }); G.rrect(ctx, 80, -45, 40, 90, 8, { fill: '#3A3A4A', lw: 4, seed: 642 });
        ctx.save(); ctx.globalAlpha = 0.7; ctx.strokeStyle = '#DDD'; ctx.lineWidth = 2; for (let k = 0; k < 5; k++) { ctx.beginPath(); ctx.moveTo(-120, -45); ctx.lineTo(-60 + k * 30, -90); ctx.stroke(); } ctx.restore(); ctx.restore();
        C.pill(ctx, t, ev.gimnasio, 'vos: 2 días', 860, 1050, '#FF8A8A'); }
      return ['El macho empolla', '*casi 3 meses*'];
    },
    function cierre(ctx, t, a) {
      forest(ctx, t);
      if (t > ev.compartilo - 0.1) G.rays(ctx, CX, 1000, { n: 18, r0: 300, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.2, spin: t * 0.4 });
      kiwi(ctx, 250, 1300, 0.95 * pop(t, a, 0.5), t, { mood: 'proud', walk: t < ev.bicho });
      kiwiFruit(ctx, 870, 1180, pop(t, ev.bicho - 0.2, 0.4), false);
      if (t > ev.bicho) C.text(ctx, '=', 720, 1200, { size: 120 * pop(t, ev.bicho, 0.3), color: '#fff', stroke: '#0b1030', strokeW: 10 });
      if (t < ev.bicho) C.pill(ctx, t, ev.tenes, 'para almendra', CX, 650, '#FFD22E'); else C.pill(ctx, t, ev.bicho, 'la fruta va por él', CX, 650, '#8FD45A');
      BIG(ctx, t, ev.compartilo, 'COMPARTILO', CX, 790, '#fff', 100);
      return ['Por este bicho', 'se llama *kiwi* la fruta'];
    },
  ]);
})();
