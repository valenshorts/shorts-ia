// El ura (Dermatobia hominis): la larva crece debajo de la piel. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    incubadora: cue(0, 'incubadora'), sudamerica: cue(0, 'sudamérica'),
    caza: cue(1, 'caza'), mosquito: cue(1, 'mosquito'), huevos: cue(1, 'huevos'), panza: cue(1, 'panza'),
    pica: cue(2, 'pica'), calor: cue(2, 'calor'), abren: cue(2, 'abren'), larva: cue(2, 'larva'), piel: cue(2, 'piel'),
    creciendo: cue(3, 'creciendo'), mes: cue(3, 'mes'), agujerito: cue(3, 'agujerito'), respirar: cue(3, 'respirar'),
    ganchitos: cue(4, 'ganchitos'), tirando: cue(4, 'tirando'), fuerte: cue(4, 'fuerte'),
    ura: cue(5, 'ura'), grasa: cue(5, 'grasa'), panceta: cue(5, 'panceta'), sale5: cue(5, 'salga'),
    lista: cue(6, 'lista'), piso: cue(6, 'piso'), mosca: cue(6, 'mosca'), alquiler: cue(6, 'alquiler'),
    pique: cue(7, 'pique'), inquilino: cue(7, 'inquilino'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  const SKIN = '#E8B48A', SKIN2 = '#D89A6A';
  function selva(ctx, t, top = '#9ADA8A', bot = '#2A6A3A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 7; i++) { const x = i * 170 + 20; ctx.save(); ctx.translate(x, 560); ctx.rotate(Math.sin(t * 0.8 + i) * 0.05);
      G.poly(ctx, [[0, 0], [70, 120], [20, 100], [40, 220], [-10, 140], [-60, 200], [-30, 90]], { fill: i % 2 ? '#3A8A4A' : '#4FA85A', lw: 5, seed: 10 + i }); ctx.restore(); }
  }
  function mosca(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    const fl = Math.sin(t * 40) * 0.4;
    for (const sg of [-1, 1]) { ctx.save(); ctx.scale(sg, 1); ctx.rotate(-0.5 + fl); G.ellipse(ctx, 70, -60, 80, 36, { fill: 'rgba(210,235,255,0.7)', lw: 4, seed: 20 + sg }); ctx.restore(); }
    G.ellipse(ctx, 0, 30, 70, 90, { fill: '#3A4A8A', lw: 6, seed: 23 });
    for (let i = 0; i < 3; i++) G.line(ctx, [[-60, 10 + i * 30], [60, 10 + i * 30]], { color: '#5A6AB0', lw: 5, seed: 24 + i });
    G.ellipse(ctx, 0, -70, 58, 48, { fill: '#5A4A3A', lw: 6, seed: 27 });
    G.ellipse(ctx, -34, -78, 28, 30, { fill: '#B8202A', lw: 4, seed: 28 }); G.ellipse(ctx, 34, -78, 28, 30, { fill: '#B8202A', lw: 4, seed: 29 });
    if (o.mood === 'smug') { G.line(ctx, [[-60, -110], [-10, -100]], { lw: 5, seed: 30 }); G.line(ctx, [[60, -110], [10, -100]], { lw: 5, seed: 31 }); }
    ctx.restore();
  }
  function mosquito(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    const fl = Math.sin(t * 45) * 0.4;
    for (const sg of [-1, 1]) { ctx.save(); ctx.scale(sg, 1); ctx.rotate(-0.8 + fl); G.ellipse(ctx, 60, -20, 70, 22, { fill: 'rgba(210,235,255,0.7)', lw: 3, seed: 40 + sg }); ctx.restore(); }
    for (let i = 0; i < 3; i++) { G.line(ctx, [[-10, 10 + i * 12], [-90, 70 + i * 30]], { lw: 3, seed: 43 + i }); G.line(ctx, [[10, 10 + i * 12], [90, 70 + i * 30]], { lw: 3, seed: 46 + i }); }
    G.ellipse(ctx, 0, 40, 18, 60, { fill: '#5A5A6A', lw: 4, seed: 49 });
    G.ellipse(ctx, 0, -20, 22, 22, { fill: '#5A5A6A', lw: 4, seed: 50 }); G.line(ctx, [[0, -40], [0, -110]], { lw: 4, seed: 51 });
    if (o.eggs) for (let i = 0; i < 5; i++) G.ellipse(ctx, -14 + (i % 2) * 28, 30 + i * 16, 9, 6, { fill: '#F4F1D0', lw: 2, seed: 52 + i });
    ctx.restore();
  }
  function larva(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    const wig = Math.sin(t * 5) * 0.12;
    ctx.scale(1 + wig, 1 - wig);
    G.ellipse(ctx, 0, 0, 110, 52, { fill: '#F4ECD0', lw: 6, seed: 60 });
    for (let i = 0; i < 6; i++) { const lx = -80 + i * 32; G.line(ctx, [[lx, -48], [lx, 48]], { color: '#C8BC98', lw: 4, seed: 61 + i });
      if (o.hooks) for (let k = -1; k <= 1; k += 2) G.poly(ctx, [[lx - 6, k * 48], [lx + 6, k * 48], [lx + 10, k * 64]], { fill: '#3A2A1A', lw: 2, seed: 70 + i * 2 + k }); }
    G.ellipse(ctx, -96, 0, 18, 22, { fill: '#3A2A1A', lw: 3, seed: 80 });
    ctx.restore();
  }
  // corte de piel: capa de arriba con agujerito y lo de abajo
  function piel(ctx, t, top = 1000) {
    C.bg(ctx, '#FFE8D0', '#F4D0B0');
    G.rrect(ctx, -40, top, 1160, 120, 0, { fill: SKIN, lw: 7, seed: 90 });
    G.rrect(ctx, -40, top + 120, 1160, 600, 0, { fill: '#F2A8A0', lw: 7, seed: 91 });
    for (let i = 0; i < 6; i++) G.line(ctx, [[i * 200, top + 200 + (i % 2) * 40], [i * 200 + 140, top + 230 + (i % 2) * 40]], { color: '#D8707A', lw: 6, seed: 92 + i });
    for (let i = 0; i < 9; i++) G.line(ctx, [[60 + i * 120, top], [70 + i * 120, top - 30]], { color: '#8A5A3A', lw: 4, seed: 100 + i });
  }
  C.film([
    function hook(ctx, t, a) {
      piel(ctx, t, 760);
      const [sx, sy] = shake(t, ev.incubadora, 24);
      ctx.save(); ctx.translate(sx, sy);
      larva(ctx, CX, 1060, 1.6, t, { hooks: true });
      G.ellipse(ctx, CX - 170, 820, 20, 14, { fill: '#5A2A2A', lw: 4, seed: 110 });
      ctx.restore();
      mosca(ctx, 820, 640 + Math.sin(t * 3) * 20, 0.55, t, { mood: 'smug' });
      BIG(ctx, t, ev.incubadora, 'INCUBADORA', CX, 1300, '#FFD22E', 100);
      return ['Debajo de tu piel', 'Este hijo de p#ta *vive en vos*'];
    },
    function mosquito_(ctx, t, a) {
      selva(ctx, t);
      const catchT = clamp((t - ev.caza + 0.4) / 0.6);
      const mx = lerp(900, CX + 80, catchT), my = lerp(700, 960, catchT);
      mosca(ctx, lerp(150, CX - 60, catchT), lerp(1200, 960, catchT), 0.75 * pop(t, a, 0.4), t, { mood: 'smug' });
      mosquito(ctx, mx, my, 0.9, t, { eggs: t > ev.huevos, rot: catchT > 0.9 ? 0.3 : 0 });
      C.pill(ctx, t, ev.caza, 'caza un mosquito', CX, 680, '#3A4A8A');
      C.pill(ctx, t, ev.huevos, 'le pega los huevos', CX, 1270, '#F4F1D0');
      return ['Usa un mosquito', 'de *delivery*'];
    },
    function pica(ctx, t, a) {
      piel(ctx, t, 1000);
      const down = out(t, ev.pica - 0.3, 0.4);
      mosquito(ctx, CX, lerp(700, 860, down), 1.0 * pop(t, a, 0.4), t, { eggs: t < ev.abren });
      if (t > ev.calor) for (let i = 0; i < 4; i++) { const p = ((t * 1.5 + i / 4) % 1); ctx.save(); ctx.globalAlpha = 1 - p; ctx.strokeStyle = '#FF6A3A'; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(CX, 1000, 40 + p * 160, Math.PI, 0); ctx.stroke(); ctx.restore(); }
      const enter = out(t, ev.larva, 1.4);
      if (t > ev.larva) larva(ctx, CX + 20, lerp(940, 1180, enter), 0.35 + 0.15 * enter, t, { rot: Math.PI / 2 * (1 - enter) });
      C.pill(ctx, t, ev.calor, 'siente tu calor', 300, 680, '#FF6A3A');
      BIG(ctx, t, ev.piel, 'ADENTRO', 780, 700, '#E8324A', 100);
      return ['La larva se te mete', 'por la *piel*'];
    },
    function crece(ctx, t, a) {
      piel(ctx, t, 820);
      const g = 0.45 + 0.9 * out(t, ev.creciendo, 2.4);
      larva(ctx, CX, 1100, g, t, { rot: -0.1 });
      G.ellipse(ctx, CX - 110 * g, 830, 18, 12, { fill: '#5A2A2A', lw: 4, seed: 120 });
      if (t > ev.respirar) for (let i = 0; i < 3; i++) { const p = ((t * 1.2 + i / 3) % 1); G.ellipse(ctx, CX - 110 * g, 800 - p * 160, 10 + p * 10, 10 + p * 10, { fill: 'rgba(255,255,255,0.6)', lw: 3, seed: 121 + i }); }
      C.pill(ctx, t, ev.mes, 'más de un mes', 820, 680, '#FFD22E');
      C.pill(ctx, t, ev.agujerito, 'agujerito para respirar', 300, 680, '#5FB8FF');
      return ['Crece abajo', 'con un *respiradero*'];
    },
    function ganchos(ctx, t, a) {
      piel(ctx, t, 820);
      larva(ctx, CX, 1100, 1.3 * pop(t, a, 0.4), t, { hooks: t > ev.ganchitos });
      const pull = t > ev.tirando ? Math.abs(Math.sin((t - ev.tirando) * 6)) : 0;
      if (t > ev.tirando) { ctx.save(); ctx.translate(CX - 140, 700 - pull * 30); G.line(ctx, [[0, 0], [-30, -140]], { color: '#C8CCD8', lw: 14, seed: 130 }); G.line(ctx, [[20, 0], [40, -140]], { color: '#C8CCD8', lw: 14, seed: 131 }); ctx.restore(); }
      if (t > ev.ganchitos) C.pill(ctx, t, ev.ganchitos, 'ganchitos', 820, 700, '#3A2A1A');
      BIG(ctx, t, ev.fuerte, 'SE AGARRA MÁS', CX, 1300, '#E8324A', 80);
      return ['Si tirás,', '*se agarra más*'];
    },
    function ura(ctx, t, a) {
      piel(ctx, t, 1000);
      larva(ctx, CX, 1240, 0.9, t, {});
      const pan = out(t, ev.panceta - 0.2, 0.6);
      if (t > ev.panceta - 0.2) { ctx.save(); ctx.translate(CX, lerp(760, 980, pan)); G.rrect(ctx, -180, -40, 360, 80, 30, { fill: '#E88A8A', lw: 6, seed: 140 });
        for (let i = 0; i < 3; i++) G.line(ctx, [[-160, -20 + i * 20], [160, -24 + i * 20]], { color: '#F4E0D0', lw: 8, seed: 141 + i }); ctx.restore(); }
      const salir = out(t, ev.sale5, 0.8);
      if (salir > 0) larva(ctx, CX + 240, lerp(1100, 960, salir), 0.6, t, { rot: -0.8 });
      if (t > ev.ura) C.text(ctx, 'URA', CX, 720, { size: 150 * pop(t, ev.ura, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 14 });
      C.pill(ctx, t, ev.grasa, 'grasa o panceta', CX, 860, '#E88A8A');
      return ['En el norte le dicen', '*ura*'];
    },
    function sale(ctx, t, a) {
      selva(ctx, t, '#B8E89A', '#4A8A3A');
      G.poly(ctx, [[-60, 1250], [1140, 1240], [1140, 2000], [-60, 2000]], { fill: '#7A5A3A', lw: 6, seed: 150 });
      const fall = out(t, ev.piso - 0.4, 0.5), fly = out(t, ev.mosca, 0.8);
      if (fly < 0.2) larva(ctx, 300, lerp(800, 1210, fall), 0.6 * pop(t, a, 0.4), t, {});
      else mosca(ctx, lerp(300, 760, fly), lerp(1150, 800, fly) + Math.sin(t * 4) * 20, 0.7, t, { mood: 'smug' });
      if (t > ev.alquiler) C.text(ctx, 'GRACIAS POR', 760, 1040, { size: 56 * pop(t, ev.alquiler, 0.3), color: '#fff', stroke: '#0b1030', strokeW: 10 }), C.text(ctx, 'EL ALQUILER', 760, 1110, { size: 56 * pop(t, ev.alquiler, 0.3), color: '#fff', stroke: '#0b1030', strokeW: 10 });
      BIG(ctx, t, ev.mosca, 'MOSCA', CX, 680, '#FFD22E', 100);
      return ['Sale sola', 'y se hace *mosca*'];
    },
    function cierre(ctx, t, a) {
      selva(ctx, t, '#C8E8F0', '#7AB8A0');
      C.person(ctx, 330, 1320, 0.9 * pop(t, a, 0.4), { eyes: t > ev.inquilino ? 'wide' : 'normal', mouth: t > ev.inquilino ? 'o' : 'smile', style: { shirt: '#19B8B2' } });
      mosquito(ctx, lerp(900, 470, out(t, ev.pique - 0.3, 0.6)), lerp(700, 960, out(t, ev.pique - 0.3, 0.6)), 0.55, t, { eggs: true });
      if (t > ev.inquilino) { ctx.save(); ctx.translate(780, 900); G.rrect(ctx, -170, -60, 340, 120, 12, { fill: '#fff', lw: 6, seed: 160 }); C.text(ctx, 'SE ALQUILA', 0, 20, { size: 54, color: '#E8324A', shadow: false, libre: false }); ctx.restore(); }
      BIG(ctx, t, ev.inquilino, 'CON INQUILINO', CX, 680, '#FFD22E', 90);
      return ['Ojo con el mosquito:', 'viene con *inquilino*'];
    },
  ]);
})();
