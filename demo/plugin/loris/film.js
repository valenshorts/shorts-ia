// El loris perezoso: cara de peluche, el único primate venenoso (glándula en el codo + saliva). Zona útil: y 560-1340.
// Titular con curvas GSAP. Loris de frente: cabeza redonda, antifaz oscuro, ojos enormes, raya blanca en la frente.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    peluche: cue(0, 'peluche'), venenoso: cue(0, 'venenoso'),
    unico: cue(1, 'único'), primate: cue(1, 'primate'), mundo: cue(1, 'mundo'),
    glandula: cue(2, 'glándula'), codo: cue(2, 'codo'), chupa: cue(2, 'chupa'), saliva: cue(2, 'saliva'),
    mordida: cue(3, 'mordida'), hospital: cue(3, 'hospital'), shock: cue(3, 'shock'),
    pasa: cue(4, 'pasa'), pelo: cue(4, 'pelo'), nadie: cue(4, 'nadie'),
    videos: cue(5, 'videos'), cosquillas: cue(5, 'cosquillas'), levanta: cue(5, 'levanta'), riendo: cue(5, 'riendo'),
    cagado: cue(6, 'cagado'), veneno: cue(6, 'veneno'),
    diste: cue(7, 'diste'), like: cue(7, 'like'), pelotudo: cue(7, 'pelotudo'),
  };
  const INK = '#0b1030', FUR = '#B48A62', FUR2 = '#8A6440', MASK = '#3A2414', VEN = '#B04CFF';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // selva de noche con luna y luciérnagas
  function selva(ctx, t, tono = 0) {
    C.bg(ctx, tono ? '#2A1A3A' : '#0F2A2A', tono ? '#4A2A5A' : '#1E4A3A');
    if (!tono) { C.glow(ctx, 820, 640, 260, '255,240,200', 0.25); G.ellipse(ctx, 820, 640, 80, 80, { fill: '#FFF2C8', lw: 4, seed: 10 }); }
    for (let i = 0; i < 6; i++) G.poly(ctx, [[-60 + i * 220, 1500], [40 + i * 220, 900 + (i % 3) * 60], [160 + i * 220, 1500]], { fill: i % 2 ? '#174A36' : '#1C5A40', lw: 4, seed: 20 + i });
    for (let i = 0; i < 14; i++) { const x = (i * 173) % 1080 + Math.sin(t * 0.9 + i) * 40, y = 620 + (i * 97) % 700 + Math.cos(t * 1.3 + i) * 30;
      ctx.save(); ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 4 + i); C.glow(ctx, x, y, 22, '230,255,120', 0.7); ctx.restore(); }
  }
  function rama(ctx, y, t) {
    G.poly(ctx, [[-60, y + Math.sin(t) * 4], [1140, y - 30 + Math.sin(t) * 4], [1140, y + 20 + Math.sin(t) * 4], [-60, y + 50 + Math.sin(t) * 4]], { fill: '#6A4424', lw: 6, seed: 30 });
    for (let k = 0; k < 4; k++) G.ellipse(ctx, 120 + k * 260, y - 10 - k * 7, 40, 16, { fill: '#3E8A4A', lw: 4, seed: 31 + k });
  }
  // el loris de frente. o: brazos ('abajo'|'arriba'|'codo'), lengua (0..1), miedo, mordida, ojos (0..1 abiertos), glow (glándulas)
  function loris(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    const br = o.brazos || 'abajo', sw = Math.sin(t * 2.2) * 6;
    G.ellipse(ctx, 0, 150, 150, 170, { fill: FUR, lw: 6, seed: 40 });
    G.ellipse(ctx, 0, 180, 90, 110, { fill: '#D8B48A', lw: 4, seed: 41 });
    const brazo = (sd) => {
      let pts;
      if (br === 'arriba') pts = [[sd * 110, 80], [sd * 210, -40 + sw], [sd * 190, -170 + sw]];
      else if (br === 'codo' && sd < 0) pts = [[sd * 110, 80], [sd * 200, -10], [sd * 70, -60]];
      else pts = [[sd * 110, 80], [sd * 170, 170 + sw], [sd * 120, 260]];
      G.limb(ctx, pts, { color: FUR2, lw: 46, outline: 5, seed: 42 + sd });
      if (o.glow !== undefined) { const e = pts[1]; ctx.save(); ctx.globalAlpha = 0.6 + 0.4 * Math.sin(t * 8); C.glow(ctx, e[0], e[1], 70 * o.glow, '176,76,255', 0.9); ctx.restore();
        G.ellipse(ctx, e[0], e[1], 16 * o.glow, 16 * o.glow, { fill: VEN, lw: 3, seed: 44 + sd }); }
    };
    brazo(-1); brazo(1);
    G.ellipse(ctx, -120, -170, 42, 38, { fill: FUR2, lw: 5, seed: 50 }); G.ellipse(ctx, 120, -170, 42, 38, { fill: FUR2, lw: 5, seed: 51 });
    G.ellipse(ctx, 0, -90, 160, 140, { fill: FUR, lw: 6, seed: 52 });
    G.ellipse(ctx, -62, -100, 62, 70, { fill: MASK, lw: 0, seed: 53 }); G.ellipse(ctx, 62, -100, 62, 70, { fill: MASK, lw: 0, seed: 54 });
    G.poly(ctx, [[-18, -220], [18, -220], [14, -40], [-14, -40]], { fill: '#F4E8D8', lw: 0, seed: 55 });
    const blink = (Math.sin(t * 1.3) > 0.97 ? 0.1 : 1) * (o.ojos ?? 1), er = o.miedo ? 52 : 46;
    for (const sx of [-62, 62]) {
      G.ellipse(ctx, sx, -100, er, er * blink, { fill: '#2A1A0A', lw: 4, seed: 56 + sx });
      G.ellipse(ctx, sx + 10, -112, 14, 14 * blink, { fill: '#fff', lw: 0, seed: 58 + sx });
      if (o.miedo) G.ellipse(ctx, sx, -100, 12, 12 * blink, { fill: '#C89A4A', lw: 0, seed: 60 + sx });
    }
    G.ellipse(ctx, 0, -20, 20, 14, { fill: '#2A1A0A', lw: 3, seed: 62 });
    if (o.mordida) { G.ellipse(ctx, 0, 20, 50, 34 * o.mordida, { fill: '#5A1A1A', lw: 5, seed: 63 });
      for (const dx of [-26, 26]) G.poly(ctx, [[dx - 8, 20 - 30 * o.mordida], [dx + 8, 20 - 30 * o.mordida], [dx, 20]], { fill: '#fff', lw: 2, seed: 64 + dx }); }
    else G.line(ctx, [[-22, 12], [0, 22], [22, 12]], { lw: 5, seed: 66 });
    if (o.lengua) G.ellipse(ctx, -30, 40 + 20 * o.lengua, 22, 34 * o.lengua, { fill: '#F07A8A', lw: 4, seed: 67 });
    ctx.restore();
  }
  function mano(ctx, x, y, s, rot = 0) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.rrect(ctx, -400, -50, 330, 100, 40, { fill: '#3E6FB0', lw: 6, seed: 70 });
    G.ellipse(ctx, 0, 0, 90, 70, { fill: '#F2C8A0', lw: 6, seed: 71 });
    for (let k = 0; k < 4; k++) G.limb(ctx, [[60, -45 + k * 30], [130 + Math.sin(k) * 10, -50 + k * 32]], { color: '#F2C8A0', lw: 26, outline: 4, seed: 72 + k });
    ctx.restore();
  }
  function calavera(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 3) * 8); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 70, 64, { fill: '#F4F4F4', lw: 6, seed: 80 });
    G.rrect(ctx, -34, 40, 68, 40, 10, { fill: '#F4F4F4', lw: 5, seed: 81 });
    G.ellipse(ctx, -26, -4, 18, 20, { fill: INK, lw: 0, seed: 82 }); G.ellipse(ctx, 26, -4, 18, 20, { fill: INK, lw: 0, seed: 83 });
    ctx.restore();
  }
  function telefono(ctx, x, y, s, inner) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.rrect(ctx, -250, -400, 500, 800, 50, { fill: '#1A1A22', lw: 7, seed: 90 });
    ctx.save(); ctx.beginPath(); ctx.roundRect(-225, -360, 450, 720, 26); ctx.clip(); inner(ctx); ctx.restore();
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      selva(ctx, t); rama(ctx, 1220, t);
      const [sx, sy] = shake(t, ev.venenoso, 18);
      ctx.save(); ctx.translate(sx, sy);
      loris(ctx, CX, 1000 + Math.sin(t * 2) * 8, 1.15 * pop(t, a, 0.5), t, { glow: t > ev.venenoso ? out(t, ev.venenoso, 0.4) : undefined });
      ctx.restore();
      if (t > ev.peluche && t < ev.venenoso) C.pill(ctx, t, ev.peluche, 'cara de peluche', CX, 640, '#FFB0C8');
      if (t > ev.venenoso) { calavera(ctx, 870, 700, 0.9 * pop(t, ev.venenoso, 0.4), t); C.cartel(ctx, t, ev.venenoso, 'VENENOSO', 330, 680, { col: '#7A2ACF', size: 60 }); }
      return ['Cara de peluche', 'Este hijo de p#ta *es venenoso*'];
    },
    function primate(ctx, t, a) {
      C.bg(ctx, '#EADCF8', '#C8A8F0');
      const fila = [['MONO', 200], ['GORILA', 380], ['VOS', 880]];
      for (const [n, x] of fila) { ctx.save(); ctx.globalAlpha = 0.55; G.ellipse(ctx, x, 1150 + Math.sin(t * 2 + x) * 6, 70, 110, { fill: '#9A9AA8', lw: 5, seed: 100 + x }); G.ellipse(ctx, x, 1000 + Math.sin(t * 2 + x) * 6, 55, 55, { fill: '#9A9AA8', lw: 5, seed: 101 + x }); ctx.restore();
        C.text(ctx, n, x, 1300, { size: 34, color: '#555', libre: false, shadow: false }); }
      C.glow(ctx, 630, 1050, 300, '176,76,255', 0.4 + 0.15 * Math.sin(t * 5));
      loris(ctx, 630, 1060, 0.75 * pop(t, a, 0.45), t, { glow: 1 });
      if (t > ev.unico) BIG(ctx, t, ev.unico, 'ÚNICO', 630, 700, '#B04CFF', 120);
      if (t > ev.primate) C.pill(ctx, t, ev.primate, 'primate venenoso', 630, 800, VEN);
      return ['El loris perezoso', 'el único *primate venenoso*'];
    },
    function codo(ctx, t, a) {
      C.bg(ctx, '#2A1A3A', '#120A1E');
      C.glow(ctx, CX, 1000, 420, '176,76,255', 0.25);
      const lick = t > ev.chupa ? 0.5 + 0.5 * Math.sin((t - ev.chupa) * 9) : 0;
      loris(ctx, CX + 60, 1040, 1.25, t, { brazos: 'codo', glow: 1.3, lengua: lick });
      if (t > ev.glandula) C.pill(ctx, t, ev.glandula, 'glándula en el codo', 330, 660, VEN);
      if (t > ev.chupa) C.globo(ctx, t, ev.chupa, 'SLURP', 820, 700, { size: 50 });
      if (t > ev.saliva) for (let k = 0; k < 4; k++) { const p = ((t - ev.saliva) * 0.9 + k / 4) % 1; G.ellipse(ctx, CX + 20 + k * 8, 1120 + p * 200, 10, 14, { fill: `rgba(176,76,255,${1 - p})`, lw: 2, seed: 110 + k }); }
      if (t > ev.saliva) C.pill(ctx, t, ev.saliva, 'veneno + saliva', CX, 1290, '#FFD22E');
      return ['Se chupa el codo', 'y *se arma el veneno*'];
    },
    function mordida(ctx, t, a) {
      selva(ctx, t, 1);
      const [sx, sy] = shake(t, ev.mordida, 26);
      ctx.save(); ctx.translate(sx, sy);
      const reach = t < ev.mordida ? out(t, a, 0.9) : 1;
      mano(ctx, lerp(1300, 640, reach), 1000, 1.1, Math.PI);
      loris(ctx, 380, 1060, 0.95, t, { mordida: t > ev.mordida - 0.15 ? out(t, ev.mordida - 0.15, 0.2) : 0, rot: 0.1 });
      ctx.restore();
      if (t > ev.hospital) { const k = pop(t, ev.hospital, 0.4); G.rrect(ctx, 780 - 70 * k, 650 - 22 * k, 140 * k, 44 * k, 6, { fill: '#E8324A', lw: 5, seed: 120 }); G.rrect(ctx, 780 - 22 * k, 650 - 70 * k, 44 * k, 140 * k, 6, { fill: '#E8324A', lw: 5, seed: 121 });
        C.cartel(ctx, t, ev.hospital, 'AL HOSPITAL', 360, 680, { col: '#E8324A', size: 56 }); }
      if (t > ev.shock) C.pill(ctx, t, ev.shock, 'shock alérgico', CX, 1290, '#E8324A');
      return ['Un mordisco', 'y *al hospital*'];
    },
    function pelo(ctx, t, a) {
      C.bg(ctx, '#1E2A4A', '#0E1428');
      loris(ctx, 430, 1060, 1.0, t, { brazos: 'codo', glow: 1, lengua: 0.4 + 0.3 * Math.sin(t * 7) });
      for (let i = 0; i < 14; i++) { const an = i * 0.45 + t * 1.5, r = 170 + (i % 3) * 30; const x = 430 + Math.cos(an) * r, y = 1060 + Math.sin(an) * r * 1.1;
        ctx.save(); ctx.globalAlpha = 0.4 + 0.6 * Math.abs(Math.sin(t * 5 + i)); G.star(ctx, x, y, 14, { fill: '#D08CFF', seed: 130 + i, rot: t }); ctx.restore(); }
      const back = t > ev.nadie ? out(t, ev.nadie, 0.5) : 0;
      mano(ctx, lerp(lerp(1250, 930, out(t, a, 1)), 1250, back), 1000, 0.9, Math.PI);
      if (t > ev.pelo) C.pill(ctx, t, ev.pelo, 'veneno en el pelo', 430, 650, VEN);
      if (t > ev.nadie) C.cartel(ctx, t, ev.nadie, 'NO SE TOCA', 760, 760, { col: '#E8324A', size: 52 });
      return ['Se peina con veneno', 'para que *nadie lo toque*'];
    },
    function cosquillas(ctx, t, a) {
      C.bg(ctx, '#FFE6F0', '#FFC0D8');
      telefono(ctx, CX, 960, 0.95, (c) => {
        C.bg(c, '#FFF6E8', '#F8DCC0');
        const up = t > ev.levanta ? 1 : 0;
        loris(c, 0, 80, 0.85, t, { brazos: up ? 'arriba' : 'abajo', glow: up ? 0.8 : undefined, miedo: up });
        const tk = Math.sin(t * 14) * 20;
        mano(c, 170 + tk, 190, 0.7, Math.PI + 0.3);
        for (let k = 0; k < 6; k++) { const p = ((t * 0.7) + k / 6) % 1; G.heart(c, 160 + Math.sin(k * 2 + t) * 30, 300 - p * 600, 2.2, { fill: `rgba(224,80,106,${1 - p})`, seed: 140 + k }); }
      });
      if (t > ev.cosquillas && t < ev.riendo) C.globo(ctx, t, ev.cosquillas, 'JIJI QUÉ TIERNO', CX, 640, { size: 46 });
      if (t > ev.riendo) BIG(ctx, t, ev.riendo, 'NO SE RÍE', CX, 680, '#E8324A', 110);
      return ['Los videos de cosquillas', '*no es risa*'];
    },
    function miedo(ctx, t, a) {
      C.bg(ctx, '#3A1020', '#180610');
      C.glow(ctx, CX, 1000, 380, '232,50,74', 0.25 + 0.1 * Math.sin(t * 6));
      const tr = Math.sin(t * 40) * 6;
      loris(ctx, CX + tr, 1040, 1.2, t, { brazos: 'arriba', miedo: true, glow: 1.4 });
      for (let k = 0; k < 3; k++) { const p = ((t * 1.2) + k / 3) % 1; G.ellipse(ctx, CX + 190 + k * 20, 850 + p * 120, 12, 18, { fill: `rgba(140,200,255,${1 - p})`, lw: 2, seed: 150 + k }); }
      if (t > ev.cagado) C.pill(ctx, t, ev.cagado, 'cagado hasta las patas', CX, 650, '#FFD22E');
      if (t > ev.veneno) C.pill(ctx, t, ev.veneno, 'cargando veneno', CX, 1290, VEN);
      return ['Brazos arriba =', '*sacando el veneno*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#E8F0FF', '#B8CCF0');
      telefono(ctx, 380, 1000, 0.75, (c) => { C.bg(c, '#FFF6E8', '#F8DCC0'); loris(c, 0, 60, 0.7, t, { brazos: 'arriba', miedo: true, glow: 1 }); });
      const k = t > ev.like ? pop(t, ev.like, 0.4) : 0.8 + 0.05 * Math.sin(t * 6);
      ctx.save(); ctx.translate(820, 980); ctx.scale(k, k);
      G.ellipse(ctx, 0, 0, 110, 110, { fill: t > ev.like ? '#E0506A' : '#fff', lw: 6, seed: 160 });
      G.heart(ctx, 0, 6, 4.2, { fill: t > ev.like ? '#fff' : '#E0506A', seed: 161 });
      ctx.restore();
      if (t > ev.like) for (let i = 0; i < 8; i++) { const an = i * 0.785, p = out(t, ev.like, 0.5); G.line(ctx, [[820 + Math.cos(an) * 130 * p, 980 + Math.sin(an) * 130 * p], [820 + Math.cos(an) * 170 * p, 980 + Math.sin(an) * 170 * p]], { color: '#E0506A', lw: 7, seed: 162 + i }); }
      BIG(ctx, t, ev.pelotudo, 'GIL', 820, 760, '#E8324A', 150);
      return ['Y vos', '*le diste like*'];
    },
  ], { titular: 'gsap' });
})();
