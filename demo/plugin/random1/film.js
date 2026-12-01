// Datos que nadie pidió (formato random/absurdo). Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    pizza: cue(0, 'pizza'), elefante: cue(0, 'elefante'), nada: cue(0, 'nada'),
    noventa: cue(1, 'noventa'), baldosa: cue(1, 'baldosa'), dato: cue(1, 'dato'),
    japon: cue(2, 'japón'), ciencia: cue(2, 'ciencia'),
    pescado: cue(3, 'pescado'), brasil: cue(3, 'brasil'), distinto: cue(3, 'distinto'),
    veinte: cue(4, 'veinte'), segui: cue(4, 'seguí'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  // fondo "serio" de documental berreta: azul con rayas que giran
  const serio = (ctx, t, a = '#2A3A8A', b = '#0E1440') => { C.bg(ctx, a, b); G.rays(ctx, CX, 950, { n: 16, r0: 200, r1: 1300, color: '#ffffff', lw: 8, alpha: 0.06, spin: t * 0.2 }); };
  const floor = (ctx, col = '#6A5A8A') => G.poly(ctx, [[-60, 1250], [1140, 1240], [1140, 1360], [-60, 1360]], { fill: col, lw: 6, seed: 700 });
  function pizza(ctx, x, y, s) {
    if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 130, 130, { fill: '#E8A23A', lw: 7, seed: 710 }); G.ellipse(ctx, 0, 0, 108, 108, { fill: '#F4D35A', lw: 0, seed: 711 });
    for (let i = 0; i < 7; i++) G.ellipse(ctx, Math.cos(i * 0.9) * 62, Math.sin(i * 0.9) * 62, 16, 16, { fill: '#D8402A', lw: 3, seed: 712 + i });
    ctx.restore();
  }
  function foot(ctx, x, y, s) {
    if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.rrect(ctx, -110, -700, 220, 700, 60, { fill: '#9AA0B0', lw: 8, seed: 720 });
    for (let i = 0; i < 3; i++) G.ellipse(ctx, -60 + i * 60, -10, 30, 20, { fill: '#E8E4D8', lw: 4, seed: 721 + i });
    ctx.restore();
  }
  function fish(ctx, x, y, s, rot, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 90, 46, { fill: rot ? '#8AA06A' : '#7FB8E8', lw: 6, seed: 730 }); G.poly(ctx, [[80, 0], [140, -40], [140, 40]], { fill: rot ? '#8AA06A' : '#7FB8E8', lw: 6, seed: 731 });
    if (rot) { G.line(ctx, [[-60, -14], [-40, 6]], { lw: 5, seed: 732 }); G.line(ctx, [[-40, -14], [-60, 6]], { lw: 5, seed: 733 }); }
    else G.ellipse(ctx, -50, -6, 8, 8, { fill: '#111', lw: 0, seed: 734 });
    ctx.restore();
    if (rot) for (let i = 0; i < 4; i++) { const a = t * 3 + i * 1.6; G.ellipse(ctx, x + Math.cos(a) * 120 * s, y - 60 * s + Math.sin(a * 1.3) * 50 * s, 8, 6, { fill: '#222', lw: 0, seed: 735 + i }); }
  }
  C.film([
    function pizzaEscena(ctx, t, a) {
      serio(ctx, t); floor(ctx);
      const squash = t > ev.elefante ? Math.max(0.15, 1 - out(t, ev.elefante, 0.25)) : 1;
      ctx.save(); ctx.translate(CX, 1240); ctx.scale(1, squash); ctx.translate(-CX, -1240);
      C.person(ctx, CX, 1240, 1.2 * pop(t, a, 0.5), { pose: 'stand', eyes: 'happy', mouth: 'grin', style: { shirt: '#E8324A' } });
      ctx.restore();
      if (t > ev.pizza - 0.2 && t < ev.elefante) pizza(ctx, 770, 820, pop(t, ev.pizza - 0.2, 0.4));
      if (t > ev.elefante - 0.5) { const k = out(t, ev.elefante - 0.5, 0.5); foot(ctx, CX, lerp(300, 1250, k), 1); }
      if (t > ev.elefante - 0.5 && t < ev.nada) C.pill(ctx, t, ev.elefante - 0.5, 'pata de elefante', CX, 1290, '#BFC6D6');
      if (t < ev.nada) BIG(ctx, t, ev.elefante + 0.1, '¡PLAF!', CX, 760, '#fff', 120);
      if (t > ev.nada) { const s = pop(t, ev.nada, 0.35); pizza(ctx, 800, 760, 0.7 * s); C.pill(ctx, t, ev.nada, 'inocente', 800, 900, '#3FE07A'); }
      return ['¿Sabías que', 'la *pizza* no tuvo nada que ver?'];
    },
    function baldosa(ctx, t, a) {
      serio(ctx, t, '#3A2A6A', '#140A30'); floor(ctx, '#B8B0A0');
      for (let i = 0; i < 6; i++) G.line(ctx, [[i * 200, 1250], [i * 200 - 20, 1360]], { color: '#7A7468', lw: 5, seed: 740 + i });
      const k = out(t, ev.baldosa, 0.5);
      G.rrect(ctx, 560, 1230 - 30 * Math.sin(Math.min(1, k) * Math.PI), 200, 30, 6, { fill: '#D8D0C0', lw: 5, seed: 750 });
      ctx.save(); ctx.translate(lerp(300, 620, out(t, a, 1.5)), 1240); ctx.rotate(1.3 * out(t, ev.baldosa + 0.2, 0.4)); C.person(ctx, 0, 0, 1.1, { pose: 'run', eyes: t > ev.baldosa ? 'wide' : 'normal', mouth: t > ev.baldosa ? 'o' : 'smile', style: { shirt: '#19B8B2' } }); ctx.restore();
      C.count(ctx, t, ev.noventa - 0.3, 99, CX, 720, { suf: ' %', size: 120 });
      BIG(ctx, t, ev.dato, 'DATO', CX, 860, '#fff', 110);
      return ['Estudio', 'que *nadie pidió*'];
    },
    function japon(ctx, t, a) {
      serio(ctx, t, '#1E5A9A', '#06203F');
      // globo con Japón marcado
      ctx.save(); ctx.translate(760, 930); ctx.rotate(t * 0.2); G.ellipse(ctx, 0, 0, 200, 200, { fill: '#3A8ADA', lw: 7, seed: 760 });
      G.poly(ctx, [[-120, -60], [-40, -110], [20, -40], [-60, 20], [-140, 0]], { fill: '#5AB05A', lw: 5, seed: 761 }); G.poly(ctx, [[40, 40], [120, 10], [150, 90], [60, 130]], { fill: '#5AB05A', lw: 5, seed: 762 });
      G.poly(ctx, [[120, -90], [150, -110], [140, -40], [115, -50]], { fill: '#E8324A', lw: 4, seed: 763 }); ctx.restore();
      C.person(ctx, 300, 1300, 1.1 * pop(t, a, 0.5), { pose: 'stand', eyes: 'focus', mouth: 'flat', style: { shirt: '#E8A23A' } });
      C.pill(ctx, t, ev.japon, 'nunca fue', 300, 700, '#FF9AB4');
      if (t > ev.ciencia - 0.2) { ctx.save(); ctx.translate(760, 1230); const s = pop(t, ev.ciencia - 0.2, 0.4); ctx.scale(s, s);
        G.rrect(ctx, -26, -110, 52, 90, 10, { fill: '#BFE6FF', lw: 5, seed: 770 }); G.poly(ctx, [[-26, -20], [-70, 60], [70, 60], [26, -20]], { fill: '#7AF0A0', lw: 5, seed: 771 }); ctx.restore(); }
      BIG(ctx, t, ev.ciencia, 'CIENCIA', CX, 640, '#7AF0A0', 100);
      return ['Los que nunca fueron a Japón', '*nunca fueron*'];
    },
    function pescado(ctx, t, a) {
      const away = t > ev.brasil - 0.2, back = t > ev.distinto - 0.6;
      C.bg(ctx, away && !back ? '#3FB06A' : '#E8F0F8', away && !back ? '#F2D22A' : '#FFFFFF'); floor(ctx, '#C8C0B0');
      // heladera
      G.rrect(ctx, 160, 640, 380, 600, 30, { fill: '#F4F7FB', lw: 8, seed: 780 }); G.line(ctx, [[160, 860], [540, 860]], { lw: 6, seed: 781 });
      G.rrect(ctx, 190, 880, 320, 330, 16, { fill: back ? '#D8E8C0' : '#DDEEFF', lw: 4, seed: 782 });
      fish(ctx, 350, 1040, 1, back, t);
      if (away && !back) { const k = out(t, ev.brasil - 0.2, 1.2); ctx.save(); ctx.translate(lerp(620, 1000, k), lerp(1000, 680, k)); ctx.rotate(-0.4);
        G.rrect(ctx, -110, -24, 220, 48, 24, { fill: '#fff', lw: 6, seed: 790 }); G.poly(ctx, [[-20, -10], [-60, -80], [-30, -80], [30, -10]], { fill: '#C8D2E0', lw: 5, seed: 791 }); ctx.restore();
        C.pill(ctx, t, ev.brasil, 'brasil (2 años)', 780, 1180, '#3FE07A'); }
      if (back) { C.glow(ctx, 350, 1040, 260, '140,190,60', 0.35); C.pill(ctx, t, ev.distinto, 'distinto', 780, 900, '#8AA06A'); }
      BIG(ctx, t, ev.pescado, 'PESCADO', 780, 720, '#5FB8FF', 90);
      return ['Si dejás un pescado', 'y te vas a *Brasil*'];
    },
    function cierre(ctx, t, a) {
      serio(ctx, t, '#4A1A3A', '#140A1A');
      ctx.save(); ctx.translate(CX, 980); const s = pop(t, a, 0.5); ctx.scale(s, s);
      G.ellipse(ctx, 0, 0, 230, 230, { fill: '#fff', lw: 9, seed: 800 });
      ctx.save(); ctx.rotate(-(t - a) * 3); G.line(ctx, [[0, 0], [0, -180]], { lw: 10, seed: 801 }); ctx.restore(); G.line(ctx, [[0, 0], [100, 0]], { lw: 14, seed: 802 }); ctx.restore();
      C.count(ctx, t, ev.veinte - 0.3, 20, CX, 700, { pre: '-', suf: ' SEGUNDOS', size: 84, color: '#FF8A8A' });
      BIG(ctx, t, ev.segui, 'SEGUÍ', CX, 1290, '#FFD22E', 110);
      return ['Perdiste', '*20 segundos*'];
    },
  ]);
})();
