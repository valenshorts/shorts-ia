// Ácaros de la cara (Demodex): viven en tus poros, de noche salen a garchar, y sí tienen orto.
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530). Titulares con curvas de GSAP (C.film titular 'gsap').
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    cara: cue(0, 'cara'), ahora: cue(0, 'ahora'), cogiendo: cue(0, 'cogiendo'),
    milimetro: cue(1, 'milímetro'), poros: cue(1, 'poros'), nariz: cue(1, 'nariz'), concha: cue(1, 'concha'),
    grasa: cue(2, 'grasa'), tenedor: cue(2, 'tenedor'), soretes: cue(2, 'soretes'),
    limpito: cue(3, 'limpito'), vieja: cue(3, 'vieja'), naciste: cue(3, 'naciste'),
    luz: cue(4, 'luz'), noche: cue(4, 'noche'), salen: cue(4, 'salen'), garchar: cue(4, 'garchar'),
    pila: cue(5, 'pila'), melatonina: cue(5, 'melatonina'), dormis: cue(5, 'dormís'), joda: cue(5, 'joda'),
    orto: cue(6, 'orto'), y2022: cue(6, '2022'), juan: cue(6, 'juan'), si: cue(6, 'sí'), cagan: cue(6, 'cagan'),
    accion: cue(7, 'acción'), vida: cue(7, 'vida'), mientras: cue(7, 'mientras'),
  };
  const INK = '#0b1030', SKIN = '#F2BE9A', SKIN2 = '#E8A47E', MITE = '#F4E6C4';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // el ácaro: cuerpo de gusanito con 8 patitas adelante y cola rayada. Mira hacia +x (o.ang rota). o: walk, mood, flip
  function acaro(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.ang || 0); ctx.scale(o.flip ? -s : s, s);
    const ph = (o.walk ? t * 22 : t * 4) + (o.seed || 0), wig = Math.sin(t * 5 + (o.seed || 0)) * 6;
    // cola (opistosoma) con rayitas, se menea
    G.poly(ctx, [[-10, -34], [-150, -22 + wig], [-215, wig], [-150, 22 + wig], [-10, 34]], { fill: o.col || MITE, lw: 6, seed: 300 + (o.seed || 0) });
    for (let i = 0; i < 6; i++) { const xx = -30 - i * 28; G.line(ctx, [[xx, -26 + i * 2 + wig * i / 7], [xx, 26 - i * 2 + wig * i / 7]], { color: '#C8B48A', lw: 3, seed: 310 + i }); }
    // 4 pares de patitas
    for (let i = 0; i < 4; i++) { const lx = 10 + i * 22, sw = Math.sin(ph + i * 1.3) * 10;
      G.line(ctx, [[lx, -28], [lx + sw, -58], [lx + sw + 8, -64]], { lw: 6, seed: 320 + i });
      G.line(ctx, [[lx, 28], [lx - sw, 58], [lx - sw + 8, 64]], { lw: 6, seed: 330 + i }); }
    // cuerpo de adelante y cabecita
    G.ellipse(ctx, 50, 0, 70, 44, { fill: o.col || MITE, lw: 6, seed: 340 + (o.seed || 0) });
    G.ellipse(ctx, 122, 0, 26, 22, { fill: '#E8D2A4', lw: 5, seed: 341 });
    // ojitos de chanta (dibujo: el bicho de verdad no tiene ojos)
    const ey = o.mood === 'love' ? 0 : 1;
    G.ellipse(ctx, 70, -16, 13, 15, { fill: '#fff', lw: 4, seed: 342 }); G.ellipse(ctx, 70, 16, 13, 15, { fill: '#fff', lw: 4, seed: 343 });
    if (ey) { G.ellipse(ctx, 75, -14, 6, 7, { fill: '#111', lw: 0, seed: 344 }); G.ellipse(ctx, 75, 18, 6, 7, { fill: '#111', lw: 0, seed: 345 }); }
    else { G.heart(ctx, 72, -16, 0.35, { fill: '#E8324A' }); G.heart(ctx, 72, 16, 0.35, { fill: '#E8324A' }); }
    if (o.mood === 'smug') { G.line(ctx, [[56, -34], [84, -30]], { lw: 5, seed: 346 }); G.line(ctx, [[56, 34], [84, 30]], { lw: 5, seed: 347 }); }
    if (o.lentes) { G.rrect(ctx, 52, -34, 40, 68, 10, { fill: '#111', lw: 3, seed: 348 }); }
    ctx.restore();
  }
  // cara enorme de frente (la tuya). o: sleep (ojos cerrados), mouth: 'smile'|'o'|'flat', blush, noche
  function cara(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const sk = o.noche ? '#9A7AA0' : SKIN, sk2 = o.noche ? '#7A5A88' : SKIN2;
    G.ellipse(ctx, -330, 20, 60, 95, { fill: sk, lw: 7, seed: 500 }); G.ellipse(ctx, 330, 20, 60, 95, { fill: sk, lw: 7, seed: 501 });
    G.ellipse(ctx, 0, 0, 330, 400, { fill: sk, lw: 8, seed: 502 });
    G.poly(ctx, [[-320, -120], [-290, -330], [0, -420], [290, -330], [320, -120], [200, -260], [-120, -250]], { fill: o.noche ? '#2A1A30' : '#3A2A1E', lw: 7, seed: 503 });
    for (const ex of [-120, 120]) {
      if (o.sleep) G.line(ctx, [[ex - 50, -60], [ex, -44], [ex + 50, -60]], { lw: 9, seed: 504 + ex });
      else { G.ellipse(ctx, ex, -60, 48, 48, { fill: '#fff', lw: 6, seed: 505 + ex }); G.ellipse(ctx, ex + Math.sin(t * 1.3) * 8, -56, 20, 22, { fill: '#111', lw: 0, seed: 506 + ex }); }
    }
    if (o.blush) for (const ex of [-190, 190]) { ctx.save(); ctx.globalAlpha = 0.5 * o.blush; G.ellipse(ctx, ex, 80, 55, 30, { fill: '#E8607A', lw: 0, seed: 507 + ex }); ctx.restore(); }
    // nariz grande con poros
    G.poly(ctx, [[-20, -40], [-80, 120], [-60, 150], [60, 150], [80, 120], [20, -40]], { fill: sk2, lw: 7, seed: 510 });
    const poros = [[-40, 80], [-10, 105], [25, 85], [45, 118], [-55, 125], [5, 60], [-25, 135]];
    poros.forEach(([px, py], i) => G.ellipse(ctx, px, py, 6, 5, { fill: '#5A2A20', lw: 0, seed: 520 + i }));
    for (let i = 0; i < 14; i++) G.ellipse(ctx, -220 + (i * 97) % 440, 160 + (i * 53) % 120, 4, 3, { fill: sk2, lw: 0, seed: 540 + i });
    const m = o.mouth || 'flat';
    if (m === 'smile') G.line(ctx, [[-90, 230], [0, 270], [90, 230]], { lw: 9, seed: 560 });
    else if (m === 'o') G.ellipse(ctx, 0, 250, 40, 50, { fill: '#5A1A28', lw: 7, seed: 561 });
    else G.line(ctx, [[-70, 245], [70, 245]], { lw: 9, seed: 562 });
    ctx.restore();
    return poros.map(([px, py]) => [x + px * s, y + py * s]);
  }
  // caquita mínima (la del ácaro)
  const caquita = (ctx, x, y, s) => { G.ellipse(ctx, x, y, 14 * s, 9 * s, { fill: '#7A4A22', lw: 3, seed: 600 }); G.ellipse(ctx, x, y - 9 * s, 9 * s, 7 * s, { fill: '#7A4A22', lw: 3, seed: 601 }); };

  C.film([
    function hook(ctx, t, a) {
      C.bg(ctx, '#FFD8C0', '#F4A888');
      const [sx, sy] = shake(t, ev.cara, 24);
      ctx.save(); ctx.translate(sx, sy);
      // la cámara se mete a la nariz: la cara crece toda la escena
      const z = lerp(1.0, 1.9, out(t, a + 0.2, 3.0));
      ctx.save(); ctx.translate(CX, 1060); ctx.scale(z, z); ctx.translate(-CX, -1060);
      const poros = cara(ctx, CX, 1000, 1.0, t, { mouth: t > ev.cogiendo ? 'o' : 'flat', blush: out(t, ev.cogiendo, 0.4) });
      // dos ácaros asomando del mismo poro, enamorados, rebotando
      const [px, py] = poros[1], b = t > ev.cogiendo ? Math.abs(Math.sin(t * 14)) * 10 : 0;
      acaro(ctx, px - 30, py - 26 - b, 0.42 * pop(t, ev.cara - 0.3, 0.4), t, { ang: -2.3, mood: t > ev.cogiendo ? 'love' : 'smug', seed: 1 });
      acaro(ctx, px + 30, py - 26 + b, 0.42 * pop(t, ev.cara - 0.1, 0.4), t, { ang: -0.85, mood: t > ev.cogiendo ? 'love' : 'smug', seed: 2 });
      if (t > ev.cogiendo) for (let i = 0; i < 6; i++) { const p = ((t - ev.cogiendo) * 0.9 + i / 6) % 1; G.heart(ctx, px + Math.sin(i * 2.1 + t * 3) * 70, py - 40 - p * 260, 0.5 + p * 0.4, { fill: `rgba(232,50,74,${0.9 * (1 - p)})` }); }
      ctx.restore(); ctx.restore();
      if (t > ev.ahora) C.cartel(ctx, t, ev.ahora, 'AHORA MISMO', 300, 640, { col: '#E8324A', size: 54 });
      return ['El bicho más hdp #4', 'Estos hijos de p#ta *cogen en tu cara*'];
    },
    function poros(ctx, t, a) {
      // corte transversal de la piel: un poro con el ácaro adentro, cabeza para abajo
      C.bg(ctx, '#FFE6D2', '#F4B89A');
      G.poly(ctx, [[-60, 700], [1140, 700], [1140, 1360], [-60, 1360]], { fill: '#F2BE9A', lw: 7, seed: 700 });
      G.poly(ctx, [[-60, 700], [1140, 700], [1140, 740], [-60, 740]], { fill: '#E8A47E', lw: 5, seed: 701 });
      const tube = (x) => G.poly(ctx, [[x - 70, 700], [x - 45, 1250], [x + 45, 1250], [x + 70, 700]], { fill: '#F8D8B0', lw: 6, seed: 702 + x });
      tube(330); tube(760);
      G.line(ctx, [[330, 1250], [330, 1330]], { color: '#5A3A2A', lw: 10, seed: 705 }); G.line(ctx, [[760, 1250], [760, 1330]], { color: '#5A3A2A', lw: 10, seed: 706 });
      const dive = out(t, ev.poros - 0.2, 1.0);
      acaro(ctx, 330 + Math.sin(t * 3) * 6, lerp(700, 980, dive), 0.85 * pop(t, a, 0.4), t, { ang: Math.PI / 2, mood: 'smug', walk: dive < 1, seed: 3 });
      acaro(ctx, 760 + Math.sin(t * 3 + 1) * 6, lerp(690, 1020, out(t, ev.nariz - 0.3, 1.0)), 0.78 * pop(t, a + 0.3, 0.4), t, { ang: Math.PI / 2, walk: true, seed: 4 });
      // regla: un tercio de milímetro
      const r = out(t, ev.milimetro - 0.4, 0.5);
      if (r > 0) { G.rrect(ctx, 120, 590, 840 * r, 46, 8, { fill: '#FFD22E', lw: 5, seed: 710 }); for (let i = 0; i <= 10; i++) if (i / 10 <= r) G.line(ctx, [[130 + i * 82, 590], [130 + i * 82, i % 5 ? 612 : 626]], { lw: 4, seed: 711 + i }); }
      BIG(ctx, t, ev.milimetro, '0,3 mm', CX, 1130, '#FFD22E', 84);
      C.pill(ctx, t, ev.nariz, 'tu nariz, por dentro', CX, 1260, '#E8324A');
      return ['Un tercio de milímetro', 'viven *en tus poros*'];
    },
    function grasa(ctx, t, a) {
      C.bg(ctx, '#FFF0C8', '#F4D088');
      // mesa de tenedor libre con gotas de grasa; el ácaro se las morfa y engorda
      G.rrect(ctx, 80, 1130, 920, 40, 12, { fill: '#B8864A', lw: 7, seed: 800 });
      const eat = out(t, ev.grasa, 2.2), fat = 1 + 0.45 * eat;
      for (let i = 0; i < 6; i++) { const gone = eat > (i + 1) / 7; if (!gone) { const gx = 600 + i * 70, gy = 1095 + Math.sin(t * 4 + i) * 6; G.ellipse(ctx, gx, gy, 26, 32, { fill: '#FFE070', lw: 5, seed: 801 + i }); G.ellipse(ctx, gx - 8, gy - 10, 7, 9, { fill: 'rgba(255,255,255,0.7)', lw: 0, seed: 810 + i }); } }
      ctx.save(); ctx.translate(430, 1000); ctx.scale(fat, 1 + 0.2 * eat); acaro(ctx, 0, 0, 1.05 * pop(t, a, 0.4), t, { mood: 'smug', seed: 5 }); ctx.restore();
      if (t > ev.grasa) { const p = (t * 3) % 1; G.ellipse(ctx, 520 - p * 60, 1000 - Math.sin(p * Math.PI) * 60, 12, 14, { fill: '#FFE070', lw: 4, seed: 820, alpha: 1 - p }); }
      if (t > ev.tenedor) C.cartel(ctx, t, ev.tenedor, 'TENEDOR LIBRE', CX, 700, { col: '#19B8B2', size: 62 });
      C.pill(ctx, t, ev.grasa, 'come la grasa de tu piel', CX, 860, '#FFB020');
      return ['Su comida:', '*tu grasa*'];
    },
    function vieja(ctx, t, a) {
      C.bg(ctx, '#F7D8E8', '#D8B0E0');
      for (let i = 0; i < 8; i++) { const p = ((t * 0.35) + i / 8) % 1; G.heart(ctx, 90 + (i * 131) % 900, 1400 - p * 800, 0.7, { fill: 'rgba(255,255,255,0.5)' }); }
      C.person(ctx, 360, 1330, 0.95 * pop(t, a, 0.4), { eyes: 'happy', mouth: 'smile', style: { shirt: '#C8A0E0', hairStyle: 'bun', hair: '#5A3A2A' } });
      // bebé en brazos (manta celeste)
      const by = 1010 + Math.sin(t * 3) * 6, bs = pop(t, ev.naciste - 0.6, 0.4);
      if (bs > 0.01) { G.ellipse(ctx, 610, by, 120 * bs, 75 * bs, { fill: '#9AD0F0', lw: 6, seed: 900 }); G.ellipse(ctx, 690, by - 30, 52 * bs, 50 * bs, { fill: SKIN, lw: 6, seed: 901 });
        G.line(ctx, [[672, by - 38], [684, by - 34]], { lw: 4, seed: 902 }); G.line(ctx, [[700, by - 38], [712, by - 34]], { lw: 4, seed: 903 }); }
      // los ácaros saltan de la vieja al bebé
      for (let i = 0; i < 3; i++) { const p = clamp((t - ev.vieja - i * 0.35) / 0.8); if (p <= 0 || p >= 1) continue;
        acaro(ctx, lerp(380, 690, p), lerp(700, by - 60, p) - Math.sin(p * Math.PI) * 220, 0.32, t, { ang: lerp(-0.8, 0.8, p), seed: 6 + i }); }
      if (t > ev.vieja + 1.1) acaro(ctx, 700, by - 100, 0.32, t, { ang: -0.3, mood: 'smug', seed: 9 });
      C.pill(ctx, t, ev.limpito, 'casi todo el mundo los tiene', CX, 620, '#19B8B2');
      if (t > ev.vieja) C.globo(ctx, t, ev.vieja + 0.2, 'REGALITO, NENE', 300, 760, { size: 44 });
      return ['Te los pasó', '*tu vieja*'];
    },
    function noche(ctx, t, a) {
      const dark = out(t, ev.noche - 0.3, 0.6);
      if (dark < 1) C.bg(ctx, '#FFE68A', '#FFB050');
      if (dark > 0) { ctx.save(); ctx.globalAlpha = dark; C.space(ctx, t, '#05081f', '#241A52'); ctx.restore(); }
      // sol tachado → luna
      if (dark < 0.5) { G.ellipse(ctx, 820, 640, 70, 70, { fill: '#FFD22E', lw: 6, seed: 1000 }); if (t > ev.luz) G.line(ctx, [[730, 560], [910, 720]], { color: '#E8324A', lw: 14, seed: 1001 }); }
      else { C.glow(ctx, 840, 640, 160, '240,240,210', 0.3); G.ellipse(ctx, 840, 640, 66, 66, { fill: '#F4F0D8', lw: 5, seed: 1002 }); }
      const poros = cara(ctx, CX, 1040, 0.78, t, { sleep: dark > 0.5, noche: dark > 0.5, mouth: 'flat' });
      // de noche salen caminando de los poros
      if (dark > 0.5) for (let i = 0; i < 3; i++) { const [px, py] = poros[i * 2], p = clamp((t - ev.salen - i * 0.25) / 2.4);
        acaro(ctx, px + (i - 1) * 260 * p, py - 60 - 200 * p + Math.sin(t * 3 + i) * 8, 0.34 * pop(t, ev.salen + i * 0.25, 0.3), t, { ang: -Math.PI / 2 + (i - 1) * 0.9, walk: true, seed: 10 + i }); }
      if (t > ev.garchar) C.globo(ctx, t, ev.garchar, '¿VENÍS SEGUIDO A ESTE PORO?', CX, 760, { size: 40 });
      if (dark < 0.5) BIG(ctx, t, ev.luz, 'LA LUZ LOS CAGA', CX, 840, '#E8324A', 76);
      return ['De noche salen', 'a buscar *con quién garchar*'];
    },
    function melatonina(ctx, t, a) {
      C.space(ctx, t, '#120828', '#3A1A5A');
      // fiesta: luces de colores girando
      if (t > ev.joda - 0.3) for (let i = 0; i < 5; i++) { const an = t * 1.6 + i * 1.26; C.glow(ctx, CX + Math.cos(an) * 360, 900 + Math.sin(an) * 220, 240, ['255,80,120', '80,200,255', '255,210,60', '120,255,140', '200,120,255'][i], 0.35); }
      cara(ctx, CX, 1130, 0.58, t, { sleep: true, noche: true, mouth: 'flat' });
      // zzz
      for (let i = 0; i < 3; i++) { const p = ((t * 0.5) + i / 3) % 1; C.text(ctx, 'Z', 820 + p * 90, 760 - p * 200, { size: 40 + 30 * p, color: `rgba(255,255,255,${1 - p})`, libre: false }); }
      // melatonina: bolitas violetas que suben de la piel a los ácaros
      if (t > ev.melatonina - 0.3) for (let i = 0; i < 10; i++) { const p = ((t - ev.melatonina) * 0.7 + i / 10) % 1; G.ellipse(ctx, 300 + (i * 97) % 480 + Math.sin(t * 2 + i) * 20, 1120 - p * 260, 12, 12, { fill: `rgba(200,140,255,${1 - p})`, lw: 3, seed: 1100 + i }); }
      // los ácaros de joda, saltando al ritmo
      for (let i = 0; i < 3; i++) { const jump = t > ev.joda ? Math.abs(Math.sin(t * 9 + i)) * 50 : 0;
        acaro(ctx, 260 + i * 280, 860 - jump, 0.55 * pop(t, a + i * 0.15, 0.4), t, { ang: -0.2 + Math.sin(t * 9 + i) * 0.25, mood: 'smug', lentes: t > ev.joda, walk: t > ev.joda, seed: 13 + i }); }
      if (t < ev.joda) C.pill(ctx, t, ev.melatonina, 'melatonina', CX, 640, '#C88CFF');
      BIG(ctx, t, ev.joda, 'DE JODA', CX, 690, '#FFD22E', 110);
      return ['Vos dormís,', 'ellos *de joda*'];
    },
    function orto(ctx, t, a) {
      // vista de microscopio
      C.bg(ctx, '#0E1430', '#05081f');
      C.glow(ctx, CX, 960, 470, '200,230,255', 0.25);
      ctx.save(); ctx.beginPath(); ctx.arc(CX, 960, 420, 0, 7); ctx.clip();
      C.bg(ctx, '#E8F4FF', '#B8D8F0');
      acaro(ctx, CX + 120 + Math.sin(t * 1.2) * 20, 960, 1.35 * pop(t, a, 0.4), t, { ang: 0, mood: 'smug', seed: 16 });
      if (t > ev.cagan) for (let i = 0; i < 3; i++) { const p = clamp((t - ev.cagan - i * 0.18) / 0.5); caquita(ctx, CX + 120 - 1.35 * 215 - 30 - p * 120, 960 + i * 30 - 30 + p * 90, 1.4 * pop(t, ev.cagan + i * 0.18, 0.3)); }
      ctx.restore();
      G.ellipse(ctx, CX, 960, 420, 420, { lw: 18, seed: 1200 });
      // flecha al orto
      if (t > ev.si - 0.1) { const k = pop(t, ev.si - 0.1, 0.4); G.line(ctx, [[260, 700], [CX + 120 - 1.35 * 205 - 20 * k, 950]], { color: '#E8324A', lw: 12, seed: 1201 }); C.pill(ctx, t, ev.si - 0.1, 'el orto', 230, 660, '#E8324A'); }
      if (t > ev.y2022 && t < ev.cagan) C.cartel(ctx, t, ev.y2022, '2022 · CIENCIA CON SAN JUAN', CX, 1330, { col: '#19B8B2', size: 44 });
      BIG(ctx, t, ev.cagan, '¡TE CAGAN!', CX, 1330, '#FFD22E', 100);
      return ['Decían que no tenían...', 'pero *sí tienen orto*'];
    },
    function cierre(ctx, t, a) {
      // arriba: tu cara de fiesta; abajo: vos solo con el celular. Termina de vuelta en la cara (empalma con el arranque)
      C.bg(ctx, '#FFD8C0', '#F4A888');
      const back = out(t, ev.mientras - 0.1, 0.9);
      if (back < 1) {
        ctx.save(); ctx.globalAlpha = 1 - back;
        for (let i = 0; i < 12; i++) { const p = ((t * 0.6) + i / 12) % 1; G.rrect(ctx, (i * 89) % 1000 + 40, 560 + p * 700, 16, 26, 4, { fill: ['#FFD22E', '#E8324A', '#19B8B2', '#C88CFF'][i % 4], lw: 0, seed: 1300 + i }); }
        cara(ctx, 300, 1010, 0.5 * pop(t, a, 0.4), t, { mouth: 'smile', blush: 1 });
        for (let i = 0; i < 2; i++) acaro(ctx, 265 + i * 80, 1035 - Math.abs(Math.sin(t * 10 + i)) * 30, 0.22, t, { mood: 'love', ang: i ? -2.4 : -0.7, seed: 18 + i });
        C.person(ctx, 780, 1300, 0.8 * pop(t, ev.vida - 0.4, 0.4), { eyes: 'normal', mouth: 'wavy', brows: 'worried', style: { shirt: '#19B8B2' } });
        G.rrect(ctx, 820, 1060, 50, 80, 10, { fill: '#222', lw: 4, seed: 1320 });
        if (back < 0.25) { BIG(ctx, t, ev.accion, 'TU CARA: FIESTA', CX, 620, '#FFD22E', 64); BIG(ctx, t, ev.vida, 'TU VIDA: NADA', CX, 750, '#E8324A', 64); }
        ctx.restore();
      }
      if (back > 0) {
        ctx.save(); ctx.globalAlpha = back;
        const poros = cara(ctx, CX, 1000, lerp(0.7, 1.05, back), t, { mouth: 'flat' });
        const [px, py] = poros[1];
        acaro(ctx, px - 30, py - 26, 0.42 * back, t, { ang: -2.3, mood: 'smug', seed: 1 }); acaro(ctx, px + 30, py - 26, 0.42 * back, t, { ang: -0.85, mood: 'smug', seed: 2 });
        ctx.restore();
      }
      return ['Y mientras tanto...', '*en tu cara*, la fiesta'];
    },
  ], { titular: 'gsap' });
})();
