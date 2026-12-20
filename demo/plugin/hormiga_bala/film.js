// La hormiga bala: la picadura más dolorosa del mundo, duele como un balazo hasta 24 h en oleadas, primera en la lista del que se hizo picar por todo, el ritual de los guantes Sateré-Mawé.
// Zona útil: y 560-1340. Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    picadura: cue(0, 'picadura'), dolorosa: cue(0, 'dolorosa'), mundo: cue(0, 'mundo'),
    hormiga: cue(1, 'hormiga'), balazo: cue(1, 'balazo'),
    dolor: cue(2, 'dolor'), veinticuatro: cue(2, 'veinticuatro'), oleadas: cue(2, 'oleadas'),
    tipo: cue(3, 'tipo'), picar: cue(3, 'picar'), medir: cue(3, 'medir'), primera: cue(3, 'primera'),
    amazonas: cue(4, 'amazonas'), guantes: cue(4, 'guantes'), pibes: cue(4, 'pibes'), hombres: cue(4, 'hombres'),
    diez: cue(5, 'diez'), mano: cue(5, 'mano'), gritar: cue(5, 'gritar'),
    veces: cue(6, 'veces'), veinte: cue(6, 'veinte'), sacados: cue(6, 'sacados'),
    llorás: cue(7, 'llorás'), mosquito: cue(7, 'mosquito'), pelotudo: cue(7, 'pelotudo'),
  };
  const INK = '#0b1030', NEG = '#2A1A12', ROJO = '#8A2A1A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  function selva(ctx, t, top = '#2A6A3A', bot = '#0E2A16') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 7; i++) { const x = 60 + i * 160; G.poly(ctx, [[x, 560], [x + 80 + Math.sin(t + i) * 10, 800], [x - 60, 820]], { fill: i % 2 ? '#3A8A4A' : '#2E7A3E', lw: 4, seed: 10 + i }); }
    G.poly(ctx, [[-60, 1240], [1140, 1220], [1140, 2100], [-60, 2100]], { fill: '#5A3A1A', lw: 6, seed: 20 });
    G.rrect(ctx, 820, 560, 120, 700, 30, { fill: '#6A4424', lw: 6, seed: 21 });
  }
  // hormiga de costado mirando a la derecha. o: pica (aguijón para adelante), enojada, flip
  function hormiga(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s); ctx.rotate(o.rot || 0);
    const w = o.camina ? Math.sin(t * 16) : 0;
    for (let k = 0; k < 3; k++) for (const sd of [-1, 1]) G.limb(ctx, [[-20 + k * 40, 20], [-40 + k * 50 + w * 14 * sd, 80], [-60 + k * 60 + w * 20 * sd, 120]], { color: NEG, lw: 10, outline: 3, seed: 30 + k + sd * 5 });
    // abdomen con aguijón
    ctx.save(); ctx.translate(-130, 10); ctx.rotate(o.pica ? -0.5 : 0);
    G.ellipse(ctx, 0, 0, 90, 64, { fill: ROJO, lw: 6, seed: 40 }); for (let k = 0; k < 3; k++) G.line(ctx, [[-50 + k * 35, -50], [-50 + k * 35, 50]], { color: '#5A1A0A', lw: 4, seed: 41 + k });
    G.poly(ctx, [[-86, -6], [-150 - (o.pica ? 30 : 0), 6], [-86, 18]], { fill: '#111', lw: 3, seed: 44 });
    ctx.restore();
    G.ellipse(ctx, -30, 0, 26, 20, { fill: NEG, lw: 4, seed: 45 });
    G.ellipse(ctx, 30, -6, 50, 34, { fill: ROJO, lw: 5, seed: 46 });
    G.ellipse(ctx, 110, -20, 50, 44, { fill: ROJO, lw: 6, seed: 47 });
    // mandíbulas
    G.poly(ctx, [[150, 0], [200, 10 + Math.sin(t * 10) * 6], [150, 20]], { fill: '#111', lw: 3, seed: 48 });
    G.ellipse(ctx, 120, -34, 12, 12, { fill: '#fff', lw: 3, seed: 49 }); G.ellipse(ctx, 124, -34, 6, 6, { fill: INK, lw: 0, seed: 50 });
    if (o.enojada !== false) G.line(ctx, [[100, -56], [146, -46]], { lw: 6, seed: 51 });
    G.line(ctx, [[130, -60], [170, -130 + Math.sin(t * 5) * 10], [210, -140]], { color: '#111', lw: 5, seed: 52 });
    ctx.restore();
  }
  function mano(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
    G.rrect(ctx, -420, -55, 340, 110, 40, { fill: '#C8784A', lw: 6, seed: 60 });
    G.ellipse(ctx, 0, 0, 100, 76, { fill: o.roja ? '#E8605A' : '#C8784A', lw: 6, seed: 61 });
    for (let k = 0; k < 4; k++) G.limb(ctx, [[70, -48 + k * 32], [150, -54 + k * 34]], { color: o.roja ? '#E8605A' : '#C8784A', lw: 28, outline: 4, seed: 62 + k });
    if (o.roja) for (let k = 0; k < 5; k++) G.ellipse(ctx, -40 + k * 30, -20 + (k % 2) * 30, 10, 10, { fill: '#B0201A', lw: 0, seed: 70 + k });
    ctx.restore();
  }
  function guante(ctx, x, y, s, t, n = 1) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.rrect(ctx, -140, -60, 280, 320, 60, { fill: '#D8B870', lw: 7, seed: 80 });
    for (let r = 0; r < 6; r++) for (let c = 0; c < 4; c++) G.line(ctx, [[-120 + c * 70, -40 + r * 50], [-60 + c * 70, -10 + r * 50]], { color: '#A88840', lw: 5, seed: 81 + r * 4 + c });
    for (let k = 0; k < 5; k++) G.limb(ctx, [[-110 + k * 55, -60], [-120 + k * 58, -190 + (k === 0 ? 90 : Math.abs(k - 2) * 20)]], { color: '#D8B870', lw: 50, outline: 6, seed: 110 + k });
    // hormigas trepando
    for (let i = 0; i < 8 * n; i++) { const p = ((t * 0.3) + i / (8 * n)) % 1; hormiga(ctx, -120 + (i * 53) % 240, 240 - p * 380, 0.22, t, { camina: true, rot: -1.4 }); }
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      selva(ctx, t);
      const [sx, sy] = shake(t, ev.dolorosa, 22);
      ctx.save(); ctx.translate(sx, sy);
      hormiga(ctx, 470, 1080, 1.5 * pop(t, a, 0.5), t, { camina: t < ev.picadura, pica: t > ev.picadura });
      ctx.restore();
      if (t > ev.dolorosa) C.cartel(ctx, t, ev.dolorosa, 'LA MÁS DOLOROSA', CX, 700, { col: '#E8324A', size: 56 });
      if (t > ev.mundo) C.pill(ctx, t, ev.mundo, 'del mundo', CX, 820, '#FFD22E');
      return ['La picadura número uno', 'Esta hija de p#ta *te destroza*'];
    },
    function bala(ctx, t, a) {
      C.bg(ctx, '#FFE6C8', '#F8B888');
      // una bala que vuela y se transforma en la hormiga
      const p = clamp((t - a) / Math.max(0.6, ev.balazo - a));
      if (p < 1) { const bx = lerp(-80, CX, p); ctx.save(); ctx.translate(bx, 1000); G.rrect(ctx, -70, -22, 110, 44, 22, { fill: '#C8A040', lw: 5, seed: 90 }); ctx.restore(); for (let k = 1; k < 5; k++) G.line(ctx, [[bx - 90 - k * 40, 990 + k * 5], [bx - 130 - k * 40, 990 + k * 5]], { color: '#C8A040', lw: 5, seed: 91 + k }); }
      else { hormiga(ctx, CX, 1020, 1.6 * pop(t, ev.balazo, 0.4), t, { pica: true }); C.glow(ctx, CX, 1020, 300, '255,200,80', 0.4 * clamp(1 - (t - ev.balazo))); }
      if (t > ev.hormiga) C.pill(ctx, t, ev.hormiga, 'hormiga bala', CX, 650, ROJO);
      if (t > ev.balazo) C.cartel(ctx, t, ev.balazo, 'COMO UN BALAZO', CX, 1290, { col: '#0b1030', size: 52 });
      return ['Le dicen bala', 'porque *duele como un balazo*'];
    },
    function horas(ctx, t, a) {
      C.bg(ctx, '#3A1020', '#160610');
      // reloj de 24 h que gira y ondas de dolor
      const an = (t - a) * 2.5;
      G.ellipse(ctx, 330, 960, 200, 200, { fill: '#fff', lw: 8, seed: 100 });
      for (let k = 0; k < 12; k++) G.line(ctx, [[330 + Math.cos(k * 0.52) * 170, 960 + Math.sin(k * 0.52) * 170], [330 + Math.cos(k * 0.52) * 190, 960 + Math.sin(k * 0.52) * 190]], { lw: 5, seed: 101 + k });
      G.line(ctx, [[330, 960], [330 + Math.cos(an) * 150, 960 + Math.sin(an) * 150]], { lw: 8, seed: 120 }); G.line(ctx, [[330, 960], [330 + Math.cos(an / 12) * 100, 960 + Math.sin(an / 12) * 100]], { lw: 10, seed: 121 });
      mano(ctx, 820, 980, 0.9, t, { roja: true, rot: Math.PI });
      for (let k = 0; k < 3; k++) { const p = ((t * 0.8) + k / 3) % 1; G.ellipse(ctx, 720, 980, 60 + p * 260, 50 + p * 220, { fill: 'rgba(0,0,0,0)', lw: 8 * (1 - p), seed: 125 + k }); }
      if (t > ev.veinticuatro) BIG(ctx, t, ev.veinticuatro, '24 HORAS', 330, 700, '#FFD22E', 100);
      if (t > ev.oleadas) C.pill(ctx, t, ev.oleadas, 'en oleadas', 760, 1290, '#E8324A');
      return ['Te duele', '*hasta 24 horas*'];
    },
    function schmidt(ctx, t, a) {
      C.bg(ctx, '#FFF6E0', '#FFE6B8');
      // tabla de posiciones del dolor: la hormiga bala en el puesto 1 con medalla
      const filas = [['1', 'HORMIGA BALA', '#FFD22E'], ['2', 'AVISPA', '#D8D8E0'], ['3', 'ABEJA', '#E8A060']];
      filas.forEach(([n, s, col], i) => { const t0 = a + 0.3 + (2 - i) * 0.35; if (t > t0) { const k = pop(t, t0, 0.35); ctx.save(); ctx.translate(CX, 760 + i * 140); ctx.scale(k, k);
        G.rrect(ctx, -380, -55, 760, 110, 20, { fill: i ? '#fff' : '#FFF2B8', lw: 6, seed: 130 + i }); G.ellipse(ctx, -310, 0, 40, 40, { fill: col, lw: 5, seed: 134 + i });
        C.text(ctx, n, -310, 16, { size: 44, color: INK, libre: false, shadow: false }); C.text(ctx, s, 40, 18, { size: 50, color: INK, libre: false, shadow: false }); ctx.restore(); } });
      hormiga(ctx, 840, 1230, 0.6, t, { camina: true });
      if (t > ev.picar) C.pill(ctx, t, ev.picar, 'se hizo picar por todo', CX, 620, '#19B8B2');
      return ['El que midió el dolor', 'la puso *primera*'];
    },
    function guantes(ctx, t, a) {
      selva(ctx, t, '#3A7A3A', '#123A1A');
      guante(ctx, CX - 40, 1050, 1.15 * pop(t, ev.guantes - 0.2, 0.4), t, 1.5);
      if (t > ev.amazonas) C.pill(ctx, t, ev.amazonas, 'Amazonas', 300, 650, '#3AA060');
      if (t > ev.guantes) C.pill(ctx, t, ev.guantes, 'guantes con cientos', 780, 650, '#D8B870');
      if (t > ev.hombres) C.cartel(ctx, t, ev.hombres, 'PARA HACERSE HOMBRES', CX, 1300, { col: ROJO, size: 46 });
      return ['Los Sateré-Mawé', '*meten cientos en guantes*'];
    },
    function minutos(ctx, t, a) {
      C.bg(ctx, '#2A1A3A', '#120A1E');
      const [sx, sy] = shake(t, a + 0.1, 8, 99);
      ctx.save(); ctx.translate(sx * 0.3, sy * 0.3);
      // la mano metida en el guante, cara aguantando con los dientes apretados
      guante(ctx, 360, 1080, 0.9, t, 1);
      ctx.save(); ctx.translate(780, 900);
      G.ellipse(ctx, 0, 0, 130, 150, { fill: '#C8784A', lw: 6, seed: 140 });
      G.line(ctx, [[-60, -30], [-20, -20]], { lw: 7, seed: 141 }); G.line(ctx, [[60, -30], [20, -20]], { lw: 7, seed: 142 });
      G.rrect(ctx, -50, 40, 100, 34, 8, { fill: '#fff', lw: 5, seed: 143 }); G.line(ctx, [[-50, 57], [50, 57]], { lw: 3, seed: 144 });
      for (let k = 0; k < 2; k++) { const p = ((t * 1.3) + k / 2) % 1; G.ellipse(ctx, -110 + k * 220, -40 + p * 80, 10, 14, { fill: `rgba(140,200,255,${1 - p})`, lw: 2, seed: 145 + k }); }
      ctx.restore(); ctx.restore();
      const m = t > ev.diez ? Math.min(10, Math.floor((t - ev.diez) * 4)) : 0;
      if (t > ev.diez) C.text(ctx, String(m).padStart(2, '0') + ':00', 780, 1180, { size: 90, color: '#FFD22E', stroke: INK, strokeW: 10, libre: false });
      if (t > ev.gritar) C.pill(ctx, t, ev.gritar, 'sin gritar', 780, 650, '#E8324A');
      return ['Diez minutos', '*sin gritar*'];
    },
    function veces(ctx, t, a) {
      C.bg(ctx, '#FFE8D8', '#F8C0A0');
      // contador de marquitas en la pared hasta 20
      guante(ctx, 860, 1120, 0.5, t, 1);
      const n = Math.min(20, Math.floor(Math.max(0, t - a) * 2) + (t > ev.veinte ? Math.floor((t - ev.veinte) * 14) : 0));
      for (let i = 0; i < n; i++) { const g = Math.floor(i / 5), j = i % 5, gx = 200 + (g % 2) * 380, gy = 800 + Math.floor(g / 2) * 220;
        if (j < 4) G.line(ctx, [[gx + j * 50, gy], [gx + j * 50 + 4, gy + 150]], { lw: 10, seed: 150 + i }); else G.line(ctx, [[gx - 20, gy + 120], [gx + 180, gy + 30]], { color: '#E8324A', lw: 10, seed: 150 + i }); }
      if (t > ev.veinte) BIG(ctx, t, ev.veinte, '×20', 860, 700, '#E8324A', 110);
      if (t > ev.sacados) C.pill(ctx, t, ev.sacados, 'los muy sacados', CX, 1300, '#7A2ACF');
      return ['Y no es una vez', 'lo repiten *unas veinte*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#E0F0FF', '#B8D8F8');
      // vos llorando a mares por la ronchita de un mosquito
      ctx.save(); ctx.translate(360, 1000);
      G.rrect(ctx, -110, 120, 220, 260, 50, { fill: '#3E6FB0', lw: 6, seed: 160 });
      G.ellipse(ctx, 0, 0, 120, 130, { fill: '#F2C8A0', lw: 6, seed: 161 });
      G.line(ctx, [[-60, -20], [-20, -10]], { lw: 6, seed: 162 }); G.line(ctx, [[60, -20], [20, -10]], { lw: 6, seed: 163 });
      G.ellipse(ctx, 0, 60, 40, 24, { fill: '#8A2A2A', lw: 5, seed: 164 });
      for (const sd of [-1, 1]) for (let k = 0; k < 3; k++) { const p = ((t * 1.5) + k / 3) % 1; G.ellipse(ctx, sd * (60 + p * 90), -10 + p * 100, 12, 16, { fill: `rgba(120,190,255,${1 - p})`, lw: 2, seed: 165 + k + sd * 5 }); }
      G.ellipse(ctx, 120, 200, 12, 12, { fill: '#F08080', lw: 3, seed: 175 });
      ctx.restore();
      // el mosquito
      const mx = 760 + Math.sin(t * 3) * 60, my = 860 + Math.cos(t * 4) * 40;
      G.ellipse(ctx, mx, my, 30, 12, { fill: '#5A5A6A', lw: 4, seed: 180 }); G.line(ctx, [[mx + 26, my], [mx + 70, my + 6]], { lw: 3, seed: 181 });
      ctx.save(); ctx.globalAlpha = 0.6; G.ellipse(ctx, mx - 4, my - 22 + Math.sin(t * 60) * 4, 24, 10, { fill: '#DDF6FF', lw: 2, seed: 182 }); ctx.restore();
      hormiga(ctx, 800, 1240, 0.5, t, { camina: false });
      if (t > ev.mosquito) C.pill(ctx, t, ev.mosquito, 'un mosquito', 760, 760, '#5A5A6A');
      BIG(ctx, t, ev.pelotudo, 'PELOTUDO', 760, 1110, '#E8324A', 76);
      return ['Y vos llorás', '*por un mosquito*'];
    },
  ], { titular: 'gsap' });
})();
