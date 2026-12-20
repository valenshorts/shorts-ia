// La reina de las termitas: panza hinchada que no se mueve, hasta 20 mil huevos por día, la atienden las obreras, rey fiel, vive 20 años, se morfan tu casa.
// Zona útil: y 560-1340. Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    reina: cue(0, 'reina'), gorda: cue(0, 'gorda'), servida: cue(0, 'servida'),
    panza: cue(1, 'panza'), hinchada: cue(1, 'hinchada'), mover: cue(1, 'mover'),
    pone: cue(2, 'pone'), veinte: cue(2, 'veinte'), cuatro: cue(2, 'cuatro'), maquina: cue(2, 'máquina'),
    obreras: cue(3, 'obreras'), boca: cue(3, 'boca'), limpian: cue(3, 'limpian'),
    rey: cue(4, 'rey'), vida: cue(4, 'vida'), zangano: cue(4, 'zángano'),
    veinteA: cue(5, 'veinte'), mueren: cue(5, 'mueren'),
    ejercito: cue(6, 'ejército'), madera: cue(6, 'madera'), casa: cue(6, 'casa'), adentro: cue(6, 'adentro'),
    mueve: cue(7, 'mueve'), cama: cue(7, 'cama'), domingo: cue(7, 'domingo'), papafrita: cue(7, 'papafrita'),
  };
  const INK = '#0b1030', PANZA = '#F4E8D0', CAB = '#C8783A', OBR = '#E8C890';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };

  function camara(ctx, t, top = '#8A5A30', bot = '#4A2A14') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 24; i++) G.ellipse(ctx, (i * 151) % 1080, 600 + (i * 97) % 900, 14 + (i % 3) * 6, 10, { fill: 'rgba(40,20,8,0.35)', lw: 0, seed: 10 + i });
    G.ellipse(ctx, CX, 1020, 520, 360, { fill: '#B07A48', lw: 6, seed: 40 });
  }
  // la reina de costado mirando a la derecha: cabecita + tórax y una panza enorme. o: infla (0..1 extra), corona
  function reina(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const inf = 1 + (o.infla || 0) * 0.25 + Math.sin(t * 3) * 0.02;
    G.ellipse(ctx, -80, 0, 280 * inf, 150 * inf, { fill: PANZA, lw: 7, seed: 20 });
    for (let k = 0; k < 7; k++) G.line(ctx, [[-300 * inf + k * 80 * inf, -110 * inf], [-300 * inf + k * 80 * inf, 110 * inf]], { color: '#C8A878', lw: 4, seed: 21 + k });
    G.ellipse(ctx, 230, -10, 60, 50, { fill: CAB, lw: 6, seed: 30 });
    G.ellipse(ctx, 320, -20, 55, 50, { fill: CAB, lw: 6, seed: 31 });
    G.ellipse(ctx, 340, -36, 10, 10, { fill: INK, lw: 0, seed: 32 });
    G.line(ctx, [[350, -60], [410, -120 + Math.sin(t * 4) * 10]], { color: '#6A3A1A', lw: 5, seed: 33 });
    for (const lx of [210, 250, 290]) G.line(ctx, [[lx, 30], [lx + Math.sin(t * 8 + lx) * 8, 80]], { color: '#6A3A1A', lw: 6, seed: 34 + lx });
    if (o.corona !== false) { ctx.save(); ctx.translate(320, -90); G.poly(ctx, [[-50, 20], [-50, -20], [-25, 5], [0, -30], [25, 5], [50, -20], [50, 20]], { fill: '#FFD22E', lw: 5, seed: 40 }); ctx.restore(); }
    if (o.dormida) { G.line(ctx, [[325, -38], [355, -34]], { lw: 5, seed: 41 }); }
    ctx.restore();
  }
  // obrera chiquita mirando a la izquierda (flip) o derecha
  function obrera(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 8 + (o.ph || 0)) * 4); ctx.scale(o.flip ? -s : s, s);
    for (let k = 0; k < 3; k++) G.line(ctx, [[-20 + k * 20, 10], [-28 + k * 20 + Math.sin(t * 14 + k) * 8, 40]], { color: '#8A5A30', lw: 4, seed: 50 + k });
    G.ellipse(ctx, -30, 0, 34, 22, { fill: OBR, lw: 4, seed: 53 });
    G.ellipse(ctx, 20, -2, 26, 20, { fill: '#C8783A', lw: 4, seed: 54 });
    G.line(ctx, [[36, -16], [56, -40]], { color: '#6A3A1A', lw: 3, seed: 55 });
    if (o.carga) G.ellipse(ctx, 52, 6, 14, 10, { fill: o.carga, lw: 3, seed: 56 });
    ctx.restore();
  }
  function huevito(ctx, x, y, seed) { G.ellipse(ctx, x, y, 14, 18, { fill: '#FFFDF0', lw: 3, seed }); }

  C.film([
    function hook(ctx, t, a) {
      camara(ctx, t);
      reina(ctx, CX - 40, 1030, 1.15 * pop(t, a, 0.5), t, {});
      for (let k = 0; k < 4; k++) obrera(ctx, 200 + k * 220, 1270, 0.9, t, { ph: k, flip: k % 2 });
      if (t > ev.gorda) C.cartel(ctx, t, ev.gorda, 'LA GORDA', 320, 700, { col: '#E8324A', size: 64 });
      if (t > ev.servida) C.pill(ctx, t, ev.servida, 'más servida del reino', 760, 700, '#FFD22E');
      return ['La reina de las termitas', 'Esta hija de p#ta *no se mueve*'];
    },
    function panza(ctx, t, a) {
      camara(ctx, t, '#9A6A3A', '#5A3418');
      const inf = out(t, ev.hinchada - 0.3, 1.0);
      reina(ctx, CX, 1020, 1.1, t, { infla: inf });
      if (t > ev.mover) { for (let k = 0; k < 3; k++) { const p = ((t * 1.2) + k / 3) % 1; G.ellipse(ctx, 820 + k * 20, 820 - p * 80, 8, 12, { fill: `rgba(140,200,255,${1 - p})`, lw: 2, seed: 60 + k }); }
        C.globo(ctx, t, ev.mover, 'NO PUEDO NI MOVERME', CX, 680, { size: 44 }); }
      if (t > ev.hinchada) C.pill(ctx, t, ev.hinchada, 'panza hinchada', CX, 1300, '#F4E8D0');
      return ['La panza', '*tan hinchada*'];
    },
    function huevos(ctx, t, a) {
      camara(ctx, t);
      reina(ctx, 600, 1000, 0.95, t, { infla: 0.4 });
      // huevitos que salen de la punta de atrás uno atrás del otro
      const n = Math.floor((t - a) * 4);
      for (let k = 0; k < 10; k++) { const p = ((t - a) * 4 - k) / 10; if (p > 0 && p < 1) huevito(ctx, 300 - p * 260, 1060 + Math.sin(p * 9) * 20 + p * 150, 70 + k); }
      const c = t > ev.veinte ? Math.round(20000 * out(t, ev.veinte, 1.5)) : 0;
      if (t > ev.veinte) C.text(ctx, c.toLocaleString('es-AR'), CX, 720, { size: 120, color: '#FFD22E', stroke: INK, strokeW: 12 });
      if (t > ev.veinte) C.pill(ctx, t, ev.veinte, 'huevos por día', CX, 800, '#FFFDF0');
      if (t > ev.cuatro) C.cartel(ctx, t, ev.cuatro, 'UNO CADA 4 SEGUNDOS', CX, 1300, { col: '#E8324A', size: 46 });
      return ['Pone hasta', '*20 mil huevos por día*'];
    },
    function servida(ctx, t, a) {
      camara(ctx, t, '#A87A48', '#6A4220');
      reina(ctx, CX - 60, 1000, 1.0, t, { infla: 0.3 });
      // obreras que le llevan comida a la boca y otras que la limpian
      for (let k = 0; k < 3; k++) { const p = ((t - a) * 0.4 + k / 3) % 1; obrera(ctx, lerp(1100, 860, clamp(p * 2)), 980 + k * 30, 0.9, t, { flip: true, ph: k, carga: '#7AB050' }); }
      for (let k = 0; k < 4; k++) obrera(ctx, 220 + k * 120, 830 + Math.sin(t * 2 + k) * 10, 0.75, t, { ph: k + 4 });
      if (t > ev.boca) C.pill(ctx, t, ev.boca, 'comida en la boca', 820, 700, '#7AB050');
      if (t > ev.limpian) C.pill(ctx, t, ev.limpian, 'la limpian enterita', 330, 700, '#19B8B2');
      return ['La atienden', '*como a una reina*'];
    },
    function rey(ctx, t, a) {
      camara(ctx, t, '#B07A48', '#704A24');
      reina(ctx, 500, 1040, 0.95, t, {});
      // el rey chiquito al lado, con corazón
      ctx.save(); ctx.translate(900, 1080); obrera(ctx, 0, 0, 1.5, t, { flip: true });
      G.poly(ctx, [[-30, -60], [-30, -80], [-15, -68], [0, -90], [15, -68], [30, -80], [30, -60]], { fill: '#FFD22E', lw: 4, seed: 80 }); ctx.restore();
      G.heart(ctx, 860, 900 + Math.sin(t * 4) * 8, 2.6, { fill: '#E0506A', seed: 81 });
      if (t > ev.rey) C.pill(ctx, t, ev.rey, 'el rey', 900, 1190, '#FFD22E');
      if (t > ev.vida) C.cartel(ctx, t, ev.vida, 'TODA LA VIDA', 330, 720, { col: '#E0506A', size: 54 });
      if (t > ev.zangano) C.cartel(ctx, t, ev.zangano, 'NO COMO EL ZÁNGANO', 760, 760, { col: '#0b1030', size: 42 });
      return ['Y tiene un rey', '*fiel toda la vida*'];
    },
    function vida(ctx, t, a) {
      C.bg(ctx, '#2A1A3A', '#120A1E');
      // dos columnas: la reina con "20 AÑOS" y las obreras que se van muriendo
      reina(ctx, 380, 1060, 0.75, t, {});
      if (t > ev.veinteA) BIG(ctx, t, ev.veinteA, '20 AÑOS', 300, 760, '#FFD22E', 90);
      for (let k = 0; k < 5; k++) { const muerta = t > ev.mueren + k * 0.25; ctx.save(); if (muerta) { ctx.globalAlpha = 0.5; } obrera(ctx, 800, 820 + k * 100, 1.0, t, { flip: true, ph: k }); ctx.restore();
        if (muerta) { G.line(ctx, [[790, 808 + k * 100], [810, 824 + k * 100]], { color: '#fff', lw: 3, seed: 90 + k }); G.line(ctx, [[810, 808 + k * 100], [790, 824 + k * 100]], { color: '#fff', lw: 3, seed: 95 + k }); } }
      if (t > ev.mueren) C.pill(ctx, t, ev.mueren, 'obreras: un par de años', 800, 1340 - 50, '#E8324A');
      return ['Ella vive veinte años', '*las obreras, un par*'];
    },
    function casa(ctx, t, a) {
      C.bg(ctx, '#FFF0D8', '#F8D8A8');
      // casita con una viga que se va ahuecando por dentro
      G.poly(ctx, [[220, 900], [540, 660], [860, 900]], { fill: '#E8324A', lw: 7, seed: 100 });
      G.rrect(ctx, 260, 900, 560, 380, 10, { fill: '#FFE8C0', lw: 7, seed: 101 });
      G.rrect(ctx, 480, 1100, 120, 180, 8, { fill: '#8A5A30', lw: 6, seed: 102 });
      const hueco = out(t, ev.madera, 2.5);
      G.rrect(ctx, 200, 880, 680, 50, 8, { fill: '#C8985A', lw: 6, seed: 103 });
      ctx.save(); ctx.beginPath(); ctx.rect(200, 880, 680, 50); ctx.clip();
      ctx.fillStyle = '#4A2A14'; ctx.fillRect(220, 892, 640 * hueco, 26);
      for (let k = 0; k < 6; k++) obrera(ctx, 230 + ((t * 80 + k * 110) % (640 * hueco + 1)), 905, 0.45, t, { ph: k });
      ctx.restore();
      if (t > ev.madera) C.pill(ctx, t, ev.madera, 'la madera de tu casa', 540, 600, '#C8985A');
      if (t > ev.adentro) C.cartel(ctx, t, ev.adentro, 'DESDE ADENTRO', 540, 1240, { col: '#4A2A14', size: 50 });
      return ['Su ejército', 'se morfa *tu casa*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#DCE8FF', '#B8C8F0');
      // la reina en una cama con almohada y control remoto
      G.rrect(ctx, 120, 1040, 840, 200, 30, { fill: '#7A4AFF', lw: 7, seed: 110 });
      G.rrect(ctx, 100, 900, 60, 340, 16, { fill: '#8A5A30', lw: 6, seed: 111 }); G.rrect(ctx, 920, 980, 60, 260, 16, { fill: '#8A5A30', lw: 6, seed: 112 });
      G.ellipse(ctx, 830, 1000, 110, 50, { fill: '#fff', lw: 6, seed: 113 });
      reina(ctx, 520, 980, 0.8, t, { dormida: t > ev.domingo });
      G.rrect(ctx, 200, 1080, 640, 120, 30, { fill: '#9A7AFF', lw: 6, seed: 114 });
      if (t > ev.domingo) { for (let k = 0; k < 3; k++) { const p = ((t * 0.6) + k / 3) % 1; C.text(ctx, 'Z', 850 + k * 30, 900 - p * 160, { size: 50 + k * 10, color: `rgba(11,16,48,${1 - p})`, libre: false }); } }
      if (t > ev.cama) C.pill(ctx, t, ev.cama, 'come en la cama', 400, 700, '#7A4AFF');
      BIG(ctx, t, ev.domingo, 'VOS UN DOMINGO', CX, 1300, '#FFD22E', 70);
      return ['No se mueve, la atienden', '*y come en la cama*'];
    },
  ], { titular: 'gsap' });
})();
