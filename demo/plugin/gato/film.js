// El gato (pedido de Ian). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    gatos: cue(0, 'gatos'), ian: cue(0, 'ian'), puta: cue(0, 'puta'),
    tercios: cue(1, 'tercios'), facultad: cue(1, 'facultad'), lindo: cue(1, 'lindo'),
    entre: cue(2, 'entre'), miau: cue(2, 'miau'), comida: cue(2, 'comida'), manipula: cue(2, 'manipula'),
    dulce: cue(3, 'dulce'), receptor: cue(3, 'receptor'), alfajor: cue(3, 'alfajor'),
    parado: cue(4, 'parado'), aire: cue(4, 'aire'), cama: cue(4, 'cama'),
    ian5: cue(5, 'ian'), egipto: cue(5, 'egipto'), dignidad: cue(5, 'dignidad'),
  };
  const FUR = '#F2A050', FURD = '#C87430', FURL = '#FFD8A8', INK = '#2A1A0A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function room(ctx, t, o = {}) {
    C.bg(ctx, o.top || '#F4E0C8', o.bot || '#FFF4E4');
    // ventana
    G.rrect(ctx, 640, 600, 300, 260, 16, { fill: o.night ? '#1A2050' : '#9AD4F0', lw: 7, seed: 500 });
    G.line(ctx, [[790, 600], [790, 860]], { lw: 6, seed: 501 }); G.line(ctx, [[640, 730], [940, 730]], { lw: 6, seed: 502 });
    if (o.night) G.ellipse(ctx, 870, 660, 26, 26, { fill: '#F4F0D0', lw: 4, seed: 503 });
    else { const cx = ((t * 20) % 400) + 600; G.ellipse(ctx, Math.min(cx, 900), 670, 40, 16, { fill: '#fff', lw: 3, seed: 504 }); }
    // piso
    G.poly(ctx, [[-60, 1140], [1140, 1130], [1140, 2000], [-60, 2000]], { fill: '#C89A6A', lw: 6, seed: 510 });
    for (let i = 0; i < 6; i++) G.line(ctx, [[i * 200, 1140], [i * 200 - 60, 1400]], { color: '#A87A4A', lw: 4, seed: 511 + i });
  }
  // gato sentado/acostado mirando a la derecha; (x,y) = centro del cuerpo
  function cat(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
    const br = Math.sin(t * (o.sleep ? 1.6 : 2.6)) * 0.03, tw = Math.sin(t * 3);
    // cola
    G.limb(ctx, [[-150, 40], [-250, 0 + tw * 20], [-260, -100 + tw * 30], [-220, -160]], { color: FUR, lw: 34, ink: INK, outline: 4, seed: 600 });
    // cuerpo
    ctx.save(); ctx.scale(1 + br, 1 - br);
    G.ellipse(ctx, 0, 30, 180, o.sleep ? 90 : 120, { fill: FUR, lw: 7, seed: 601 });
    for (let i = 0; i < 4; i++) G.line(ctx, [[-90 + i * 50, -60], [-80 + i * 50, -20]], { color: FURD, lw: 8, seed: 602 + i });
    G.ellipse(ctx, 40, 70, 100, 50, { fill: FURL, lw: 0, seed: 606 });
    ctx.restore();
    if (!o.sleep) for (const lx of [40, 110]) G.rrect(ctx, lx - 22, 100, 44, 70, 18, { fill: FUR, lw: 5, seed: 607 + lx });
    // cabeza
    const hx = o.sleep ? 170 : 150, hy = o.sleep ? 20 : -100 + Math.sin(t * 2) * 5;
    ctx.save(); ctx.translate(hx, hy);
    G.poly(ctx, [[-80, -50], [-70, -140], [-20, -80]], { fill: FUR, lw: 6, seed: 610 }); G.poly(ctx, [[30, -80], [70, -140], [80, -50]], { fill: FUR, lw: 6, seed: 611 });
    G.poly(ctx, [[-62, -70], [-58, -118], [-34, -84]], { fill: '#FFB0B0', lw: 0, seed: 612 }); G.poly(ctx, [[44, -84], [62, -118], [64, -70]], { fill: '#FFB0B0', lw: 0, seed: 613 });
    G.ellipse(ctx, 0, 0, 100, 85, { fill: FUR, lw: 7, seed: 614 });
    G.ellipse(ctx, 0, 30, 46, 30, { fill: FURL, lw: 0, seed: 615 });
    G.poly(ctx, [[-10, 18], [10, 18], [0, 30]], { fill: '#FF7A9A', lw: 3, seed: 616 });
    for (const sg of [-1, 1]) for (let i = 0; i < 2; i++) G.line(ctx, [[sg * 30, 34 + i * 10], [sg * 110, 26 + i * 18]], { color: INK, lw: 3, seed: 617 + i + (sg + 1) });
    const blink = (t % 3.3) < 0.12;
    if (o.sleep || blink) for (const sg of [-1, 1]) G.line(ctx, [[sg * 50, -10], [sg * 20, -6]], { color: INK, lw: 5, seed: 622 + sg });
    else for (const sg of [-1, 1]) { G.ellipse(ctx, sg * 36, -10, 20, 24, { fill: '#9AD040', lw: 4, seed: 624 + sg }); G.ellipse(ctx, sg * 36, -10, 6, o.big ? 18 : 12, { fill: '#111', lw: 0, seed: 626 + sg }); }
    if (o.mouth) G.ellipse(ctx, 0, 52, 18, 16 * o.mouth, { fill: '#5A1A2A', lw: 4, seed: 628 });
    if (o.angry) for (const sg of [-1, 1]) G.line(ctx, [[sg * 60, -42], [sg * 16, -30]], { color: INK, lw: 5, seed: 629 + sg });
    ctx.restore();
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      room(ctx, t);
      cat(ctx, CX - 60, 1020, 1.1 * pop(t, ev.gatos - 0.4, 0.5), t, { mouth: t > ev.puta ? Math.abs(Math.sin(t * 10)) : 0 });
      C.pill(ctx, t, ev.ian, 'pedido de ian', CX, 640, '#FFD22E');
      if (t > ev.ian + 0.4) BIG(ctx, t, ev.ian + 0.4, 'IAN MANDA', CX, 1250, '#fff', 90);
      return ['Gato, vos, salame:', 'hoy *gatos*'];
    },
    function duerme(ctx, t, a) {
      room(ctx, t, { night: true, top: '#5A5A8A', bot: '#9A9AC0' });
      cat(ctx, 380, 1060, 1.0, t, { sleep: true });
      for (let i = 0; i < 3; i++) { const q = (t * 0.8 + i * 0.33) % 1; ctx.save(); ctx.globalAlpha = 1 - q; C.text(ctx, 'z', 560 + q * 60, 900 - q * 140, { size: 50 + i * 14, color: '#fff', stroke: '#0b1030', strokeW: 8 }); ctx.restore(); }
      if (t > ev.tercios - 0.2) { const k = out(t, ev.tercios - 0.2, 0.8); ctx.save(); ctx.translate(800, 760);
        G.ellipse(ctx, 0, 0, 110, 110, { fill: '#fff', lw: 6, seed: 640 });
        ctx.fillStyle = '#7A6AE0'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 104, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (2 / 3) * k); ctx.closePath(); ctx.fill(); ctx.restore();
        C.pill(ctx, t, ev.tercios, '2/3 de su vida', 800, 910, '#B0A0FF'); }
      if (t > ev.lindo - 0.1) BIG(ctx, t, ev.lindo, 'PERO ES LINDO', CX, 1240, '#fff', 80);
      return ['Duerme', '*dos tercios* de su vida'];
    },
    function miau(ctx, t, a) {
      room(ctx, t);
      cat(ctx, 380, 1020, 1.0, t, { mouth: t > ev.miau - 0.1 ? Math.abs(Math.sin(t * 6)) : 0, big: t > ev.comida });
      if (t > ev.miau - 0.1) { const s = pop(t, ev.miau - 0.1, 0.35); ctx.save(); ctx.translate(780, 720); ctx.scale(s, s); G.rrect(ctx, -150, -60, 300, 120, 50, { fill: '#fff', lw: 6, seed: 650 }); G.poly(ctx, [[-90, 50], [-140, 110], [-40, 56]], { fill: '#fff', lw: 6, seed: 651 }); C.text(ctx, 'MIAU', 0, 22, { size: 70, color: '#2A2A2A', shadow: false }); ctx.restore(); }
      if (t > ev.comida - 0.2) { const s = pop(t, ev.comida - 0.2, 0.4); ctx.save(); ctx.translate(800, 1180); ctx.scale(s, s); G.poly(ctx, [[-100, -30], [100, -30], [80, 30], [-80, 30]], { fill: '#E04060', lw: 6, seed: 652 }); for (let i = 0; i < 5; i++) G.ellipse(ctx, -60 + i * 30, -34, 14, 10, { fill: '#9A6A3A', lw: 3, seed: 653 + i }); ctx.restore(); }
      if (t > ev.manipula - 0.1) BIG(ctx, t, ev.manipula, 'TE MANIPULA', CX, 1250, '#FF8A8A', 90);
      return ['El *miau*', 'es para vos'];
    },
    function dulce(ctx, t, a) {
      room(ctx, t, { top: '#F8D0E0', bot: '#FFF0F6' });
      cat(ctx, 360, 1020, 1.0, t, { angry: t > ev.alfajor + 0.3 });
      if (t > ev.dulce - 0.2 && t < ev.alfajor) { const s = pop(t, ev.dulce - 0.2, 0.4); ctx.save(); ctx.translate(790, 820); ctx.scale(s, s); ctx.rotate(Math.sin(t * 3) * 0.1); G.ellipse(ctx, 0, 0, 70, 70, { fill: '#FF8AC0', lw: 6, seed: 660 }); G.ellipse(ctx, 0, 0, 30, 30, { fill: '#FFE0F0', lw: 4, seed: 661 }); G.line(ctx, [[-60, -60], [60, 60]], { color: '#E04040', lw: 12, seed: 662 }); ctx.restore(); C.pill(ctx, t, ev.dulce, 'no siente lo dulce', 790, 940, '#FF8AC0'); }
      if (t > ev.alfajor - 0.2) { const s = pop(t, ev.alfajor - 0.2, 0.4); ctx.save(); ctx.translate(790, 1060 + Math.sin(t * 4) * 6); ctx.scale(s, s);
        G.ellipse(ctx, 0, 20, 110, 36, { fill: '#5A3418', lw: 6, seed: 670 }); G.ellipse(ctx, 0, 0, 104, 22, { fill: '#F2DDB0', lw: 4, seed: 671 }); G.ellipse(ctx, 0, -20, 110, 36, { fill: '#6A3E1E', lw: 6, seed: 672 }); ctx.restore();
        BIG(ctx, t, ev.alfajor, 'NO LO VALORA', CX, 780, '#fff', 84); }
      return ['No siente', 'el sabor *dulce*'];
    },
    function cae(ctx, t, a) {
      room(ctx, t);
      const p = t > ev.aire - 0.4 ? clamp((t - ev.aire + 0.4) / 1.0, 0, 1) : 0;
      const y = lerp(640, 1020, p * p), rot = lerp(Math.PI, 0, out(t, ev.aire - 0.4, 0.8));
      cat(ctx, CX - 60, p > 0 ? y : 1020, 0.85, t, { rot: p > 0 ? rot : 0 });
      if (p >= 1) BIG(ctx, t, ev.aire + 0.7, '¡PARADO!', CX, 760, '#7FE08A', 100);
      C.pill(ctx, t, ev.parado, 'casi siempre cae parado', CX, 650, '#FFD22E');
      if (t > ev.cama - 0.2) { const s = pop(t, ev.cama - 0.2, 0.4); ctx.save(); ctx.translate(820, 1230); ctx.scale(s * 0.8, s * 0.8); G.rrect(ctx, -160, -40, 320, 70, 20, { fill: '#8A9AE0', lw: 6, seed: 680 }); G.rrect(ctx, -170, 30, 30, 40, 4, { fill: '#7A5A3A', lw: 4, seed: 681 }); G.rrect(ctx, 140, 30, 30, 40, 4, { fill: '#7A5A3A', lw: 4, seed: 682 }); ctx.restore(); BIG(ctx, t, ev.cama, '¿Y VOS?', 820, 1150, '#FF8A8A', 70); }
      return ['Casi siempre', 'cae *parado*'];
    },
    function cierre(ctx, t, a) {
      const eg = t > ev.egipto - 0.2;
      if (eg) { C.bg(ctx, '#F2C070', '#FFE8B0'); G.poly(ctx, [[520, 1000], [800, 620], [1080, 1000]], { fill: '#E0A850', lw: 7, seed: 700 }); G.poly(ctx, [[-60, 1000], [1140, 990], [1140, 2000], [-60, 2000]], { fill: '#E8C890', lw: 6, seed: 701 }); C.glow(ctx, 200, 660, 160, '255,230,120', 0.5); }
      else room(ctx, t);
      if (!eg && t > ev.ian5 + 0.4) G.rays(ctx, CX, 1000, { n: 18, r0: 280, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.2, spin: t * 0.4 });
      cat(ctx, eg ? 330 : CX - 60, 1000, 1.0 * pop(t, a, 0.5), t, {});
      if (eg) { ctx.save(); ctx.translate(eg ? 480 : CX + 90, 900); G.poly(ctx, [[-50, -60], [50, -60], [30, 20], [-30, 20]], { fill: '#3A6AD0', lw: 5, seed: 710 }); G.rrect(ctx, -50, -60, 100, 16, 4, { fill: '#FFD22E', lw: 3, seed: 711 }); ctx.restore(); }
      if (!eg) { C.pill(ctx, t, ev.ian5, 'pedido de ian', CX, 650, '#FFD22E'); BIG(ctx, t, ev.ian5 + 0.4, 'RE BUEN GUSTO', CX, 770, '#fff', 90); }
      else if (t < ev.dignidad) C.pill(ctx, t, ev.egipto, 'antiguo egipto', CX, 650, '#FFD22E');
      if (t > ev.dignidad - 0.1) BIG(ctx, t, ev.dignidad, 'ADIÓS DIGNIDAD', CX, 700, '#FF8A8A', 84);
      return [eg ? 'En Egipto' : 'Pedido de Ian', eg ? 'el gato era *sagrado*' : 'que tiene *re buen gusto*'];
    },
  ]);
})();
