// Formato "consejo absurdo" (aprobado 08/12): tu inodoro te habla en francés. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C, Ch = globalThis.Ch;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    inodoro: cue(0, 'inodoro'), frances: cue(0, 'francés'), tres: cue(0, 'tres'), calmate: cue(0, 'calmate'),
    mayoria: cue(1, 'mayoría'), cadena: cue(1, 'cadena'), boluda: cue(1, 'boluda'), zapallos: cue(1, 'zapallos'),
    esto: cue(2, 'esto'), error: cue(2, 'error'),
    primero: cue(3, 'primero'), pulpo: cue(3, 'pulpo'), bidet: cue(3, 'bidet'), traduzca: cue(3, 'traduzca'),
    segundo: cue(4, 'segundo'), medialunas: cue(4, 'medialunas'), paloma: cue(4, 'paloma'), contrato: cue(4, 'contrato'),
    tercero: cue(5, 'tercero'), himno: cue(5, 'himno'), ducha: cue(5, 'ducha'), patineta: cue(5, 'patineta'),
    listo: cue(6, 'listo'), castellano: cue(6, 'castellano'), frances6: cue(6, 'francés'), sorete: cue(6, 'sorete'),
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
  // baño de fondo: azulejos y vapor
  function banio(ctx, t, top = '#CFEAF0', bot = '#9AC8D4') {
    C.bg(ctx, top, bot);
    for (let r = 0; r < 6; r++) for (let c = 0; c < 6; c++) G.rrect(ctx, -20 + c * 190, 560 + r * 120, 180, 110, 6, { fill: (r + c) % 2 ? 'rgba(255,255,255,0.35)' : 'rgba(255,255,255,0.15)', lw: 2, seed: 400 + r * 6 + c });
    G.poly(ctx, [[-60, 1250], [1140, 1250], [1140, 2000], [-60, 2000]], { fill: '#E8E0D0', lw: 6, seed: 440 });
    for (let i = 0; i < 12; i++) { const x = (i * 157) % 1080 + Math.sin(t + i) * 30, y = 600 + ((i * 97 + t * 30) % 650);
      ctx.save(); ctx.globalAlpha = 0.3; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, 3 + (i % 3), 0, 7); ctx.fill(); ctx.restore(); }
  }
  // inodoro con cara en la mochila. origen = piso. o.habla (boca que se mueve), o.boina
  function inodoro(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2 + seed) * 0.02);
    G.rrect(ctx, -60, -150, 120, 150, 20, { fill: '#F4F7FB', lw: 7, seed: seed + 1 });
    G.ellipse(ctx, 40, -190, 180, 60, { fill: '#F4F7FB', lw: 7, seed: seed + 2 });
    G.ellipse(ctx, 40, -200, 140, 36, { fill: '#BFE6FF', lw: 4, seed: seed + 3 });
    G.rrect(ctx, -170, -520, 200, 300, 22, { fill: '#F4F7FB', lw: 7, seed: seed + 4 });
    G.rrect(ctx, -130, -500, 50, 20, 8, { fill: '#C8D0DA', lw: 3, seed: seed + 5 });
    const bl = Math.sin(t * 1.7 + seed) > 0.97 ? 0.1 : 1;
    for (const ex of [-110, -30]) { G.ellipse(ctx, ex, -400, 22, 22 * bl, { fill: '#fff', lw: 4, seed: seed + 6 + ex }); G.ellipse(ctx, ex + 4, -398, 9, 9 * bl, { fill: '#111', lw: 0, seed: seed + 7 + ex }); }
    if (o.bigote) { G.line(ctx, [[-110, -335], [-70, -350], [-30, -335]], { lw: 9, seed: seed + 8 }); }
    const m = o.habla ? Math.abs(Math.sin(t * 11)) : 0.15;
    G.ellipse(ctx, -70, -300, 40, 8 + 22 * m, { fill: '#5A1A2A', lw: 4, seed: seed + 9 });
    if (o.boina) { G.ellipse(ctx, -70, -530, 120, 34, { fill: '#2A2A3A', lw: 5, seed: seed + 10 }); G.line(ctx, [[-70, -560], [-66, -585]], { lw: 6, seed: seed + 11 }); }
    ctx.restore();
  }
  function globo(ctx, t, t0, txt, x, y, w = 360, col = '#fff') { if (t < t0) return; const k = pop(t, t0, 0.35);
    ctx.save(); ctx.translate(x, y + Math.sin(t * 3) * 6); ctx.scale(k, k);
    G.rrect(ctx, -w / 2, -60, w, 110, 40, { fill: col, lw: 6, seed: 470 }); G.poly(ctx, [[-30, 48], [-60, 100], [10, 48]], { fill: col, lw: 6, seed: 471 });
    C.text(ctx, txt, 0, 14, { size: 48, color: '#0b1030', shadow: false }); ctx.restore(); }
  function pulpo(ctx, x, y, s, t, seed) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (let i = 0; i < 6; i++) { const bx = (i - 2.5) * 40, pts = []; for (let j = 0; j <= 4; j++) { const f = j / 4; pts.push([bx + (i - 2.5) * 50 * f + Math.sin(t * 3 + i + f * 3) * 30 * f, 30 + 170 * f]); }
      G.limb(ctx, pts, { color: '#F08A4A', lw: 36, ink: '#A04A1A', outline: 5, seed: seed + i }); }
    G.ellipse(ctx, 0, -80, 150, 160, { fill: '#F08A4A', lw: 6, seed: seed + 10 });
    for (const d of [-1, 1]) { G.ellipse(ctx, d * 50, -70, 26, 26, { fill: '#fff', lw: 4, seed: seed + 11 + d }); G.ellipse(ctx, d * 50 + Math.sin(t) * 5, -68, 11, 11, { fill: '#111', lw: 0, seed: seed + 13 + d }); }
    // anteojos de traductor
    G.line(ctx, [[-24, -70], [24, -70]], { lw: 5, seed: seed + 15 });
    for (const d of [-1, 1]) G.ellipse(ctx, d * 50, -70, 36, 36, { fill: 'rgba(0,0,0,0)', lw: 6, seed: seed + 16 + d });
    ctx.restore();
  }
  function medialuna(ctx, x, y, s, rot, seed) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(rot);
    const pts = []; for (let i = 0; i <= 8; i++) { const a = Math.PI * (0.15 + 0.7 * i / 8); pts.push([Math.cos(a) * 60, -Math.sin(a) * 40 + 20]); }
    G.line(ctx, pts, { color: '#E0A040', lw: 34, seed });
    for (let i = 2; i < 7; i += 2) G.line(ctx, [[pts[i][0] - 6, pts[i][1] - 14], [pts[i][0] + 6, pts[i][1] + 14]], { color: '#A06020', lw: 4, seed: seed + i });
    ctx.restore();
  }
  function contrato(ctx, x, y, s, t, firmado, seed) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(-0.08 + Math.sin(t * 2) * 0.03);
    G.rrect(ctx, -120, -160, 240, 320, 10, { fill: '#FFFDF4', lw: 6, seed });
    C.text(ctx, 'CONTRATO', 0, -110, { size: 34, color: '#0b1030', shadow: false });
    for (let i = 0; i < 5; i++) G.line(ctx, [[-90, -60 + i * 34], [90 - (i % 2) * 40, -60 + i * 34]], { color: '#B8B8C8', lw: 5, seed: seed + i });
    if (firmado > 0) { const n = Math.floor(8 * firmado) + 2, pts = []; for (let i = 0; i < n; i++) pts.push([-70 + i * 16, 120 + Math.sin(i * 2.3) * 16]); G.line(ctx, pts, { color: '#2A4AC8', lw: 5, seed: seed + 9 }); }
    ctx.restore();
  }
  function nota(ctx, x, y, s, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 22, 16, { fill: '#0b1030', lw: 0, seed }); G.line(ctx, [[18, -4], [18, -80], [48, -64]], { lw: 7, seed: seed + 1 }); ctx.restore(); }
  C.film([
    function problema(ctx, t) {
      punch(ctx, t, [ev.inodoro, ev.frances]);
      banio(ctx, t, '#2A3A5A', '#5A6A8A');
      // reloj 3:00
      ctx.save(); ctx.translate(250, 760); G.ellipse(ctx, 0, 0, 90, 90, { fill: '#FFFDF4', lw: 6, seed: 480 }); G.line(ctx, [[0, 0], [0, -64]], { lw: 8, seed: 481 }); G.line(ctx, [[0, 0], [46, 0]], { lw: 8, seed: 482 }); ctx.restore();
      inodoro(ctx, 620, 1260, 1.0, t, 10, { habla: t > ev.inodoro, boina: t > ev.frances - 0.2, bigote: t > ev.frances - 0.2 });
      globo(ctx, t, ev.frances - 0.1, 'BONJOUR, MON AMI', 640, 640, 480);
      C.person(ctx, 220, 1270, 0.8, { pose: 'stand', eyes: t > ev.frances ? 'wide' : 'sleep', mouth: t > ev.frances ? 'o' : 'sleep', style: YO });
      C.pill(ctx, t, ev.calmate, 'calma', 250, 1250, '#FFD22E');
      return ['Si tu inodoro', 'te habla en *francés*'];
    },
    function mayoria(ctx, t) {
      punch(ctx, t, [ev.zapallos]);
      banio(ctx, t);
      inodoro(ctx, 700, 1260, 0.9, t, 60, { habla: true, boina: true, bigote: true });
      const k = out(t, ev.cadena - 0.1, 0.3);
      // cadena
      G.line(ctx, [[600, 700], [600, 820 + 30 * k]], { color: '#888', lw: 6, seed: 70 }); G.ellipse(ctx, 600, 840 + 30 * k, 16, 16, { fill: '#C8C8D0', lw: 4, seed: 71 });
      if (t > ev.cadena) for (let i = 0; i < 6; i++) { const p = ((t - ev.cadena) * 1.5 + i / 6) % 1; G.ellipse(ctx, 740 + Math.cos(p * 9 + i) * 80 * (1 - p), 1080 - p * 40, 14, 10, { fill: '#5FB8FF', lw: 2, seed: 72 + i }); }
      C.person(ctx, 300, 1270, 0.85, { pose: 'stand', handR: [430, 870 + 30 * k], look: -1, mouth: 'smirk', style: YO });
      if (t > ev.boluda) for (let i = 0; i < 2; i++) nota(ctx, 160 + i * 90, 880 + Math.sin(t * 4 + i) * 20, 0.8, 90 + i * 3);
      cartel(ctx, t, ev.zapallos, 'ZAPALLOS', CX, 720, '#D8303A', 420, 60);
      return ['La mayoría', 'tira la *cadena*'];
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
      punch(ctx, t, [ev.pulpo, ev.traduzca]);
      banio(ctx, t);
      paso(ctx, t, ev.primero, 1);
      inodoro(ctx, 820, 1260, 0.75, t, 130, { habla: true, boina: true, bigote: true });
      // bidet
      G.rrect(ctx, 370, 1110, 220, 150, 40, { fill: '#F4F7FB', lw: 7, seed: 140 }); G.ellipse(ctx, 480, 1110, 120, 34, { fill: '#BFE6FF', lw: 5, seed: 141 });
      pulpo(ctx, 480, 1000, 0.65 * pop(t, ev.pulpo - 0.3, 0.45), t, 150);
      globo(ctx, t, ev.traduzca - 0.1, 'DICE QUE TE QUIERE', 480, 680, 470, '#FFF6C8');
      C.pill(ctx, t, ev.bidet, 'en el bidet', 480, 1250, '#19B8B2');
      return ['Paso 1:', 'un *pulpo* traductor'];
    },
    function paso2(ctx, t) {
      punch(ctx, t, [ev.paloma, ev.contrato]);
      C.bg(ctx, '#BEE6F8', '#F8E8B8');
      G.poly(ctx, [[-100, 1240], [1180, 1230], [1180, 2000], [-100, 2000]], { fill: '#B8B0A0', lw: 6, seed: 220 });
      paso(ctx, t, ev.segundo, 2);
      C.person(ctx, 260, 1270, 0.8, { pose: 'stand', handR: [400, 1000], mouth: 'flat', brows: 'determined', style: YO });
      // medialunas que vuelan de la mano a la paloma
      if (t > ev.medialunas - 0.2) for (let i = 0; i < 4; i++) { const p = ((t - ev.medialunas) * 1.2 + i / 4) % 1; medialuna(ctx, lerp(420, 680, p), 990 - Math.sin(p * Math.PI) * 140, 0.8, t * 3 + i, 230 + i); }
      Ch.bird(ctx, { x: 720, y: 1120, s: 3.2 * pop(t, ev.paloma - 0.4, 0.4), color: '#9AA0B4', t, flap: t > ev.contrato ? 0 : Math.abs(Math.sin(t * 6)), facing: -1 });
      contrato(ctx, 820, 860, 0.9 * pop(t, ev.contrato - 0.2, 0.4), t, clamp((t - ev.contrato) / 0.8), 250);
      C.pill(ctx, t, ev.contrato, 'firmado y sellado', 820, 1250, '#FFD22E');
      return ['Paso 2:', 'medialunas a una *paloma*'];
    },
    function paso3(ctx, t) {
      punch(ctx, t, [ev.ducha, ev.patineta]);
      banio(ctx, t, '#2A1A4A', '#5A3A6A');
      paso(ctx, t, ev.tercero, 3);
      // ducha con cara
      G.line(ctx, [[820, 600], [820, 680], [700, 680]], { color: '#C0C0C8', lw: 12, seed: 320 });
      G.ellipse(ctx, 700, 700, 70, 26, { fill: '#D8D8E0', lw: 5, seed: 321 });
      for (let i = 0; i < 14; i++) { const p = (t * 1.4 + i * 0.07) % 1; G.line(ctx, [[650 + (i % 7) * 16, 730 + p * 500], [652 + (i % 7) * 16, 760 + p * 500]], { color: '#8FD8FF', lw: 4, seed: 330 + i }); }
      // vos en patineta cantando
      const k = out(t, ev.patineta - 0.4, 0.5), px = 380 + Math.sin(t * 2.2) * 120 * k;
      if (k > 0) { G.rrect(ctx, px - 110, 1240, 220, 22, 10, { fill: '#D8303A', lw: 5, seed: 340 }); for (const d of [-70, 70]) G.ellipse(ctx, px + d, 1272, 16, 16, { fill: '#222', lw: 3, seed: 341 + d }); }
      C.person(ctx, px, 1240 - 6 * k, 0.8, { pose: 'stand', gesture: 'mic', mouth: { open: Math.abs(Math.sin(t * 8)), talking: true }, eyes: 'closed', style: YO });
      for (let i = 0; i < 3; i++) { const p = (t * 0.8 + i / 3) % 1; nota(ctx, px + 80 + i * 40 + p * 100, 900 - p * 200, 0.9, 350 + i * 3); }
      C.pill(ctx, t, ev.himno, 'el himno, entero', 700, 1250, '#5FB8FF');
      cartel(ctx, t, ev.patineta, '¡EN PATINETA!', 560, 640, '#D8303A', 460, 54);
      return ['Paso 3:', 'el himno a la *ducha*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.frances6, ev.sorete]);
      banio(ctx, t);
      inodoro(ctx, 760, 1260, 0.95, t, 430, { habla: t < ev.frances6 });
      globo(ctx, t, ev.castellano - 0.1, '¿TODO BIEN, CHE?', 760, 640, 440);
      const fr = t > ev.frances6;
      C.person(ctx, 250, 1270, 0.85, { pose: 'stand', mouth: fr ? { open: Math.abs(Math.sin(t * 9)), talking: true } : 'smile', eyes: fr ? 'happy' : 'normal', style: Object.assign({}, YO, fr ? { headwear: 'cap', headwearColor: '#2A2A3A' } : {}) });
      if (fr) { globo(ctx, t, ev.frances6, 'OUI, OUI', 260, 780, 280, '#FFF6C8');
        ctx.save(); ctx.translate(380, 1050); ctx.rotate(-0.5 + Math.sin(t * 3) * 0.1); G.rrect(ctx, -20, -130, 40, 260, 20, { fill: '#E0A040', lw: 5, seed: 460 }); ctx.restore(); }
      C.pill(ctx, t, ev.sorete, 'ahora el francés sos vos', CX, 1250, '#FF5FA8');
      return ['Listo:', 'ahora el francés *sos vos*'];
    },
  ]);
})();
