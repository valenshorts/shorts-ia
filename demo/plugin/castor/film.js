// El castor en Tierra del Fuego: dientes naranjas con hierro, voltea árboles, diques, 1946, decenas de miles, castóreo = saborizante de vainilla.
// Zona útil: y 560-1340. Titular con curvas GSAP. Guiño local (Tierra del Fuego).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    rompe: cue(0, 'rompe'), tierra: cue(0, 'tierra'), fuego: cue(0, 'fuego'),
    dientes: cue(1, 'dientes'), naranjas: cue(1, 'naranjas'), hierro: cue(1, 'hierro'), crecer: cue(1, 'crecer'),
    royendo: cue(2, 'royendo'), voltear: cue(2, 'voltear'), noche: cue(2, 'noche'),
    troncos: cue(3, 'troncos'), diques: cue(3, 'diques'), inundan: cue(3, 'inundan'), bosques: cue(3, 'bosques'),
    y1946: cue(4, '1946'), canadienses: cue(4, 'canadienses'), tapados: cue(4, 'tapados'), piel: cue(4, 'piel'),
    hoy: cue(5, 'hoy'), miles: cue(5, 'miles'), destrozando: cue(5, 'destrozando'), nativo: cue(5, 'nativo'),
    atenti: cue(6, 'atenti'), glandulas: cue(6, 'glándulas'), orto: cue(6, 'orto'), vainilla: cue(6, 'vainilla'),
    helado: cue(7, 'helado'), culo: cue(7, 'culo'), castor: cue(7, 'castor'), gil: cue(7, 'gil'),
  };
  const INK = '#0b1030', FUR = '#8A5A30', FUR2 = '#6A4220', COLA = '#4A3A3A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // bosque fueguino: lengas, montañas nevadas, agua
  function bosque(ctx, t, o = {}) {
    C.bg(ctx, o.noche ? '#1A2246' : '#BFE0F0', o.noche ? '#2E3A6A' : '#E8F4F8');
    G.poly(ctx, [[-60, 1000], [200, 700], [380, 900], [600, 640], [860, 900], [1140, 720], [1140, 1100], [-60, 1100]], { fill: o.noche ? '#4A5680' : '#8AA0B8', lw: 5, seed: 10 });
    G.poly(ctx, [[170, 730], [200, 700], [235, 735], [205, 760]], { fill: '#fff', lw: 3, seed: 11 }); G.poly(ctx, [[565, 675], [600, 640], [640, 680], [600, 700]], { fill: '#fff', lw: 3, seed: 12 });
    G.poly(ctx, [[-60, 1180], [1140, 1160], [1140, 2100], [-60, 2100]], { fill: o.agua ? '#4A8ABF' : '#5A8A4A', lw: 6, seed: 13 });
    if (!o.sinArboles) for (let i = 0; i < 5; i++) { const x = 80 + i * 230; arbol(ctx, x, 1180, 0.9 + (i % 2) * 0.15, t, 20 + i, o.secos); }
  }
  function arbol(ctx, x, y, s, t, seed, seco = false, caida = 0) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(caida * 1.45); ctx.scale(s, s);
    G.rrect(ctx, -22, -260, 44, 260, 10, { fill: seco ? '#8A7A6A' : '#6A4424', lw: 5, seed });
    if (!seco) { const sw = Math.sin(t * 1.3 + seed) * 6; G.ellipse(ctx, sw, -320, 110, 90, { fill: '#3E7A3A', lw: 5, seed: seed + 50 }); G.ellipse(ctx, -50 + sw, -270, 70, 60, { fill: '#4E8A44', lw: 4, seed: seed + 60 }); }
    else { G.line(ctx, [[0, -200], [-60, -280]], { color: '#8A7A6A', lw: 10, seed: seed + 70 }); G.line(ctx, [[0, -230], [50, -300]], { color: '#8A7A6A', lw: 10, seed: seed + 71 }); }
    ctx.restore();
  }
  // el castor de costado mirando a la derecha. o: roe (masticando), dientes (0..1 brillo), cola (golpe), glandula (0..1 brillo en el culo)
  function castor(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 2) * 5); ctx.scale(o.flip ? -s : s, s);
    // cola de paleta con cuadriculado
    const cg = o.cola ? Math.sin(t * 10) * 0.3 : Math.sin(t * 2) * 0.08;
    ctx.save(); ctx.translate(-170, 60); ctx.rotate(cg);
    G.ellipse(ctx, -110, 20, 130, 50, { fill: COLA, lw: 6, seed: 30 });
    for (let k = 0; k < 4; k++) G.line(ctx, [[-200 + k * 55, -15], [-200 + k * 55, 55]], { color: '#2A2020', lw: 3, seed: 31 + k });
    ctx.restore();
    if (o.glandula) { C.glow(ctx, -170, 60, 120 * o.glandula, '255,235,150', 0.8); }
    // cuerpo
    G.ellipse(ctx, 0, 30, 190, 140, { fill: FUR, lw: 6, seed: 40 });
    G.ellipse(ctx, 40, 70, 110, 80, { fill: '#A87A4A', lw: 4, seed: 41 });
    // patas
    G.ellipse(ctx, -60, 160, 50, 26, { fill: FUR2, lw: 5, seed: 42 }); G.ellipse(ctx, 110, 160, 50, 26, { fill: FUR2, lw: 5, seed: 43 });
    // cabeza
    G.ellipse(ctx, 190, -60, 110, 95, { fill: FUR, lw: 6, seed: 44 });
    G.ellipse(ctx, 140, -150, 26, 22, { fill: FUR2, lw: 4, seed: 45 });
    G.ellipse(ctx, 270, -40, 50, 40, { fill: '#B88A5A', lw: 4, seed: 46 });
    G.ellipse(ctx, 300, -60, 18, 14, { fill: '#2A1A10', lw: 3, seed: 47 });
    G.ellipse(ctx, 210, -90, 16, 18, { fill: '#fff', lw: 3, seed: 48 }); G.ellipse(ctx, 214, -88, 8, 9, { fill: INK, lw: 0, seed: 49 });
    G.line(ctx, [[190, -118], [232, -112]], { lw: 5, seed: 50 });
    // dientes naranjas
    const ch = o.roe ? Math.abs(Math.sin(t * 16)) * 8 : 0;
    G.rrect(ctx, 248, -10 + ch, 22, 46, 4, { fill: '#F28C28', lw: 4, seed: 51 }); G.rrect(ctx, 270, -10 + ch, 22, 46, 4, { fill: '#F28C28', lw: 4, seed: 52 });
    if (o.dientes) { ctx.save(); ctx.globalAlpha = o.dientes * (0.6 + 0.4 * Math.sin(t * 8)); C.glow(ctx, 270, 15, 80, '255,160,60', 0.9); ctx.restore(); }
    ctx.restore();
  }
  function astillas(ctx, x, y, t, seed) {
    for (let k = 0; k < 6; k++) { const p = ((t * 1.8) + k / 6) % 1; G.rrect(ctx, x + Math.cos(k * 1.1) * 120 * p, y - 60 * p + 160 * p * p, 22, 10, 3, { fill: '#D8A860', lw: 2, seed: seed + k }); }
  }

  C.film([
    function hook(ctx, t, a) {
      bosque(ctx, t);
      const [sx, sy] = shake(t, ev.rompe, 18);
      ctx.save(); ctx.translate(sx, sy);
      castor(ctx, 470, 1170, 1.05 * pop(t, a, 0.5), t, { roe: true, cola: t > ev.rompe });
      ctx.restore();
      if (t > ev.tierra) C.cartel(ctx, t, ev.tierra, 'TIERRA DEL FUEGO', CX, 690, { col: '#19B8B2', size: 52 });
      return ['Rompe bolas', 'Este hijo de p#ta *se morfa el sur*'];
    },
    function dientes(ctx, t, a) {
      C.bg(ctx, '#FFF0D8', '#FFD8A8');
      // primer plano de la cara con los dientes naranjas que crecen
      ctx.save(); ctx.translate(-180, 0);
      castor(ctx, 560, 1100, 1.9, t, { dientes: t > ev.naranjas ? 1 : 0 });
      ctx.restore();
      if (t > ev.naranjas) C.pill(ctx, t, ev.naranjas, 'dientes naranjas', 780, 660, '#F28C28');
      if (t > ev.hierro) { const k = pop(t, ev.hierro, 0.4); G.rrect(ctx, 250 - 70 * k, 640, 140 * k, 120 * k, 14, { fill: '#9AA0AA', lw: 6, seed: 60 }); C.text(ctx, 'Fe', 250, 720, { size: 64 * k, color: '#fff', stroke: INK, strokeW: 8 }); }
      if (t > ev.crecer) C.pill(ctx, t, ev.crecer, 'nunca paran de crecer', CX, 1290, '#E8324A');
      return ['Dientes con hierro', 'que *no paran de crecer*'];
    },
    function arboles(ctx, t, a) {
      bosque(ctx, t, { noche: true, sinArboles: true });
      for (let i = 0; i < 6; i++) { ctx.save(); ctx.globalAlpha = 0.6 + 0.4 * Math.sin(t * 3 + i); G.star(ctx, 120 + i * 170, 620 + (i % 2) * 40, 10, { fill: '#FFF2C8', seed: 70 + i }); ctx.restore(); }
      const cae = t > ev.noche ? out(t, ev.noche, 0.9) : 0;
      arbol(ctx, 720, 1180, 1.2, t, 80, false, cae);
      castor(ctx, 430, 1170, 0.95, t, { roe: cae < 0.5 });
      if (cae < 0.9) astillas(ctx, 700, 1120, t, 90);
      if (t > ev.voltear) C.pill(ctx, t, ev.voltear, 'voltea un arbolito', 330, 650, '#D8A860');
      if (t > ev.noche) C.cartel(ctx, t, ev.noche, 'EN UNA NOCHE', 760, 760, { col: '#3A4A8A', size: 52 });
      return ['Roe y roe', '*y lo voltea*'];
    },
    function dique(ctx, t, a) {
      bosque(ctx, t, { agua: true, secos: t > ev.inundan });
      // el dique de troncos y el agua que sube
      const sube = out(t, ev.inundan, 1.4);
      ctx.save(); ctx.globalAlpha = 0.75; ctx.fillStyle = '#4A8ABF'; ctx.fillRect(-60, 1160 - 260 * sube, 700, 260 * sube + 900); ctx.restore();
      for (let k = 0; k < 7; k++) G.rrect(ctx, 600 + (k % 2) * 14, 1180 - k * 46, 300, 40, 18, { fill: '#7A5030', lw: 5, seed: 100 + k });
      castor(ctx, 860, 860 + Math.sin(t * 2) * 6, 0.7, t, { flip: true, cola: true });
      if (t > ev.diques) C.pill(ctx, t, ev.diques, 'arma diques', 760, 650, '#7A5030');
      if (t > ev.inundan) C.cartel(ctx, t, ev.inundan, 'BOSQUE INUNDADO', 330, 760, { col: '#3A7ABF', size: 48 });
      return ['Con los troncos', '*inunda bosques*'];
    },
    function viaje(ctx, t, a) {
      // foto vieja color sepia: 1946, barco desde Canadá, tapados de piel
      C.bg(ctx, '#E8D8B0', '#C8B080');
      ctx.save(); ctx.translate(CX, 980); ctx.rotate(-0.03 + Math.sin(t) * 0.01);
      G.rrect(ctx, -420, -330, 840, 640, 12, { fill: '#D8C090', lw: 8, seed: 110 });
      G.poly(ctx, [[-400, 120], [400, 120], [400, 300], [-400, 300]], { fill: '#8AA0A8', lw: 4, seed: 111 });
      const bx = lerp(-300, 120, out(t, a, 2.5));
      G.poly(ctx, [[bx - 150, 70], [bx + 150, 70], [bx + 110, 140], [bx - 120, 140]], { fill: '#6A4A30', lw: 5, seed: 112 });
      G.rrect(ctx, bx - 40, -20, 70, 90, 6, { fill: '#8A6A4A', lw: 4, seed: 113 });
      for (let k = 0; k < 3; k++) castor(ctx, bx - 100 + k * 70, 60, 0.18, t, {});
      ctx.restore();
      if (t > ev.y1946) BIG(ctx, t, ev.y1946, '1946', CX, 720, '#8A5A30', 120);
      if (t > ev.canadienses) C.pill(ctx, t, ev.canadienses, 'castores de Canadá', 330, 1290, '#E8324A');
      if (t > ev.tapados) C.cartel(ctx, t, ev.tapados, 'PARA TAPADOS', 760, 1260, { col: '#6A4A30', size: 46 });
      return ['Los trajeron', '*para hacer tapados*'];
    },
    function miles(ctx, t, a) {
      bosque(ctx, t, { secos: true });
      // una horda de castores que va llenando la pantalla
      const n = Math.min(14, Math.floor((t - a) * 5) + 1);
      for (let i = 0; i < n; i++) { const x = 100 + (i * 157) % 900, y = 1220 + (i % 3) * 70 - Math.floor(i / 7) * 40; castor(ctx, x + Math.sin(t * 3 + i) * 10, y, 0.38, t, { roe: true, flip: i % 2 }); }
      if (t > ev.miles) BIG(ctx, t, ev.miles, 'DECENAS DE MILES', CX, 700, '#FFD22E', 76);
      if (t > ev.nativo) C.pill(ctx, t, ev.nativo, 'bosque nativo destrozado', CX, 820, '#E8324A');
      return ['Hoy son', '*decenas de miles*'];
    },
    function orto(ctx, t, a) {
      C.bg(ctx, '#FFF4E0', '#FFE0B8');
      castor(ctx, 560, 1080, 1.2, t, { glandula: t > ev.glandulas ? 1 : 0 });
      if (t > ev.orto) { G.line(ctx, [[240, 780], [330, 1090]], { color: '#E8324A', lw: 8, seed: 120 }); G.poly(ctx, [[312, 1080], [348, 1100], [336, 1060]], { fill: '#E8324A', lw: 3, seed: 121 }); C.pill(ctx, t, ev.orto, 'al lado del orto', 260, 700, '#E8324A'); }
      if (t > ev.vainilla) { const k = pop(t, ev.vainilla, 0.4); ctx.save(); ctx.translate(820, 760); ctx.scale(k, k);
        G.rrect(ctx, -60, -90, 120, 180, 20, { fill: '#F8F0D0', lw: 6, seed: 122 }); G.rrect(ctx, -30, -120, 60, 40, 8, { fill: '#6A4A2A', lw: 5, seed: 123 }); ctx.restore();
        C.cartel(ctx, t, ev.vainilla, 'SABOR VAINILLA', 760, 960, { col: '#C89A4A', size: 46 }); }
      return ['Unas glándulas', 'con *gusto a vainilla*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE4F0', '#FFC0D8');
      // un cucurucho de helado de vainilla con un castorcito asomado
      ctx.save(); ctx.translate(380, 900 + Math.sin(t * 2) * 8);
      G.poly(ctx, [[-90, 0], [90, 0], [0, 300]], { fill: '#E8B060', lw: 6, seed: 130 });
      for (let k = 0; k < 3; k++) G.line(ctx, [[-70 + k * 50, 10], [-20 + k * 30, 200]], { color: '#B07A30', lw: 3, seed: 131 + k });
      G.ellipse(ctx, 0, -40, 120, 90, { fill: '#FFF6D8', lw: 6, seed: 134 });
      G.ellipse(ctx, 30, -110, 70, 60, { fill: '#FFF6D8', lw: 5, seed: 135 });
      ctx.restore();
      castor(ctx, 780, 1150, 0.6, t, { flip: true, glandula: 0.6 });
      if (t > ev.helado) C.pill(ctx, t, ev.helado, 'helado de vainilla', 380, 700, '#FFD22E');
      if (t > ev.culo) C.globo(ctx, t, ev.culo, 'DE NADA', 820, 880, { size: 48, cola: 1 });
      BIG(ctx, t, ev.gil, 'GIL', 380, 1290, '#E8324A', 120);
      return ['Capaz te comiste', '*un helado de culo de castor*'];
    },
  ], { titular: 'gsap' });
})();
