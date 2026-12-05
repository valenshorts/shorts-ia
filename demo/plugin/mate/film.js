// La mateína es cafeína y la yerba es pariente del acebo. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    termo: cue(0, 'termo'), mate: cue(0, 'mate'), droga: cue(0, 'droga'), cafe: cue(0, 'café'),
    mateina: cue(1, 'mateína'), existe: cue(1, 'existe'), cafeina: cue(1, 'cafeína'), molecula: cue(1, 'molécula'), sano: cue(1, 'sano'),
    yerba: cue(2, 'yerba'), acebo: cue(2, 'acebo'), rojas: cue(2, 'rojas'), navidad: cue(2, 'navidad'), adorno: cue(2, 'adorno'),
    guarani: cue(3, 'guaraníes'), espanoles: cue(3, 'españoles'), jesuitas: cue(3, 'jesuitas'), chacras: cue(3, 'chacras'), chanta: cue(3, 'chanta'),
    argentino: cue(4, 'argentino'), kilos: cue(4, 'kilos'), bebe: cue(4, 'bebé'),
    lavado: cue(5, 'lavado'), forro: cue(5, 'forro'),
  };
  const VERDE = '#5FA83A', YERBA = '#7FB04A';
  // mate (calabaza) con yerba y bombilla. o.lavado = yerba pálida
  function mate(ctx, x, y, s, t, seed, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 2 + seed) * 0.05); ctx.scale(s, s);
    G.ellipse(ctx, 0, 40, 120, 130, { fill: o.color || '#8A5A32', lw: 7, seed });
    G.rrect(ctx, -70, 150, 140, 30, 12, { fill: '#C9A84A', lw: 6, seed: seed + 1 });
    G.ellipse(ctx, 0, -78, 92, 28, { fill: '#C9A84A', lw: 6, seed: seed + 2 });
    G.ellipse(ctx, 0, -80, 80, 22, { fill: o.lavado ? '#C8D49A' : YERBA, lw: 4, seed: seed + 3 });
    for (let i = 0; i < 6; i++) G.ellipse(ctx, -50 + i * 20, -82 + Math.sin(i * 2) * 6, 6, 4, { fill: o.lavado ? '#B4BE88' : '#4E8A2A', lw: 0, seed: seed + 4 + i });
    G.line(ctx, [[20, -80], [70, -230]], { color: '#C9CED8', lw: 14, seed: seed + 12 });
    G.rrect(ctx, 56, -250, 34, 24, 8, { fill: '#C9CED8', lw: 5, seed: seed + 13 });
    if (!o.lavado) for (let i = 0; i < 3; i++) { const p = (t * 0.7 + i / 3) % 1;
      G.line(ctx, [[-30 + i * 30, -110 - p * 120], [-20 + i * 30 + Math.sin(t * 3 + i) * 14, -150 - p * 140]], { color: '#fff', lw: 6, seed: seed + 20 + i, alpha: 0.5 * (1 - p) }); }
    ctx.restore();
  }
  function termo(ctx, x, y, s, t, seed) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 1.6 + seed) * 0.04); ctx.scale(s, s);
    G.rrect(ctx, -70, -200, 140, 400, 40, { fill: '#2E7AB8', lw: 7, seed });
    G.rrect(ctx, -60, -260, 120, 70, 20, { fill: '#C9CED8', lw: 6, seed: seed + 1 });
    G.rrect(ctx, 66, -120, 50, 180, 20, { fill: 'rgba(0,0,0,0)', lw: 10, seed: seed + 2 });
    G.rrect(ctx, -50, -60, 100, 120, 14, { fill: '#F4F7FB', lw: 4, seed: seed + 3 });
    ctx.restore();
  }
  // taza de café
  function taza(ctx, x, y, s, t, seed) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 2.2 + seed) * 0.05); ctx.scale(s, s);
    G.ellipse(ctx, 0, 110, 150, 26, { fill: '#F4F7FB', lw: 6, seed });
    G.poly(ctx, [[-110, -60], [110, -60], [80, 100], [-80, 100]], { fill: '#F4F7FB', lw: 7, seed: seed + 1 });
    G.ellipse(ctx, 0, -60, 110, 24, { fill: '#5A3418', lw: 5, seed: seed + 2 });
    G.ellipse(ctx, 130, 10, 40, 46, { fill: 'rgba(0,0,0,0)', lw: 12, seed: seed + 3 });
    for (let i = 0; i < 3; i++) { const p = (t * 0.7 + i / 3) % 1;
      G.line(ctx, [[-40 + i * 40, -90 - p * 110], [-30 + i * 40 + Math.sin(t * 3 + i) * 14, -130 - p * 130]], { color: '#fff', lw: 6, seed: seed + 10 + i, alpha: 0.5 * (1 - p) }); }
    ctx.restore();
  }
  // molécula de cafeína (dos anillos con átomos)
  function molecula(ctx, x, y, s, t, seed, glow) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 0.8) * 0.15); ctx.scale(s, s);
    const hex = [], pen = [];
    for (let i = 0; i < 6; i++) { const a = Math.PI / 6 + i * Math.PI / 3; hex.push([-70 + Math.cos(a) * 80, Math.sin(a) * 80]); }
    pen.push(hex[0], hex[5]);
    for (let i = 0; i < 3; i++) { const a = -Math.PI * 0.35 + i * Math.PI * 0.35; pen.push([60 + Math.cos(a) * 70, Math.sin(a) * 70]); }
    G.poly(ctx, hex, { fill: 'rgba(0,0,0,0)', lw: 8, seed });
    G.poly(ctx, [hex[0], [70, 60], [120, 0], [70, -60], hex[5]], { fill: 'rgba(0,0,0,0)', lw: 8, seed: seed + 1 });
    const atoms = hex.concat([[70, 60], [120, 0], [70, -60], [-70, -160], [-210, 40], [130, 110]]);
    G.line(ctx, [hex[4], [-70, -160]], { lw: 7, seed: seed + 2 }); G.line(ctx, [hex[2], [-210, 40]], { lw: 7, seed: seed + 3 }); G.line(ctx, [[70, 60], [130, 110]], { lw: 7, seed: seed + 4 });
    atoms.forEach((p, i) => { const r = 22 + 3 * Math.sin(t * 4 + i); G.ellipse(ctx, p[0], p[1], r, r, { fill: ['#2A2A2A', '#3E6FD8', '#D8303A', '#F4F7FB'][i % 4], lw: 4, seed: seed + 10 + i }); });
    ctx.restore();
    if (glow) C.glow(ctx, x, y, 260 * s, '255,210,80', 0.25 * glow);
  }
  // hoja de acebo (pinchuda) + bolitas rojas
  function acebo(ctx, x, y, s, t, seed, rot = 0) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot + Math.sin(t * 2 + seed) * 0.08); ctx.scale(s, s);
    for (const side of [-1, 1]) { ctx.save(); ctx.rotate(side * 0.6);
      const pts = []; for (let i = 0; i <= 8; i++) { const u = i / 8, w = Math.sin(u * Math.PI) * 55 + (i % 2 ? 22 : 0); pts.push([w, -u * 220]); }
      for (let i = 8; i >= 0; i--) { const u = i / 8, w = Math.sin(u * Math.PI) * 55 + (i % 2 ? 22 : 0); pts.push([-w, -u * 220]); }
      G.poly(ctx, pts, { fill: '#2F7A3A', lw: 6, seed: seed + (side > 0 ? 1 : 2) }); G.line(ctx, [[0, 0], [0, -210]], { color: '#1E5A28', lw: 4, seed: seed + 3 }); ctx.restore(); }
    for (let i = 0; i < 3; i++) G.ellipse(ctx, -24 + i * 24, 8 + (i % 2) * 18, 22, 22, { fill: '#D8303A', lw: 5, seed: seed + 5 + i });
    ctx.restore();
  }
  function arbolito(ctx, x, y, s, t, seed, k) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (let i = 0; i < 3; i++) G.poly(ctx, [[0, -380 + i * 110], [180 - i * 0 + i * 40, -170 + i * 110], [-180 - i * 40, -170 + i * 110]], { fill: '#2A8A4A', lw: 6, seed: seed + i });
    G.rrect(ctx, -30, 50, 60, 60, 6, { fill: '#7A4A30', lw: 5, seed: seed + 4 });
    G.star(ctx, 0, -390, 44, { fill: '#FFD22E', rot: t });
    for (let i = 0; i < 10; i++) { const bx = Math.sin(i * 2.3) * (60 + i * 12), by = -300 + i * 32, on = Math.sin(t * 5 + i) > 0;
      G.ellipse(ctx, bx, by, 14, 14, { fill: on ? ['#D8303A', '#FFD22E', '#3E8FD8'][i % 3] : '#555', lw: 3, seed: seed + 10 + i }); }
    if (k > 0) acebo(ctx, 70, -120, 0.35 * k, t, seed + 40, 0.4);
    ctx.restore();
  }
  function arbusto(ctx, x, y, s, t, seed) {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 2 + seed) * 3); ctx.scale(s, s);
    G.line(ctx, [[0, 0], [0, -60]], { color: '#6A4A2A', lw: 10, seed });
    for (let i = 0; i < 5; i++) G.ellipse(ctx, Math.cos(i * 1.3) * 40, -90 + Math.sin(i * 1.3) * 30, 48, 40, { fill: i % 2 ? '#4E9A3A' : '#5FB04A', lw: 4, seed: seed + 1 + i });
    ctx.restore();
  }
  function bebe(ctx, x, y, s, t, seed) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 3) * 0.06); ctx.scale(s, s);
    G.ellipse(ctx, 0, 80, 110, 100, { fill: '#F4F7FB', lw: 6, seed });
    G.ellipse(ctx, 0, -60, 90, 86, { fill: '#F2C49A', lw: 6, seed: seed + 1 });
    G.ellipse(ctx, -30, -66, 8, 10, { fill: '#222', lw: 0, seed: seed + 2 }); G.ellipse(ctx, 30, -66, 8, 10, { fill: '#222', lw: 0, seed: seed + 3 });
    G.ellipse(ctx, -50, -36, 16, 10, { fill: '#F49A9A', lw: 0, seed: seed + 4 }); G.ellipse(ctx, 50, -36, 16, 10, { fill: '#F49A9A', lw: 0, seed: seed + 5 });
    G.ellipse(ctx, 0, -24, 14, 10 + 4 * Math.sin(t * 6), { fill: '#7A2A2A', lw: 3, seed: seed + 6 });
    G.line(ctx, [[0, -146], [10, -170], [24, -160]], { lw: 5, seed: seed + 7 });
    ctx.restore();
  }
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.09 * e; sh += 14 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  const rays = (ctx, t, color, alpha = 0.12, cy = 960) => G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 });
  const tacha = (ctx, x, y, w, k, seed) => { if (k <= 0) return;
    G.line(ctx, [[x - w, y - w * 0.5], [lerp(x - w, x + w, k), lerp(y - w * 0.5, y + w * 0.5, k)]], { color: '#D8303A', lw: 16, seed });
    if (k > 0.5) { const k2 = (k - 0.5) * 2; G.line(ctx, [[x + w, y - w * 0.5], [lerp(x + w, x - w, k2), lerp(y - w * 0.5, y + w * 0.5, k2)]], { color: '#D8303A', lw: 16, seed: seed + 1 }); } };
  const hojas = (ctx, t, n, alpha) => { for (let i = 0; i < n; i++) { const p = (t * 0.25 + i * 0.137) % 1, x = (i * 173) % 1080 + Math.sin(t + i) * 40;
    ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, 520 + p * 900); ctx.rotate(t * 2 + i); G.ellipse(ctx, 0, 0, 16, 8, { fill: '#6FA83A', lw: 2, seed: 300 + i }); ctx.restore(); } };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.droga, ev.cafe]);
      C.bg(ctx, '#2A4A1A', '#0E1A08');
      rays(ctx, t, '#9AD05A', 0.06 + 0.08 * fade(t, ev.cafe));
      hojas(ctx, t, 16, 0.5);
      const k = out(t, ev.mate - 0.3, 0.6), sw = out(t, ev.cafe - 0.1, 0.5);
      termo(ctx, 230, 1040, 0.8 * pop(t, ev.termo - 0.2, 0.4), t, 10);
      mate(ctx, lerp(CX + 60, 380, sw), 1000 + Math.sin(t * 2.4) * 12, 1.3 * k - 0.35 * sw, t, 20);
      C.glow(ctx, 800, 960, 300, '255,180,90', 0.3 * sw);
      taza(ctx, lerp(1300, 790, sw), 990 + Math.sin(t * 2.1) * 12, 0.95, t, 40);
      if (sw > 0) C.text(ctx, '=', 590, 1010, { size: 160 * pop(t, ev.cafe, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      C.pill(ctx, t, ev.droga, 'la misma droga', CX, 1250, '#FFD22E');
      return ['Pará de scrollear:', 'tu mate es *café*'];
    },
    function dato1(ctx, t) {
      punch(ctx, t, [ev.existe, ev.cafeina, ev.sano]);
      C.bg(ctx, '#1A2A4A', '#080E1E');
      rays(ctx, t, '#19B8B2', 0.07);
      // cartel "MATEÍNA" que se tacha
      const mk = pop(t, ev.mateina - 0.2, 0.4);
      ctx.save(); ctx.translate(CX, 690); ctx.rotate(-0.05 + Math.sin(t * 2) * 0.03); ctx.scale(mk, mk);
      G.rrect(ctx, -260, -66, 520, 132, 24, { fill: '#F4F7FB', lw: 7, seed: 60 });
      C.text(ctx, 'MATEÍNA', 0, 26, { size: 80, color: '#2A6A2A', shadow: false });
      tacha(ctx, 0, 0, 230, out(t, ev.existe, 0.5), 61);
      ctx.restore();
      // molécula que gira con dos etiquetas: misma
      const g = fade(t, ev.molecula - 0.2);
      molecula(ctx, CX, 1020 + Math.sin(t * 1.5) * 14, 1.05 * pop(t, ev.cafeina - 0.3, 0.5), t, 70, g);
      C.pill(ctx, t, ev.cafeina, 'cafeína', 260, 1240, '#FFD22E');
      C.pill(ctx, t, ev.molecula, 'misma molécula', 780, 1240, '#19B8B2');
      // pibe haciéndose el sano
      const sk = out(t, ev.sano - 0.2, 0.5);
      if (sk > 0) { C.person(ctx, lerp(1250, 900, sk), 1200, 0.55, { pose: 'stand', eyes: 'happy', mouth: 'smirk', style: { shirt: '#5FA83A' } });
        G.heart(ctx, lerp(1250, 900, sk) + 10, 820 + Math.sin(t * 4) * 12, 0.9, { fill: '#5FA83A', lw: 4, seed: 90 }); }
      return ['La mateína no existe:', 'es *cafeína*'];
    },
    function dato2(ctx, t) {
      punch(ctx, t, [ev.acebo, ev.navidad, ev.adorno]);
      C.bg(ctx, '#3A0E14', '#14060A');
      rays(ctx, t, '#D8303A', 0.06 + 0.06 * fade(t, ev.navidad));
      // nieve
      for (let i = 0; i < 30; i++) { const p = (t * 0.15 + i * 0.0731) % 1; G.ellipse(ctx, (i * 151) % 1080 + Math.sin(t + i) * 30, 520 + p * 860, 6, 6, { fill: '#fff', lw: 0, seed: 200 + i, alpha: 0.6 }); }
      const nk = out(t, ev.navidad - 0.2, 0.6);
      // la rama de yerba y la de acebo, lado a lado: familia
      const yk = pop(t, ev.yerba - 0.2, 0.4);
      ctx.save(); ctx.translate(lerp(300, 200, nk), 980); ctx.scale(yk * (1 - 0.35 * nk), yk * (1 - 0.35 * nk)); ctx.rotate(Math.sin(t * 2) * 0.06);
      G.line(ctx, [[0, 140], [0, -160]], { color: '#6A4A2A', lw: 10, seed: 100 });
      for (let i = 0; i < 6; i++) { const sd = i % 2 ? 1 : -1; ctx.save(); ctx.translate(0, 100 - i * 50); ctx.rotate(sd * 0.9); G.ellipse(ctx, 0, -50, 26, 56, { fill: VERDE, lw: 5, seed: 101 + i }); ctx.restore(); }
      ctx.restore();
      acebo(ctx, lerp(780, 880, nk), 1060, 1.3 * pop(t, ev.acebo - 0.2, 0.45) * (1 - 0.4 * nk), t, 120);
      if (t > ev.acebo + 0.3 && nk < 1) G.heart(ctx, CX, 860 + Math.sin(t * 4) * 14, 1.2 * (1 - nk), { fill: '#FF5FA8', lw: 4, seed: 130 });
      C.pill(ctx, t, ev.yerba, 'yerba', 300, 680, '#5FA83A');
      C.pill(ctx, t, ev.acebo, 'acebo', 780, 680, '#D8303A');
      if (nk > 0) arbolito(ctx, CX, 1180, 0.95 * pop(t, ev.navidad - 0.2, 0.5), t, 140, fade(t, ev.adorno - 0.1, 0.4));
      C.pill(ctx, t, ev.adorno, 'misma familia', CX, 1250, '#FFD22E');
      return ['La yerba es pariente', 'del *acebo* navideño'];
    },
    function dato3(ctx, t) {
      punch(ctx, t, [ev.guarani, ev.jesuitas, ev.chanta]);
      C.bg(ctx, '#2A4A1A', '#0E1A08');
      C.glow(ctx, 860, 640, 260, '255,200,90', 0.5);
      G.ellipse(ctx, 860, 640, 80, 80, { fill: '#FFD22E', lw: 5, seed: 150 });
      // selva / chacra con arbustos de yerba en filas
      const ck = out(t, ev.chacras - 0.4, 0.8);
      for (let r = 0; r < 2; r++) for (let i = 0; i < 7; i++) { const k = clamp(ck * 7 - i); if (k > 0) arbusto(ctx, 100 + i * 150 + r * 75, 1150 + r * 90, 0.7 * k, t, 160 + r * 20 + i); }
      // indígena guaraní tomando de una calabaza
      const gk = out(t, ev.guarani - 0.2, 0.5), ek = out(t, ev.espanoles - 0.2, 0.6);
      C.person(ctx, lerp(-150, 300, gk), 1140, 0.7, { pose: 'stand', eyes: 'happy', mouth: 'smile', style: { shirt: '#C9A84A', skin: '#C08A5A' } });
      mate(ctx, lerp(-150, 300, gk) + 90, 960, 0.35, t, 170);
      // barco de los españoles que llega tarde
      ctx.save(); ctx.translate(lerp(1250, 820, ek), 860 + Math.sin(t * 2) * 10); ctx.rotate(Math.sin(t * 2) * 0.05);
      G.poly(ctx, [[-140, 0], [140, 0], [100, 60], [-100, 60]], { fill: '#7A4A30', lw: 6, seed: 180 });
      G.line(ctx, [[0, 0], [0, -170]], { color: '#5A3420', lw: 8, seed: 181 });
      G.poly(ctx, [[6, -160], [110, -110], [6, -40]], { fill: '#F4F7FB', lw: 5, seed: 182 });
      ctx.restore();
      if (ek > 0.5) C.pill(ctx, t, ev.espanoles, 'llegaron tarde', 800, 1000, '#ff5a3a');
      C.pill(ctx, t, ev.guarani, 'los guaraníes', 300, 700, '#FFD22E');
      C.pill(ctx, t, ev.jesuitas, 'jesuitas: chacras', CX, 1250, '#5FA83A');
      return ['Antes que los españoles', 'la tomaban los *guaraníes*'];
    },
    function dato4(ctx, t) {
      punch(ctx, t, [ev.kilos, ev.bebe]);
      C.bg(ctx, '#1A3A5A', '#08121E');
      rays(ctx, t, '#9AD05A', 0.08, 760);
      C.count(ctx, t, ev.argentino - 0.2, 6, 330, 760, { size: 230, dur: 1.0, pre: '+' });
      C.text(ctx, 'KG', 330, 850, { size: 70 * pop(t, ev.kilos - 0.2, 0.4), color: '#fff', stroke: '#0b1030', strokeW: 10 });
      C.pill(ctx, t, ev.kilos, 'por año, por cabeza', 330, 930, '#5FA83A');
      // paquetes de yerba que se apilan
      const pk = clamp((t - ev.argentino) / 1.4);
      for (let i = 0; i < 6; i++) { const k = pop(t, ev.argentino + i * 0.2, 0.35); if (k <= 0) continue;
        ctx.save(); ctx.translate(240 + (i % 3) * 110, 1250 - Math.floor(i / 3) * 130 + Math.sin(t * 3 + i) * 3); ctx.scale(k, k);
        G.rrect(ctx, -48, -60, 96, 120, 10, { fill: i % 2 ? '#E8C04A' : '#D8303A', lw: 5, seed: 220 + i });
        C.text(ctx, '1kg', 0, 14, { size: 30, color: '#0b1030', shadow: false }); ctx.restore(); }
      // balanza con un bebé del otro lado
      const bk = pop(t, ev.bebe - 0.2, 0.45), tilt = Math.sin(t * 2) * 0.05 * (1 - pk * 0.5);
      ctx.save(); ctx.translate(800, 1150); G.line(ctx, [[0, 130], [0, -60]], { lw: 10, seed: 240 }); ctx.rotate(tilt);
      G.line(ctx, [[-170, -60], [170, -60]], { lw: 10, seed: 241 });
      G.poly(ctx, [[-230, 20], [-110, 20], [-140, 50], [-200, 50]], { fill: '#C9CED8', lw: 5, seed: 242 });
      G.poly(ctx, [[110, 20], [230, 20], [200, 50], [140, 50]], { fill: '#C9CED8', lw: 5, seed: 243 });
      G.line(ctx, [[-170, -60], [-170, 20]], { lw: 4, seed: 244 }); G.line(ctx, [[170, -60], [170, 20]], { lw: 4, seed: 245 });
      G.rrect(ctx, -215, -60, 90, 80, 10, { fill: '#E8C04A', lw: 5, seed: 246 });
      C.text(ctx, '6kg', -170, -8, { size: 30, color: '#0b1030', shadow: false });
      if (bk > 0) bebe(ctx, 170, -60, 0.6 * bk, t, 250);
      ctx.restore();
      C.pill(ctx, t, ev.bebe, 'un bebé de 6 meses', 800, 880, '#FF5FA8');
      return ['Cada argentino toma', '*6 kilos* por año'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.lavado, ev.forro]);
      C.bg(ctx, '#3A3A2A', '#12120A');
      rays(ctx, t, '#C8D49A', 0.08 + 0.06 * fade(t, ev.forro));
      // el Profe triste con el mate lavado
      C.person(ctx, 380, 1250, 0.95, { pose: 'stand', eyes: t > ev.forro ? 'closed' : 'worried', mouth: t > ev.forro ? 'grin' : 'wavy', brows: 'worried', style: { shirt: '#3E6FB0' } });
      const lk = pop(t, ev.lavado - 0.25, 0.45);
      mate(ctx, 720, 1030 + Math.sin(t * 3) * 10, 0.9 * lk, t, 300, { lavado: true, color: '#9A7A52' });
      for (let i = 0; i < 4; i++) { const p = (t * 0.5 + i / 4) % 1; G.ellipse(ctx, 720 + Math.sin(t * 2 + i) * 60, 820 - p * 200, 10, 10, { fill: 'rgba(200,212,154,0.6)', lw: 0, seed: 310 + i, alpha: 1 - p }); }
      C.pill(ctx, t, ev.lavado, 'mate lavado', 720, 700, '#C8D49A');
      // moscas dando vueltas al mate lavado
      for (let i = 0; i < 3; i++) { const a = t * 3 + i * 2.1; G.ellipse(ctx, 720 + Math.cos(a) * 140, 900 + Math.sin(a * 1.3) * 60, 8, 6, { fill: '#111', lw: 0, seed: 320 + i }); }
      if (t > ev.forro - 0.1) C.text(ctx, 'FORRO', 720, 1250, { size: 90 * pop(t, ev.forro - 0.1, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      return ['Te lo explico con', 'el mate *lavado*'];
    },
  ]);
})();
