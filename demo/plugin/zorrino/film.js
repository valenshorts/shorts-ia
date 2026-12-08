// El zorrino. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    chorro: cue(0, 'chorro'), tres: cue(0, 'tres'), cara: cue(0, 'cara'),
    olor: cue(1, 'olor'), kilometro: cue(1, 'kilómetro'), perfume: cue(1, 'perfume'),
    caballero: cue(2, 'caballero'), avisa: cue(2, 'avisa'), pisotea: cue(2, 'Pisotea'), bufa: cue(2, 'bufa'), manos: cue(2, 'manos'), payaso: cue(2, 'payaso'),
    cinco: cue(3, 'cinco'), diez: cue(3, 'diez'), recargar: cue(3, 'recargar'), cargador: cue(3, 'cargador'),
    tomate: cue(4, 'tomate'), nariz: cue(4, 'nariz'), cagaron: cue(4, 'cagaron'),
    buho: cue(5, 'búho'), olfato: cue(5, 'olfato'), morfa: cue(5, 'morfa'),
    manos6: cue(6, 'manos'), raja: cue(6, 'rajá'), advertencia: cue(6, 'advertencia'),
  };
  const BK = '#1E1E26', WH = '#F4F4EC';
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
  // zorrino de costado mirando a la derecha. o.vertical 0-1 (parado de manos), o.chorro 0-1 (sale hacia la izquierda), o.pisa, o.ojos, o.bufa
  function zorrino(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s);
    const v = o.vertical || 0;
    ctx.translate(110 * v, 0); ctx.rotate(-v * 1.35); ctx.translate(-110 * v, 0);
    const st = o.pisa ? Math.abs(Math.sin(t * 12)) * 30 : 0;
    for (const [lx, ph] of [[-80, 0], [-40, 2], [70, 1], [110, 3]]) G.limb(ctx, [[lx, 30], [lx + Math.sin(t * 2 + ph) * 4, 90 - (lx > 0 ? st : 0)]], { color: BK, lw: 26, outline: '#000' });
    // cola peluda
    const tw = Math.sin(t * 2.5 + seed) * 0.15;
    ctx.save(); ctx.translate(-120, -20); ctx.rotate(-0.4 + tw);
    G.ellipse(ctx, -40, -110, 70, 130, { fill: BK, lw: 6, seed: seed + 1 });
    G.ellipse(ctx, -40, -120, 28, 100, { fill: WH, lw: 0, seed: seed + 2 });
    ctx.restore();
    // chorro
    const ch = o.chorro || 0;
    if (ch > 0) { const L = 620 * ch, pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push([-150 - u * L, 10 - Math.sin(u * Math.PI) * 80 * ch + Math.sin(u * 10 + t * 10) * 8]); }
      ctx.save(); ctx.globalAlpha = 0.85; G.line(ctx, pts, { color: '#C8E040', lw: 26, seed: seed + 3 }); ctx.restore();
      for (let k = 0; k < 8; k++) { const p = (t * 2.5 + k / 8) % 1; G.ellipse(ctx, -150 - p * L, 10 - Math.sin(p * Math.PI) * 80 * ch + Math.sin(k * 2) * 20, 12, 10, { fill: '#E8F060', lw: 0, seed: seed + 4 + k, alpha: 1 - p * 0.5 }); } }
    // cuerpo
    G.ellipse(ctx, 0, 0, 150, 80, { fill: BK, lw: 6, seed: seed + 20 });
    G.poly(ctx, [[150, -50], [40, -70], [-140, -40], [-140, -20], [40, -44], [150, -30]], { fill: WH, lw: 0, seed: seed + 21 });
    // cabeza
    ctx.save(); ctx.translate(150, -10 + Math.sin(t * 3 + seed) * 3);
    G.ellipse(ctx, 0, 0, 62, 50, { fill: BK, lw: 6, seed: seed + 30 });
    G.poly(ctx, [[40, -10], [100, 10], [40, 30]], { fill: BK, lw: 5, seed: seed + 31 }); G.ellipse(ctx, 98, 10, 12, 10, { fill: '#E88A8A', lw: 3, seed: seed + 32 });
    G.rrect(ctx, -6, -46, 12, 70, 6, { fill: WH, lw: 0, seed: seed + 33 });
    G.ellipse(ctx, -20, -44, 14, 16, { fill: BK, lw: 4, seed: seed + 34 });
    ojo(ctx, 26, -12, 10, t, seed + 35, { cerrado: o.ojos === 'sleep' });
    if (o.bufa) for (let k = 0; k < 3; k++) { const p = (t * 2 + k / 3) % 1; G.ellipse(ctx, 110 + p * 60, 10 - k * 10, 10 * (1 - p) + 4, 8 * (1 - p) + 3, { fill: 'rgba(255,255,255,0.6)', lw: 2, seed: seed + 36 + k }); }
    ctx.restore();
    ctx.restore();
  }
  // nube de olor verde
  function nube(ctx, t, x, y, r, k = 1) { if (k <= 0) return; ctx.save(); ctx.globalAlpha = 0.45 * k;
    for (let i = 0; i < 7; i++) { const a = i * 0.9 + t * 0.4; G.ellipse(ctx, x + Math.cos(a) * r * 0.6, y + Math.sin(a) * r * 0.35, r * 0.5, r * 0.35, { fill: '#B8D840', lw: 3, seed: 700 + i }); } ctx.restore(); }
  function buho(ctx, x, y, s, t, seed, ataca = 0) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2) * 0.05);
    for (const d of [-1, 1]) G.poly(ctx, [[d * 40, -40], [d * (90 + 160 * ataca), -60 - 60 * ataca + Math.sin(t * 10) * 30 * ataca], [d * 80, 60]], { fill: '#6A4A2A', lw: 5, seed: seed + d });
    G.ellipse(ctx, 0, 0, 90, 110, { fill: '#8A6A3A', lw: 6, seed: seed + 2 });
    G.ellipse(ctx, 0, 30, 54, 64, { fill: '#D8C098', lw: 0, seed: seed + 3 });
    for (const d of [-1, 1]) { G.poly(ctx, [[d * 30, -90], [d * 60, -150], [d * 70, -80]], { fill: '#6A4A2A', lw: 4, seed: seed + 4 + d }); G.ellipse(ctx, d * 34, -40, 30, 30, { fill: '#F2C230', lw: 4, seed: seed + 6 + d }); G.ellipse(ctx, d * 34, -40, 12, 12, { fill: '#111', lw: 0, seed: seed + 8 + d }); }
    G.poly(ctx, [[-12, -14], [12, -14], [0, 14]], { fill: '#3A2A1A', lw: 3, seed: seed + 10 });
    ctx.restore();
  }
  const campo = (ctx, t, top = '#F4B060', bot = '#7A5AA0') => { cielo(ctx, t, top, bot); fondo(ctx, t, '#6A8A3A', 1230);
    for (let i = 0; i < 8; i++) G.line(ctx, [[60 + i * 140, 1240], [60 + i * 140 + Math.sin(t * 2 + i) * 15, 1190]], { color: '#4A6A2A', lw: 8, seed: 990 + i }); };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.chorro, ev.cara]);
      campo(ctx, t);
      zorrino(ctx, 760, 1110, 1.2 * pop(t, -0.1, 0.5), t, 10, { chorro: out(t, ev.chorro - 0.1, 0.5) });
      C.person(ctx, 160, 1220, 0.85, { pose: 'stand', style: { shirt: '#3E6FB0' } });
      if (t > ev.cara) nube(ctx, t, 170, 880, 160, fade(t, ev.cara, 0.3));
      C.count(ctx, t, ev.tres - 0.2, 3, 480, 760, { size: 120, suf: ' metros', dur: 0.4 });
      C.pill(ctx, t, ev.cara, 'apunta a la cara', CX, 1250, '#C8E040');
      return ['El zorrino', 'te apunta a la *cara*'];
    },
    function olorEsc(ctx2, t) {
      const ctx = ctx2; punch(ctx, t, [ev.kilometro, ev.perfume]);
      campo(ctx, t, '#8AC8F0', '#C8E0A0');
      // nube que se expande sobre un pueblito
      for (let i = 0; i < 5; i++) { const hx = 160 + i * 190; G.rrect(ctx, hx - 60, 1110, 120, 110, 6, { fill: ['#F4EDE0', '#E8C8A0'][i % 2], lw: 5, seed: 40 + i }); G.poly(ctx, [[hx - 75, 1110], [hx, 1050], [hx + 75, 1110]], { fill: '#C8503A', lw: 5, seed: 46 + i }); }
      const ex = out(t, ev.olor - 0.2, 2.5);
      nube(ctx, t, CX, 1000, 120 + 500 * ex, 1);
      zorrino(ctx, CX, 1180, 0.45, t, 60, {});
      // flecha de 1 km
      if (t > ev.kilometro - 0.2) { const k = out(t, ev.kilometro - 0.2, 0.6); G.line(ctx, [[CX, 760], [CX + 420 * k, 760]], { color: '#FFD22E', lw: 10, seed: 70 }); G.line(ctx, [[CX, 760], [CX - 420 * k, 760]], { color: '#FFD22E', lw: 10, seed: 71 });
        C.text(ctx, '+1 km', CX, 730, { size: 90, color: '#FFD22E', stroke: '#0b1030', strokeW: 10 }); }
      C.pill(ctx, t, ev.perfume, 'perfume de la concha de la lora', CX, 640, '#C8E040');
      return ['Se siente a más', 'de *un kilómetro*'];
    },
    function avisa(ctx, t) {
      punch(ctx, t, [ev.pisotea, ev.manos]);
      campo(ctx, t);
      const vt = out(t, ev.manos - 0.2, 0.5);
      zorrino(ctx, CX - 20, 1110, 1.15, t, 90, { pisa: t > ev.pisotea && t < ev.manos, bufa: t > ev.bufa && t < ev.manos + 0.3, vertical: vt });
      if (t > ev.pisotea && t < ev.manos) for (let i = 0; i < 4; i++) { const p = (t * 3 + i / 4) % 1; G.ellipse(ctx, CX + 100 + i * 30, 1210 - p * 30, 14 * (1 - p), 8 * (1 - p), { fill: '#B88A5A', lw: 2, seed: 100 + i }); }
      if (t > ev.caballero - 0.2) { const k = pop(t, ev.caballero - 0.2, 0.4); ctx.save(); ctx.translate(CX + 180, 870 - 120 * vt); ctx.scale(k, k); ctx.rotate(-0.1);
        G.rrect(ctx, -60, -20, 120, 30, 8, { fill: BK, lw: 4, seed: 110 }); G.rrect(ctx, -40, -90, 80, 80, 10, { fill: BK, lw: 4, seed: 111 }); ctx.restore(); }
      C.pill(ctx, t, ev.avisa, 'antes de tirar, avisa', CX, 640, '#FFD22E');
      C.pill(ctx, t, ev.payaso, 'se para de manos', CX, 1250, '#FF5FA8');
      return ['Es un caballero:', 'primero *avisa*'];
    },
    function balas(ctx, t) {
      punch(ctx, t, [ev.cinco, ev.diez]);
      C.bg(ctx, '#3A3A4A', '#101018');
      zorrino(ctx, 640, 1120, 1.0, t, 130, { chorro: t < ev.diez ? 0.35 + 0.25 * Math.abs(Math.sin(t * 5)) : 0, ojos: t > ev.recargar ? 'sleep' : undefined });
      // balas que se gastan
      const usadas = t < ev.cinco ? 0 : Math.min(6, Math.floor((t - ev.cinco) * 4));
      for (let i = 0; i < 6; i++) { ctx.save(); ctx.translate(180 + i * 70, 700); ctx.globalAlpha = i < 6 - usadas ? 1 : 0.2;
        G.rrect(ctx, -18, -50, 36, 90, 16, { fill: '#C8E040', lw: 4, seed: 140 + i }); ctx.restore(); }
      // calendario de 10 días
      if (t > ev.diez - 0.2) { const k = pop(t, ev.diez - 0.2, 0.4); ctx.save(); ctx.translate(860, 760); ctx.scale(k, k);
        G.rrect(ctx, -110, -100, 220, 200, 16, { fill: '#F4F7FB', lw: 6, seed: 150 }); G.rrect(ctx, -110, -100, 220, 50, 16, { fill: '#D8303A', lw: 6, seed: 151 });
        const d = Math.min(10, 1 + Math.floor((t - ev.diez) * 5)); C.text(ctx, String(d), 0, 60, { size: 90, color: '#0b1030', shadow: false }); ctx.restore(); }
      C.pill(ctx, t, ev.cinco, '5 o 6 tiros', 360, 820, '#C8E040');
      C.pill(ctx, t, ev.recargar, '10 días para recargar', CX, 1250, '#D8303A');
      return ['Unos cinco o seis tiros', 'y *diez días* de recarga'];
    },
    function tomate(ctx, t) {
      punch(ctx, t, [ev.tomate, ev.cagaron]);
      C.bg(ctx, '#E8F4F8', '#A8C8D8');
      // bañadera
      G.rrect(ctx, 160, 1060, 760, 200, 80, { fill: '#F4F7FB', lw: 8, seed: 170 });
      G.rrect(ctx, 200, 1060, 680, 70, 30, { fill: '#E8503A', lw: 0, seed: 171 });
      C.person(ctx, CX, 1180, 0.8, { pose: 'stand', style: { shirt: '#E8503A' } });
      nube(ctx, t, CX, 820, 140, 0.8);
      // lata de tomate
      ctx.save(); ctx.translate(850, 860); ctx.rotate(-0.9 + Math.sin(t * 3) * 0.1);
      G.rrect(ctx, -50, -80, 100, 160, 14, { fill: '#D8303A', lw: 6, seed: 180 }); G.rrect(ctx, -50, -30, 100, 60, 4, { fill: '#F4F7FB', lw: 3, seed: 181 }); ctx.restore();
      for (let i = 0; i < 6; i++) { const p = (t * 1.6 + i / 6) % 1; G.ellipse(ctx, 780 - p * 160, 880 + p * 160, 10, 10, { fill: '#E8503A', lw: 0, seed: 190 + i }); }
      if (t > ev.nariz) { const k = pop(t, ev.nariz, 0.4); ctx.save(); ctx.translate(260, 760); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 60, 80, { fill: '#E9B48A', lw: 6, seed: 200 }); C.text(ctx, 'z', 60 + Math.sin(t * 3) * 10, -60, { size: 60, color: '#fff' }); ctx.restore(); }
      cartel(ctx, t, ev.cagaron, 'TE CAGARON', CX, 640, '#D8303A', 400, 56);
      C.pill(ctx, t, ev.tomate, 'el tomate no sirve', CX, 1250, '#E8503A');
      return ['El jugo de tomate', '*no sirve*'];
    },
    function enemigo(ctx, t) {
      punch(ctx, t, [ev.buho, ev.morfa]);
      C.bg(ctx, '#1A2A4A', '#060A18');
      G.ellipse(ctx, 860, 660, 60, 60, { fill: '#F4EDC0', lw: 5, seed: 220 });
      fondo(ctx, t, '#2A3A20', 1230);
      const at = out(t, ev.morfa - 0.4, 0.6);
      zorrino(ctx, 600, 1120, 0.95, t, 230, { chorro: t > ev.olfato ? 0.5 + 0.2 * Math.sin(t * 6) : 0 });
      buho(ctx, lerp(260, 600, at), lerp(780, 980, at), 1.0, t, 240, at);
      if (t > ev.olfato - 0.2) { const k = pop(t, ev.olfato - 0.2, 0.4); ctx.save(); ctx.translate(260, 1110); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 40, 30, { fill: '#C8A080', lw: 5, seed: 250 }); G.line(ctx, [[-60, -50], [60, 50]], { color: '#D8303A', lw: 12, seed: 251 }); ctx.restore(); }
      C.pill(ctx, t, ev.buho, 'su peor enemigo', 300, 640, '#F2C230');
      C.pill(ctx, t, ev.morfa, 'se lo morfa igual', 760, 1250, '#D8303A');
      return ['El búho', 'casi no tiene *olfato*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.raja, ev.advertencia]);
      C.bg(ctx, '#2A1A4A', '#0A0618');
      rays(ctx, t, '#C8E040', 0.12);
      zorrino(ctx, 700, 1110, 1.05, t, 300, { vertical: 0.85 + 0.1 * Math.sin(t * 3) });
      const rk = out(t, ev.raja, 0.9);
      C.person(ctx, lerp(260, -200, rk), 1220, 0.85, { pose: 'stand', style: { shirt: '#3E6FB0' } });
      cartel(ctx, t, ev.raja, '¡RAJÁ!', 360, 700, '#D8303A', 320, 64);
      C.pill(ctx, t, ev.advertencia, 'última advertencia', CX, 1250, '#C8E040');
      return ['Si se para de manos', '*rajá*'];
    },
  ]);
})();
