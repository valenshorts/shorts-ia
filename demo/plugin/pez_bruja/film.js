// El pez bruja. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    baboso: cue(0, 'baboso'), tocas: cue(0, 'tocás'), litro: cue(0, 'litro'), segundo: cue(0, 'segundo'),
    baba: cue(1, 'baba'), diez: cue(1, 'diez'), agallas: cue(1, 'agallas'), tiburon: cue(1, 'tiburón'), moco: cue(1, 'moco'),
    nudo: cue(2, 'nudo'), corre: cue(2, 'corre'), limpia: cue(2, 'limpia'),
    muertos: cue(3, 'muertos'), cadaver: cue(3, 'cadáver'), vacia: cue(3, 'vacía'), okupa: cue(3, 'okupa'),
    absorbe: cue(4, 'absorbe'), piel: cue(4, 'piel'),
    volco: cue(5, 'volcó'), camion: cue(5, 'camión'), autos: cue(5, 'autos'), baba5: cue(5, 'baba'),
    corea: cue(6, 'Corea'), parrilla: cue(6, 'parrilla'), asco: cue(6, 'asco'), cagon: cue(6, 'cagón'),
  };
  const PK = '#C89098', PKD = '#8A5A60';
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
  // pez bruja: anguila rosada. (x,y) = cabeza, mira a la derecha. o.nudo 0-1 (posición del nudo a lo largo del cuerpo), o.len, o.baba 0-1, o.boca
  function bruja(ctx, x, y, s, t, seed, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s);
    const L = o.len || 520, N = 26, pts = [];
    for (let i = 0; i <= N; i++) { const u = i / N; pts.push([-u * L, Math.sin(u * 7 - t * 5 + seed) * 30 * u]); }
    if (o.nudo !== undefined) { const c = Math.floor(lerp(4, N - 4, o.nudo)); const [cx, cy] = pts[c];
      const loop = []; for (let k = 0; k <= 14; k++) { const a = k / 14 * Math.PI * 2; loop.push([cx + Math.sin(a) * 60 - 20 * Math.sin(a * 0.5), cy - 60 + Math.cos(a) * 60]); }
      pts.splice(c, 1, ...loop); }
    const bb = o.baba || 0;
    if (bb > 0) { ctx.save(); ctx.globalAlpha = 0.45; for (let k = 0; k < 9; k++) { const p = pts[Math.floor(k / 9 * (pts.length - 1))];
      G.ellipse(ctx, p[0] + Math.sin(t * 2 + k) * 20, p[1] + Math.cos(t * 2.3 + k) * 20, 90 * bb + 20, 70 * bb + 20, { fill: '#E8F4C8', lw: 3, seed: seed + 60 + k }); } ctx.restore(); }
    G.line(ctx, pts, { color: PKD, lw: 74, seed: seed + 1 });
    G.line(ctx, pts, { color: PK, lw: 60, seed: seed + 2 });
    for (let i = 3; i < Math.min(pts.length, 24); i += 2) G.ellipse(ctx, pts[i][0], pts[i][1] + 22, 4, 4, { fill: '#FFF8E8', lw: 0, seed: seed + 3 + i });
    // cabeza con bigotes
    G.ellipse(ctx, 10, 0, 50, 36, { fill: PK, lw: 6, seed: seed + 30 });
    for (let k = 0; k < 4; k++) G.line(ctx, [[50, -10 + k * 8], [80 + Math.sin(t * 6 + k) * 8, -24 + k * 16]], { color: PKD, lw: 5, seed: seed + 31 + k });
    G.ellipse(ctx, 16, -12, 5, 5, { fill: '#3A2A2A', lw: 0, seed: seed + 36 });
    if (o.boca) { G.ellipse(ctx, 50, 12, 12, 10 + 6 * Math.abs(Math.sin(t * 10)), { fill: '#5A1A28', lw: 3, seed: seed + 37 }); }
    ctx.restore();
  }
  function tiburon(ctx, x, y, s, t, seed, ahogo = 0) {
    ctx.save(); ctx.translate(x, y); ctx.scale(-s, s); ctx.rotate(Math.sin(t * 2) * 0.05 + ahogo * 0.4);
    G.poly(ctx, [[-180, 0], [-260, -70 + Math.sin(t * 6) * 10], [-240, 0], [-260, 70 + Math.sin(t * 6) * 10]], { fill: '#6A7A8A', lw: 5, seed: seed + 1 });
    G.ellipse(ctx, 0, 0, 200, 70, { fill: '#7A8A9A', lw: 6, seed });
    G.poly(ctx, [[-20, -60], [20, -140], [60, -60]], { fill: '#6A7A8A', lw: 5, seed: seed + 2 });
    G.poly(ctx, [[-150, 30], [190, 30], [150, 60], [-120, 60]], { fill: '#E8EEF4', lw: 4, seed: seed + 3 });
    for (let k = 0; k < 3; k++) G.line(ctx, [[60 + k * 18, -20], [56 + k * 18, 20]], { lw: 4, seed: seed + 4 + k });
    if (ahogo > 0) { ctx.save(); ctx.globalAlpha = 0.7; G.ellipse(ctx, 120, 10, 120 * ahogo, 70 * ahogo, { fill: '#E8F4C8', lw: 4, seed: seed + 10 }); ctx.restore();
      G.line(ctx, [[140, -30], [160, -10]], { lw: 5, seed: seed + 11 }); G.line(ctx, [[160, -30], [140, -10]], { lw: 5, seed: seed + 12 }); }
    else { G.ellipse(ctx, 150, -20, 10, 10, { fill: '#111', lw: 0, seed: seed + 13 }); }
    G.line(ctx, [[150, 30], [195, 15]], { lw: 5, seed: seed + 14 });
    ctx.restore();
  }
  function camion(ctx, x, y, s, t, rot) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.rrect(ctx, -260, -140, 380, 180, 12, { fill: '#E8EEF4', lw: 7, seed: 300 });
    G.rrect(ctx, 130, -90, 140, 130, 18, { fill: '#D8303A', lw: 7, seed: 301 }); G.rrect(ctx, 180, -70, 70, 50, 8, { fill: '#BFE6FF', lw: 4, seed: 302 });
    for (const wx of [-180, 0, 200]) G.ellipse(ctx, wx, 50, 40, 40, { fill: '#2A2A30', lw: 5, seed: 303 + wx });
    ctx.restore();
  }
  const fondoMar = (ctx, t) => { sea(ctx, t, '#2A4A6A', '#060E1E'); fondo(ctx, t, '#5A5A6A', 1260); };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.litro, ev.segundo]);
      fondoMar(ctx, t);
      rays(ctx, t, '#C8FF8A', 0.03 + 0.1 * fade(t, ev.litro));
      bruja(ctx, CX + 220, 960, 1.15 * pop(t, -0.1, 0.5), t, 10, { baba: out(t, ev.litro - 0.2, 0.5) });
      // mano que lo toca
      const hk = out(t, ev.tocas - 0.3, 0.4), back = out(t, ev.litro, 0.3);
      G.limb(ctx, [[CX - 100, lerp(300, 650, hk) - 200 * back - 250], [CX - 50, lerp(300, 650, hk) - 200 * back + 120]], { color: '#E9B48A', lw: 80, outline: '#7a4a30' });
      C.count(ctx, t, ev.litro - 0.1, 1, CX, 700, { size: 130, suf: ' litro', dur: 0.4 });
      C.pill(ctx, t, ev.segundo, 'en menos de un segundo', CX, 1250, '#C8FF8A');
      return ['El pez bruja larga', 'un litro de *moco*'];
    },
    function baba(ctx, t) {
      punch(ctx, t, [ev.diez, ev.agallas]);
      fondoMar(ctx, t);
      const ah = out(t, ev.agallas - 0.2, 0.8);
      tiburon(ctx, 720 + ah * 60, 900 + ah * 120, 1.1, t, 40, ah);
      bruja(ctx, 300, 1120, 0.8, t, 60, { baba: 0.6 + 0.4 * Math.sin(t * 2) });
      C.count(ctx, t, ev.diez - 0.2, 10000, 330, 720, { size: 110, pre: 'x', dur: 1.0 });
      C.pill(ctx, t, ev.agallas, 'le tapa las agallas', 740, 640, '#C8FF8A');
      C.pill(ctx, t, ev.moco, 'defensa de moco', CX, 1250, '#E8F4C8');
      return ['La baba crece', '*diez mil veces*'];
    },
    function nudo(ctx, t) {
      punch(ctx, t, [ev.nudo, ev.limpia]);
      fondoMar(ctx, t);
      const nk = t > ev.nudo - 0.2 ? clamp((t - ev.nudo + 0.2) / 2.5) : -1;
      bruja(ctx, 860, 1000, 1.1, t, 80, nk >= 0 ? { nudo: nk, baba: 0.6 * (1 - nk), len: 600 } : { baba: 0.6, len: 600 });
      for (let i = 0; i < 6; i++) { if (nk < 0.2) break; const p = (t * 0.6 + i / 6) % 1; G.ellipse(ctx, 200 - p * 120, 1000 + Math.sin(i * 2) * 60, 30 * (1 - p), 24 * (1 - p), { fill: 'rgba(232,244,200,0.6)', lw: 2, seed: 100 + i }); }
      cartel(ctx, t, ev.limpia, 'SE LIMPIA CON UN NUDO', CX, 680, '#7A5AD8', 640, 46);
      C.pill(ctx, t, ev.nudo, 'se hace un nudo', CX, 1250, '#C89098');
      return ['Se limpia', 'haciéndose un *nudo*'];
    },
    function cadaver(ctx, t) {
      punch(ctx, t, [ev.cadaver, ev.okupa]);
      fondoMar(ctx, t);
      // pescado muerto grande
      ctx.save(); ctx.translate(CX, 1080); const sh = Math.sin(t * 9) * 4 * fade(t, ev.cadaver);
      ctx.translate(sh, 0);
      G.poly(ctx, [[-300, 0], [-400, -90], [-400, 90]], { fill: '#8A9AA8', lw: 6, seed: 130 });
      G.ellipse(ctx, 0, 0, 320, 130, { fill: '#9AAAB8', lw: 7, seed: 131 });
      G.line(ctx, [[220, -40], [250, -10]], { lw: 6, seed: 132 }); G.line(ctx, [[250, -40], [220, -10]], { lw: 6, seed: 133 });
      const vac = out(t, ev.vacia, 1.2); if (vac > 0) for (let k = 0; k < 4; k++) G.line(ctx, [[-200 + k * 110, -110], [-160 + k * 110, 100]], { color: '#5A6A78', lw: 6, seed: 134 + k, alpha: vac });
      ctx.restore();
      // bruja que entra y sale
      const en = out(t, ev.cadaver - 0.3, 1.0);
      bruja(ctx, lerp(1200, 860, en), 1000 + Math.sin(t * 2) * 10, 0.7, t, 140, { flip: true, boca: true });
      for (let k = 0; k < 2; k++) { const kk = pop(t, ev.vacia + k * 0.4, 0.4); if (kk > 0) bruja(ctx, 280 + k * 160, 900 - k * 40, 0.4 * kk, t + k, 150 + k * 9, { flip: k % 2 === 1 }); }
      cartel(ctx, t, ev.okupa, 'OKUPA', CX, 720, '#D8303A', 300, 60);
      C.pill(ctx, t, ev.muertos, 'come muertos desde adentro', CX, 1250, '#9AAAB8');
      return ['Se mete en el cadáver', 'y lo *vacía*'];
    },
    function piel(ctx, t) {
      punch(ctx, t, [ev.piel]);
      fondoMar(ctx, t);
      rays(ctx, t, '#FFD22E', 0.08, 980);
      bruja(ctx, 820, 980, 1.2, t, 170, { len: 620 });
      // partículas de comida que entran por la piel
      for (let i = 0; i < 18; i++) { const p = (t * 0.7 + i / 18) % 1, a = i * 2.3, x0 = 520 + Math.cos(a) * 380, y0 = 980 + Math.sin(a) * 260;
        G.ellipse(ctx, lerp(x0, 520 + (i % 6) * 60, p), lerp(y0, 980, p), 8, 8, { fill: '#FFD22E', lw: 2, seed: 180 + i, alpha: 1 - p * 0.8 }); }
      cartel(ctx, t, ev.piel, 'COME POR LA PIEL', CX, 690, '#19B8B2', 520, 50);
      C.pill(ctx, t, ev.absorbe, 'absorbe comida', CX, 1250, '#FFD22E');
      return ['Absorbe comida', 'por la *piel*'];
    },
    function camion5(ctx, t) {
      punch(ctx, t, [ev.volco, ev.baba5]);
      cielo(ctx, t, '#7AA8D8', '#C8D8E8');
      G.poly(ctx, [[-100, 1150], [1180, 1150], [1180, 2000], [-100, 2000]], { fill: '#4A4E5A', lw: 6, seed: 200 });
      for (let i = 0; i < 5; i++) G.rrect(ctx, ((i * 260 - t * 0) % 1300) - 60, 1240, 120, 16, 6, { fill: '#F4F7FB', lw: 0, seed: 201 + i });
      const rot = out(t, ev.volco - 0.2, 0.5) * 1.3;
      camion(ctx, 330, 1060, 0.85, t, rot);
      // autos bañados
      for (let i = 0; i < 2; i++) { const cx = 720 + i * 230, cy = 1140;
        G.rrect(ctx, cx - 100, cy - 60, 200, 80, 20, { fill: ['#3E6FD8', '#F2C230'][i], lw: 6, seed: 210 + i }); G.ellipse(ctx, cx - 60, cy + 20, 26, 26, { fill: '#2A2A30', lw: 4, seed: 212 + i }); G.ellipse(ctx, cx + 60, cy + 20, 26, 26, { fill: '#2A2A30', lw: 4, seed: 214 + i });
        const b = out(t, ev.baba5 - 0.6, 1.0); if (b > 0) { ctx.save(); ctx.globalAlpha = 0.7; G.ellipse(ctx, cx, cy - 40, 130 * b, 70 * b, { fill: '#E8F4C8', lw: 4, seed: 216 + i }); ctx.restore(); } }
      if (rot > 0.5) for (let k = 0; k < 4; k++) bruja(ctx, 380 + k * 120, 1180 + Math.sin(t * 3 + k) * 10, 0.35, t + k, 220 + k * 5, { flip: k % 2 === 0, len: 400 });
      C.text(ctx, '2017', 300, 720, { size: 120, color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      C.pill(ctx, t, ev.camion, 'camión lleno de peces bruja', CX, 640, '#D8303A');
      return ['Volcó un camión', 'y bañó todo en *baba*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.parrilla, ev.asco]);
      C.bg(ctx, '#5A1A1A', '#1A0606');
      rays(ctx, t, '#FF8A3A', 0.1);
      // parrilla
      ctx.save(); ctx.translate(CX, 1150);
      G.rrect(ctx, -380, -20, 760, 40, 10, { fill: '#3A3E4A', lw: 6, seed: 250 });
      for (let i = 0; i < 9; i++) G.line(ctx, [[-340 + i * 85, -20], [-340 + i * 85, 20]], { color: '#9AA0AA', lw: 6, seed: 251 + i });
      ctx.restore();
      for (let i = 0; i < 6; i++) { const p = (t * 0.8 + i / 6) % 1; G.ellipse(ctx, 260 + i * 110, 1180 + 30 - p * 30, 18, 14, { fill: ['#FF8A3A', '#FFD22E'][i % 2], lw: 2, seed: 260 + i, alpha: 1 - p }); }
      bruja(ctx, CX + 280, 1110, 0.8, t, 270, { len: 520 });
      olor(ctx, t, CX, 1060, 4, '#F4F7FB', 200, 0.6);
      C.pill(ctx, t, ev.corea, 'en Corea, a la parrilla', CX, 640, '#FF8A3A');
      cartel(ctx, t, ev.cagon, 'CAGÓN', CX, 820, '#3E6FD8', 300, 60);
      return ['Y en Corea', 'se lo comen a la *parrilla*'];
    },
  ]);
})();
