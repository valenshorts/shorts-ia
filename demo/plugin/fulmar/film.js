// El fulmar: el pichón tierno que te tira un chorro de aceite naranja que apesta, engrasa plumas, el olor dura semanas, "gaviota podrida".
// Zona útil: y 560-1340. Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    vomita: cue(0, 'vomita'), acercas: cue(0, 'acercás'),
    fulmar: cue(1, 'fulmar'), mar: cue(1, 'mar'), bolita: cue(1, 'bolita'), tierna: cue(1, 'tierna'),
    nido: cue(2, 'nido'), chorro: cue(2, 'chorro'), naranja: cue(2, 'naranja'), cara: cue(2, 'cara'),
    comun: cue(3, 'común'), aceite: cue(3, 'aceite'), apesta: cue(3, 'apesta'), podrido: cue(3, 'podrido'),
    pajaros: cue(4, 'pájaros'), engrasa: cue(4, 'engrasa'), volar: cue(4, 'volar'), mueren: cue(4, 'mueren'),
    olor: cue(5, 'olor'), semanas: cue(5, 'semanas'),
    nordico: cue(6, 'nórdico'), gaviota: cue(6, 'gaviota'), podrida: cue(6, 'podrida'), vikingos: cue(6, 'vikingos'),
    bebe: cue(7, 'bebé'), alzar: cue(7, 'alzar'), sobrino: cue(7, 'sobrino'), gil: cue(7, 'gil'),
  };
  const INK = '#0b1030', OIL = '#F2A020';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  function acantilado(ctx, t, top = '#9AD0F0', bot = '#D8F0FF') {
    C.bg(ctx, top, bot);
    G.poly(ctx, [[-60, 1400], [1140, 1400], [1140, 2100], [-60, 2100]], { fill: '#3A7AAF', lw: 5, seed: 10 });
    for (let i = 0; i < 5; i++) G.line(ctx, [[i * 240 - 40 + Math.sin(t + i) * 20, 1440], [i * 240 + 60 + Math.sin(t + i) * 20, 1440]], { color: '#fff', lw: 5, seed: 11 + i });
    G.poly(ctx, [[-60, 1180], [700, 1160], [820, 1250], [900, 1600], [-60, 1600]], { fill: '#8A7A6A', lw: 6, seed: 20 });
    G.poly(ctx, [[-60, 1180], [700, 1160], [720, 1200], [-60, 1220]], { fill: '#6AA050', lw: 5, seed: 21 });
    for (let i = 0; i < 3; i++) { const x = (900 + i * 300 - t * 40) % 1300 - 100; G.line(ctx, [[x, 640 + i * 50], [x + 30, 620 + i * 50], [x + 60, 640 + i * 50]], { color: '#3A3A4A', lw: 4, seed: 22 + i }); }
  }
  // el pichón: bola de plumón blanca. o: abre (0..1 boca abierta para tirar), ojos ('tierno'|'malo')
  function pichon(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return { bx: x, by: y };
    ctx.save(); ctx.translate(x, y + Math.sin(t * 3) * 6); ctx.scale(o.flip ? -s : s, s);
    for (let k = 0; k < 14; k++) { const an = k * 0.45; G.ellipse(ctx, Math.cos(an) * 120, 20 + Math.sin(an) * 100, 46, 40, { fill: '#F4F4F8', lw: 4, seed: 30 + k }); }
    G.ellipse(ctx, 0, 20, 140, 120, { fill: '#FAFAFE', lw: 6, seed: 50 });
    G.ellipse(ctx, 40, -80, 80, 70, { fill: '#FAFAFE', lw: 5, seed: 51 });
    // pico con tubito en la nariz (típico de los fulmares)
    const ab = o.abre || 0;
    G.poly(ctx, [[100, -90], [175, -80], [100, -66]], { fill: '#5A6A7A', lw: 4, seed: 52 });
    G.poly(ctx, [[100, -66], [165, -60 + ab * 40], [100, -54]], { fill: '#4A5A6A', lw: 4, seed: 53 });
    G.rrect(ctx, 108, -104, 40, 16, 8, { fill: '#7A8A9A', lw: 3, seed: 54 });
    const malo = o.ojos === 'malo';
    G.ellipse(ctx, 60, -100, malo ? 12 : 18, malo ? 10 : 20, { fill: INK, lw: 0, seed: 55 });
    if (!malo) G.ellipse(ctx, 66, -106, 6, 6, { fill: '#fff', lw: 0, seed: 56 }); else G.line(ctx, [[40, -124], [84, -110]], { lw: 6, seed: 57 });
    if (!malo) { ctx.save(); ctx.globalAlpha = 0.5; G.ellipse(ctx, 20, -60, 20, 12, { fill: '#FFB0C0', lw: 0, seed: 58 }); ctx.restore(); }
    ctx.restore();
    return { bx: x + (o.flip ? -1 : 1) * 165 * s, by: y - 62 * s };
  }
  function chorro(ctx, x0, y0, x1, y1, p, t, seed = 60) {
    if (p <= 0) return;
    const pts = []; for (let k = 0; k <= 12; k++) { const u = (k / 12) * p; pts.push([lerp(x0, x1, u), lerp(y0, y1, u) - Math.sin(u * Math.PI) * 120 + Math.sin(t * 20 + k) * 4]); }
    G.limb(ctx, pts, { color: OIL, lw: 34, outline: 4, ink: '#8A4A00', seed });
  }
  function cara(ctx, x, y, s, t, sucio = 0, asco = false) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 130, 150, { fill: '#F2C8A0', lw: 6, seed: 70 });
    G.ellipse(ctx, 0, -120, 120, 60, { fill: '#4A3020', lw: 5, seed: 71 });
    for (const ex of [-45, 45]) { if (asco) G.line(ctx, [[ex - 18, -10], [ex + 18, 0]], { lw: 6, seed: 72 + ex }); else G.ellipse(ctx, ex, -10, 12, 16, { fill: INK, lw: 0, seed: 72 + ex }); }
    G.ellipse(ctx, 0, 70, asco ? 40 : 26, asco ? 14 : 20, { fill: '#8A2A2A', lw: 4, seed: 74 });
    if (sucio) { ctx.save(); ctx.globalAlpha = sucio; G.ellipse(ctx, -10, 10, 120, 90, { fill: OIL, lw: 4, seed: 75 }); for (let k = 0; k < 4; k++) G.ellipse(ctx, -60 + k * 40, 100 + ((t * 60 + k * 30) % 80), 10, 16, { fill: OIL, lw: 2, seed: 76 + k }); ctx.restore(); }
    ctx.restore();
  }
  function olor(ctx, x, y, t, seed = 80, col = '#9AB040') {
    for (let k = 0; k < 3; k++) { const p = ((t * 0.7) + k / 3) % 1; ctx.save(); ctx.globalAlpha = 1 - p;
      G.line(ctx, [[x - 40 + k * 40, y - p * 160], [x - 25 + k * 40 + Math.sin(t * 4 + k) * 14, y - 50 - p * 160], [x - 40 + k * 40, y - 100 - p * 160]], { color: col, lw: 8, seed: seed + k }); ctx.restore(); }
  }
  function gaviota(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    const fl = o.sucia ? 0.2 : Math.sin(t * 12) * 0.6;
    ctx.save(); ctx.rotate(-0.3 - fl); G.ellipse(ctx, -40, -60, 140, 40, { fill: o.sucia ? '#C89040' : '#DDE4EA', lw: 5, seed: 90 }); ctx.restore();
    G.ellipse(ctx, 0, 0, 110, 55, { fill: o.sucia ? '#D8A050' : '#fff', lw: 6, seed: 91 });
    G.ellipse(ctx, 100, -30, 44, 38, { fill: o.sucia ? '#D8A050' : '#fff', lw: 5, seed: 92 });
    G.poly(ctx, [[136, -36], [190, -24], [136, -16]], { fill: '#F2C830', lw: 3, seed: 93 });
    G.ellipse(ctx, 110, -40, 7, 7, { fill: INK, lw: 0, seed: 94 });
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      acantilado(ctx, t);
      const [sx, sy] = shake(t, ev.vomita, 20);
      ctx.save(); ctx.translate(sx, sy);
      const b = pichon(ctx, 330, 1030, 1.25 * pop(t, a, 0.5), t, { abre: t > ev.vomita ? 1 : 0, ojos: t > ev.vomita ? 'malo' : 'tierno' });
      chorro(ctx, b.bx, b.by, 860, 880, out(t, ev.vomita, 0.35), t);
      if (t > ev.vomita + 0.3) { G.ellipse(ctx, 860, 880, 140 * out(t, ev.vomita + 0.3, 0.2), 110 * out(t, ev.vomita + 0.3, 0.2), { fill: OIL, lw: 5, seed: 100 }); olor(ctx, 860, 780, t); }
      ctx.restore();
      if (t > ev.acercas) C.cartel(ctx, t, ev.acercas, 'TE VOMITA', 700, 690, { col: '#F2A020', size: 58 });
      return ['Si te acercás', 'Este hijo de p#ta *te vomita*'];
    },
    function pichon2(ctx, t, a) {
      C.bg(ctx, '#FFE8F0', '#FFC8DC');
      pichon(ctx, CX, 1020, 1.5 * pop(t, a, 0.5), t);
      for (let k = 0; k < 5; k++) { const p = ((t * 0.6) + k / 5) % 1; G.heart(ctx, 260 + k * 140, 1200 - p * 520, 2.4, { fill: `rgba(224,80,106,${1 - p})`, seed: 110 + k }); }
      if (t > ev.fulmar) C.pill(ctx, t, ev.fulmar, 'el fulmar', CX, 640, '#3A7AAF');
      if (t > ev.tierna) C.cartel(ctx, t, ev.tierna, 'RE TIERNO', CX, 1290, { col: '#FF6A9A', size: 52 });
      return ['El pichón es', '*una bolita de plumas*'];
    },
    function chorrazo(ctx, t, a) {
      acantilado(ctx, t, '#F8D0A0', '#FFF0D8');
      const [sx, sy] = shake(t, ev.cara, 22);
      ctx.save(); ctx.translate(sx, sy);
      const b = pichon(ctx, 280, 1060, 0.85, t, { abre: t > ev.chorro ? 1 : 0, ojos: t > ev.chorro - 0.5 ? 'malo' : 'tierno' });
      cara(ctx, 820, 900, 0.95, t, t > ev.cara ? out(t, ev.cara, 0.3) : 0, t > ev.cara);
      chorro(ctx, b.bx, b.by, 780, 900, out(t, ev.chorro, 0.4), t, 120);
      ctx.restore();
      if (t > ev.naranja) C.pill(ctx, t, ev.naranja, 'vómito naranja', CX, 650, OIL);
      if (t > ev.cara) C.cartel(ctx, t, ev.cara, 'EN LA CARA', 760, 1180, { col: '#E8324A', size: 52 });
      return ['Si te acercás al nido', '*chorro en la cara*'];
    },
    function aceite(ctx, t, a) {
      C.bg(ctx, '#EAF0C8', '#C8D890');
      // frasco de aceite asqueroso con un pescado podrido al lado
      ctx.save(); ctx.translate(380, 1000 + Math.sin(t * 2) * 6);
      G.rrect(ctx, -110, -180, 220, 320, 40, { fill: OIL, lw: 7, seed: 130 });
      G.rrect(ctx, -50, -240, 100, 70, 10, { fill: '#8A6A4A', lw: 6, seed: 131 });
      for (let k = 0; k < 4; k++) G.ellipse(ctx, -40 + k * 28, -60 + ((t * 40 + k * 50) % 160), 10, 10, { fill: 'rgba(255,240,180,0.7)', lw: 2, seed: 132 + k });
      ctx.restore();
      olor(ctx, 380, 760, t, 140);
      ctx.save(); ctx.translate(780, 1120); ctx.rotate(Math.sin(t * 1.5) * 0.05);
      G.poly(ctx, [[-160, 0], [-220, -50], [-220, 50]], { fill: '#8AA060', lw: 5, seed: 145 });
      G.ellipse(ctx, 0, 0, 170, 70, { fill: '#9AB070', lw: 6, seed: 146 });
      for (let k = 0; k < 4; k++) G.line(ctx, [[-90 + k * 40, -40], [-90 + k * 40, 40]], { color: '#5A7040', lw: 4, seed: 147 + k });
      G.line(ctx, [[110, -24], [134, 0]], { lw: 5, seed: 151 }); G.line(ctx, [[134, -24], [110, 0]], { lw: 5, seed: 152 });
      ctx.restore();
      olor(ctx, 780, 1000, t, 160, '#7A9030');
      for (let k = 0; k < 4; k++) { const an = t * 3 + k * 1.6; G.ellipse(ctx, 780 + Math.cos(an) * 160, 940 + Math.sin(an) * 60, 9, 7, { fill: INK, lw: 0, seed: 165 + k }); }
      if (t > ev.aceite) C.pill(ctx, t, ev.aceite, 'aceite del estómago', 380, 640, OIL);
      if (t > ev.podrido) C.cartel(ctx, t, ev.podrido, 'PESCADO PODRIDO', 760, 780, { col: '#6A7A30', size: 48 });
      return ['No es vómito común', '*es aceite podrido*'];
    },
    function plumas(ctx, t, a) {
      acantilado(ctx, t);
      const b = pichon(ctx, 250, 1090, 0.75, t, { abre: 1, ojos: 'malo' });
      const sucia = t > ev.engrasa, cae = t > ev.volar ? out(t, ev.volar, 1.2) : 0;
      if (t < ev.engrasa) chorro(ctx, b.bx, b.by, 700, 820, out(t, a + 0.3, 0.4), t, 170);
      gaviota(ctx, 720, lerp(800, 1250, cae), 0.95, t, { sucia, rot: cae * 1.2 });
      if (sucia) for (let k = 0; k < 4; k++) { const p = ((t - ev.engrasa) * 0.8 + k / 4) % 1; G.ellipse(ctx, 700 + k * 30, 860 + p * 200 + cae * 400, 8, 12, { fill: OIL, lw: 2, seed: 175 + k }); }
      if (t > ev.engrasa) C.pill(ctx, t, ev.engrasa, 'plumas engrasadas', 720, 650, OIL);
      if (t > ev.volar) C.cartel(ctx, t, ev.volar, 'NO VUELA MÁS', 330, 760, { col: '#E8324A', size: 52 });
      return ['A otros pájaros', '*los deja sin volar*'];
    },
    function semanas(ctx, t, a) {
      C.bg(ctx, '#E8F4E0', '#C8E0B8');
      // un científico con guardapolvo y la nube de olor; calendario que pasa hojas
      ctx.save(); ctx.translate(380, 1040);
      G.rrect(ctx, -120, 0, 240, 280, 40, { fill: '#fff', lw: 6, seed: 180 });
      ctx.restore();
      cara(ctx, 380, 900, 0.8, t, 0.5, true);
      olor(ctx, 380, 760, t, 185); olor(ctx, 300, 900, t + 0.3, 188); olor(ctx, 470, 920, t + 0.6, 191);
      const pg = t > ev.semanas ? Math.floor((t - ev.semanas) * 5) % 31 + 1 : 1;
      G.rrect(ctx, 650, 820, 300, 320, 20, { fill: '#fff', lw: 6, seed: 195 }); G.rrect(ctx, 650, 820, 300, 80, 20, { fill: '#E8324A', lw: 6, seed: 196 });
      C.text(ctx, String(pg), 800, 1070, { size: 120, color: INK, libre: false, shadow: false });
      if (t > ev.semanas) BIG(ctx, t, ev.semanas, 'SEMANAS', 800, 720, '#FFD22E', 90);
      return ['El olor', '*te dura semanas*'];
    },
    function nombre(ctx, t, a) {
      C.bg(ctx, '#3A4A6A', '#1A2238');
      // vikingo tapándose la nariz
      ctx.save(); ctx.translate(320, 1020 + Math.sin(t * 2) * 6);
      G.ellipse(ctx, 0, 120, 160, 170, { fill: '#8A5A3A', lw: 6, seed: 200 });
      G.ellipse(ctx, 0, -60, 110, 110, { fill: '#F2C8A0', lw: 6, seed: 201 });
      G.ellipse(ctx, 0, 20, 110, 80, { fill: '#E8A040', lw: 5, seed: 202 });
      G.ellipse(ctx, 0, -130, 120, 60, { fill: '#9AA0AA', lw: 6, seed: 203 });
      G.poly(ctx, [[-110, -140], [-190, -260], [-90, -170]], { fill: '#F4F0E0', lw: 5, seed: 204 }); G.poly(ctx, [[110, -140], [190, -260], [90, -170]], { fill: '#F4F0E0', lw: 5, seed: 205 });
      for (const ex of [-36, 36]) G.line(ctx, [[ex - 14, -70], [ex + 14, -62]], { lw: 6, seed: 206 + ex });
      G.limb(ctx, [[100, 60], [60, -20], [10, -30]], { color: '#F2C8A0', lw: 34, outline: 5, seed: 208 });
      ctx.restore();
      olor(ctx, 320, 840, t, 210);
      if (t > ev.nordico) C.pill(ctx, t, ev.nordico, 'nórdico antiguo', 760, 660, '#19B8B2');
      if (t > ev.gaviota) C.cartel(ctx, t, ev.gaviota, 'GAVIOTA', 760, 830, { col: '#3A7AAF', size: 56 });
      if (t > ev.podrida) C.cartel(ctx, t, ev.podrida, 'PODRIDA', 760, 990, { col: '#6A7A30', size: 56 });
      return ['Fulmar quiere decir', '*gaviota podrida*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFF0D8', '#FFD8A8');
      // el sobrino (bebé) y el pichón, los dos tirando
      ctx.save(); ctx.translate(330, 1050 + Math.sin(t * 3) * 6);
      G.ellipse(ctx, 0, 140, 130, 120, { fill: '#9AD0FF', lw: 6, seed: 220 });
      G.ellipse(ctx, 0, -20, 120, 115, { fill: '#F8D0B0', lw: 6, seed: 221 });
      for (const ex of [-40, 40]) G.ellipse(ctx, ex, -30, 12, 14, { fill: INK, lw: 0, seed: 222 + ex });
      G.ellipse(ctx, 0, 40, 26, 20, { fill: '#8A2A2A', lw: 4, seed: 224 });
      ctx.restore();
      if (t > ev.alzar) chorro(ctx, 330, 1090, 120, 1240, out(t, ev.alzar, 0.4), t, 230);
      pichon(ctx, 780, 1080, 0.7, t, { abre: 0.6, ojos: 'malo' });
      if (t > ev.sobrino) C.pill(ctx, t, ev.sobrino, 'tu sobrino', 330, 760, '#9AD0FF');
      BIG(ctx, t, ev.gil, 'GIL', 780, 800, '#E8324A', 130);
      return ['Un bebé que te vomita', '*como tu sobrino*'];
    },
  ], { titular: 'gsap' });
})();
