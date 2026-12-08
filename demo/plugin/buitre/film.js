// El buitre. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    mea: cue(0, 'mea'), patas: cue(0, 'patas'), cochino: cue(0, 'cochino'),
    calor: cue(1, 'calor'), liquida: cue(1, 'líquida'), secarse: cue(1, 'secarse'), aire: cue(1, 'Aire'),
    cabeza: cue(2, 'cabeza'), podridos: cue(2, 'podridos'), pelada: cue(2, 'pelada'),
    acido: cue(3, 'ácido'), antrax: cue(3, 'ántrax'), nada: cue(3, 'nada'),
    molestas: cue(4, 'molestás'), vomita: cue(4, 'vomita'), cara: cue(4, 'cara'),
    condor: cue(5, 'cóndor'), cinco: cue(5, 'cinco'), ciento: cue(5, 'ciento'), aletear: cue(5, 'aletear'), vago: cue(5, 'vago'),
    cadaveres: cue(6, 'cadáveres'), respeta: cue(6, 'respetá'), limpia: cue(6, 'limpia'),
  };
  const BK = '#2A2228', BKD = '#14101A', HEAD = '#D85A4A';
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
  // buitre parado mirando a la derecha. o.patas 0-1 (blancas de caca), o.agacha 0-1, o.vomito 0-1, o.ojos, o.alas 0-1 (abiertas)
  function buitre(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const br = Math.sin(t * 2 + seed) * 4, ag = o.agacha || 0, al = o.alas || 0;
    // patas
    if (!al) for (const lx of [-30, 30]) { G.limb(ctx, [[lx, 80], [lx + 4, 210]], { color: '#C8B8A8', lw: 20, outline: '#5A4A3A' });
      const p = o.patas || 0; if (p > 0) { G.limb(ctx, [[lx, 90], [lx + 4, 90 + 120 * p]], { color: '#F4F4EC', lw: 24, outline: '#B8B8A8' });
        for (let k = 0; k < 2; k++) { const d = ((t * 0.8 + k * 0.5 + lx) % 1); G.ellipse(ctx, lx + 6, 100 + d * 110 * p, 6, 9, { fill: '#FFFFFF', lw: 2, seed: seed + 2 + k, alpha: 1 - d }); } }
      G.line(ctx, [[lx - 20, 214], [lx + 30, 214]], { color: '#5A4A3A', lw: 8, seed: seed + 5 }); }
    // alas
    for (const d of [-1, 1]) { ctx.save(); ctx.translate(d * 20, -10);
      if (al > 0) { const fl = Math.sin(t * 1.2 + d) * 10;
        G.poly(ctx, [[0, -30], [d * 360, -50 + fl], [d * 420, -10 + fl], [d * 380, 20 + fl], [d * 300, 30 + fl], [0, 50]], { fill: d > 0 ? BK : BKD, lw: 6, seed: seed + 10 + d });
        for (let k = 0; k < 4; k++) G.line(ctx, [[d * (340 + k * 20), 10 + fl], [d * (370 + k * 22), 40 + fl]], { color: BK, lw: 8, seed: seed + 16 + k });
        if (o.condor) G.poly(ctx, [[d * 120, -10], [d * 300, -30 + fl], [d * 310, 20 + fl], [d * 130, 30]], { fill: '#E8E8E0', lw: 4, seed: seed + 14 + d }); }
      else { ctx.rotate(d * (-0.2 + Math.sin(t * 3 + seed) * 0.05));
        G.poly(ctx, [[0, -20], [d * 80, 40], [d * 60, 140], [0, 110]], { fill: d > 0 ? BK : BKD, lw: 6, seed: seed + 10 + d }); }
      ctx.restore(); }
    // cuerpo
    G.ellipse(ctx, 0, 20 + br, 110, 120, { fill: BK, lw: 7, seed: seed + 20 });
    // cuello pelado y cabeza
    ctx.save(); ctx.translate(40, -80 + br); ctx.rotate(ag * 1.2);
    if (o.condor) G.ellipse(ctx, 0, 10, 60, 30, { fill: '#F4F4EC', lw: 5, seed: seed + 30 });
    else G.ellipse(ctx, -10, 10, 56, 30, { fill: '#5A4A44', lw: 5, seed: seed + 30 });
    G.limb(ctx, [[0, 0], [30, -60]], { color: o.condor ? '#5A5050' : HEAD, lw: 40, outline: '#6A2A22' });
    G.ellipse(ctx, 50, -80, 48, 38, { fill: o.condor ? '#5A5050' : HEAD, lw: 6, seed: seed + 31 });
    G.poly(ctx, [[85, -95], [130, -80], [125, -55], [100, -60], [85, -65]], { fill: '#F4EDD8', lw: 5, seed: seed + 32 });
    G.poly(ctx, [[120, -60], [130, -48], [118, -50]], { fill: '#F4EDD8', lw: 3, seed: seed + 33 });
    ojo(ctx, 52, -90, 11, t, seed + 34, { cerrado: o.ojos === 'sleep' });
    const v = o.vomito || 0;
    if (v > 0) for (let k = 0; k < 10; k++) { const p = ((t * 2 + k / 10) % 1) * v; G.ellipse(ctx, 130 + p * 420, -60 + Math.sin(k * 3) * 40 * p + p * p * 120, 16 + k % 3 * 5, 12, { fill: ['#9AAA3A', '#C8A04A', '#7A8A2A'][k % 3], lw: 3, seed: seed + 40 + k }); }
    ctx.restore();
    ctx.restore();
  }
  // cadáver (vaca dibujito con X en los ojos)
  function cadaver(ctx, x, y, s, t, seed) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (const lx of [-90, -40, 40, 90]) G.limb(ctx, [[lx, -40], [lx + Math.sin(t + lx) * 4, -150]], { color: '#F4EDE0', lw: 26, outline: '#6A5A4A' });
    G.ellipse(ctx, 0, 0, 170, 70, { fill: '#F4EDE0', lw: 6, seed });
    G.ellipse(ctx, -50, -10, 50, 30, { fill: '#3A2A22', lw: 0, seed: seed + 1 }); G.ellipse(ctx, 70, 20, 40, 22, { fill: '#3A2A22', lw: 0, seed: seed + 2 });
    G.ellipse(ctx, 190, 10, 60, 45, { fill: '#F4EDE0', lw: 6, seed: seed + 3 });
    G.line(ctx, [[180, -10], [200, 10]], { lw: 5, seed: seed + 4 }); G.line(ctx, [[200, -10], [180, 10]], { lw: 5, seed: seed + 5 });
    ctx.restore();
    olor(ctx, t, x, y - 60, 3, '#8ACB3A', 150);
    for (let i = 0; i < 3; i++) { const a = t * 3 + i * 2.1; G.ellipse(ctx, x + Math.cos(a) * 120, y - 130 + Math.sin(a * 1.4) * 40, 6, 6, { fill: '#111', lw: 0, seed: seed + 10 + i }); }
  }
  const desierto = (ctx, t, top = '#F4B860', bot = '#F4D8A0') => { cielo(ctx, t, top, bot); fondo(ctx, t, '#D8A860', 1250); };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.patas, ev.cochino]);
      desierto(ctx, t);
      buitre(ctx, CX, 1000, 1.35 * pop(t, -0.1, 0.5), t, 10, { patas: out(t, ev.patas - 0.2, 0.8) });
      C.pill(ctx, t, ev.mea, 'se mea y se caga', CX, 640, '#F4F4EC');
      C.pill(ctx, t, ev.patas, 'en las patas, a propósito', CX, 1250, '#8ACB3A');
      return ['El buitre', 'se caga en las *patas*'];
    },
    function calor(ctx, t) {
      punch(ctx, t, [ev.liquida, ev.aire]);
      const hot = 1 - fade(t, ev.secarse, 1.2);
      cielo(ctx, t, hot > 0.5 ? '#F48A40' : '#7AC8F0', '#F4D8A0'); fondo(ctx, t, '#D8A860', 1250);
      G.ellipse(ctx, 200, 680, 80, 80, { fill: '#FFD22E', lw: 6, seed: 50 }); rays(ctx, t, '#FFD22E', 0.1 * hot, 680);
      buitre(ctx, 600, 1000, 1.2, t, 40, { patas: out(t, ev.liquida - 0.3, 0.6) });
      // termómetro que baja
      ctx.save(); ctx.translate(900, 900);
      G.rrect(ctx, -26, -200, 52, 280, 26, { fill: '#F4F7FB', lw: 6, seed: 60 }); G.ellipse(ctx, 0, 100, 48, 48, { fill: '#D8303A', lw: 6, seed: 61 });
      const lv = 0.2 + 0.75 * hot + 0.03 * Math.sin(t * 5); G.rrect(ctx, -12, 70 - 260 * lv, 24, 260 * lv, 12, { fill: '#D8303A', lw: 0, seed: 62 }); ctx.restore();
      if (t > ev.aire) for (let i = 0; i < 4; i++) { const p = (t * 0.9 + i / 4) % 1; G.line(ctx, [[480 + p * 30, 1180 - i * 20], [560 + p * 30, 1170 - i * 20 + Math.sin(t * 6 + i) * 10]], { color: '#BFF0FF', lw: 7, seed: 70 + i, alpha: 1 - p }); }
      C.pill(ctx, t, ev.calor, 'cuando hace calor', 320, 1250, '#F48A40');
      C.pill(ctx, t, ev.aire, 'aire acondicionado', 640, 640, '#7FD4FF');
      return ['Se refresca', 'con su *caca*'];
    },
    function pelado(ctx, t) {
      punch(ctx, t, [ev.podridos, ev.pelada]);
      desierto(ctx, t, '#C8A070', '#E8C890');
      cadaver(ctx, 330, 1150, 1.0, t, 100);
      const ag = t > ev.cabeza ? 0.5 + 0.35 * Math.abs(Math.sin(t * 2.5)) : 0;
      buitre(ctx, 740, 960, 1.15, t, 120, { agacha: ag });
      if (t > ev.pelada) { ctx.save(); const k = pop(t, ev.pelada, 0.4); ctx.translate(800, 680); ctx.scale(k, k); G.ellipse(ctx, 0, 0, 90, 70, { fill: HEAD, lw: 6, seed: 130 });
        G.ellipse(ctx, -20, -30, 30, 12, { fill: 'rgba(255,255,255,0.7)', lw: 0, seed: 131 }); C.text(ctx, '0 plumas', 0, 120, { size: 44, color: '#fff', stroke: '#0b1030', strokeW: 8 }); ctx.restore(); }
      C.pill(ctx, t, ev.podridos, 'cabeza adentro del podrido', CX, 1250, '#8ACB3A');
      return ['Cabeza pelada', 'para meterla en *lo podrido*'];
    },
    function acido(ctx, t) {
      punch(ctx, t, [ev.acido, ev.antrax]);
      C.bg(ctx, '#2A4A1A', '#0A1806');
      rays(ctx, t, '#9BE05A', 0.06 + 0.08 * fade(t, ev.acido));
      buitre(ctx, 330, 1020, 1.1, t, 150, {});
      // panza con ácido burbujeante
      const k = pop(t, ev.acido - 0.2, 0.4);
      if (k > 0) { ctx.save(); ctx.translate(780, 960); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 190, 170, { fill: '#F2C8B0', lw: 7, seed: 160 });
        G.ellipse(ctx, 0, 50 + Math.sin(t * 3) * 6, 160, 90, { fill: '#9BE05A', lw: 4, seed: 161 });
        for (let i = 0; i < 7; i++) { const p = (t * 0.8 + i / 7) % 1; G.ellipse(ctx, -110 + i * 36, 90 - p * 120, 10, 10, { fill: '#D8FFA0', lw: 2, seed: 162 + i, alpha: 1 - p }); }
        if (t > ev.antrax) { const mk = 1 - out(t, ev.antrax + 0.5, 1.2); for (let i = 0; i < 4; i++) { ctx.save(); ctx.globalAlpha = mk; ctx.translate(-80 + i * 55, 20 + Math.sin(t * 4 + i) * 10); ctx.rotate(t * 2 + i);
          G.rrect(ctx, -26, -10, 52, 20, 10, { fill: '#7A5AD8', lw: 3, seed: 170 + i }); ctx.restore(); } }
        ctx.restore(); }
      C.pill(ctx, t, ev.antrax, 'come carne con ántrax', 780, 700, '#7A5AD8');
      C.pill(ctx, t, ev.nada, 'y no le pasa nada', CX, 1250, '#9BE05A');
      return ['Ácido en la panza', 'que *mata el ántrax*'];
    },
    function vomita(ctx, t) {
      punch(ctx, t, [ev.vomita, ev.cara]);
      desierto(ctx, t);
      buitre(ctx, 300, 1000, 1.15, t, 190, { vomito: out(t, ev.vomita - 0.1, 0.4) });
      // persona que lo molesta con un palito
      const sp = t > ev.cara ? 1 : 0;
      C.person(ctx, 840, 1180, 0.95, { pose: 'stand' });
      G.line(ctx, [[790, 960], [560, 900 + Math.sin(t * 8) * 20 * (1 - sp)]], { color: '#8A5A2A', lw: 10, seed: 200 });
      if (sp) { for (let i = 0; i < 6; i++) G.ellipse(ctx, 830 + Math.cos(i) * 40, 830 + Math.sin(i * 2) * 30, 18, 14, { fill: ['#9AAA3A', '#C8A04A'][i % 2], lw: 3, seed: 210 + i }); }
      C.pill(ctx, t, ev.molestas, 'si lo molestás', 820, 640, '#F48A40');
      C.pill(ctx, t, ev.cara, 'carne podrida a la cara', CX, 1250, '#9AAA3A');
      return ['Te vomita', '*encima*'];
    },
    function condor(ctx, t) {
      punch(ctx, t, [ev.cinco, ev.ciento]);
      cielo(ctx, t, '#4A8AD8', '#BFE0F4');
      // montañas de los Andes
      for (let i = 0; i < 4; i++) { const bx = ((i * 380 - t * 60) % 1520 + 1520) % 1520 - 220;
        G.poly(ctx, [[bx - 260, 1340], [bx, 960 - (i % 2) * 120], [bx + 260, 1340]], { fill: '#7A7A8A', lw: 6, seed: 230 + i }); G.poly(ctx, [[bx - 70, 1040 - (i % 2) * 120 + 70], [bx, 960 - (i % 2) * 120], [bx + 70, 1040 - (i % 2) * 120 + 70]], { fill: '#F4F7FB', lw: 4, seed: 236 + i }); }
      buitre(ctx, CX, 780 + Math.sin(t * 0.8) * 30, 0.8, t, 240, { alas: 1, condor: true, ojos: t > ev.vago ? 'sleep' : undefined });
      ctx.save(); ctx.globalAlpha = 1; ctx.restore();
      C.count(ctx, t, ev.ciento - 0.2, 170, 300, 1180, { size: 110, suf: ' km' });
      C.count(ctx, t, ev.cinco - 0.2, 5, 820, 1180, { size: 110, suf: ' h' });
      C.pill(ctx, t, ev.aletear, 'sin aletear una vez', CX, 1250, '#FFD22E');
      return ['El cóndor andino', '*sin aletear*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.respeta]);
      C.bg(ctx, '#2A1A4A', '#0A0618');
      rays(ctx, t, '#FFD22E', 0.1 + 0.08 * fade(t, ev.respeta));
      buitre(ctx, CX, 1040, 1.1, t, 300, { patas: 1 });
      // medallita de limpiador
      if (t > ev.respeta - 0.2) { const k = pop(t, ev.respeta - 0.2, 0.4); ctx.save(); ctx.translate(CX, 690); ctx.scale(k, k); ctx.rotate(Math.sin(t * 2.5) * 0.05);
        G.rrect(ctx, -300, -70, 600, 140, 26, { fill: '#F4F7FB', lw: 7, seed: 310 }); C.text(ctx, 'EMPLEADO DEL MES', 0, 22, { size: 54, color: '#0b1030', shadow: false }); ctx.restore(); confeti(ctx, t, ev.respeta); }
      C.pill(ctx, t, ev.cadaveres, 'sin él, todo podrido', CX, 1250, '#8ACB3A');
      return ['Respetá al que', 'limpia tu *mierda*'];
    },
  ]);
})();
