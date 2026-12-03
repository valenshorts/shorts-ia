// ¿Los animales pueden tener síndrome de Down? (pedido de Galo). Tono leve: mito desmentido, sin burlas sobre personas.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    galo: cue(0, 'galo'), down0: cue(0, 'down'), cabeza0: cue(0, 'cabeza'),
    copia: cue(1, 'copia'), veintiuno: cue(1, 'veintiuno'), animales: cue(1, 'animales'), pueden: cue(1, 'pueden'),
    japon: cue(2, 'japón'), kanako: cue(2, 'kanako'), veintidos: cue(2, 'veintidós'), equivalente: cue(2, 'equivalente'),
    kenny: cue(3, 'kenny'), mentira: cue(3, 'mentira'), parientes: cue(3, 'parientes'), verso: cue(3, 'verso'),
    perros: cue(4, 'perros'), tiroides: cue(4, 'tiroides'), compartir: cue(4, 'compartir'), chequea: cue(4, 'chequeá'),
    galo5: cue(5, 'galo'), hora: cue(5, 'hora'), mamerto: cue(5, 'mamerto'),
  };
  const INK = '#1A1A2A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function lab(ctx, t, top = '#2A3A6A', bot = '#0A1030') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 10; i++) { const p = (t * 0.12 + i * 0.1) % 1; const x = (i * 113) % 1080, y = 1340 - p * 800; ctx.save(); ctx.globalAlpha = 0.25 * (1 - p); G.poly(ctx, [[x, y - 14], [x + 12, y], [x, y + 14], [x - 12, y]], { fill: '#9AD8FF', lw: 0, seed: 500 + i }); ctx.restore(); }
  }
  // cromosoma en X
  function chromo(ctx, x, y, s, t, color, i, extra) {
    if (s <= 0.01) return; ctx.save(); ctx.translate(x, y + Math.sin(t * 2.5 + i) * 6); ctx.scale(s, s); ctx.rotate(Math.sin(t * 1.5 + i) * 0.06);
    G.rrect(ctx, -40, -90, 34, 180, 17, { fill: color, lw: 5, seed: 520 + i }); G.rrect(ctx, 6, -90, 34, 180, 17, { fill: color, lw: 5, seed: 540 + i });
    G.ellipse(ctx, 0, -10, 26, 16, { fill: '#fff', lw: 4, seed: 560 + i });
    for (let k = 0; k < 3; k++) { G.line(ctx, [[-40, -60 + k * 50], [-6, -60 + k * 50]], { color: 'rgba(0,0,0,0.35)', lw: 4, seed: 580 + i * 3 + k }); G.line(ctx, [[6, -60 + k * 50], [40, -60 + k * 50]], { color: 'rgba(0,0,0,0.35)', lw: 4, seed: 600 + i * 3 + k }); }
    if (extra) { ctx.save(); ctx.globalAlpha = 0.4 + 0.4 * Math.abs(Math.sin(t * 4)); C.glow(ctx, 0, 0, 120, '255,210,60', 0.5); ctx.restore(); }
    ctx.restore();
  }
  function chimp(ctx, x, y, s, t) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const w = Math.sin(t * 3) * 0.3;
    G.limb(ctx, [[-60, 40], [-120, 120], [-110 + Math.sin(t * 2) * 10, 200]], { color: '#4A3020', lw: 30, ink: INK, outline: 3, seed: 620 });
    G.limb(ctx, [[60, 40], [130, 100 - w * 60], [150, 20 - w * 80]], { color: '#4A3020', lw: 30, ink: INK, outline: 3, seed: 621 });
    G.ellipse(ctx, 0, 80, 110, 130, { fill: '#5A3A24', lw: 6, seed: 622 });
    G.ellipse(ctx, 0, -100, 100, 92, { fill: '#5A3A24', lw: 6, seed: 623 });
    for (const sg of [-1, 1]) G.ellipse(ctx, sg * 100, -100, 30, 34, { fill: '#D8B090', lw: 5, seed: 624 + sg });
    G.ellipse(ctx, 0, -80, 70, 64, { fill: '#D8B090', lw: 5, seed: 627 });
    for (const sg of [-1, 1]) { G.ellipse(ctx, sg * 26, -100, 12, 14, { fill: '#111', lw: 0, seed: 628 + sg }); G.ellipse(ctx, sg * 22, -105, 4, 4, { fill: '#fff', lw: 0, seed: 631 + sg }); }
    G.line(ctx, [[-24, -48], [0, -40], [24, -48]], { color: INK, lw: 5, seed: 634 });
    ctx.restore(); }
  function tiger(ctx, x, y, s, t) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.limb(ctx, [[-170, 0], [-260, -40 + Math.sin(t * 3) * 20], [-280, -120]], { color: '#F4F0E8', lw: 30, ink: INK, outline: 4, seed: 640 });
    G.ellipse(ctx, 0, 20, 190, 100, { fill: '#F4F0E8', lw: 7, seed: 641 });
    for (let i = 0; i < 6; i++) G.line(ctx, [[-130 + i * 45, -60], [-120 + i * 45, 0]], { color: '#3A3A4A', lw: 10, seed: 642 + i });
    for (const lx of [-120, -50, 60, 130]) G.rrect(ctx, lx - 22, 90, 44, 70, 18, { fill: '#F4F0E8', lw: 5, seed: 650 + lx });
    ctx.save(); ctx.translate(190, -40 + Math.sin(t * 2) * 5);
    for (const sg of [-1, 1]) G.ellipse(ctx, sg * 60, -80, 26, 26, { fill: '#F4F0E8', lw: 5, seed: 660 + sg });
    G.ellipse(ctx, 0, 0, 100, 90, { fill: '#F4F0E8', lw: 7, seed: 663 });
    for (let i = 0; i < 3; i++) G.line(ctx, [[-30 + i * 30, -88], [-26 + i * 30, -56]], { color: '#3A3A4A', lw: 8, seed: 664 + i });
    G.ellipse(ctx, 0, 40, 48, 32, { fill: '#FFFFFF', lw: 4, seed: 668 }); G.poly(ctx, [[-14, 22], [14, 22], [0, 38]], { fill: '#E8909A', lw: 3, seed: 669 });
    for (const sg of [-1, 1]) G.ellipse(ctx, sg * 36, -16, 13, 15, { fill: '#5AA0E0', lw: 4, seed: 670 + sg });
    ctx.restore(); ctx.restore(); }
  function phone(ctx, x, y, s, t, label, fake) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2) * 0.04);
    G.rrect(ctx, -140, -230, 280, 460, 34, { fill: '#1A1A2A', lw: 6, seed: 680 }); G.rrect(ctx, -120, -200, 240, 400, 18, { fill: '#F4F4F8', lw: 0, seed: 681 });
    G.rrect(ctx, -100, -170, 200, 160, 12, { fill: '#C8D0E0', lw: 3, seed: 682 }); C.text(ctx, label, 0, 40, { size: 30, color: '#333', shadow: false });
    for (let i = 0; i < 3; i++) G.rrect(ctx, -100, 70 + i * 34, 200 - i * 40, 16, 8, { fill: '#C8C8D0', lw: 0, seed: 683 + i });
    if (fake) { ctx.save(); ctx.rotate(-0.3); G.rrect(ctx, -130, -60, 260, 90, 10, { fill: 'rgba(0,0,0,0)', lw: 8, seed: 690 }); C.text(ctx, 'FAKE', 0, 10, { size: 70, color: '#E04040', stroke: '#fff', strokeW: 8 }); ctx.restore(); }
    ctx.restore(); }

  C.film([
    function hook(ctx, t, a) {
      lab(ctx, t);
      for (let i = 0; i < 3; i++) chromo(ctx, 340 + i * 200, 1000, pop(t, a + 0.1 + i * 0.15, 0.4) * 1.3, t, ['#7FD4FF', '#FF9AB4', '#9AE07A'][i], i, false);
      C.pill(ctx, t, ev.galo, 'pedido de galo', CX, 640, '#FFD22E');
      if (t > ev.down0 - 0.1) BIG(ctx, t, ev.down0, '¿ANIMALES CON DOWN?', CX, 760, '#fff', 70);
      return ['Escuchame, forro:', '¿un animal con *Down*?'];
    },
    function cromosoma(ctx, t, a) {
      lab(ctx, t);
      chromo(ctx, 300, 960, 1.2, t, '#7FD4FF', 0, false);
      chromo(ctx, 470, 960, 1.2, t, '#7FD4FF', 1, false);
      chromo(ctx, 640, 960, 1.2 * pop(t, ev.copia - 0.2, 0.4), t, '#FFD22E', 2, true);
      if (t > ev.veintiuno - 0.2) C.pill(ctx, t, ev.veintiuno, 'cromosoma 21 humano', 470, 1200, '#FFD22E');
      C.pill(ctx, t, ev.copia, 'una copia de más', 640, 760, '#FFD22E');
      if (t > ev.animales - 0.2) { const s = pop(t, ev.animales - 0.2, 0.4); ctx.save(); ctx.translate(860, 900); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 80, 80, { fill: '#FF8A8A', lw: 6, seed: 700 }); G.line(ctx, [[-40, -40], [40, 40]], { color: '#fff', lw: 14, seed: 701 }); G.line(ctx, [[40, -40], [-40, 40]], { color: '#fff', lw: 14, seed: 702 }); ctx.restore(); }
      if (t > ev.pueden - 0.1) BIG(ctx, t, ev.pueden, 'EXACTO, NO', CX, 1260, '#FF8A8A', 80);
      return ['Down es', 'un *cromosoma 21* de más'];
    },
    function kanako(ctx, t, a) {
      lab(ctx, t, '#E8C8A0', '#F8E8D0');
      G.poly(ctx, [[-60, 1160], [1140, 1150], [1140, 2000], [-60, 2000]], { fill: '#8AC060', lw: 6, seed: 710 });
      chimp(ctx, 360, 1000, 1.0 * pop(t, ev.kanako - 0.4, 0.5), t);
      C.pill(ctx, t, ev.japon, 'japón', 360, 660, '#FFD22E');
      if (t > ev.kanako - 0.1) C.pill(ctx, t, ev.kanako, 'kanako, chimpancé', 360, 760, '#FFB0C0');
      if (t > ev.veintidos - 0.2) { chromo(ctx, 760, 900, 1.0, t, '#9AE07A', 3, false); chromo(ctx, 900, 900, pop(t, ev.veintidos - 0.2, 0.4), t, '#FFD22E', 4, true); C.pill(ctx, t, ev.veintidos, 'cromosoma 22 de más', 830, 1080, '#FFD22E'); }
      if (t > ev.equivalente - 0.1) BIG(ctx, t, ev.equivalente, '= NUESTRO 21', 830, 1240, '#fff', 70);
      return ['Caso parecido:', 'la chimpancé *Kanako*'];
    },
    function kenny(ctx, t, a) {
      lab(ctx, t);
      tiger(ctx, 400, 1020, 0.9 * pop(t, ev.kenny - 0.4, 0.5), t);
      C.pill(ctx, t, ev.kenny, 'el tigre kenny', CX, 660, '#FFD22E');
      if (t > ev.mentira - 0.1 && t < ev.parientes) BIG(ctx, t, ev.mentira, 'MENTIRA', CX, 780, '#FF5A5A', 120);
      if (t > ev.parientes - 0.2) { for (let i = 0; i < 2; i++) { const s = pop(t, ev.parientes - 0.2 + i * 0.2, 0.4); ctx.save(); ctx.translate(760 + i * 140, 800); ctx.scale(s * 0.5, s * 0.5); G.ellipse(ctx, 0, 0, 70, 64, { fill: '#F4F0E8', lw: 6, seed: 720 + i }); for (let k = 0; k < 3; k++) G.line(ctx, [[-20 + k * 20, -60], [-18 + k * 20, -36]], { color: '#3A3A4A', lw: 8, seed: 722 + k }); ctx.restore(); }
        G.heart(ctx, 830, 760, 2, { fill: '#FF5A7A', seed: 730 }); C.pill(ctx, t, ev.parientes, 'cruza entre parientes', 830, 900, '#FFB0C0'); }
      if (t > ev.verso - 0.1) BIG(ctx, t, ev.verso, 'TE COMISTE EL VERSO', CX, 1260, '#fff', 66);
      return ['Kenny no tenía Down:', 'era *cruza entre parientes*'];
    },
    function internet(ctx, t, a) {
      lab(ctx, t, '#3A2A6A', '#120A30');
      phone(ctx, 340, 980, pop(t, ev.perros - 0.4, 0.5), t, 'perro con down', t > ev.tiroides);
      if (t > ev.tiroides - 0.2) C.pill(ctx, t, ev.tiroides, 'otra cosa: tiroides', 340, 680, '#FFB0C0');
      if (t > ev.compartir - 0.2) { const s = pop(t, ev.compartir - 0.2, 0.4); ctx.save(); ctx.translate(800, 900); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 110, 110, { fill: '#7FE08A', lw: 7, seed: 740 }); G.line(ctx, [[-50, 0], [-10, 45], [55, -45]], { color: '#fff', lw: 16, seed: 741 }); ctx.restore(); }
      if (t > ev.chequea - 0.1) BIG(ctx, t, ev.chequea, 'CHEQUEÁ', 800, 1120, '#7FE08A', 96);
      return ['Los de internet', 'casi siempre son *otra cosa*'];
    },
    function cierre(ctx, t, a) {
      lab(ctx, t);
      if (t > ev.hora - 0.1) G.rays(ctx, CX, 1000, { n: 18, r0: 280, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.18, spin: t * 0.4 });
      for (let i = 0; i < 3; i++) chromo(ctx, 340 + i * 200, 1000, 1.1, t, ['#7FD4FF', '#FF9AB4', '#9AE07A'][i], i, false);
      C.pill(ctx, t, ev.galo5, 'pedido de galo', CX, 640, '#FFD22E');
      if (t > ev.hora - 0.1 && t < ev.mamerto) BIG(ctx, t, ev.hora, 'SABÉS MÁS QUE YO', CX, 770, '#fff', 76);
      if (t > ev.mamerto - 0.1) BIG(ctx, t, ev.mamerto, 'SOY UN MAMERTO', CX, 770, '#FF8A8A', 80);
      return [t > ev.hora ? 'Ya sabés' : 'Pedido de Galo', t > ev.hora ? 'más que *yo*' : 'el que *preguntó*'];
    },
  ]);
})();
