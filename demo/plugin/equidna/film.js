// La equidna: parece puercoespín, pariente del ornitorrinco, mamífera que pone huevos, bolsa, leche que sale por la piel, pene de 4 cabezas, se entierra.
// Zona útil: y 560-1340. Titular con curvas GSAP. Lo del pene: chiste sin nada explícito (un cartel "4" y la cara de sorpresa).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    rara: cue(0, 'rara'), australia: cue(0, 'australia'), mamifera: cue(0, 'mamífera'),
    puercoespin: cue(1, 'puercoespín'), pariente: cue(1, 'pariente'), ornitorrinco: cue(1, 'ornitorrinco'),
    pone: cue(2, 'pone'), huevos: cue(2, 'huevos'), gallina: cue(2, 'gallina'),
    bolsa: cue(3, 'bolsa'), cria: cue(3, 'cría'), adentro: cue(3, 'adentro'),
    pezones: cue(4, 'pezones'), leche: cue(4, 'leche'), piel: cue(4, 'piel'), sudara: cue(4, 'sudara'),
    macho: cue(5, 'macho'), cuatro: cue(5, 'cuatro'), dos: cue(5, 'dos'),
    asusta: cue(6, 'asusta'), entierra: cue(6, 'entierra'), bola: cue(6, 'bola'),
    abajo: cue(7, 'abajo'), sola: cue(7, 'sola'), galan: cue(7, 'galán'), gil: cue(7, 'gil'),
  };
  const INK = '#0b1030', FUR = '#6A4A2E', PUA = '#E8DCC0';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  function outback(ctx, t, top = '#FFB870', bot = '#E8743A') {
    C.bg(ctx, top, bot);
    C.glow(ctx, 820, 700, 260, '255,240,190', 0.35);
    G.ellipse(ctx, 820, 700, 80, 80, { fill: '#FFE6A0', lw: 4, seed: 10 });
    G.poly(ctx, [[-60, 1100], [300, 980], [520, 1060], [760, 960], [1140, 1080], [1140, 1300], [-60, 1300]], { fill: '#B8542A', lw: 5, seed: 11 });
    G.poly(ctx, [[-60, 1240], [1140, 1220], [1140, 2100], [-60, 2100]], { fill: '#D8763A', lw: 6, seed: 12 });
    for (let i = 0; i < 6; i++) G.line(ctx, [[90 + i * 180, 1260], [80 + i * 180 + Math.sin(t * 2 + i) * 8, 1210]], { color: '#8A9A3A', lw: 6, seed: 13 + i });
  }
  // equidna de costado mirando a la derecha: cuerpo con púas, hocico largo, patitas. o: bola (0..1 se hace bola), entierra (0..1 baja)
  function equidna(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + (o.entierra || 0) * 120 * s); ctx.scale(o.flip ? -s : s, s);
    const b = o.bola || 0, walk = o.camina ? Math.sin(t * 10) : 0;
    for (const lx of [-90, -30, 50, 110]) G.limb(ctx, [[lx, 60], [lx + walk * (lx > 0 ? 12 : -12), 130]], { color: FUR, lw: 26, outline: 4, seed: 20 + lx });
    G.ellipse(ctx, 0, 10, 180 - 40 * b, 110 + 40 * b, { fill: FUR, lw: 6, seed: 30 });
    // púas
    for (let k = 0; k < 22; k++) { const an = Math.PI + (k / 21) * Math.PI * (1 + b * 0.8) - b * 0.4, r1 = 100 + 30 * b, r2 = 175 + 30 * b + Math.sin(t * 5 + k) * 4;
      const cx = Math.cos(an), cy = Math.sin(an);
      G.poly(ctx, [[cx * r1 * 1.4 - cy * 10, 10 + cy * r1 - cx * 10 * 0.5], [cx * r1 * 1.4 + cy * 10, 10 + cy * r1 + cx * 10 * 0.5], [cx * r2 * 1.25, 10 + cy * r2 * 0.95]], { fill: PUA, lw: 3, seed: 40 + k }); }
    if (b < 0.8) {
      // cabeza y hocico
      G.ellipse(ctx, 150, 10, 60, 50, { fill: FUR, lw: 5, seed: 70 });
      G.poly(ctx, [[190, 0], [330, 26 + Math.sin(t * 3) * 6], [330, 40 + Math.sin(t * 3) * 6], [190, 34]], { fill: '#3A2A1A', lw: 4, seed: 71 });
      if (o.lengua) G.line(ctx, [[330, 34], [330 + 120 * o.lengua, 50 + Math.sin(t * 9) * 14]], { color: '#F07A8A', lw: 7, seed: 72 });
      G.ellipse(ctx, 160, -6, 9, 9, { fill: INK, lw: 0, seed: 73 });
      if (o.sorpresa) { G.ellipse(ctx, 160, -6, 16, 16, { fill: '#fff', lw: 3, seed: 74 }); G.ellipse(ctx, 160, -6, 7, 7, { fill: INK, lw: 0, seed: 75 }); }
    }
    ctx.restore();
  }
  function huevito(ctx, x, y, s, seed = 80) { G.ellipse(ctx, x, y, 34 * s, 44 * s, { fill: '#FFF6E0', lw: 5, seed }); }
  function orni(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 2) * 6); ctx.scale(s, s);
    G.ellipse(ctx, -150, 30, 90, 40, { fill: '#5A3A20', lw: 5, seed: 90 });
    G.ellipse(ctx, 0, 0, 150, 90, { fill: '#8A5A30', lw: 6, seed: 91 });
    G.ellipse(ctx, 180, -10, 110, 40, { fill: '#3A3A44', lw: 5, seed: 92 });
    G.ellipse(ctx, 80, -30, 10, 10, { fill: INK, lw: 0, seed: 93 });
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      outback(ctx, t);
      equidna(ctx, 460, 1140, 1.15 * pop(t, a, 0.5), t, { camina: true, lengua: 0.5 + 0.5 * Math.sin(t * 4) });
      if (t > ev.australia) C.pill(ctx, t, ev.australia, 'Australia', 800, 840, '#E8743A');
      if (t > ev.mamifera) C.cartel(ctx, t, ev.mamifera, 'MAMÍFERA (?)', CX, 700, { col: '#7A2ACF', size: 58 });
      return ['La más rara de Australia', 'Esta hija de p#ta *es un misterio*'];
    },
    function pariente(ctx, t, a) {
      C.bg(ctx, '#E8F4E0', '#C8E4B8');
      // puercoespín tachado y el ornitorrinco con el corazón de familia
      ctx.save(); ctx.globalAlpha = 0.55; equidna(ctx, 300, 830, 0.55, t, {}); ctx.restore();
      if (t > ev.puercoespin + 0.4) { G.line(ctx, [[150, 720], [460, 940]], { color: '#E8324A', lw: 12, seed: 100 }); G.line(ctx, [[460, 720], [150, 940]], { color: '#E8324A', lw: 12, seed: 101 }); }
      C.text(ctx, 'PUERCOESPÍN', 300, 1010, { size: 40, color: '#555', libre: false, shadow: false });
      equidna(ctx, 330, 1210, 0.6, t, { camina: true });
      if (t > ev.ornitorrinco) { orni(ctx, 760, 1180, 0.75 * pop(t, ev.ornitorrinco, 0.4), t); G.heart(ctx, 560, 1080 + Math.sin(t * 4) * 8, 3, { fill: '#E0506A', seed: 102 }); }
      if (t > ev.ornitorrinco) C.pill(ctx, t, ev.ornitorrinco, 'primo: el ornitorrinco', 760, 820, '#19B8B2');
      return ['Parece puercoespín', 'pero es *pariente del ornitorrinco*'];
    },
    function huevos(ctx, t, a) {
      C.bg(ctx, '#FFF6E0', '#FFE0B0');
      const [sx, sy] = shake(t, ev.huevos, 16);
      ctx.save(); ctx.translate(sx, sy);
      equidna(ctx, CX - 40, 1080, 1.2, t, { sorpresa: t > ev.huevos });
      if (t > ev.huevos) { const p = out(t, ev.huevos, 0.6); huevito(ctx, lerp(CX - 120, CX - 300, p), lerp(1100, 1230, p), 1.2); }
      ctx.restore();
      if (t > ev.pone) C.cartel(ctx, t, ev.pone, 'PONE HUEVOS', CX, 690, { col: '#E8324A', size: 60 });
      if (t > ev.gallina) C.pill(ctx, t, ev.gallina, 'como una gallina', 760, 1300, '#FFD22E');
      return ['Es mamífera', 'y *pone huevos*'];
    },
    function bolsa(ctx, t, a) {
      C.bg(ctx, '#3A2A1A', '#1A120A');
      C.glow(ctx, CX, 1000, 400, '255,200,140', 0.25);
      // rayos X de la panza: la bolsa con el huevito y la cría que nace
      equidna(ctx, CX, 1000, 1.4, t, {});
      ctx.save(); ctx.globalAlpha = 0.9; G.ellipse(ctx, CX - 20, 1090, 120, 70, { fill: '#F8E6C8', lw: 5, seed: 110 }); ctx.restore();
      if (t < ev.cria) huevito(ctx, CX - 20, 1090, 0.9, 111);
      else { const k = pop(t, ev.cria, 0.4); G.ellipse(ctx, CX - 20, 1090, 46 * k, 30 * k, { fill: '#F8B8B8', lw: 4, seed: 112 }); G.ellipse(ctx, CX + 10, 1084, 5, 5, { fill: INK, lw: 0, seed: 113 }); }
      if (t > ev.bolsa) C.pill(ctx, t, ev.bolsa, 'bolsa en la panza', CX, 650, '#F8E6C8');
      if (t > ev.adentro) C.cartel(ctx, t, ev.adentro, 'NACE AHÍ ADENTRO', CX, 1290, { col: '#E8743A', size: 50 });
      return ['Lo guarda', '*en una bolsa*'];
    },
    function leche(ctx, t, a) {
      C.bg(ctx, '#E6F4FF', '#C0DCF8');
      equidna(ctx, CX, 1030, 1.25, t, { sorpresa: true });
      // gotitas de leche que salen de la piel como sudor
      if (t > ev.leche) for (let k = 0; k < 8; k++) { const p = ((t - ev.leche) * 0.7 + k / 8) % 1; G.ellipse(ctx, CX - 160 + k * 40, 1110 + p * 160, 10, 14, { fill: `rgba(255,255,255,${1 - p * 0.6})`, lw: 3, seed: 120 + k }); }
      if (t > ev.pezones) C.cartel(ctx, t, ev.pezones, 'SIN PEZONES', 330, 700, { col: '#E8324A', size: 54 });
      if (t > ev.sudara) C.pill(ctx, t, ev.sudara, 'suda leche', 780, 700, '#fff');
      return ['Sin pezones:', '*suda leche*'];
    },
    function cuatro(ctx, t, a) {
      C.bg(ctx, '#FFE0EA', '#FFB8CC');
      // el macho con cara de canchero y la censura
      equidna(ctx, 420, 1080, 1.05, t, {});
      G.rrect(ctx, 260, 1150, 260, 70, 12, { fill: INK, lw: 5, seed: 130 });
      C.text(ctx, 'CENSURADO', 390, 1198, { size: 34, color: '#fff', libre: false, shadow: false });
      if (t > ev.cuatro) BIG(ctx, t, ev.cuatro, '4', 800, 900, '#FFD22E', 260);
      if (t > ev.cuatro) C.pill(ctx, t, ev.cuatro, 'cuatro cabezas', 800, 650, '#E8324A');
      if (t > ev.dos) C.pill(ctx, t, ev.dos, 'usa dos por vez', 800, 1290, '#7A2ACF');
      return ['El macho', 'tiene *cuatro cabezas ahí abajo*'];
    },
    function bola(ctx, t, a) {
      outback(ctx, t, '#9AD0FF', '#D8F0FF');
      const b = t > ev.asusta ? out(t, ev.asusta, 0.5) : 0, e = t > ev.entierra ? out(t, ev.entierra, 1.0) : 0;
      // perro que se asoma (el susto)
      ctx.save(); ctx.translate(860, 1080); G.ellipse(ctx, 0, 0, 80, 70, { fill: '#C89A5A', lw: 6, seed: 140 }); G.ellipse(ctx, -50, -50, 26, 40, { fill: '#8A6A3A', lw: 5, seed: 141 }); G.ellipse(ctx, -40, -10, 9, 9, { fill: INK, lw: 0, seed: 142 }); G.ellipse(ctx, -80, 10, 14, 10, { fill: INK, lw: 0, seed: 143 }); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.rect(-100, 0, 1300, 1240); ctx.clip();
      equidna(ctx, 420, 1120, 1.0, t, { bola: b, entierra: e });
      ctx.restore();
      if (t > ev.entierra) for (let k = 0; k < 6; k++) { const p = ((t - ev.entierra) * 1.5 + k / 6) % 1; G.ellipse(ctx, 420 + Math.cos(k) * 160 * p, 1230 - 100 * p + 140 * p * p, 12, 10, { fill: '#B8542A', lw: 3, seed: 145 + k }); }
      if (t > ev.bola) C.cartel(ctx, t, ev.bola, 'BOLA DE PINCHES', 420, 720, { col: '#6A4A2E', size: 54 });
      return ['Si se asusta', '*se entierra*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFF0D8', '#FFD8A8');
      equidna(ctx, 290, 1110, 0.9, t, { camina: true });
      // lista apilada (no en fila): HUEVOS / LECHE / 4
      const items = [['PONE HUEVOS', ev.abajo - 1.6], ['SUDA LECHE', ev.abajo - 0.9], ['4 CABEZAS', ev.abajo]];
      items.forEach(([s, t0], i) => { if (t > t0) C.text(ctx, s, 760, 700 + i * 90, { size: 52 * pop(t, t0, 0.3), color: '#fff', stroke: INK, strokeW: 10 }); });
      BIG(ctx, t, ev.gil, 'GIL', 800, 1080, '#E8324A', 140);
      return ['Y vos con una sola', '*te hacés el galán*'];
    },
  ], { titular: 'gsap' });
})();
