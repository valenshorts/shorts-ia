// Avispa esmeralda (Ampulex compressa): le pica el cerebro a la cucaracha, la pasea de la antena, la entierra y la larva se la come viva.
// Reusa la cucaracha del video que hizo 1,9 M (demo/plugin/cucaracha). Zona útil: y 560-1340. Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    hija: cue(0, 'hija'), zombi: cue(0, 'zombi'), perro: cue(0, 'perro'),
    esmeralda: cue(1, 'esmeralda'), verde: cue(1, 'verde'), inspector: cue(1, 'inspector'),
    picotazos: cue(2, 'picotazos'), segundo: cue(2, 'segundo'), cerebro: cue(2, 'cerebro'),
    viva: cue(3, 'viva'), caminar: cue(3, 'caminar'), ganas: cue(3, 'ganas'),
    corta: cue(4, 'corta'), sangre: cue(4, 'sangre'), perrito: cue(4, 'perrito'),
    cueva: cue(5, 'cueva'), huevo: cue(5, 'huevo'), piedras: cue(5, 'piedras'),
    larva: cue(6, 'larva'), adentro: cue(6, 'adentro'), queja: cue(6, 'queja'),
    bomba: cue(7, 'bomba'), avispa: cue(7, 'avispa'), gil: cue(7, 'gil'),
  };
  const INK = '#0b1030', BROWN = '#7A3E1E', BDARK = '#3A1A0A', EMER = '#16C79A', EMER2 = '#0A7D6A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // piso de cocina (el mismo de la cucaracha)
  function kitchen(ctx, t, night = false) {
    C.bg(ctx, night ? '#141A3A' : '#F3E2C2', night ? '#2A2F5A' : '#E2C79A');
    for (let i = 0; i < 4; i++) G.rrect(ctx, 60 + i * 250, 520, 210, 300, 16, { fill: night ? '#2E3566' : '#FFF4DE', lw: 5, seed: 400 + i });
    G.poly(ctx, [[-60, 1200], [1140, 1200], [1140, 2000], [-60, 2000]], { fill: night ? '#3A3F70' : '#C9A26E', lw: 6, seed: 410 });
    for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) { const x = -40 + c * 200 + (r % 2) * 100, y = 1240 + r * 170;
      G.rrect(ctx, x, y, 180, 150, 10, { fill: (r + c) % 2 ? (night ? '#454A80' : '#D8B27E') : (night ? '#3D4278' : '#CFA36A'), lw: 3, seed: 420 + r * 6 + c }); }
    for (let i = 0; i < 18; i++) { const x = (i * 157) % 1080 + Math.sin(t + i) * 30, y = 600 + ((i * 97 + t * 30) % 900);
      ctx.save(); ctx.globalAlpha = 0.25; ctx.fillStyle = night ? '#C8D0FF' : '#fff'; ctx.beginPath(); ctx.arc(x, y, 3 + (i % 3), 0, 7); ctx.fill(); ctx.restore(); }
  }
  // la cucaracha de arriba, mirando hacia arriba (rot gira). o: walk, zombi (ojos en espiral), antenas (0..1 largo), xray (larva adentro 0..1)
  function cuca(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    const step = o.walk ? Math.sin(t * 16) : 0;
    for (const side of [-1, 1]) for (let k = 0; k < 3; k++) { const ly = -40 + k * 80, sw = step * (k % 2 ? 1 : -1) * side * 18;
      G.limb(ctx, [[side * 60, ly], [side * 150, ly - 40 + sw], [side * 200, ly + 40 + sw]], { color: BDARK, lw: 14, ink: '#120600', outline: 3, seed: 500 + k + side * 5 }); }
    G.ellipse(ctx, 0, 40, 105, 170, { fill: BROWN, lw: 6, seed: 510 });
    G.line(ctx, [[0, -100], [0, 200]], { color: BDARK, lw: 6, seed: 511 });
    for (let k = 0; k < 4; k++) G.line(ctx, [[-90, -20 + k * 55], [90, -20 + k * 55]], { color: 'rgba(40,15,5,0.45)', lw: 4, seed: 512 + k });
    if (o.xray) { ctx.save(); ctx.globalAlpha = 0.85; G.ellipse(ctx, 0, 60, 80, 140, { fill: '#F8E6C8', lw: 4, seed: 517 }); ctx.restore();
      const L = lerp(30, 120, o.xray); G.ellipse(ctx, 0, 90 - L * 0.3, 34 + 10 * o.xray, L, { fill: '#FFFFFF', lw: 5, seed: 518 });
      for (let k = 0; k < 4; k++) G.line(ctx, [[-30, 90 - L * 0.3 - L * 0.6 + k * L * 0.4], [30, 90 - L * 0.3 - L * 0.6 + k * L * 0.4]], { color: '#C8B48A', lw: 3, seed: 519 + k });
      const ch = Math.sin(t * 14) * 6; G.ellipse(ctx, 0, 90 - L * 1.25 + ch, 18, 14, { fill: '#C89A4A', lw: 4, seed: 523 }); }
    G.ellipse(ctx, 0, -140, 85, 55, { fill: '#5A2A12', lw: 6, seed: 540 });
    G.ellipse(ctx, 0, -205, 55, 42, { fill: BDARK, lw: 5, seed: 541 });
    const an = o.antenas ?? 1, a1 = Math.sin(t * 5) * 0.25, a2 = Math.cos(t * 4.3) * 0.25;
    G.line(ctx, [[-20, -235], [-20 + (-70 + 40 * a1) * an, -235 - 95 * an], [-20 + (-150 + 60 * a1) * an, -235 - 235 * an]], { color: BDARK, lw: 7, seed: 542 });
    G.line(ctx, [[20, -235], [20 + (70 + 40 * a2) * an, -235 - 95 * an], [20 + (150 + 60 * a2) * an, -235 - 235 * an]], { color: BDARK, lw: 7, seed: 543 });
    for (const sx of [-24, 24]) {
      G.ellipse(ctx, sx, -215, 17, 17, { fill: '#fff', lw: 3, seed: 544 + sx });
      if (o.zombi) { ctx.save(); ctx.strokeStyle = '#7A2ACF'; ctx.lineWidth = 3; ctx.beginPath(); for (let k = 0; k < 40; k++) { const a = k * 0.45 + t * 6, r = k * 0.38; ctx.lineTo(sx + Math.cos(a) * r, -215 + Math.sin(a) * r); } ctx.stroke(); ctx.restore(); }
      else G.ellipse(ctx, sx + 3, -212, 8, 8, { fill: '#111', lw: 0, seed: 546 + sx });
    }
    if (o.zombi) G.line(ctx, [[-16, -184], [0, -180], [18, -184]], { lw: 4, seed: 552 });
    else { G.line(ctx, [[-44, -244], [-10, -232]], { lw: 6, seed: 548 }); G.line(ctx, [[44, -244], [10, -232]], { lw: 6, seed: 549 }); G.line(ctx, [[-16, -186], [0, -178], [18, -190]], { lw: 5, seed: 552 }); }
    ctx.restore();
  }
  // la avispa de costado, mirando a la derecha: tórax y abdomen verde metálico, patas rojas, alas que zumban, aguijón
  function avispa(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 9 + (o.seed || 0)) * 8); ctx.scale(o.flip ? -s : s, s); ctx.rotate(o.rot || 0);
    for (let k = 0; k < 3; k++) G.limb(ctx, [[-10 + k * 30, 30], [-30 + k * 35, 90], [-50 + k * 40, 130]], { color: '#C0302A', lw: 9, ink: '#3A0A08', outline: 2, seed: 600 + k });
    G.ellipse(ctx, -120, 20, 95, 50, { fill: EMER, lw: 7, seed: 610 }); // abdomen
    for (let k = 0; k < 3; k++) G.line(ctx, [[-170 + k * 40, -20], [-170 + k * 40, 60]], { color: EMER2, lw: 5, seed: 611 + k });
    G.poly(ctx, [[-210, 30], [-255, 42], [-210, 48]], { fill: '#111', lw: 3, seed: 615 }); // aguijón
    G.ellipse(ctx, -20, 0, 18, 12, { fill: EMER2, lw: 4, seed: 616 }); // cinturita
    G.ellipse(ctx, 40, -5, 60, 45, { fill: EMER, lw: 7, seed: 617 }); // tórax
    G.ellipse(ctx, 120, -25, 40, 38, { fill: EMER, lw: 7, seed: 618 }); // cabeza
    G.ellipse(ctx, 130, -32, 14, 16, { fill: '#fff', lw: 4, seed: 619 }); G.ellipse(ctx, 134, -30, 7, 8, { fill: '#111', lw: 0, seed: 620 });
    G.line(ctx, [[115, -55], [150, -60]], { lw: 6, seed: 621 }); // ceja de forra
    G.line(ctx, [[130, -58], [170, -120], [200, -130]], { color: '#111', lw: 5, seed: 622 });
    const wa = Math.sin(t * 60) * 0.5;
    ctx.save(); ctx.globalAlpha = 0.55; ctx.translate(30, -40); ctx.rotate(-0.4 + wa); G.ellipse(ctx, -60, -40, 90, 34, { fill: '#DDF6FF', lw: 4, seed: 623 }); ctx.restore();
    ctx.save(); ctx.globalAlpha = 0.85; G.ellipse(ctx, 25, -20, 18, 10, { fill: 'rgba(255,255,255,0.6)', lw: 0, seed: 624 }); ctx.restore(); // brillo
    ctx.restore();
  }
  // cucaracha paseada de la antena por la avispa (camina hacia la izquierda)
  function paseo(ctx, t, x, y, s) {
    cuca(ctx, x, y, s, t, { rot: -Math.PI / 2, walk: true, zombi: true });
    const ax = x - 470 * s, ay = y - 150 * s;
    G.line(ctx, [[x - 235 * s, y - 20 * s], [ax + 40, ay + 30]], { color: BDARK, lw: 6, seed: 630 });
    avispa(ctx, ax, ay, s * 0.9, t, { flip: true });
  }

  C.film([
    function hook(ctx, t, a) {
      kitchen(ctx, t);
      const x = lerp(900, 760, out(t, a, 1.2)) - Math.max(0, t - a - 1.2) * 60;
      paseo(ctx, t, x, 1060, 0.85);
      if (t > ev.perro) C.cartel(ctx, t, ev.perro, 'DE PASEO', 760, 640, { col: '#16C79A', size: 54 });
      return ['El bicho más hdp #9', 'Esta hija de p#ta *hace zombis*'];
    },
    function verde(ctx, t, a) {
      C.bg(ctx, '#E6FFF6', '#B8F0DC');
      C.glow(ctx, CX, 950, 420, '22,199,154', 0.35);
      avispa(ctx, CX + 60, 980, 1.9 * pop(t, a, 0.45), t, {});
      for (let i = 0; i < 5; i++) { const p = ((t * 0.8) + i / 5) % 1, an = i * 1.3; G.line(ctx, [[CX + Math.cos(an) * 360, 950 + Math.sin(an) * 300], [CX + Math.cos(an) * (360 + 40 * p), 950 + Math.sin(an) * (300 + 40 * p)]], { color: `rgba(255,255,255,${1 - p})`, lw: 6, seed: 640 + i }); }
      if (t > ev.esmeralda) C.pill(ctx, t, ev.esmeralda, 'avispa esmeralda', CX, 640, '#0A7D6A');
      if (t > ev.inspector) C.cartel(ctx, t, ev.inspector, 'INSPECTORA', CX, 1250, { col: '#E8324A', size: 56 });
      return ['Chiquita, verde', 'y *re forra*'];
    },
    function picotazos(ctx, t, a) {
      kitchen(ctx, t);
      const [sx, sy] = shake(t, ev.cerebro, 26);
      ctx.save(); ctx.translate(sx, sy);
      cuca(ctx, 470, 1010, 1.0, t, { zombi: t > ev.cerebro + 0.3 });
      // la avispa entra y pica dos veces: panza y cabeza
      const hit1 = ev.picotazos, hit2 = ev.cerebro;
      const tx = t < hit2 - 0.3 ? 700 : 690, ty = t < hit2 - 0.3 ? 1020 : 780;
      const jab = (t0) => (t > t0 - 0.15 && t < t0 + 0.2 ? Math.sin(((t - t0 + 0.15) / 0.35) * Math.PI) * 60 : 0);
      avispa(ctx, tx - jab(hit1) - jab(hit2), ty, 0.9, t, { flip: true, rot: -0.3 });
      if (t > hit2) { const p = out(t, hit2, 0.4); G.ellipse(ctx, 470, 800, 70 * p, 55 * p, { fill: '#F8A8C8', lw: 6, seed: 650 });
        for (let k = 0; k < 3; k++) G.line(ctx, [[440 + k * 30, 770], [430 + k * 30, 830]], { color: '#C0607E', lw: 4, seed: 651 + k });
        for (let k = 0; k < 6; k++) { const an = k * 1.05 + t * 4; G.line(ctx, [[470 + Math.cos(an) * 90, 800 + Math.sin(an) * 80], [470 + Math.cos(an) * 130, 800 + Math.sin(an) * 115]], { color: '#FFD22E', lw: 7, seed: 655 + k }); } }
      ctx.restore();
      if (t > ev.segundo) C.pill(ctx, t, ev.segundo, 'el 2º: al cerebro', CX, 620, '#E8324A');
      return ['Dos picotazos', 'uno *al cerebro*'];
    },
    function zombi(ctx, t, a) {
      kitchen(ctx, t, true);
      // la puerta de salida abierta y la cucaracha que ni la mira
      G.rrect(ctx, 760, 780, 220, 420, 12, { fill: '#FFE9A8', lw: 7, seed: 660 }); C.glow(ctx, 870, 990, 200, '255,230,150', 0.4);
      C.text(ctx, 'SALIDA', 870, 740, { size: 50, color: '#5CFF9A', stroke: INK, strokeW: 8 });
      cuca(ctx, 400, 1040, 0.95, t, { zombi: true, rot: Math.sin(t * 0.8) * 0.08 });
      if (t > ev.caminar) C.pill(ctx, t, ev.caminar, 'puede caminar', 400, 640, '#19B8B2');
      if (t > ev.ganas) C.globo(ctx, t, ev.ganas, 'NAH, PAJA', 400, 760, { size: 46 });
      return ['Viva, pero', '*sin ganas de nada*'];
    },
    function antenas(ctx, t, a) {
      kitchen(ctx, t);
      const cut = out(t, ev.corta, 0.3);
      if (t < ev.perrito - 0.3) {
        cuca(ctx, 420, 1060, 0.95, t, { zombi: true, antenas: 1 - 0.45 * cut });
        avispa(ctx, 760, 760, 0.85, t, { flip: true, rot: -0.2 });
        if (t > ev.corta && t < ev.corta + 0.5) for (let k = 0; k < 2; k++) G.line(ctx, [[420 + (k ? 160 : -160), 640], [420 + (k ? 200 : -200), 600]], { color: BDARK, lw: 7, seed: 670 + k });
        if (t > ev.sangre) { const p = ((t - ev.sangre) * 2) % 1; G.ellipse(ctx, 560, 740 + p * 20, 10, 14, { fill: '#9AE070', lw: 3, seed: 672 }); C.pill(ctx, t, ev.sangre, 'le toma la sangre', CX, 620, '#9AE070'); }
      } else {
        const x = 1000 - (t - ev.perrito + 0.3) * 220;
        paseo(ctx, t, x, 1060, 0.8);
        C.cartel(ctx, t, ev.perrito - 0.3, 'COMO UN PERRITO', CX, 640, { col: '#16C79A', size: 54 });
      }
      return ['Le corta las antenas', 'y *la saca a pasear*'];
    },
    function cueva(ctx, t, a) {
      // corte de tierra: la cueva con la cucaracha adentro, el huevo en la pata y las piedras tapando
      C.bg(ctx, '#BFE6FF', '#E8F6FF');
      G.poly(ctx, [[-60, 760], [1140, 760], [1140, 1500], [-60, 1500]], { fill: '#8B5A2B', lw: 6, seed: 680 });
      for (let i = 0; i < 20; i++) G.ellipse(ctx, (i * 113) % 1080, 820 + (i * 71) % 600, 10, 7, { fill: '#6E4520', lw: 0, seed: 681 + i });
      G.poly(ctx, [[380, 760], [470, 760], [520, 980], [800, 1000], [820, 1220], [420, 1230], [360, 1000]], { fill: '#3A2410', lw: 6, seed: 700 });
      cuca(ctx, 600, 1120, 0.5, t, { zombi: true, rot: -Math.PI / 2 });
      if (t > ev.huevo) { const k = pop(t, ev.huevo, 0.35); G.ellipse(ctx, 640, 1185, 22 * k, 12 * k, { fill: '#FFFFFF', lw: 4, seed: 701 }); C.pill(ctx, t, ev.huevo, 'el huevo, en la pata', 640, 1280, '#FFD22E'); }
      for (let i = 0; i < 5; i++) { const t0 = ev.piedras + i * 0.12, p = out(t, t0, 0.35); if (t > t0) G.ellipse(ctx, 400 + i * 20, lerp(560, 740 + (i % 2) * 20, p), 34, 26, { fill: '#9A9A9A', lw: 5, seed: 702 + i }); }
      avispa(ctx, 640, 640, 0.6, t, { flip: t > ev.piedras });
      return ['La entierra', '*viva*'];
    },
    function larva(ctx, t, a) {
      C.bg(ctx, '#1A0F0A', '#3A2410');
      C.glow(ctx, CX, 980, 420, '255,220,160', 0.25);
      // la cucaracha con rayos X: la larva crece adentro comiendo; ella tranquila
      cuca(ctx, CX, 1060, 1.1, t, { zombi: true, xray: out(t, ev.larva, 3.0) });
      for (let i = 0; i < 4; i++) { const p = ((t * 1.4) + i / 4) % 1; C.text(ctx, '*ÑAM*', CX + 220 + i * 10, 900 - p * 180, { size: 30, color: `rgba(255,210,46,${1 - p})`, libre: false }); }
      if (t > ev.queja) C.globo(ctx, t, ev.queja, 'TODO BIEN, CHE', 330, 700, { size: 44 });
      if (t > ev.adentro) C.pill(ctx, t, ev.adentro, 'se la come viva', 780, 620, '#E8324A');
      return ['La larva se la come', '*desde adentro*'];
    },
    function cierre(ctx, t, a) {
      // flashback: la cucaracha aguantando la bomba; después la avispita de 2 cm que la cagó
      if (t < ev.avispa - 0.2) {
        C.bg(ctx, '#FFB050', '#E8324A');
        const k = out(t, ev.bomba - 0.3, 0.8);
        G.ellipse(ctx, CX, 760, 220 * k, 150 * k, { fill: '#FFE070', lw: 7, seed: 710 });
        G.rrect(ctx, CX - 50, 840, 100, 260 * k, 16, { fill: '#FFD08A', lw: 7, seed: 711 });
        cuca(ctx, CX, 1170, 0.55, t, { rot: Math.sin(t * 3) * 0.1 });
        C.pill(ctx, t, ev.bomba, 'aguanta una bomba atómica', CX, 1290, '#0b1030');
      } else {
        kitchen(ctx, t);
        cuca(ctx, 430, 1110, 1.0, t, { zombi: true });
        avispa(ctx, 820, 1100, 0.45 * pop(t, ev.avispa - 0.2, 0.4), t, { flip: true });
        C.pill(ctx, t, ev.avispa, '2 cm', 820, 980, '#16C79A');
        BIG(ctx, t, ev.gil, 'GIL', CX, 680, '#E8324A', 150);
      }
      return ['La indestructible...', '*cagada por una avispa*'];
    },
  ], { titular: 'gsap' });
})();
