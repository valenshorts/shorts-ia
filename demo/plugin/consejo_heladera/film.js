// PROTOTIPO formato "consejo absurdo": tu heladera se fue con tu ex. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C, Ch = globalThis.Ch;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    heladera: cue(0, 'heladera'), casa: cue(0, 'casa'), vive: cue(0, 'vive'), ex: cue(0, 'ex'), tranq: cue(0, 'tranquilo'),
    mayoria: cue(1, 'mayoría'), audio: cue(1, 'audio'), veinte: cue(1, 'veinte'), mamertos: cue(1, 'mamertos'),
    esto: cue(2, 'esto'), error: cue(2, 'error'),
    primero: cue(3, 'primero'), pinguino: cue(3, 'pingüino'), valija: cue(3, 'valija'), puerta: cue(3, 'puerta'),
    segundo: cue(4, 'segundo'), cosquillas: cue(4, 'cosquillas'), vaca: cue(4, 'vaca'), freezer: cue(4, 'freezer'),
    tercero: cue(5, 'tercero'), casamiento: cue(5, 'casamiento'), lucecita: cue(5, 'lucecita'), caballo: cue(5, 'caballo'),
    listo: cue(6, 'listo'), vuelve: cue(6, 'vuelve'), ex6: cue(6, 'ex'), adentro: cue(6, 'adentro'), gil: cue(6, 'gil'),
  };
  const EX = { hairStyle: 'long', shirt: '#E05A9A', hairColor: '#5A3420' };
  const YO = { shirt: '#3E6FB0' };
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
  // casa vista de frente (la de tu ex). o.abierta 0-1
  function casa(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.rrect(ctx, -200, -300, 400, 300, 8, { fill: '#F4EDE0', lw: 7, seed: 300 });
    G.poly(ctx, [[-240, -300], [0, -470], [240, -300]], { fill: '#C8503A', lw: 7, seed: 301 });
    G.rrect(ctx, -150, -240, 90, 80, 6, { fill: '#BFE6FF', lw: 5, seed: 302 });
    const ab = o.abierta || 0;
    G.rrect(ctx, 30, -190, 110, 190, 6, { fill: '#2A1A10', lw: 5, seed: 303 });
    ctx.save(); ctx.translate(30, 0); ctx.scale(1 - 0.85 * ab, 1); G.rrect(ctx, 0, -190, 110, 190, 6, { fill: '#8A5A3A', lw: 5, seed: 304 }); ctx.restore();
    G.ellipse(ctx, 120 - 80 * ab, -95, 7, 7, { fill: '#FFD22E', lw: 2, seed: 305 });
    // humo de la chimenea
    G.rrect(ctx, 110, -440, 50, 90, 4, { fill: '#8A4A3A', lw: 5, seed: 306 });
    for (let i = 0; i < 3; i++) { const p = (t * 0.5 + i / 3) % 1; ctx.save(); ctx.globalAlpha = 0.5 * (1 - p); G.ellipse(ctx, 135 + Math.sin(t + i) * 20, -470 - p * 160, 26 + 30 * p, 22 + 20 * p, { fill: '#fff', lw: 3, seed: 307 + i }); ctx.restore(); }
    ctx.restore();
  }
  // heladera con patitas y cara. origen = pies. o.walk (camina), o.abierta 0-1 (puerta de abajo), o.luz, o.ex (tu ex adentro), o.mira
  function heladera(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s);
    const bob = o.walk ? Math.abs(Math.sin(t * 9)) * 14 : Math.sin(t * 2 + seed) * 4;
    for (const [lx, ph] of [[-60, 0], [60, Math.PI]]) { const st = o.walk ? Math.sin(t * 9 + ph) * 24 : 0;
      G.limb(ctx, [[lx, -40], [lx + st, 0]], { color: '#D8DCE4', lw: 22, outline: '#000' }); G.ellipse(ctx, lx + st + 10, 2, 26, 12, { fill: '#333', lw: 4, seed: seed + lx }); }
    ctx.translate(0, -bob); ctx.rotate(o.walk ? Math.sin(t * 9) * 0.04 : 0);
    G.rrect(ctx, -130, -520, 260, 480, 30, { fill: '#EEF2F8', lw: 8, seed: seed + 1 });
    // interior + puerta de abajo
    const ab = o.abierta || 0;
    if (ab > 0) {
      G.rrect(ctx, -115, -340, 230, 290, 12, { fill: '#FFF6C8', lw: 4, seed: seed + 2 });
      C.glow(ctx, 0, -200, 260, '255,240,160', 0.5 * ab);
      G.line(ctx, [[-110, -240], [110, -240]], { lw: 4, seed: seed + 3 }); G.line(ctx, [[-110, -140], [110, -140]], { lw: 4, seed: seed + 4 });
      if (o.ex) { C.person(ctx, 0, -60, 0.42, { pose: 'stand', gesture: 'wave', mouth: 'smile', style: EX }); }
      else { G.ellipse(ctx, -50, -270, 30, 26, { fill: '#E8503A', lw: 4, seed: seed + 5 }); G.rrect(ctx, 20, -300, 60, 56, 8, { fill: '#F4F7FB', lw: 4, seed: seed + 6 }); G.ellipse(ctx, 0, -175, 50, 26, { fill: '#F2C230', lw: 4, seed: seed + 7 }); }
      ctx.save(); ctx.translate(-130, 0); ctx.scale(1 - 0.92 * ab, 1); G.rrect(ctx, 0, -340, 260, 300, 20, { fill: '#E2E8F0', lw: 7, seed: seed + 8 }); ctx.restore();
    } else {
      G.line(ctx, [[-130, -340], [130, -340]], { lw: 6, seed: seed + 9 });
      G.rrect(ctx, 90, -300, 16, 120, 8, { fill: '#9AA4B4', lw: 3, seed: seed + 10 });
    }
    G.rrect(ctx, 90, -480, 16, 90, 8, { fill: '#9AA4B4', lw: 3, seed: seed + 11 });
    // cara en el freezer
    const m = o.mira || 0, bl = (Math.sin(t * 1.7 + seed) > 0.97) ? 0.1 : 1;
    for (const ex of [-55, 25]) { G.ellipse(ctx, ex, -440, 24, 24 * bl, { fill: '#fff', lw: 4, seed: seed + 12 + ex }); G.ellipse(ctx, ex + 8 * m + Math.sin(t * 1.3) * 4, -438, 10, 10 * bl, { fill: '#111', lw: 0, seed: seed + 13 + ex }); }
    G.line(ctx, [[-50, -395], [-15, -385 - (o.feliz ? 8 : 0)], [20, -395]], { lw: 5, seed: seed + 14 });
    if (o.luz) C.glow(ctx, 0, -460, 180, '255,240,160', 0.35 + 0.15 * Math.sin(t * 6));
    ctx.restore();
  }
  function pinguino(ctx, x, y, s, t, seed) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 3 + seed) * 0.08);
    for (const d of [-1, 1]) { ctx.save(); ctx.translate(d * 70, -110); ctx.rotate(d * (0.3 + Math.abs(Math.sin(t * 8)) * 0.5)); G.ellipse(ctx, d * 10, 40, 22, 60, { fill: '#1E1E26', lw: 5, seed: seed + d }); ctx.restore(); }
    G.ellipse(ctx, 0, -100, 80, 110, { fill: '#1E1E26', lw: 6, seed: seed + 2 });
    G.ellipse(ctx, 0, -80, 52, 84, { fill: '#F4F4EC', lw: 0, seed: seed + 3 });
    for (const d of [-1, 1]) { G.ellipse(ctx, d * 22, -160, 12, 14, { fill: '#fff', lw: 3, seed: seed + 4 + d }); G.ellipse(ctx, d * 22, -158, 6, 7, { fill: '#111', lw: 0, seed: seed + 6 + d }); }
    G.poly(ctx, [[-16, -138], [16, -138], [0, -112]], { fill: '#F29A2E', lw: 4, seed: seed + 8 });
    for (const d of [-1, 1]) G.ellipse(ctx, d * 34, 6, 30, 12, { fill: '#F29A2E', lw: 4, seed: seed + 9 + d });
    ctx.restore();
  }
  // valija marrón. o.abierta 0-1 (tapa), o.dentro(ctx) dibuja lo de adentro
  function valija(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.tiembla ? Math.sin(t * 30) * 0.03 : 0);
    if (o.dentro) o.dentro(ctx);
    G.rrect(ctx, -170, -150, 340, 150, 20, { fill: '#9A6A3A', lw: 7, seed: seed + 1 });
    const ab = o.abierta || 0;
    ctx.save(); ctx.translate(-170, -150); ctx.rotate(-ab * 1.9); G.rrect(ctx, 0, -30, 340, 40, 14, { fill: '#B07A44', lw: 7, seed: seed + 2 });
    G.line(ctx, [[140, -30], [150, -66], [190, -66], [200, -30]], { lw: 9, seed: seed + 3 }); ctx.restore();
    G.rrect(ctx, -110, -110, 24, 90, 6, { fill: '#5A3A1A', lw: 3, seed: seed + 4 }); G.rrect(ctx, 86, -110, 24, 90, 6, { fill: '#5A3A1A', lw: 3, seed: seed + 5 });
    ctx.restore();
  }
  function vaca(ctx, x, y, s, t, seed, risa = 0) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const sh = risa * Math.sin(t * 28) * 8; ctx.translate(sh, -risa * Math.abs(Math.sin(t * 14)) * 10);
    for (const lx of [-90, -40, 50, 100]) G.limb(ctx, [[lx, 60], [lx + (risa ? Math.sin(t * 20 + lx) * 12 : 0), 140]], { color: '#fff', lw: 30, ink: '#111', outline: 5, seed: seed + lx });
    G.ellipse(ctx, 0, 0, 150, 90, { fill: '#fff', lw: 7, seed: seed + 1 });
    G.ellipse(ctx, -50, -20, 40, 30, { fill: '#222', lw: 0, seed: seed + 2 }); G.ellipse(ctx, 60, 20, 34, 24, { fill: '#222', lw: 0, seed: seed + 3 });
    G.ellipse(ctx, 0, 70, 30, 18, { fill: '#FFB4C8', lw: 4, seed: seed + 4 });
    ctx.save(); ctx.translate(170, -50); ctx.rotate(risa * Math.sin(t * 14) * 0.15);
    for (const d of [-1, 1]) G.poly(ctx, [[d * 20, -50], [d * 40, -90], [d * 50, -40]], { fill: '#E8E0C8', lw: 4, seed: seed + 5 + d });
    G.ellipse(ctx, 0, 0, 70, 56, { fill: '#fff', lw: 6, seed: seed + 8 }); G.ellipse(ctx, 40, 20, 40, 28, { fill: '#FFB4C8', lw: 5, seed: seed + 9 });
    if (risa > 0.3) { G.line(ctx, [[-25, -25], [-10, -32], [5, -25]], { lw: 5, seed: seed + 10 }); G.ellipse(ctx, 40, 44, 20, 12 + 6 * Math.abs(Math.sin(t * 14)), { fill: '#5A1A2A', lw: 4, seed: seed + 11 }); }
    else G.ellipse(ctx, -10, -20, 8, 10, { fill: '#111', lw: 0, seed: seed + 12 });
    ctx.restore();
    if (risa > 0.3) for (let i = 0; i < 3; i++) { const p = (t * 1.5 + i / 3) % 1; C.text(ctx, 'JA', 200 + i * 40 + p * 80, -140 - p * 140 - i * 30, { size: 56, color: '#FFD22E', stroke: '#0b1030', strokeW: 8, alpha: 1 - p }); }
    ctx.restore();
  }
  // burbuja de audio de WhatsApp que se estira
  function audio(ctx, t, t0, x, y, k, minutos) {
    if (k <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
    G.rrect(ctx, -300, -60, 600, 120, 60, { fill: '#DCF8C6', lw: 6, seed: 500 });
    G.poly(ctx, [[-230, -24], [-190, 0], [-230, 24]], { fill: '#4A8A5A', lw: 3, seed: 501 });
    for (let i = 0; i < 22; i++) { const h = 12 + Math.abs(Math.sin(i * 1.7 + t * 6)) * 34; G.rrect(ctx, -160 + i * 16, -h / 2, 8, h, 4, { fill: i / 22 < ((t - t0) * 0.3) % 1 ? '#2A7A4A' : '#9AC8A8', lw: 0, seed: 510 + i }); }
    C.text(ctx, `${minutos}:00`, 220, 16, { size: 40, color: '#2A5A3A', shadow: false });
    ctx.restore();
  }
  C.film([
    function problema(ctx, t) {
      punch(ctx, t, [ev.heladera, ev.ex]);
      C.bg(ctx, '#8AC8F0', '#F4D8A0');
      G.poly(ctx, [[-100, 1240], [1180, 1230], [1180, 2000], [-100, 2000]], { fill: '#7AA84A', lw: 6, seed: 20 });
      casa(ctx, 740, 1240, 1.0, t, { abierta: out(t, ev.vive - 0.3, 0.4) });
      // la heladera camina hasta la casa y se pone al lado de tu ex
      const k = out(t, ev.heladera - 0.6, 1.6);
      const llego = t > ev.vive;
      heladera(ctx, lerp(-160, 470, k), 1260, 0.75, t, 30, { walk: !llego, mira: 1, feliz: llego });
      if (t > ev.ex - 0.3) C.person(ctx, 900, 1260, 0.85 * pop(t, ev.ex - 0.3, 0.4), { pose: 'stand', gesture: 'wave', mouth: 'smile', style: EX });
      if (t > ev.ex) corazones(ctx, t, 690, 820);
      C.pill(ctx, t, ev.tranq, 'que no cunda el pánico', CX, 640, '#FFD22E');
      return ['Si tu heladera', 'se fue con *tu ex*'];
    },
    function mayoria(ctx, t) {
      punch(ctx, t, [ev.mamertos]);
      living(ctx, t);
      // tres personas, todas mandando audio
      for (let i = 0; i < 3; i++) C.person(ctx, 220 + i * 320, 1270, 0.72 * pop(t, ev.mayoria - 0.2 + i * 0.12, 0.4), { pose: 'stand', gesture: 'phone', mouth: { open: 0.5 + 0.5 * Math.abs(Math.sin(t * 9 + i)), talking: true }, style: { shirt: ['#3E6FB0', '#E8A030', '#5AA84A'][i] } });
      const k = out(t, ev.audio - 0.2, 0.4);
      const min = t < ev.veinte ? Math.max(1, Math.floor((t - ev.audio) * 6)) : 20;
      audio(ctx, t, ev.audio, CX, 760, k, Math.min(20, min));
      cartel(ctx, t, ev.mamertos, 'MAMERTOS', CX, 960, '#D8303A', 440, 60);
      return ['La mayoría', 'manda un *audio*'];
    },
    function error(ctx, t, a, b, d) {
      // primer plano mirando a cámara, serio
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
      punch(ctx, t, [ev.valija, ev.puerta]);
      C.bg(ctx, '#8AC8F0', '#F4D8A0');
      G.poly(ctx, [[-100, 1240], [1180, 1230], [1180, 2000], [-100, 2000]], { fill: '#7AA84A', lw: 6, seed: 120 });
      casa(ctx, 800, 1240, 0.95, t, {});
      paso(ctx, t, ev.primero, 1);
      // el pingüino se mete, se cierra la valija y se desliza hasta la puerta
      const ab = 1 - out(t, ev.valija - 0.1, 0.35);
      const mv = out(t, ev.puerta - 0.5, 0.7);
      const sumido = clamp((t - ev.pinguino) / 0.6);
      valija(ctx, lerp(330, 790, mv), 1250 - Math.abs(Math.sin(mv * Math.PI)) * 120, 0.9, t, 130, {
        abierta: t < ev.pinguino ? 1 : ab, tiembla: t > ev.valija,
        dentro: (c) => { if (t > ev.pinguino - 0.3 && ab > 0.05) pinguino(c, 0, -60 + 40 * (1 - ab) - 60 * (1 - sumido), 0.8 * pop(t, ev.pinguino - 0.3, 0.4), t, 140); },
      });
      if (t > ev.valija && mv < 0.05) C.text(ctx, '¡cuac!', 330, 1000 + Math.sin(t * 8) * 10, { size: 60, color: '#fff', stroke: '#0b1030', strokeW: 10 });
      C.pill(ctx, t, ev.puerta, 'en la puerta de tu ex', CX, 640, '#19B8B2');
      return ['Paso 1:', 'pingüino en *valija*'];
    },
    function paso2(ctx, t) {
      punch(ctx, t, [ev.vaca, ev.freezer]);
      C.bg(ctx, '#BEE6F8', '#F8E8B8');
      G.poly(ctx, [[-100, 1240], [1180, 1230], [1180, 2000], [-100, 2000]], { fill: '#8AB85A', lw: 6, seed: 220 });
      for (let i = 0; i < 6; i++) G.line(ctx, [[60 + i * 190, 1250], [60 + i * 190 + Math.sin(t * 2 + i) * 15, 1205]], { color: '#4A6A2A', lw: 8, seed: 230 + i });
      paso(ctx, t, ev.segundo, 2);
      const risa = t > ev.cosquillas ? 1 : 0;
      vaca(ctx, 640, 1080, 1.05 * pop(t, ev.vaca - 0.6, 0.4), t, 240, risa);
      // vos con una pluma
      const px = 300, py = 1280;
      C.person(ctx, px, py, 0.8, { pose: 'stand', handR: [px + 160, py - 320 + Math.sin(t * 20) * 20], mouth: 'flat', brows: 'determined', style: YO });
      ctx.save(); ctx.translate(px + 170, py - 330 + Math.sin(t * 20) * 20); ctx.rotate(-0.6 + Math.sin(t * 20) * 0.3);
      G.ellipse(ctx, 0, -40, 18, 60, { fill: '#F4F4EC', lw: 4, seed: 250 }); G.line(ctx, [[0, -100], [0, 30]], { lw: 4, seed: 251 }); ctx.restore();
      // la vaca escupe un freezer
      if (t > ev.freezer - 0.2) { const k = out(t, ev.freezer - 0.2, 0.6); ctx.save(); ctx.translate(lerp(820, 300, k), lerp(1000, 820, k) - Math.sin(k * Math.PI) * 220); ctx.rotate(k * 6.3 + t);
        G.rrect(ctx, -80, -70, 160, 140, 16, { fill: '#EEF2F8', lw: 7, seed: 260 }); G.rrect(ctx, 40, -40, 12, 60, 6, { fill: '#9AA4B4', lw: 3, seed: 261 }); for (let a = 0; a < 3; a++) { const r = a * Math.PI / 3; G.line(ctx, [[-10 - Math.cos(r) * 34, 4 - Math.sin(r) * 34], [-10 + Math.cos(r) * 34, 4 + Math.sin(r) * 34]], { color: '#5FB8FF', lw: 7, seed: 262 + a }); } ctx.restore(); }
      C.pill(ctx, t, ev.freezer, 'te devuelve el freezer', 640, 1250, '#5FB8FF');
      return ['Paso 2:', 'cosquillas a una *vaca*'];
    },
    function paso3(ctx, t) {
      punch(ctx, t, [ev.caballo]);
      living(ctx, t, '#2A1A4A', '#5A3A6A', '#4A3A5A');
      paso(ctx, t, ev.tercero, 3);
      heladera(ctx, 820, 1260, 0.8, t, 330, { luz: t > ev.lucecita - 0.2, abierta: 0.35 * out(t, ev.lucecita - 0.2, 0.4), mira: -1, feliz: t > ev.caballo });
      // a caballo, con el anillo en alto
      const k = out(t, ev.tercero - 0.1, 1.4);
      const hx = lerp(-300, 380, k);
      const hr = Ch.horse(ctx, { x: hx, y: 1270, s: 0.85, walk: k < 1 ? t * 8 : Math.sin(t * 3) * 0.3, facing: 1, color: '#8A5A3A', seed: 340 });
      const seat = (hr && hr.seat) || [hx, 1000];
      C.person(ctx, seat[0], seat[1], 0.75, { pose: 'sit', handR: [seat[0] + 140, seat[1] - 300], mouth: 'flat', brows: 'determined', style: YO });
      if (t > ev.casamiento - 0.2) { ctx.save(); ctx.translate(seat[0] + 150, seat[1] - 330); ctx.scale(pop(t, ev.casamiento - 0.2, 0.4), pop(t, ev.casamiento - 0.2, 0.4));
        G.rrect(ctx, -34, -20, 68, 44, 8, { fill: '#C8303A', lw: 5, seed: 350 }); G.ellipse(ctx, 0, -34, 18, 18, { fill: 'rgba(0,0,0,0)', lw: 7, color: '#F2C230', seed: 351 });
        G.star(ctx, 10, -54, 14 + 4 * Math.sin(t * 8), { fill: '#fff', rot: t * 2 }); ctx.restore(); }
      if (t > ev.caballo) corazones(ctx, t, 820, 760, 4);
      C.pill(ctx, t, ev.lucecita, 'a la lucecita, no a la heladera', CX, 1250, '#FFD22E');
      cartel(ctx, t, ev.caballo, '¡A CABALLO!', 620, 700, '#D8303A', 420, 56);
      return ['Paso 3:', 'casamiento *a caballo*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.adentro, ev.gil]);
      living(ctx, t);
      // la heladera entra a casa, se abre y adentro está tu ex
      const k = out(t, ev.listo - 0.2, 1.0);
      const ab = out(t, ev.adentro - 0.4, 0.4);
      heladera(ctx, lerp(1300, 560, k), 1260, 0.95, t, 430, { walk: k < 1, abierta: ab, ex: true, mira: -1, feliz: true });
      C.person(ctx, 200, 1270, 0.8, { pose: 'stand', mouth: t > ev.adentro ? 'o' : 'smile', eyes: t > ev.adentro ? 'wide' : 'normal', gesture: t > ev.gil ? 'facepalm' : undefined, style: YO });
      cartel(ctx, t, ev.vuelve, 'VOLVIÓ', 760, 680, '#19B8B2', 340, 60);
      if (t > ev.adentro) C.pill(ctx, t, ev.adentro, 'tu ex vive adentro', CX, 1250, '#FF5FA8');
      return ['Listo:', 'tu ex vive *adentro*'];
    },
  ]);
})();
