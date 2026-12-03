// Los erizos (pedido de Caro). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    caro: cue(0, 'caro'), ex0: cue(0, 'ex'), erizos: cue(0, 'erizos'), concha: cue(0, 'concha'),
    cinco: cue(1, 'cinco'), puas: cue(1, 'púas'), veneno1: cue(1, 'veneno'), pinchudo: cue(1, 'pinchudo'),
    asusta: cue(2, 'asusta'), bola: cue(2, 'bola'), agarrarlo: cue(2, 'agarrarlo'), ex2: cue(2, 'ex'),
    europeo: cue(3, 'europeo'), vibora: cue(3, 'víbora'), muerden: cue(3, 'muerden'), mosquito: cue(3, 'mosquito'), ambulancia: cue(3, 'ambulancia'),
    huele: cue(4, 'huele'), chupa: cue(4, 'chupa'), espuma: cue(4, 'espuma'), unta: cue(4, 'unta'), cientificos: cue(4, 'científicos'),
    caro5: cue(5, 'caro'), escribi: cue(5, 'escribí'), poquito: cue(5, 'poquito'), sorete: cue(5, 'sorete'),
  };
  const SP = '#6A4A30', SPL = '#9A7550', FACE = '#E8C8A0', INK = '#2A1A0A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function garden(ctx, t, o = {}) {
    C.bg(ctx, o.top || '#9AD4E8', o.bot || '#E8F4D8');
    if (o.moon) { G.ellipse(ctx, 860, 640, 60, 60, { fill: '#F4F0D0', lw: 5, seed: 500 }); }
    else { C.glow(ctx, 860, 640, 180, '255,230,120', 0.5); G.ellipse(ctx, 860, 640, 66, 66, { fill: '#FFE07A', lw: 5, seed: 500 }); }
    for (let i = 0; i < 3; i++) { const x = ((i * 430 + t * 22) % 1500) - 200; G.ellipse(ctx, x, 620 + i * 26, 90, 28, { fill: 'rgba(255,255,255,0.85)', lw: 3, seed: 501 + i }); }
    // arbustos
    for (let i = 0; i < 5; i++) G.ellipse(ctx, 60 + i * 240, 1000 + Math.sin(t * 1.5 + i) * 4, 150, 90, { fill: i % 2 ? '#4E9A3A' : '#5EAA44', lw: 6, seed: 510 + i });
    G.poly(ctx, [[-60, 1040], [1140, 1030], [1140, 2000], [-60, 2000]], { fill: '#7CBF52', lw: 6, seed: 520 });
    for (let i = 0; i < 16; i++) { const x = 30 + i * 68, sw = Math.sin(t * 2.2 + i) * 8; G.line(ctx, [[x, 1060], [x + sw, 1022]], { color: '#4A8A2E', lw: 5, seed: 521 + i }); }
    for (let i = 0; i < 4; i++) { const x = 140 + i * 260; G.ellipse(ctx, x, 1250, 14, 14, { fill: i % 2 ? '#FF8AB0' : '#FFD22E', lw: 4, seed: 540 + i }); G.line(ctx, [[x, 1264], [x, 1310]], { color: '#3A7A2A', lw: 5, seed: 544 + i }); }
  }
  // erizo de costado mirando a la derecha; (x,y) = centro. o.ball 0..1 lo convierte en bola
  function hog(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const ball = o.ball || 0;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    if (ball > 0.5) {
      const r = 150, spin = o.roll ? t * 4 : Math.sin(t * 6) * 0.08;
      ctx.save(); ctx.rotate(spin);
      for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2, j = (i % 2) * 14; G.poly(ctx, [[Math.cos(a - 0.09) * r, Math.sin(a - 0.09) * r], [Math.cos(a) * (r + 60 + j), Math.sin(a) * (r + 60 + j)], [Math.cos(a + 0.09) * r, Math.sin(a + 0.09) * r]], { fill: i % 2 ? SP : SPL, lw: 4, seed: 600 + i }); }
      G.ellipse(ctx, 0, 0, r + 4, r + 4, { fill: SP, lw: 7, seed: 640 });
      for (let i = 0; i < 10; i++) G.line(ctx, [[Math.cos(i) * 40, Math.sin(i * 1.3) * 40], [Math.cos(i) * 90, Math.sin(i * 1.3) * 90]], { color: SPL, lw: 5, seed: 641 + i });
      ctx.restore(); ctx.restore(); return;
    }
    const br = Math.sin(t * 3) * 0.03, step = o.walk ? t * 9 : 0;
    // patitas
    for (const [lx, ph] of [[-90, 0], [-40, 2], [50, 1], [100, 3]]) G.rrect(ctx, lx - 16 + (o.walk ? Math.sin(step + ph) * 10 : 0), 60, 32, 50, 14, { fill: FACE, lw: 5, seed: 650 + ph });
    // panza
    G.ellipse(ctx, 10, 30, 170, 70, { fill: FACE, lw: 6, seed: 655 });
    // púas
    ctx.save(); ctx.scale(1 + br, 1 - br);
    for (let row = 0; row < 3; row++) for (let i = 0; i < 13; i++) {
      const a = Math.PI + 0.15 + i / 12 * (Math.PI - 0.5), r = 150 - row * 28, wig = Math.sin(t * 5 + i + row) * 0.04;
      const bx = Math.cos(a) * r * 1.1, by = Math.sin(a) * r * 0.9 + 20;
      G.poly(ctx, [[bx - 14, by + 6], [bx + Math.cos(a + wig - 0.4) * 70, by + Math.sin(a + wig - 0.4) * 70], [bx + 14, by + 6]], { fill: (i + row) % 2 ? SP : SPL, lw: 3, seed: 660 + row * 20 + i });
    }
    G.ellipse(ctx, -10, -10, 150, 100, { fill: SP, lw: 6, seed: 700 });
    ctx.restore();
    // cara (hocico cónico)
    const nod = Math.sin(t * 2) * 5;
    ctx.save(); ctx.translate(140, 10 + nod);
    G.poly(ctx, [[-50, -60], [110, 10], [-40, 60]], { fill: FACE, lw: 6, seed: 710 });
    G.ellipse(ctx, 112, 10, 16, 14, { fill: '#1A1008', lw: 0, seed: 711 });
    G.ellipse(ctx, -30, -64, 16, 14, { fill: '#D8A880', lw: 4, seed: 712 });
    if (o.foam) for (let i = 0; i < 6; i++) { const p = (t * 1.5 + i * 0.17) % 1; ctx.save(); ctx.globalAlpha = 0.9 * (1 - p); G.ellipse(ctx, 90 + Math.sin(i * 2 + t * 3) * 20, 40 + p * 40, Math.max(0, 10 + (i % 3) * 5), Math.max(0, 10 + (i % 3) * 5), { fill: '#FFFFFF', lw: 2, seed: 713 + i }); ctx.restore(); }
    const blink = (t % 3.1) < 0.12;
    if (blink || o.chill) G.line(ctx, [[10, -12], [36, -10]], { color: INK, lw: 5, seed: 720 });
    else { G.ellipse(ctx, 22, -12, 12, 13, { fill: '#111', lw: 0, seed: 721 }); G.ellipse(ctx, 18, -16, 4, 4, { fill: '#fff', lw: 0, seed: 722 }); }
    if (o.angry) G.line(ctx, [[2, -38], [42, -26]], { color: INK, lw: 5, seed: 723 });
    ctx.restore();
    ctx.restore();
  }
  function snake(ctx, x, y, s, t) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const pts = []; for (let i = 0; i <= 8; i++) pts.push([-i * 45, Math.sin(t * 4 + i * 0.9) * 26]);
    G.limb(ctx, pts, { color: '#6AA040', lw: 34, ink: '#22401A', outline: 4, seed: 760 });
    G.ellipse(ctx, 20, 0, 50, 34, { fill: '#6AA040', lw: 5, seed: 761 }); G.ellipse(ctx, 30, -12, 8, 8, { fill: '#111', lw: 0, seed: 762 });
    G.line(ctx, [[66, 4], [90, 4 + Math.sin(t * 20) * 6]], { color: '#E04040', lw: 4, seed: 763 }); ctx.restore(); }

  C.film([
    function hook(ctx, t, a) {
      garden(ctx, t);
      hog(ctx, CX - 30, 1010 + Math.sin(t * 2) * 6, 1.1 * pop(t, ev.erizos - 0.4, 0.5), t, { walk: true });
      C.pill(ctx, t, ev.caro, 'pedido de caro', CX, 640, '#FFD22E');
      if (t > ev.ex0 - 0.1 && t < ev.concha) BIG(ctx, t, ev.ex0, 'COMO MI EX', CX, 760, '#FF8A8A', 90);
      if (t > ev.concha - 0.1) BIG(ctx, t, ev.concha, 'VAMOS', CX, 760, '#fff', 100);
      return ['Escuchame, forro:', 'hoy *erizos*'];
    },
    function puas(ctx, t, a) {
      garden(ctx, t);
      hog(ctx, 400, 1010, 1.05, t, {});
      C.count(ctx, t, ev.cinco - 0.2, 7000, 760, 690, { suf: '', size: 96 });
      if (t > ev.puas - 0.2) C.pill(ctx, t, ev.puas, 'púas', 760, 790, '#FFD22E');
      if (t > ev.veneno1 - 0.2 && t < ev.pinchudo) { const s = pop(t, ev.veneno1 - 0.2, 0.4); ctx.save(); ctx.translate(780, 930); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 60, 60, { fill: '#7FD06A', lw: 6, seed: 780 }); G.line(ctx, [[-50, -50], [50, 50]], { color: '#E04040', lw: 12, seed: 781 }); ctx.restore(); C.pill(ctx, t, ev.veneno1, 'sin veneno', 780, 1030, '#7FE08A'); }
      if (t > ev.pinchudo - 0.1) BIG(ctx, t, ev.pinchudo, 'PINCHUDO', 760, 950, '#fff', 96);
      return ['Tiene hasta', '*7.000 púas*'];
    },
    function bola(ctx, t, a) {
      garden(ctx, t, { top: '#B0A0E0', bot: '#E8E0F8' });
      const b = t > ev.bola - 0.2 ? 1 : 0;
      const shake = t > ev.agarrarlo - 0.2 ? Math.sin(t * 30) * 8 : 0;
      hog(ctx, CX + shake, 1000, (b ? 0.95 : 1.05) * (b ? pop(t, ev.bola - 0.2, 0.4) * 0.2 + 0.8 : 1), t, { ball: b, angry: t > ev.asusta });
      if (t > ev.asusta - 0.2 && !b) BIG(ctx, t, ev.asusta, '¡!', CX + 180, 820, '#FF4A4A', 140);
      if (t > ev.agarrarlo - 0.2) { // mano que se pincha
        const k = out(t, ev.agarrarlo - 0.2, 0.5), back = t > ev.agarrarlo + 0.6 ? out(t, ev.agarrarlo + 0.6, 0.3) : 0;
        const hx = lerp(1250, 830, k) + back * 300; ctx.save(); ctx.translate(hx, 980);
        G.rrect(ctx, -40, -50, 300, 100, 40, { fill: '#F2C8A0', lw: 6, seed: 790 }); for (let i = 0; i < 3; i++) G.rrect(ctx, -90, -45 + i * 32, 80, 28, 14, { fill: '#F2C8A0', lw: 5, seed: 791 + i }); ctx.restore();
        if (back > 0) BIG(ctx, t, ev.agarrarlo + 0.6, 'AUCH', 820, 780, '#FF8A8A', 100); }
      if (t > ev.ex2 - 0.2) C.pill(ctx, t, ev.ex2, 'modo ex', CX, 650, '#FF8AB0');
      return ['Se hace', 'una *bola de pinches*'];
    },
    function veneno(ctx, t, a) {
      garden(ctx, t, { top: '#F2B060', bot: '#F8E0A0' });
      hog(ctx, 330, 1010, 0.95, t, { chill: t > ev.muerden + 0.6 && t < ev.mosquito });
      const k = pop(t, ev.vibora - 0.3, 0.4), lunge = t > ev.muerden - 0.1 ? Math.sin(clamp((t - ev.muerden + 0.1) / 0.4, 0, 1) * Math.PI) : 0;
      snake(ctx, lerp(900, 640, lunge) + 200, 1040, 1.1 * k, t);
      if (t > ev.muerden + 0.2 && t < ev.mosquito) BIG(ctx, t, ev.muerden + 0.2, 'COMO SI NADA', CX, 760, '#fff', 84);
      C.pill(ctx, t, ev.europeo, 'erizo europeo', CX, 640, '#FFD22E');
      if (t > ev.mosquito - 0.2) { const s = pop(t, ev.mosquito - 0.2, 0.4); ctx.save(); ctx.translate(760 + Math.sin(t * 7) * 40, 820 + Math.cos(t * 9) * 20); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 22, 12, { fill: '#333', lw: 3, seed: 800 }); G.ellipse(ctx, -6, -18, 16, 8, { fill: 'rgba(200,230,255,0.8)', lw: 2, seed: 801 }); G.line(ctx, [[20, 0], [46, 6]], { color: '#333', lw: 3, seed: 802 }); ctx.restore(); }
      if (t > ev.ambulancia - 0.2) { const s = pop(t, ev.ambulancia - 0.2, 0.4); ctx.save(); ctx.translate(760, 960); ctx.scale(s, s); G.rrect(ctx, -140, -60, 280, 120, 16, { fill: '#fff', lw: 6, seed: 810 }); G.rrect(ctx, -20, -40, 40, 80, 4, { fill: '#E04040', lw: 0, seed: 811 }); G.rrect(ctx, -40, -20, 80, 40, 4, { fill: '#E04040', lw: 0, seed: 812 }); G.ellipse(ctx, 0, -75, 20, 14, { fill: (t * 4) % 1 < 0.5 ? '#3A8CFF' : '#E04040', lw: 3, seed: 813 }); ctx.restore(); }
      return ['Aguanta', 'el *veneno de víbora*'];
    },
    function baba(ctx, t, a) {
      garden(ctx, t);
      hog(ctx, 420, 1010, 1.0, t, { foam: t > ev.espuma - 0.2 });
      // cosa nueva: una zapatilla
      const k = pop(t, ev.huele - 0.3, 0.4); ctx.save(); ctx.translate(800, 1080); ctx.scale(k, k); ctx.rotate(Math.sin(t * 2) * 0.03);
      G.rrect(ctx, -110, -40, 220, 70, 30, { fill: '#3A8CFF', lw: 6, seed: 820 }); G.rrect(ctx, -110, 20, 230, 24, 10, { fill: '#fff', lw: 5, seed: 821 }); for (let i = 0; i < 3; i++) G.line(ctx, [[-50 + i * 30, -36], [-30 + i * 30, -10]], { color: '#fff', lw: 4, seed: 822 + i }); ctx.restore();
      C.pill(ctx, t, ev.huele, 'algo nuevo', 800, 960, '#FFD22E');
      if (t > ev.chupa - 0.1 && t < ev.unta) BIG(ctx, t, ev.chupa, 'LO CHUPA', CX, 720, '#fff', 90);
      if (t > ev.unta - 0.1 && t < ev.cientificos) BIG(ctx, t, ev.unta, 'SE UNTA LA BABA', CX, 720, '#7FE0FF', 80);
      if (t > ev.cientificos - 0.1) BIG(ctx, t, ev.cientificos, 'NADIE SABE POR QUÉ', CX, 720, '#FFD22E', 76);
      return ['Se unta las púas', 'con su *propia baba*'];
    },
    function cierre(ctx, t, a) {
      garden(ctx, t, { top: '#1A2050', bot: '#3A3A7A', moon: true });
      for (let i = 0; i < 12; i++) { ctx.save(); ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 4 + i); G.ellipse(ctx, (i * 97) % 1000 + 40, 580 + (i * 53) % 260, 4, 4, { fill: '#fff', lw: 0, seed: 840 + i }); ctx.restore(); }
      hog(ctx, 380, 1010, 1.0 * pop(t, a, 0.5), t, { chill: t > ev.poquito });
      // celular con el chat de la ex
      if (t > ev.escribi - 0.2) { const s = pop(t, ev.escribi - 0.2, 0.4); ctx.save(); ctx.translate(800, 920 + Math.sin(t * 3) * 8); ctx.scale(s, s); ctx.rotate(0.08);
        G.rrect(ctx, -110, -190, 220, 380, 30, { fill: '#1A1A2A', lw: 6, seed: 850 }); G.rrect(ctx, -92, -165, 184, 330, 16, { fill: '#F4F4F8', lw: 0, seed: 851 });
        C.text(ctx, 'caro (ex)', 0, -125, { size: 30, color: '#333', shadow: false });
        if (t > ev.poquito - 0.2) { G.rrect(ctx, -70, -80, 150, 50, 20, { fill: '#3A8CFF', lw: 0, seed: 852 }); C.text(ctx, 'hola', 5, -45, { size: 30, color: '#fff', shadow: false }); }
        if (t > ev.sorete - 0.2) { G.rrect(ctx, -70, -10, 150, 50, 20, { fill: '#3A8CFF', lw: 0, seed: 853 }); C.text(ctx, '¿estás?', 5, 25, { size: 30, color: '#fff', shadow: false }); }
        ctx.restore(); }
      if (t < ev.escribi) C.pill(ctx, t, ev.caro5, 'pedido de caro', CX, 650, '#FFD22E');
      if (t > ev.sorete - 0.1) BIG(ctx, t, ev.sorete, 'SOY UN SORETE', CX, 650, '#FF8A8A', 80);
      return [t > ev.escribi ? '¿Le escribí' : 'Pedido de Caro', t > ev.escribi ? 'a mi *ex*?' : 'la de los *erizos*'];
    },
  ]);
})();
