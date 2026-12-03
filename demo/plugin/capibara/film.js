// El carpincho / capibara (pedido de Renata). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    capi: cue(0, 'capibara'), carpincho: cue(0, 'carpincho'), roedor: cue(0, 'roedor'), mundo: cue(0, 'mundo'),
    sesenta: cue(1, 'sesenta'), rata: cue(1, 'rata'), perro: cue(1, 'perro'), social: cue(1, 'social'),
    membranas: cue(2, 'membranas'), cinco: cue(2, 'cinco'), agua: cue(2, 'agua'), sopa: cue(2, 'sopa'),
    maniana: cue(3, 'mañana'), caca: cue(3, 'caca'), pasto: cue(3, 'pasto'), cuatro: cue(3, 'cuatro'),
    tranqui: cue(4, 'tranqui'), pajaros: cue(4, 'pájaros'), monos: cue(4, 'monos'), mosquea: cue(4, 'mosquea'), bocina: cue(4, 'bocina'),
    renata: cue(5, 'renata'), gusto: cue(5, 'gusto'), noche: cue(5, 'noche'), sorete: cue(5, 'sorete'),
  };
  const FUR = '#A8743E', FURD = '#7A4E24', FURL = '#C8925A', INK = '#3A2410';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  // orilla de río: cielo, pasto y agua que se mueve
  function shore(ctx, t, o = {}) {
    C.bg(ctx, o.top || '#7FC8E8', o.bot || '#D8F0E0');
    if (o.sun !== false) { const sy = o.sunY || 640; C.glow(ctx, 860, sy, 200, '255,230,120', 0.55); G.ellipse(ctx, 860, sy, 70, 70, { fill: '#FFE07A', lw: 5, seed: 600 }); }
    for (let i = 0; i < 3; i++) { const x = ((i * 420 + t * 25) % 1500) - 200; G.ellipse(ctx, x, 600 + i * 30, 90, 30, { fill: 'rgba(255,255,255,0.85)', lw: 3, seed: 601 + i }); }
    G.poly(ctx, [[-60, 1060], [1140, 1040], [1140, 2000], [-60, 2000]], { fill: '#6FB04A', lw: 6, seed: 610 });
    for (let i = 0; i < 16; i++) { const x = 30 + i * 68, sw = Math.sin(t * 2.2 + i) * 8; G.line(ctx, [[x, 1080], [x + sw, 1040]], { color: '#3E7A2A', lw: 5, seed: 611 + i }); }
    G.poly(ctx, [[-60, 1250], [1140, 1230], [1140, 2000], [-60, 2000]], { fill: '#4A9AC0', lw: 6, seed: 630 });
    for (let i = 0; i < 7; i++) { const x = ((i * 180 + t * 50) % 1300) - 100; G.line(ctx, [[x, 1290 + (i % 3) * 25], [x + 80, 1290 + (i % 3) * 25]], { color: 'rgba(255,255,255,0.6)', lw: 5, seed: 631 + i }); }
  }

  // carpincho de costado mirando a la derecha; (x,y) = centro del cuerpo
  function capy(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s);
    const br = Math.sin(t * 2.4) * 0.025, walk = o.walk ? t * 8 : 0;
    // patas
    for (const [lx, ph] of [[-110, 0], [-60, 2], [70, 1], [120, 3]]) { const sw = o.walk ? Math.sin(walk + ph) * 14 : 0;
      G.rrect(ctx, lx - 22 + sw, 60, 44, 90, 18, { fill: ph % 2 ? FURD : FUR, lw: 5, seed: 640 + ph }); }
    // cuerpo (barril)
    ctx.save(); ctx.scale(1 + br, 1 - br);
    G.ellipse(ctx, 0, 0, 200, 120, { fill: FUR, lw: 7, seed: 650 });
    for (let i = 0; i < 6; i++) G.line(ctx, [[-140 + i * 50, -60 + (i % 2) * 20], [-120 + i * 50, -40 + (i % 2) * 20]], { color: FURD, lw: 4, seed: 651 + i });
    ctx.restore();
    // cabeza cuadradota
    const nod = Math.sin(t * 1.6) * 4 + (o.chew ? Math.abs(Math.sin(t * 10)) * 5 : 0);
    ctx.save(); ctx.translate(170, -50 + nod);
    G.rrect(ctx, -40, -70, 170, 130, 50, { fill: FURL, lw: 7, seed: 660 });
    G.rrect(ctx, 80, -40, 70, 100, 30, { fill: FUR, lw: 6, seed: 661 });
    G.ellipse(ctx, 128, -12, 7, 10, { fill: INK, lw: 0, seed: 662 });
    G.ellipse(ctx, -5, -78, 22, 18, { fill: FURD, lw: 5, seed: 663 });
    const blink = (t % 3.3) < 0.12;
    if (o.chill || blink) G.line(ctx, [[30, -30], [62, -26]], { color: INK, lw: 6, seed: 664 });
    else { G.ellipse(ctx, 46, -30, 16, 16, { fill: '#1A1008', lw: 0, seed: 665 }); G.ellipse(ctx, 41, -35, 5, 5, { fill: '#fff', lw: 0, seed: 666 }); }
    if (o.angry) G.line(ctx, [[22, -58], [70, -46]], { color: INK, lw: 6, seed: 667 });
    G.line(ctx, [[110, 30], [125, 38], [140, 30]], { color: INK, lw: 4, seed: 668 });
    ctx.restore();
    ctx.restore();
  }
  function bird(ctx, x, y, s, t, i) { if (s <= 0.01) return; const f = Math.sin(t * 14 + i) * 0.5; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 34, 26, { fill: '#F2C230', lw: 5, seed: 700 + i }); G.ellipse(ctx, 26, -18, 18, 18, { fill: '#F2C230', lw: 5, seed: 702 + i });
    G.poly(ctx, [[40, -20], [60, -14], [40, -10]], { fill: '#E87A2A', lw: 3, seed: 704 + i }); G.ellipse(ctx, 30, -22, 4, 4, { fill: '#111', lw: 0, seed: 706 + i });
    G.poly(ctx, [[-10, -6], [-40, -30 - f * 30], [10, -10]], { fill: '#D8A020', lw: 4, seed: 708 + i }); ctx.restore(); }
  function monkey(ctx, x, y, s, t) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const w = Math.sin(t * 5) * 0.4;
    G.limb(ctx, [[-30, 20], [-80, 0], [-90 + Math.sin(t * 3) * 20, -60]], { color: '#6A4428', lw: 12, ink: INK, outline: 3, seed: 720 });
    G.ellipse(ctx, 0, 20, 50, 60, { fill: '#7A5030', lw: 6, seed: 721 });
    G.limb(ctx, [[30, 0], [70, -40 - w * 40], [80, -90 - w * 30]], { color: '#7A5030', lw: 14, ink: INK, outline: 3, seed: 722 });
    G.ellipse(ctx, 0, -60, 46, 44, { fill: '#7A5030', lw: 6, seed: 723 }); G.ellipse(ctx, 0, -52, 32, 28, { fill: '#E8C8A0', lw: 4, seed: 724 });
    for (const sg of [-1, 1]) { G.ellipse(ctx, sg * 46, -64, 14, 14, { fill: '#E8C8A0', lw: 4, seed: 725 + sg }); G.ellipse(ctx, sg * 13, -62, 6, 7, { fill: '#111', lw: 0, seed: 727 + sg }); }
    G.line(ctx, [[-10, -40], [0, -34], [10, -40]], { color: INK, lw: 4, seed: 729 }); ctx.restore(); }
  function poop(ctx, x, y, s, i) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 34, 22, { fill: '#5A3A1A', lw: 4, seed: 740 + i }); G.ellipse(ctx, 0, -18, 24, 16, { fill: '#6A4422', lw: 4, seed: 742 + i }); G.ellipse(ctx, 0, -32, 12, 10, { fill: '#7A5030', lw: 4, seed: 744 + i }); ctx.restore(); }

  C.film([
    function hook(ctx, t, a) {
      shore(ctx, t);
      const k = pop(t, ev.capi - 0.3, 0.5), grow = t > ev.mundo - 0.2 ? 1 + 0.25 * out(t, ev.mundo - 0.2, 0.6) : 1;
      capy(ctx, CX - 40, 1010 + Math.sin(t * 2) * 8, 1.15 * k * grow, t, { angry: t < ev.carpincho });
      if (t > ev.carpincho - 0.1 && t < ev.roedor) C.pill(ctx, t, ev.carpincho, 'acá: carpincho', CX, 690, '#FFD22E');
      BIG(ctx, t, ev.roedor, 'EL ROEDOR MÁS GRANDE', CX, 700, '#fff', 74);
      if (t > ev.mundo) C.pill(ctx, t, ev.mundo, 'del mundo', CX, 800, '#7FE08A');
      return ['Escuchame, forro:', 'el *carpincho*'];
    },
    function dato1(ctx, t, a) {
      shore(ctx, t, { top: '#F2B060', bot: '#F8E0A0', sunY: 620 });
      capy(ctx, 400, 1000, 1.0, t, { walk: true });
      C.count(ctx, t, ev.sesenta - 0.2, 60, 760, 680, { suf: ' KG', size: 96 });
      // ratita chiquita al lado
      if (t > ev.rata - 0.2) { const s = pop(t, ev.rata - 0.2, 0.4) * 0.22; capy(ctx, 860, 1100, s, t, { walk: true }); G.line(ctx, [[810, 1110], [760, 1130 + Math.sin(t * 6) * 10]], { color: '#C88A8A', lw: 5, seed: 760 }); C.pill(ctx, t, ev.rata, 'una rata...', 860, 1200, '#FFB0B0'); }
      if (t > ev.perro - 0.2 && t < ev.social) BIG(ctx, t, ev.perro, 'TAMAÑO PERRO', CX, 820, '#FFD22E', 80);
      if (t > ev.social - 0.2) { const s = pop(t, ev.social - 0.2, 0.4); for (let i = 0; i < 3; i++) { const bx = 250 + i * 150, by = 760 + Math.sin(t * 3 + i) * 12; ctx.save(); ctx.translate(bx, by); ctx.scale(s, s); G.heart(ctx, 0, 0, 3, { fill: '#FF5A7A', seed: 770 + i }); ctx.restore(); } C.pill(ctx, t, ev.social, 'más amigos que vos', 760, 860, '#FF8AB0'); }
      return ['Puede pesar', 'más de *60 kilos*'];
    },
    function dato2(ctx, t, a) {
      const dive = t > ev.agua - 0.3 ? out(t, ev.agua - 0.3, 0.8) : 0;
      C.bg(ctx, '#7FC8E8', '#D8F0E0');
      // agua alta: el carpincho asoma ojos y nariz, después se hunde
      const wl = 900;
      capy(ctx, 430, lerp(930, 1180, dive) + Math.sin(t * 2) * 10, 1.0, t, {});
      ctx.save(); ctx.globalAlpha = 0.82; G.poly(ctx, [[-60, wl], [1140, wl - 20], [1140, 2000], [-60, 2000]], { fill: '#2A7AB0', lw: 6, seed: 780 }); ctx.restore();
      for (let i = 0; i < 7; i++) { const x = ((i * 180 + t * 50) % 1300) - 100; G.line(ctx, [[x, wl + 30 + (i % 3) * 25], [x + 80, wl + 30 + (i % 3) * 25]], { color: 'rgba(255,255,255,0.6)', lw: 5, seed: 781 + i }); }
      if (dive > 0) for (let i = 0; i < 10; i++) { const p = (t * 0.6 + i * 0.1) % 1; ctx.save(); ctx.globalAlpha = 0.7 * (1 - p); ctx.strokeStyle = '#DDF4FF'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(560 + Math.sin(t * 3 + i) * 20, 1150 - p * 230, Math.max(0, 6 + (i % 3) * 4), 0, 7); ctx.stroke(); ctx.restore(); }
      // pata con membranas
      if (t > ev.membranas - 0.2 && t < ev.cinco) { const s = pop(t, ev.membranas - 0.2, 0.4); ctx.save(); ctx.translate(800, 720); ctx.scale(s, s); ctx.rotate(Math.sin(t * 3) * 0.1);
        const tips = [[-80, 90], [0, 110], [80, 90]];
        G.poly(ctx, [[-30, -10], ...tips.map(([x, y]) => [x * 0.85, y * 0.8]), [30, -10]], { fill: '#F4A8B0', lw: 5, seed: 790 });
        for (const [i, [x, y]] of tips.entries()) G.limb(ctx, [[0, -20], [x * 0.5, y * 0.4], [x, y]], { color: FURD, lw: 22, ink: INK, outline: 3, seed: 791 + i });
        G.ellipse(ctx, 0, -40, 60, 50, { fill: FUR, lw: 6, seed: 795 });
        ctx.restore(); C.pill(ctx, t, ev.membranas, 'patas de pato', 800, 840, '#FFB0B0'); }
      if (t > ev.cinco - 0.2) { C.count(ctx, t, ev.cinco - 0.2, 5, 780, 700, { suf: ' MIN', size: 96 });
        const p = clamp((t - ev.cinco) / 3, 0, 1); ctx.save(); ctx.translate(780, 830); G.ellipse(ctx, 0, 0, 60, 60, { fill: '#fff', lw: 6, seed: 795 }); G.line(ctx, [[0, 0], [Math.sin(p * 6.28 * 3) * 45, -Math.cos(p * 6.28 * 3) * 45]], { color: '#E04040', lw: 6, seed: 796 }); ctx.restore(); }
      BIG(ctx, t, ev.sopa, 'Y VOS CON LA SOPA', CX, 1290, '#FFD22E', 70);
      return ['Aguanta', '*5 minutos* abajo del agua'];
    },
    function dato3(ctx, t, a) {
      const sunUp = out(t, a, 1.2);
      shore(ctx, t, { top: '#F8A878', bot: '#FFE8C0', sunY: lerp(1000, 640, sunUp) });
      capy(ctx, 380, 1000, 0.95, t, { chew: t > ev.caca });
      if (t < ev.caca) C.pill(ctx, t, ev.maniana, 'a la mañana...', CX, 680, '#FFD22E');
      for (let i = 0; i < 3; i++) poop(ctx, 680 + i * 110, 1120 + Math.sin(t * 4 + i) * 6, pop(t, ev.caca - 0.2 + i * 0.15, 0.35) * 1.3, i);
      if (t < ev.cuatro - 0.2) BIG(ctx, t, ev.caca, 'ÑAM ÑAM', CX, 720, '#fff', 96);
      if (t > ev.pasto - 0.2 && t < ev.cuatro - 0.2) C.pill(ctx, t, ev.pasto, 'para digerir el pasto', CX, 840, '#7FE08A');
      if (t > ev.cuatro - 0.2) { const s = pop(t, ev.cuatro - 0.2, 0.4); ctx.save(); ctx.translate(780, 760); ctx.scale(s, s);
        G.rrect(ctx, -150, -60, 300, 120, 20, { fill: '#1A1A2A', lw: 6, seed: 800 }); C.text(ctx, '04:00', 0, 24, { size: 72, color: '#FF4A4A', shadow: false }); ctx.restore();
        ctx.save(); ctx.translate(780, 900 + Math.sin(t * 5) * 6); ctx.scale(s, s); G.rrect(ctx, -110, -30, 220, 60, 30, { fill: '#E8B060', lw: 5, seed: 801 }); G.rrect(ctx, -95, -16, 190, 32, 16, { fill: '#9A3A2A', lw: 4, seed: 802 }); ctx.restore(); }
      return ['A la mañana', 'se come su *propia caca*'];
    },
    function dato4(ctx, t, a) {
      shore(ctx, t);
      const shake = t > ev.bocina ? Math.sin(t * 40) * 6 : 0;
      capy(ctx, CX + shake, 1020, 1.15, t, { chill: t < ev.bocina, angry: t > ev.bocina });
      for (let i = 0; i < 3; i++) bird(ctx, 420 + i * 120, 860 - Math.abs(Math.sin(t * 3 + i)) * 20, pop(t, ev.pajaros - 0.2 + i * 0.15, 0.35), t, i);
      monkey(ctx, 700, 830 + Math.sin(t * 4) * 8, pop(t, ev.monos - 0.2, 0.45) * 0.9, t);
      if (t < ev.bocina - 0.2) C.pill(ctx, t, ev.tranqui, 'paz interior nivel dios', CX, 640, '#7FE08A');
      if (t > ev.mosquea - 0.1 && t < ev.bocina - 0.2) BIG(ctx, t, ev.mosquea, 'NI SE MOSQUEA', CX, 760, '#fff', 80);
      if (t > ev.bocina - 0.2) { const s = pop(t, ev.bocina - 0.2, 0.35); ctx.save(); ctx.translate(CX, 700); ctx.scale(s, s); ctx.rotate(Math.sin(t * 30) * 0.05);
        G.poly(ctx, [[-170, -70], [170, -50], [150, 70], [-150, 60]], { fill: '#FF4A4A', lw: 7, seed: 820 }); C.text(ctx, 'PIIII!', 0, 26, { size: 80, color: '#fff', stroke: '#0b1030', strokeW: 10 }); ctx.restore(); }
      return ['Es tan *tranqui*', 'que se le suben encima'];
    },
    function cierre(ctx, t, a) {
      const night = t > ev.noche - 0.3 ? out(t, ev.noche - 0.3, 0.8) : 0;
      shore(ctx, t, night > 0.5 ? { top: '#1A2050', bot: '#3A3A7A', sun: false } : {});
      if (night > 0.5) { G.ellipse(ctx, 860, 640, 60, 60, { fill: '#F4F0D0', lw: 5, seed: 840 }); for (let i = 0; i < 12; i++) { ctx.save(); ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 4 + i); G.ellipse(ctx, (i * 97) % 1000 + 40, 580 + (i * 53) % 300, 4, 4, { fill: '#fff', lw: 0, seed: 841 + i }); ctx.restore(); } }
      if (t > ev.gusto - 0.1 && night < 0.5) G.rays(ctx, CX, 1000, { n: 18, r0: 280, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.2, spin: t * 0.4 });
      capy(ctx, CX - 40, 1010 + Math.sin(t * 2.5) * 10, 1.1 * pop(t, a, 0.5), t, { chill: t > ev.gusto && night < 0.5 });
      if (night < 0.5) {
        C.pill(ctx, t, ev.renata, 'pedido de renata', CX, 640, '#FFD22E');
        BIG(ctx, t, ev.gusto, 'RE BUEN GUSTO', CX, 770, '#fff', 90);
      } else {
        BIG(ctx, t, ev.noche, 'CARPINCHOS A LAS 23 HS', CX, 700, '#fff', 66);
        if (t > ev.sorete) C.pill(ctx, t, ev.sorete, 'con vos, sorete', CX, 810, '#FF8A8A');
      }
      return [night > 0.5 ? 'Y yo acá' : 'Pedido de Renata', night > 0.5 ? 'hablando de *carpinchos*' : 'que tiene *re buen gusto*'];
    },
  ]);
})();
