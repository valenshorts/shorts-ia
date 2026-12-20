// La hiena manchada: la risa es de nervios, mandan las hembras, seudopene y parto por ahí (sin nada explícito), mastica huesos y caga blanco, caza y el león le afana.
// Zona útil: y 560-1340. Titular con curvas GSAP. Estrella del día (19:00).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    jodida: cue(0, 'jodida'), sabana: cue(0, 'sabana'), mira: cue(0, 'mirá'),
    risa: cue(1, 'risa'), cagando: cue(1, 'cagando'), nerviosa: cue(1, 'nerviosa'), pelea: cue(1, 'pelea'), histerica: cue(1, 'histérica'),
    manada: cue(2, 'manada'), hembras: cue(2, 'hembras'), bravas: cue(2, 'bravas'), felpudos: cue(2, 'felpudos'),
    abajo: cue(3, 'abajo'), parece: cue(3, 'parece'), pene: cue(3, 'pene'),
    pare: cue(4, 'pare'), tubito: cue(4, 'tubito'), escuchaste: cue(4, 'escuchaste'),
    huesos: cue(5, 'huesos'), galletitas: cue(5, 'galletitas'), blanco: cue(5, 'blanco'), calcio: cue(5, 'calcio'),
    carronera: cue(6, 'carroñera'), caza: cue(6, 'caza'), leon: cue(6, 'león'), afana: cue(6, 'afana'),
    rie: cue(7, 'ríe'), vida: cue(7, 'vida'), material: cue(7, 'material'), papafrita: cue(7, 'papafrita'),
  };
  const INK = '#0b1030', PIEL = '#C8A060', MANCHA = '#5A3A1A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  function sabana(ctx, t, top = '#FFC070', bot = '#F08A40') {
    C.bg(ctx, top, bot);
    C.glow(ctx, 260, 720, 260, '255,240,190', 0.35); G.ellipse(ctx, 260, 720, 80, 80, { fill: '#FFE6A0', lw: 4, seed: 10 });
    G.poly(ctx, [[-60, 1240], [1140, 1220], [1140, 2100], [-60, 2100]], { fill: '#D8A050', lw: 6, seed: 11 });
    ctx.save(); ctx.translate(860, 1230); G.line(ctx, [[0, 0], [0, -260]], { color: '#5A3A1A', lw: 18, seed: 12 }); G.ellipse(ctx, 0, -280, 200, 50, { fill: '#5A7A2A', lw: 5, seed: 13 }); ctx.restore();
    for (let i = 0; i < 10; i++) { const x = (i * 113 + 30) % 1080; G.line(ctx, [[x, 1250], [x - 6 + Math.sin(t * 2 + i) * 6, 1215]], { color: '#8A7A30', lw: 5, seed: 14 + i }); }
  }
  // hiena de costado mirando a la derecha. o: rie (boca que se abre y cierra), tam (escala del cuerpo), corona, sumisa (orejas abajo), hueso, sudor
  function hiena(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    const walk = o.camina ? Math.sin(t * 10) : 0, sumisa = o.sumisa;
    // patas (las de adelante más largas: lomo en bajada)
    G.limb(ctx, [[-120, 40], [-130 + walk * 14, 130], [-120 + walk * 20, 200]], { color: PIEL, lw: 34, outline: 5, seed: 20 });
    G.limb(ctx, [[-60, 40], [-70 - walk * 14, 130], [-60 - walk * 20, 200]], { color: '#B08A50', lw: 34, outline: 5, seed: 21 });
    G.limb(ctx, [[90, 20], [100 - walk * 14, 120], [100 - walk * 20, 200]], { color: PIEL, lw: 36, outline: 5, seed: 22 });
    G.limb(ctx, [[140, 20], [150 + walk * 14, 120], [150 + walk * 20, 200]], { color: '#B08A50', lw: 36, outline: 5, seed: 23 });
    // cola
    G.limb(ctx, [[-170, -10], [-220, 40 + Math.sin(t * 3) * 10], [-230, 90]], { color: MANCHA, lw: 22, outline: 4, seed: 24 });
    // cuerpo en bajada
    G.poly(ctx, [[-180, -20], [60, -100], [180, -80], [190, 50], [-170, 60]], { fill: PIEL, lw: 6, seed: 25 });
    for (let k = 0; k < 9; k++) G.ellipse(ctx, -140 + (k % 5) * 70, -30 + Math.floor(k / 5) * 50 + (k % 2) * 10, 16, 13, { fill: MANCHA, lw: 0, seed: 26 + k });
    // crin
    for (let k = 0; k < 6; k++) G.line(ctx, [[-40 + k * 40, -70 - k * 6], [-30 + k * 40, -100 - k * 6]], { color: MANCHA, lw: 6, seed: 40 + k });
    // cabeza
    const hx = 250, hy = -90, ab = o.rie ? 0.5 + 0.5 * Math.abs(Math.sin(t * 14)) : (o.boca || 0);
    G.ellipse(ctx, hx - 20, hy, 90, 70, { fill: PIEL, lw: 6, seed: 50 });
    G.ellipse(ctx, hx - 60, hy - 70 + (sumisa ? 30 : 0), 30, 30, { fill: '#B08A50', lw: 5, seed: 51 }); G.ellipse(ctx, hx - 20, hy - 76 + (sumisa ? 30 : 0), 30, 30, { fill: '#B08A50', lw: 5, seed: 52 });
    G.poly(ctx, [[hx + 40, hy - 30], [hx + 130, hy - 10], [hx + 130, hy + 10], [hx + 40, hy + 10]], { fill: '#8A6A3A', lw: 5, seed: 53 });
    G.poly(ctx, [[hx + 40, hy + 14], [hx + 120, hy + 14 + ab * 60], [hx + 40, hy + 40]], { fill: '#8A6A3A', lw: 5, seed: 54 });
    if (ab > 0.2) for (let k = 0; k < 3; k++) G.poly(ctx, [[hx + 60 + k * 22, hy + 10], [hx + 70 + k * 22, hy + 30], [hx + 80 + k * 22, hy + 10]], { fill: '#fff', lw: 2, seed: 55 + k });
    G.ellipse(ctx, hx + 130, hy - 6, 14, 12, { fill: INK, lw: 0, seed: 58 });
    G.ellipse(ctx, hx + 10, hy - 26, 13, 13, { fill: '#fff', lw: 3, seed: 59 }); G.ellipse(ctx, hx + 14, hy - 26, 6, 6, { fill: INK, lw: 0, seed: 60 });
    if (o.ceja) G.line(ctx, [[hx - 12, hy - 50], [hx + 30, hy - 40]], { lw: 6, seed: 61 });
    if (o.hueso) { ctx.save(); ctx.translate(hx + 100, hy + 22); ctx.rotate(Math.sin(t * 6) * 0.1); G.rrect(ctx, -60, -10, 120, 20, 10, { fill: '#F4F0E0', lw: 4, seed: 62 }); for (const ex of [-60, 60]) { G.ellipse(ctx, ex, -10, 14, 14, { fill: '#F4F0E0', lw: 4, seed: 63 + ex }); G.ellipse(ctx, ex, 10, 14, 14, { fill: '#F4F0E0', lw: 4, seed: 64 + ex }); } ctx.restore(); }
    if (o.corona) { ctx.save(); ctx.translate(hx - 40, hy - 120); G.poly(ctx, [[-50, 20], [-50, -20], [-25, 5], [0, -30], [25, 5], [50, -20], [50, 20]], { fill: '#FFD22E', lw: 5, seed: 65 }); ctx.restore(); }
    if (o.sudor) for (let k = 0; k < 2; k++) { const p = ((t * 1.4) + k / 2) % 1; G.ellipse(ctx, hx - 80, hy - 40 + p * 60, 8, 12, { fill: `rgba(140,200,255,${1 - p})`, lw: 2, seed: 66 + k }); }
    ctx.restore();
  }
  function jaja(ctx, x, y, t, col = '#FFD22E') {
    for (let k = 0; k < 3; k++) { const p = ((t * 0.9) + k / 3) % 1; C.text(ctx, 'JA', x + k * 50 + Math.sin(t * 5 + k) * 10, y - p * 140, { size: 48, color: col, stroke: INK, strokeW: 8, alpha: 1 - p, libre: false }); }
  }
  function leon(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    for (const lx of [-100, -40, 70, 130]) G.limb(ctx, [[lx, 40], [lx, 180]], { color: '#E8B050', lw: 36, outline: 5, seed: 70 + lx });
    G.ellipse(ctx, 0, 0, 200, 100, { fill: '#E8B050', lw: 6, seed: 71 });
    for (let k = 0; k < 12; k++) { const an = k * 0.52; G.ellipse(ctx, 200 + Math.cos(an) * 80, -60 + Math.sin(an) * 80, 40, 40, { fill: '#A8642A', lw: 4, seed: 72 + k }); }
    G.ellipse(ctx, 210, -60, 70, 64, { fill: '#E8B050', lw: 5, seed: 90 });
    G.ellipse(ctx, 230, -80, 9, 9, { fill: INK, lw: 0, seed: 91 }); G.line(ctx, [[210, -100], [250, -94]], { lw: 5, seed: 92 });
    ctx.restore();
  }
  function carne(ctx, x, y, s, seed = 95) { G.ellipse(ctx, x, y, 70 * s, 44 * s, { fill: '#C8404A', lw: 5, seed }); G.rrect(ctx, x + 50 * s, y - 8 * s, 60 * s, 16 * s, 8, { fill: '#F4F0E0', lw: 4, seed: seed + 1 }); }

  C.film([
    function hook(ctx, t, a) {
      sabana(ctx, t);
      hiena(ctx, 430, 1040, 1.15 * pop(t, a, 0.5), t, { rie: true, ceja: true });
      jaja(ctx, 640, 780, t);
      if (t > ev.jodida) C.cartel(ctx, t, ev.jodida, 'LA MÁS JODIDA', 760, 660, { col: '#E8324A', size: 54 });
      return ['La sabana tiene una jefa', 'Esta hija de p#ta *es jodida*'];
    },
    function risa(ctx, t, a) {
      sabana(ctx, t, '#F8D8A0', '#E8A860');
      const [sx, sy] = shake(t, ev.pelea, 14);
      ctx.save(); ctx.translate(sx, sy);
      carne(ctx, CX, 1200, 1.1);
      hiena(ctx, 250, 1030, 0.8, t, { rie: true, sudor: t > ev.nerviosa });
      hiena(ctx, 830, 1030, 0.8, t, { rie: true, flip: true, sudor: t > ev.nerviosa });
      ctx.restore();
      jaja(ctx, 200, 820, t); jaja(ctx, 760, 820, t + 0.4);
      if (t > ev.nerviosa) C.pill(ctx, t, ev.nerviosa, 'risa de nervios', CX, 650, '#19B8B2');
      if (t > ev.histerica) C.cartel(ctx, t, ev.histerica, 'HISTÉRICA', CX, 1300, { col: '#7A2ACF', size: 50 });
      return ['No se ríe de vos', 'se ríe *de nervios*'];
    },
    function jefas(ctx, t, a) {
      sabana(ctx, t, '#FFE0B0', '#F8B878');
      hiena(ctx, 380, 1030, 1.15, t, { corona: true, ceja: true });
      hiena(ctx, 860, 1110, 0.6, t, { flip: true, sumisa: true });
      if (t > ev.hembras) C.cartel(ctx, t, ev.hembras, 'MANDAN ELLAS', 380, 700, { col: '#E8324A', size: 56 });
      if (t > ev.felpudos) C.pill(ctx, t, ev.felpudos, 'los machos: felpudos', 820, 900, '#8A6A3A');
      return ['En la manada', '*mandan las hembras*'];
    },
    function pseudo(ctx, t, a) {
      C.bg(ctx, '#FFE0EA', '#FFB8CC');
      hiena(ctx, 450, 1040, 1.1, t, { boca: 0.4 });
      // franja de censura donde va "eso"
      G.rrect(ctx, 260, 1060, 260, 70, 12, { fill: INK, lw: 5, seed: 100 });
      C.text(ctx, 'CENSURADO', 390, 1108, { size: 34, color: '#fff', libre: false, shadow: false });
      if (t > ev.parece) for (let k = 0; k < 3; k++) { const p = ((t * 0.9) + k / 3) % 1; C.text(ctx, '?', 780 + k * 60, 960 - p * 140, { size: 80, color: `rgba(11,16,48,${1 - p})`, libre: false }); }
      if (t > ev.pene) C.cartel(ctx, t, ev.pene, 'PARECE UN PENE', CX, 700, { col: '#E8324A', size: 54 });
      return ['La hembra', 'tiene algo *que parece un pene*'];
    },
    function parto(ctx, t, a) {
      C.bg(ctx, '#E8E0FF', '#C8B8F0');
      // cigüeña que trae un tubito y sale una hienita: chiste, sin nada explícito
      const [sx, sy] = shake(t, ev.tubito, 16);
      ctx.save(); ctx.translate(sx, sy);
      G.rrect(ctx, 300, 1000, 480, 70, 35, { fill: '#F4B8C8', lw: 6, seed: 110 });
      const p = t > ev.tubito ? out(t, ev.tubito, 0.6) : 0;
      ctx.save(); ctx.translate(lerp(560, 860, p), 1035 - Math.sin(p * Math.PI) * 120); G.ellipse(ctx, 0, 0, 60, 46, { fill: PIEL, lw: 5, seed: 111 }); for (let k = 0; k < 3; k++) G.ellipse(ctx, -20 + k * 20, -10, 7, 6, { fill: MANCHA, lw: 0, seed: 112 + k }); G.ellipse(ctx, 30, -14, 6, 6, { fill: INK, lw: 0, seed: 115 }); ctx.restore();
      ctx.restore();
      if (t > ev.tubito) C.cartel(ctx, t, ev.tubito, 'PLOP', 860, 760, { col: '#FF6A9A', size: 70 });
      if (t > ev.escuchaste) C.pill(ctx, t, ev.escuchaste, 'sí, escuchaste bien', 380, 760, '#7A2ACF');
      return ['Y pare', '*por ese tubito*'];
    },
    function huesos(ctx, t, a) {
      sabana(ctx, t, '#F4F0E0', '#E0D8C0');
      const crunch = Math.sin(t * 12) > 0.7;
      hiena(ctx, 360, 1030, 1.0, t, { hueso: true, boca: crunch ? 0.6 : 0.1 });
      if (crunch && t > ev.huesos) for (let k = 0; k < 4; k++) G.line(ctx, [[640 + k * 14, 920 - k * 12], [670 + k * 14, 900 - k * 12]], { color: '#F4F0E0', lw: 6, seed: 120 + k });
      // la caca blanca, con brillito
      if (t > ev.blanco) { const k = pop(t, ev.blanco, 0.4); G.ellipse(ctx, 120, 1250, 60 * k, 34 * k, { fill: '#FFFFFF', lw: 5, seed: 125 }); G.ellipse(ctx, 120, 1215, 40 * k, 26 * k, { fill: '#FFFFFF', lw: 5, seed: 126 }); G.star(ctx, 170, 1190, 12 * k, { fill: '#FFD22E', seed: 127, rot: t }); }
      if (t > ev.galletitas) C.pill(ctx, t, ev.galletitas, 'huesos = galletitas', 760, 640, '#F4F0E0');
      if (t > ev.blanco) C.cartel(ctx, t, ev.blanco, 'CAGA BLANCO', 760, 760, { col: '#0b1030', size: 54 });
      if (t > ev.calcio) C.pill(ctx, t, ev.calcio, 'por el calcio', 760, 1300, '#19B8B2');
      return ['Mastica huesos', 'y *caga blanco*'];
    },
    function afano(ctx, t, a) {
      sabana(ctx, t);
      const p = t > ev.afana ? out(t, ev.afana, 0.7) : 0;
      hiena(ctx, lerp(380, 300, p), 1030, 0.9, t, { boca: p > 0.5 ? 0 : 0.3, hueso: false });
      carne(ctx, lerp(650, 120, p), lerp(1010, 1220, p), 0.9);
      leon(ctx, lerp(1250, 900, out(t, ev.leon - 0.3, 0.7)), 1060, 0.75, t, { flip: true });
      if (t > ev.caza) C.pill(ctx, t, ev.caza, 'caza casi todo lo que come', CX, 650, '#E8324A');
      if (t > ev.afana) C.cartel(ctx, t, ev.afana, 'EL LEÓN LE AFANA A ELLA', CX, 790, { col: '#A8642A', size: 46 });
      return ['No es carroñera chanta', '*el león le afana a ella*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F8C890');
      hiena(ctx, 330, 1040, 0.95, t, { rie: true });
      jaja(ctx, 470, 860, t);
      // un celular con la vida del espectador: sillón y una sola notificación de tu vieja
      ctx.save(); ctx.translate(820, 1020); ctx.rotate(0.08 + Math.sin(t * 2) * 0.03);
      G.rrect(ctx, -150, -250, 300, 500, 34, { fill: '#1A1A22', lw: 6, seed: 140 });
      G.rrect(ctx, -130, -220, 260, 440, 18, { fill: '#E8F0FF', lw: 0, seed: 141 });
      G.rrect(ctx, -110, -190, 220, 70, 14, { fill: '#fff', lw: 3, seed: 142 });
      C.text(ctx, 'MAMÁ: ¿COMISTE?', 0, -146, { size: 22, color: INK, libre: false, shadow: false });
      G.rrect(ctx, -90, 40, 180, 90, 20, { fill: '#8A6AAA', lw: 4, seed: 143 });
      ctx.restore();
      if (t > ev.vida) C.pill(ctx, t, ev.vida, 'tu vida', 820, 700, '#8A6AAA');
      BIG(ctx, t, ev.papafrita, 'PAPAFRITA', 330, 700, '#FFD22E', 80);
      return ['Se ríe de todo', 'y *con tu vida tiene material*'];
    },
  ], { titular: 'gsap' });
})();
