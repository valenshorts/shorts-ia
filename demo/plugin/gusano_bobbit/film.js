// El gusano de Bobbit: hasta 3 m, enterrado con la boca afuera, mandíbulas tijera que parten peces, el nombre (Lorena Bobbitt, 1993), Barry del acuario inglés.
// Zona útil: y 560-1340. Titular con curvas GSAP. Lo del nombre: tijera y cartel, sin nada explícito.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    enterrado: cue(0, 'enterrado'), parte: cue(0, 'parte'), mitad: cue(0, 'mitad'),
    gusano: cue(1, 'gusano'), tres: cue(1, 'tres'), metros: cue(1, 'metros'),
    arena: cue(2, 'arena'), boca: cue(2, 'boca'), esperando: cue(2, 'esperando'), psicopata: cue(2, 'psicópata'),
    pasa: cue(3, 'pasa'), golpe: cue(3, 'golpe'), tijeras: cue(3, 'tijeras'), corta: cue(3, 'corta'),
    nombre: cue(4, 'nombre'), lorena: cue(4, 'lorena'), y1993: cue(4, '1993'), corto: cue(4, 'cortó'),
    acuario: cue(5, 'acuario'), inglaterra: cue(5, 'inglaterra'), piedra: cue(5, 'piedra'), peces: cue(5, 'peces'),
    barry: cue(6, 'barry'), encontraron: cue(6, 'encontraron'), pecera: cue(6, 'pecera'),
    metros2: cue(7, 'metros'), tiburones: cue(7, 'tiburones'), pelotudo: cue(7, 'pelotudo'),
  };
  const INK = '#0b1030', VIOL = '#8A4A9A', VIOL2 = '#C87ADA';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  const SUELO = 1160;

  function fondo(ctx, t, top = '#2A7AAA', bot = '#0A2A4A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = 0.1; ctx.fillStyle = '#fff'; const x = 100 + i * 230 + Math.sin(t * 0.6 + i) * 30; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 50, 0); ctx.lineTo(x - 90, 1920); ctx.lineTo(x - 150, 1920); ctx.fill(); ctx.restore(); }
    G.poly(ctx, [[-60, SUELO], [1140, SUELO - 20], [1140, 2100], [-60, 2100]], { fill: '#E8D4A0', lw: 6, seed: 10 });
    for (let i = 0; i < 14; i++) G.ellipse(ctx, (i * 83) % 1080, SUELO + 40 + (i * 37) % 160, 8, 5, { fill: '#C8B080', lw: 0, seed: 11 + i });
    for (let i = 0; i < 3; i++) { const x = 120 + i * 380; G.line(ctx, [[x, SUELO], [x + Math.sin(t * 1.5 + i) * 20, SUELO - 120], [x + Math.sin(t * 1.5 + i + 1) * 30, SUELO - 220]], { color: '#3AA060', lw: 12, seed: 30 + i }); }
  }
  // la cabeza del gusano saliendo de la arena: L = cuánto sale (px), ab = mandíbulas abiertas (0..1). Dibuja también lo enterrado con alfa si xray.
  function gusano(ctx, x, L, t, o = {}) {
    const ab = o.ab ?? (0.4 + 0.3 * Math.sin(t * 2)), sw = Math.sin(t * 1.2) * 10;
    if (o.xray) { ctx.save(); ctx.globalAlpha = 0.6; const pts = []; for (let k = 0; k <= 20; k++) { const u = k / 20; pts.push([x + Math.sin(u * 9 + t) * 80, SUELO + u * o.xray]); } G.limb(ctx, pts, { color: VIOL, lw: 70, outline: 4, seed: 40 }); ctx.restore(); }
    if (L <= 0) return { tx: x, ty: SUELO };
    const tx = x + sw, ty = SUELO - L;
    G.limb(ctx, [[x, SUELO + 20], [x + sw * 0.5, SUELO - L * 0.5], [tx, ty]], { color: VIOL, lw: 84, outline: 6, seed: 41 });
    ctx.save(); ctx.translate(tx, ty); ctx.scale(1.7, 1.7); ctx.translate(-tx, -ty);
    for (let k = 1; k < 5; k++) { const yy = SUELO - L * k / 5; G.line(ctx, [[x + sw * k / 5 - 38, yy], [x + sw * k / 5 + 38, yy]], { color: '#5A2A6A', lw: 3, seed: 42 + k }); }
    // antenitas
    for (let k = 0; k < 5; k++) G.line(ctx, [[tx - 20 + k * 10, ty - 10], [tx - 40 + k * 20 + Math.sin(t * 4 + k) * 10, ty - 70 - (k % 2) * 20]], { color: VIOL2, lw: 5, seed: 50 + k });
    // mandíbulas tipo tijera
    ctx.save(); ctx.translate(tx, ty);
    ctx.save(); ctx.rotate(-0.2 - ab * 0.9); G.poly(ctx, [[0, 0], [70, -10], [90, 6], [0, 14]], { fill: '#2A1A2A', lw: 4, seed: 60 }); ctx.restore();
    ctx.save(); ctx.rotate(0.2 + ab * 0.9); G.poly(ctx, [[0, 0], [70, 10], [90, -6], [0, -14]], { fill: '#2A1A2A', lw: 4, seed: 61 }); ctx.restore();
    ctx.restore();
    // ojitos de psicópata
    G.ellipse(ctx, tx - 16, ty + 20, 8, 8, { fill: '#FFF', lw: 2, seed: 62 }); G.ellipse(ctx, tx + 16, ty + 20, 8, 8, { fill: '#FFF', lw: 2, seed: 63 });
    G.ellipse(ctx, tx - 16, ty + 20, 3, 3, { fill: INK, lw: 0, seed: 64 }); G.ellipse(ctx, tx + 16, ty + 20, 3, 3, { fill: INK, lw: 0, seed: 65 });
    ctx.restore();
    return { tx, ty };
  }
  function pez(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    const c = o.corte || 0;
    ctx.save(); ctx.translate(-c * 40, c * 30); ctx.rotate(-c * 0.4);
    G.poly(ctx, [[-110, 0], [-170, -50 + Math.sin(t * 9) * 8], [-170, 50 - Math.sin(t * 9) * 8]], { fill: '#F28C28', lw: 5, seed: 70 });
    G.poly(ctx, [[-120, -60], [0, -60], [0, 60], [-120, 60]].map(([px, py]) => [px * 0.8, py]), { fill: '#F8B030', lw: 0, seed: 71 });
    G.ellipse(ctx, -50, 0, 70, 56, { fill: '#F8B030', lw: 5, seed: 72 });
    ctx.restore();
    ctx.save(); ctx.translate(c * 40, c * 30); ctx.rotate(c * 0.4);
    G.ellipse(ctx, 40, 0, 70, 56, { fill: '#F8B030', lw: 5, seed: 73 });
    G.ellipse(ctx, 70, -14, 14, 14, { fill: '#fff', lw: 3, seed: 74 }); G.ellipse(ctx, 72, -14, 6, 6, { fill: INK, lw: 0, seed: 75 });
    ctx.restore();
    if (c > 0) G.line(ctx, [[0, -60], [0, 60]], { color: '#E8324A', lw: 6, seed: 76 });
    ctx.restore();
  }
  function tijera(ctx, x, y, s, t, ab = 0.5) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (const sd of [-1, 1]) { ctx.save(); ctx.rotate(sd * ab * 0.5); G.poly(ctx, [[0, 0], [220, sd * -14], [230, 0], [0, sd * 18]], { fill: '#C8D0DA', lw: 5, seed: 80 + sd }); G.ellipse(ctx, -60, sd * 34, 44, 30, { fill: '#E8324A', lw: 5, seed: 82 + sd }); ctx.restore(); }
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      fondo(ctx, t);
      const [sx, sy] = shake(t, ev.mitad, 22);
      ctx.save(); ctx.translate(sx, sy);
      const ataque = t > ev.parte ? out(t, ev.parte, 0.15) : 0;
      gusano(ctx, 420, lerp(160, 420, ataque) * pop(t, a, 0.5), t, { ab: t > ev.mitad ? 0.05 : 0.9 });
      pez(ctx, 600, 760, 1.0, t, { flip: true, corte: t > ev.mitad ? out(t, ev.mitad, 0.3) : 0 });
      ctx.restore();
      if (t > ev.mitad) C.cartel(ctx, t, ev.mitad, 'A LA MITAD', 760, 1000, { col: '#E8324A', size: 56 });
      return ['Vive enterrado', 'Este hijo de p#ta *parte peces*'];
    },
    function largo(ctx, t, a) {
      fondo(ctx, t, '#3A8ABA', '#12345A');
      // corte de la arena: el gusano entero de 3 metros, y una persona de 1,75 para comparar
      gusano(ctx, 330, 160, t, { xray: lerp(100, 680, out(t, ev.tres, 1.2)) });
      ctx.save(); ctx.globalAlpha = 0.9; ctx.translate(800, SUELO); G.ellipse(ctx, 0, -330, 46, 46, { fill: '#F2C8A0', lw: 5, seed: 90 }); G.rrect(ctx, -50, -280, 100, 170, 30, { fill: '#3E6FB0', lw: 5, seed: 91 }); G.limb(ctx, [[-20, -110], [-24, 0]], { color: '#2A3A5A', lw: 30, outline: 4, seed: 92 }); G.limb(ctx, [[20, -110], [24, 0]], { color: '#2A3A5A', lw: 30, outline: 4, seed: 93 }); ctx.restore();
      C.pill(ctx, t, a + 0.3, 'vos: 1,75 m', 800, 760, '#3E6FB0');
      if (t > ev.metros) BIG(ctx, t, ev.metros, '3 METROS', 330, 700, '#FFD22E', 100);
      return ['El gusano de Bobbit', 'mide *hasta tres metros*'];
    },
    function espera(ctx, t, a) {
      fondo(ctx, t, '#1A5A8A', '#061A30');
      gusano(ctx, CX, 120 + Math.sin(t * 0.7) * 8, t, { ab: 0.9 + Math.sin(t * 6) * 0.05 });
      // relojito de espera
      const an = t * 2;
      G.ellipse(ctx, 830, 760, 70, 70, { fill: '#fff', lw: 6, seed: 100 }); G.line(ctx, [[830, 760], [830 + Math.cos(an) * 50, 760 + Math.sin(an) * 50]], { lw: 6, seed: 101 }); G.line(ctx, [[830, 760], [830, 720]], { lw: 6, seed: 102 });
      if (t > ev.boca) C.pill(ctx, t, ev.boca, 'la boca afuera', CX, 900, VIOL2);
      if (t > ev.psicopata) C.cartel(ctx, t, ev.psicopata, 'PSICÓPATA', 330, 720, { col: '#8A4A9A', size: 58 });
      return ['Enterrado, quieto', '*esperando*'];
    },
    function ataque(ctx, t, a) {
      fondo(ctx, t);
      const [sx, sy] = shake(t, ev.golpe, 26);
      ctx.save(); ctx.translate(sx, sy);
      const px = lerp(1200, 560, clamp((t - a) / Math.max(0.5, ev.golpe - a)));
      const sale = t > ev.golpe ? out(t, ev.golpe, 0.12) : 0;
      gusano(ctx, 500, lerp(120, 460, sale), t, { ab: t > ev.tijeras ? 0.05 : 0.95 });
      pez(ctx, px, 760, 0.9, t, { flip: true, corte: t > ev.corta ? out(t, ev.corta, 0.3) : 0 });
      ctx.restore();
      if (t > ev.tijeras) C.pill(ctx, t, ev.tijeras, 'mandíbulas tijera', 780, 1000, '#2A1A2A');
      if (t > ev.corta) C.cartel(ctx, t, ev.corta, 'EN DOS', 300, 760, { col: '#E8324A', size: 64 });
      return ['Sale de golpe', 'y *lo corta en dos*'];
    },
    function nombre(ctx, t, a) {
      C.bg(ctx, '#F4E8FF', '#D8C0F0');
      // tijera gigante que se cierra + diario viejo con "1993"
      const ab = t > ev.corto ? Math.max(0, 0.9 - out(t, ev.corto, 0.2) * 0.9) : 0.9;
      tijera(ctx, 300, 1050, 1.3, t, ab);
      ctx.save(); ctx.translate(790, 1020); ctx.rotate(0.06);
      G.rrect(ctx, -200, -240, 400, 480, 10, { fill: '#F4F0E0', lw: 6, seed: 110 });
      for (let k = 0; k < 7; k++) G.line(ctx, [[-160, -60 + k * 40], [160 - (k % 3) * 40, -60 + k * 40]], { color: '#9A9A9A', lw: 6, seed: 111 + k });
      ctx.restore();
      if (t > ev.y1993) C.text(ctx, '1993', 790, 880, { size: 90 * pop(t, ev.y1993, 0.3), color: INK, libre: false, shadow: false });
      if (t > ev.lorena) C.pill(ctx, t, ev.lorena, 'Lorena Bobbitt', CX, 650, '#E8324A');
      if (t > ev.corto) C.cartel(ctx, t, ev.corto, 'ZAS', 300, 820, { col: '#E8324A', size: 70 });
      return ['El nombre viene', 'de *Lorena Bobbitt*'];
    },
    function acuario(ctx, t, a) {
      C.bg(ctx, '#F0F0E8', '#D8D8C8');
      G.rrect(ctx, 120, 640, 840, 640, 20, { fill: '#7AC8E0', lw: 8, seed: 120 });
      ctx.save(); ctx.beginPath(); ctx.rect(128, 648, 824, 624); ctx.clip();
      G.poly(ctx, [[120, 1180], [960, 1170], [960, 1290], [120, 1290]], { fill: '#E8D4A0', lw: 5, seed: 121 });
      G.ellipse(ctx, 540, 1150, 160, 90, { fill: '#8A8A94', lw: 6, seed: 122 });
      // peces que van desapareciendo
      const n = 5 - Math.min(5, Math.floor(Math.max(0, t - ev.peces) * 2));
      for (let k = 0; k < n; k++) pez(ctx, 220 + k * 150 + Math.sin(t + k) * 20, 780 + (k % 2) * 90, 0.4, t, {});
      // un ojito que espía desde la piedra
      G.ellipse(ctx, 560, 1110, 10, 10, { fill: '#fff', lw: 2, seed: 123 }); G.ellipse(ctx, 560 + Math.sin(t * 2) * 3, 1110, 4, 4, { fill: INK, lw: 0, seed: 124 });
      ctx.restore();
      if (t > ev.inglaterra) C.pill(ctx, t, ev.inglaterra, 'un acuario de Inglaterra', CX, 600, '#3E6FB0');
      if (t > ev.peces) C.cartel(ctx, t, ev.peces, 'FALTAN PECES', CX, 1300, { col: '#E8324A', size: 48 });
      return ['Se coló en una piedra', 'y *se morfaba los peces*'];
    },
    function barry(ctx, t, a) {
      C.bg(ctx, '#FFF4D8', '#FFE0A8');
      // la pecera desarmada y Barry asomado con cartelito de nombre
      G.rrect(ctx, 160, 1120, 760, 160, 16, { fill: '#9AC8D8', lw: 6, seed: 130 });
      ctx.save(); ctx.translate(0, 0);
      G.limb(ctx, [[300, 1180], [420, 1000 + Math.sin(t * 2) * 20], [580, 900], [720, 980 + Math.sin(t * 2.4) * 20]], { color: VIOL, lw: 80, outline: 6, seed: 131 });
      ctx.restore();
      G.ellipse(ctx, 740, 990, 10, 10, { fill: '#fff', lw: 2, seed: 132 }); G.ellipse(ctx, 770, 990, 10, 10, { fill: '#fff', lw: 2, seed: 133 });
      if (t > ev.barry) C.cartel(ctx, t, ev.barry, 'BARRY', 560, 720, { col: '#8A4A9A', size: 76 });
      if (t > ev.pecera) C.pill(ctx, t, ev.pecera, 'recién al desarmar la pecera', CX, 1300, '#3E6FB0');
      return ['Le pusieron', '*Barry*'];
    },
    function cierre(ctx, t, a) {
      fondo(ctx, t, '#3A9ACA', '#16466A');
      // un tiburón de juguete arriba y el gusano abajo, verdadero peligro
      ctx.save(); ctx.translate(780 + Math.sin(t) * 40, 760); G.ellipse(ctx, 0, 0, 160, 50, { fill: '#9AA8B8', lw: 5, seed: 140 }); G.poly(ctx, [[-20, -40], [20, -110], [50, -40]], { fill: '#9AA8B8', lw: 5, seed: 141 }); G.poly(ctx, [[-150, 0], [-220, -50], [-220, 50]], { fill: '#9AA8B8', lw: 5, seed: 142 }); G.ellipse(ctx, 100, -10, 8, 8, { fill: INK, lw: 0, seed: 143 }); ctx.restore();
      gusano(ctx, 330, 200, t, { ab: 0.9 });
      if (t > ev.tiburones) C.pill(ctx, t, ev.tiburones, 'vos, con miedo del tiburón', 780, 640, '#9AA8B8');
      BIG(ctx, t, ev.pelotudo, 'PELOTUDO', 700, 1000, '#E8324A', 90);
      return ['Tres metros y esperando', '*y vos con miedo de los tiburones*'];
    },
  ], { titular: 'gsap' });
})();
