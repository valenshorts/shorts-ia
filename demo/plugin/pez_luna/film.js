// El pez luna (pedido de Francisco Araña). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    francisco: cue(0, 'francisco'), luna: cue(0, 'luna'), arania: cue(0, 'araña'), temu: cue(0, 'temu'),
    cabeza: cue(1, 'cabeza'), cola: cue(1, 'cola'), volante: cue(1, 'volante'), cara: cue(1, 'cara'),
    pesado: cue(2, 'pesado'), toneladas: cue(2, 'toneladas'), auto: cue(2, 'auto'), menos: cue(2, 'menos'),
    hembra: cue(3, 'hembra'), millones: cue(3, 'millones'), planta: cue(3, 'planta'),
    costado: cue(4, 'costado'), sol: cue(4, 'sol'), pajaros: cue(4, 'pájaros'), spa: cue(4, 'spa'),
    francisco5: cue(5, 'francisco'), radioactiva: cue(5, 'radioactiva'), temu5: cue(5, 'temu'), boludo: cue(5, 'boludo'),
  };
  const SK = '#9AA8B8', SKD = '#6A788A', SKL = '#D0D8E2', INK = '#1E2430';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function sea(ctx, t, top = '#1E6AA8', bot = '#041C3A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = 0.07; ctx.fillStyle = '#BFF0FF'; ctx.beginPath(); const x = 120 + i * 220 + Math.sin(t * 0.6 + i) * 30; ctx.moveTo(x, 520); ctx.lineTo(x + 60, 520); ctx.lineTo(x + 200, 1360); ctx.lineTo(x + 80, 1360); ctx.fill(); ctx.restore(); }
    for (let i = 0; i < 14; i++) { const p = (t * 0.25 + i * 0.137) % 1; const x = (i * 83.7) % 1080 + Math.sin(t * 2 + i) * 10, y = 1340 - p * 780; ctx.save(); ctx.globalAlpha = 0.5 * (1 - p); ctx.strokeStyle = '#CFF6FF'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, Math.max(0, 6 + (i % 3) * 4), 0, 7); ctx.stroke(); ctx.restore(); }
  }
  // pez luna de costado mirando a la derecha; (x,y) = centro
  function mola(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
    const fl = Math.sin(t * 3) * 0.35;
    // aletas arriba y abajo (se mueven)
    ctx.save(); ctx.rotate(fl * 0.3); G.poly(ctx, [[-40, -150], [-10, -360], [60, -150]], { fill: SKD, lw: 6, seed: 600 }); ctx.restore();
    ctx.save(); ctx.rotate(-fl * 0.3); G.poly(ctx, [[-40, 150], [-10, 360], [60, 150]], { fill: SKD, lw: 6, seed: 601 }); ctx.restore();
    // volante de atrás (clavus)
    const pts = []; for (let i = 0; i <= 10; i++) { const a = -1.3 + i * 0.26; pts.push([-170 + Math.cos(a) * -60 - 20 * Math.abs(Math.sin(t * 4 + i)), Math.sin(a) * 170]); }
    G.poly(ctx, [[-150, -170], ...pts, [-150, 170]], { fill: o.hiTail ? '#FFB0C0' : SKD, lw: 6, seed: 602 });
    // cuerpo redondo
    G.ellipse(ctx, 0, 0, 200, 180, { fill: SK, lw: 7, seed: 603 });
    G.ellipse(ctx, 20, 60, 150, 90, { fill: SKL, lw: 0, seed: 604 });
    for (let i = 0; i < 9; i++) G.ellipse(ctx, -120 + (i * 61) % 220, -110 + (i * 47) % 200, 12, 9, { fill: SKD, lw: 0, seed: 605 + i });
    // aleta pectoral
    G.poly(ctx, [[40, 10], [100, -20 + fl * 30], [90, 50]], { fill: SKD, lw: 5, seed: 620 });
    // cara
    if (o.sleep || (t % 3.2) < 0.12) G.line(ctx, [[110, -50], [150, -46]], { color: INK, lw: 6, seed: 621 });
    else { G.ellipse(ctx, 130, -50, 26, 26, { fill: '#fff', lw: 5, seed: 622 }); G.ellipse(ctx, 136, -48, 13, 13, { fill: '#111', lw: 0, seed: 623 }); }
    G.ellipse(ctx, 194, 10, 16, o.oh ? 20 : 10, { fill: '#3A2A3A', lw: 4, seed: 624 });
    ctx.restore();
  }
  function spider(ctx, x, y, s, t) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.line(ctx, [[0, -400], [0, -40]], { color: 'rgba(255,255,255,0.8)', lw: 3, seed: 640 });
    for (let i = 0; i < 4; i++) for (const sg of [-1, 1]) { const w = Math.sin(t * 8 + i) * 8; G.limb(ctx, [[0, 0], [sg * (40 + i * 6), -20 + i * 14 + w], [sg * (70 + i * 8), 20 + i * 18]], { color: '#2A2A2A', lw: 7, ink: '#000', outline: 2, seed: 641 + i + (sg + 1) * 4 }); }
    G.ellipse(ctx, 0, 0, 34, 40, { fill: '#2A2A2A', lw: 5, seed: 660 }); G.ellipse(ctx, 0, -40, 22, 20, { fill: '#2A2A2A', lw: 5, seed: 661 });
    for (const sg of [-1, 1]) G.ellipse(ctx, sg * 8, -44, 6, 6, { fill: '#fff', lw: 0, seed: 662 + sg });
    ctx.restore(); }
  function egg(ctx, x, y, r, i) { G.ellipse(ctx, x, y, r, r, { fill: 'rgba(255,240,200,0.85)', lw: 2, seed: 700 + (i % 50) }); }
  function bird(ctx, x, y, s, t, i) { if (s <= 0.01) return; const f = Math.sin(t * 14 + i) * 0.5; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 34, 24, { fill: '#F4F4F4', lw: 5, seed: 760 + i }); G.ellipse(ctx, 26, -16, 16, 16, { fill: '#F4F4F4', lw: 5, seed: 762 + i });
    G.poly(ctx, [[38, -16], [62, -10], [38, -6]], { fill: '#F2C230', lw: 3, seed: 764 + i }); G.ellipse(ctx, 30, -20, 4, 4, { fill: '#111', lw: 0, seed: 766 + i });
    G.poly(ctx, [[-10, -6], [-44, -30 - f * 30], [10, -10]], { fill: '#C8C8D0', lw: 4, seed: 768 + i }); ctx.restore(); }

  C.film([
    function hook(ctx, t, a) {
      sea(ctx, t);
      mola(ctx, 420, 1020 + Math.sin(t * 1.8) * 14, (0.75 + 0.2 * pop(t, ev.luna - 0.4, 0.5)) * pop(t, a, 0.4), t, { oh: t > ev.temu });
      if (t > ev.arania - 0.2) spider(ctx, 830, lerp(560, 900, out(t, ev.arania - 0.2, 0.8)), 1.2, t);
      C.pill(ctx, t, ev.francisco, 'pedido de francisco araña', CX, 640, '#FFD22E');
      if (t > ev.temu - 0.1) BIG(ctx, t, ev.temu, 'SPIDER-MAN DE TEMU', CX, 1240, '#FF5A5A', 70);
      return ['Escuchame, forro:', 'el *pez luna*'];
    },
    function cola(ctx, t, a) {
      sea(ctx, t);
      mola(ctx, CX + 40, 1000, 1.0, t, { hiTail: t > ev.volante - 0.2 });
      if (t > ev.cabeza - 0.1 && t < ev.cola) BIG(ctx, t, ev.cabeza, 'UNA CABEZA SIN CUERPO', CX, 700, '#fff', 66);
      if (t > ev.cola - 0.2) { C.pill(ctx, t, ev.cola, 'cola: no hay', CX, 650, '#FF8A8A'); }
      if (t > ev.volante - 0.2) { const k = 0.6 + 0.4 * Math.abs(Math.sin(t * 4)); ctx.save(); ctx.globalAlpha = k; G.line(ctx, [[230, 760], [300, 880]], { color: '#FFD22E', lw: 10, seed: 780 }); G.poly(ctx, [[300, 880], [270, 840], [320, 850]], { fill: '#FFD22E', lw: 4, seed: 781 }); ctx.restore(); C.pill(ctx, t, ev.volante, 'volante de carne', 260, 740, '#FFB0C0'); }
      if (t > ev.cara - 0.1) BIG(ctx, t, ev.cara, 'ATRÁS: NADA', CX, 1250, '#fff', 70);
      return ['No tiene cola:', 'tiene un *volante*'];
    },
    function peso(ctx, t, a) {
      sea(ctx, t, '#2A5AA0', '#061A38');
      const sink = t > ev.toneladas - 0.2 ? out(t, ev.toneladas - 0.2, 0.5) : 0;
      mola(ctx, 360, 960 + sink * 60 + Math.sin(t * 2) * 8, 0.9 + 0.08 * sink, t, {});
      if (t > ev.toneladas - 0.2) C.count(ctx, t, ev.toneladas - 0.2, 2, 800, 690, { suf: ' TONELADAS', size: 64 });
      C.pill(ctx, t, ev.pesado, 'el pez óseo más pesado', CX, 600, '#FFD22E');
      if (t > ev.auto - 0.2) { const s = pop(t, ev.auto - 0.2, 0.4); ctx.save(); ctx.translate(800, 1000); ctx.scale(s, s);
        G.rrect(ctx, -150, -40, 300, 80, 20, { fill: '#E04040', lw: 6, seed: 790 }); G.rrect(ctx, -90, -100, 170, 70, 24, { fill: '#E04040', lw: 6, seed: 791 }); G.rrect(ctx, -70, -88, 60, 46, 8, { fill: '#BFE6FF', lw: 4, seed: 792 }); G.rrect(ctx, 0, -88, 60, 46, 8, { fill: '#BFE6FF', lw: 4, seed: 793 });
        for (const wx of [-90, 90]) { ctx.save(); ctx.translate(wx, 40); ctx.rotate(t * 3); G.ellipse(ctx, 0, 0, 36, 36, { fill: '#222', lw: 5, seed: 794 + wx }); G.line(ctx, [[-20, 0], [20, 0]], { color: '#888', lw: 4, seed: 796 }); ctx.restore(); }
        ctx.restore(); C.text(ctx, '<', 620, 1020, { size: 110 * s, color: '#fff', stroke: '#0b1030', strokeW: 10 }); }
      if (t > ev.menos - 0.1) BIG(ctx, t, ev.menos, 'VOS PESÁS MÁS', CX, 1240, '#FF8A8A', 80);
      return ['Puede pasar', 'las *2 toneladas*'];
    },
    function huevos(ctx, t, a) {
      sea(ctx, t);
      mola(ctx, 320, 1000, 0.75, t, {});
      if (t > ev.millones - 0.4) { const k = out(t, ev.millones - 0.4, 2.0); const n = Math.floor(k * 160);
        for (let i = 0; i < n; i++) { const xx = 520 + ((i * 97.3) % 500), yy = 700 + ((i * 53.7) % 560) + Math.sin(t * 2 + i) * 8; egg(ctx, xx, yy, 7 + (i % 3) * 3, i); } }
      if (t > ev.millones - 0.3) C.count(ctx, t, ev.millones - 0.3, 300, 770, 660, { suf: ' MILLONES', size: 70 });
      C.pill(ctx, t, ev.hembra, 'una sola hembra', 320, 680, '#FFB0C0');
      if (t > ev.planta - 0.2) { const s = pop(t, ev.planta - 0.2, 0.4), droop = Math.min(1, (t - ev.planta) * 0.8); ctx.save(); ctx.translate(780, 1180); ctx.scale(s, s);
        G.rrect(ctx, -60, 0, 120, 90, 14, { fill: '#C8743E', lw: 5, seed: 800 }); G.line(ctx, [[0, 0], [10 * droop, -90 + 20 * droop]], { color: '#7A6A2A', lw: 7, seed: 801 });
        G.ellipse(ctx, -30 + 20 * droop, -70 + 30 * droop, 30, 14, { fill: '#9A8A3A', lw: 4, seed: 802 }); G.ellipse(ctx, 40, -90 + 40 * droop, 30, 14, { fill: '#9A8A3A', lw: 4, seed: 803 }); ctx.restore(); }
      return ['Pone hasta', '*300 millones* de huevos'];
    },
    function sol(ctx, t, a) {
      C.bg(ctx, '#8FD0F0', '#E0F4FF');
      C.glow(ctx, 860, 640, 200, '255,230,120', 0.6); G.ellipse(ctx, 860, 640, 70, 70, { fill: '#FFE07A', lw: 5, seed: 820 });
      const tilt = t > ev.costado - 0.3 ? out(t, ev.costado - 0.3, 0.8) : 0;
      mola(ctx, CX - 40, 1010 + Math.sin(t * 1.5) * 6, 0.8, t, { rot: tilt * Math.PI / 2 * 0.95, sleep: t > ev.spa });
      ctx.save(); ctx.globalAlpha = 0.85; G.poly(ctx, [[-60, 1000 + Math.sin(t * 2) * 8], [1140, 990 + Math.sin(t * 2 + 1) * 8], [1140, 2000], [-60, 2000]], { fill: '#3A8AC0', lw: 6, seed: 821 }); ctx.restore();
      for (let i = 0; i < 6; i++) { const x = ((i * 200 + t * 50) % 1300) - 100; G.line(ctx, [[x, 1040 + (i % 3) * 40], [x + 80, 1040 + (i % 3) * 40]], { color: 'rgba(255,255,255,0.6)', lw: 5, seed: 822 + i }); }
      for (let i = 0; i < 3; i++) bird(ctx, 400 + i * 130, 920 - Math.abs(Math.sin(t * 4 + i)) * 30, pop(t, ev.pajaros - 0.2 + i * 0.15, 0.35), t, i);
      C.pill(ctx, t, ev.sol, 'tomando sol', CX, 650, '#FFD22E');
      if (t > ev.spa - 0.1) BIG(ctx, t, ev.spa, 'TREMENDO SPA', CX, 770, '#fff', 90);
      return ['Se tira de costado', 'a tomar *sol*'];
    },
    function cierre(ctx, t, a) {
      sea(ctx, t);
      const rad = t > ev.radioactiva - 0.2 ? out(t, ev.radioactiva - 0.2, 0.5) : 0;
      if (rad > 0) { C.glow(ctx, 820, 900, 260, '120,255,120', 0.5 * rad); }
      mola(ctx, 360, 1020 + Math.sin(t * 2) * 12, 0.85 * pop(t, a, 0.5), t, { oh: t > ev.temu5 });
      spider(ctx, 820, 880 + Math.sin(t * 2) * 30, 1.3, t);
      if (rad > 0 && t < ev.temu5) BIG(ctx, t, ev.radioactiva, 'RADIOACTIVA', CX, 700, '#7FFF7F', 90);
      if (t < ev.radioactiva) C.pill(ctx, t, ev.francisco5, 'francisco araña', CX, 650, '#FFD22E');
      if (t > ev.temu5 - 0.1 && t < ev.boludo) BIG(ctx, t, ev.temu5, 'SPIDER-MAN DE TEMU', CX, 700, '#FF5A5A', 70);
      if (t > ev.boludo - 0.1) BIG(ctx, t, ev.boludo, 'Y YO, EL BOLUDO', CX, 700, '#fff', 84);
      return [t > ev.boludo ? 'Y yo' : 'Francisco', t > ev.boludo ? 'el *boludo* de los videos' : 'el *Spider-Man de Temu*'];
    },
  ]);
})();
