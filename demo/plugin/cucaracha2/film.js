// La cucaracha parte 2 (El bicho más hijo de puta #1). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
// Reusa la cucaracha y la cocina de demo/plugin/cucaracha/film.js.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    volvio: cue(0, 'volvió'), trucos: cue(0, 'trucos'),
    mes: cue(1, 'mes'), forra: cue(1, 'forra'), heladera: cue(1, 'heladera'),
    aplasta: cue(2, 'aplasta'), rendija: cue(2, 'rendija'), tres: cue(2, 'tres'), concha: cue(2, 'concha'),
    cincuenta: cue(3, 'cincuenta'), fueras: cue(3, 'fueras'), trescientos: cue(3, 'trescientos'), gordo: cue(3, 'gordo'),
    pegamento: cue(4, 'pegamento'), jabon: cue(4, 'jabón'), pelo: cue(4, 'pelo'), libros: cue(4, 'libros'), aspiradora: cue(4, 'aspiradora'),
    seis: cue(5, 'seis'), radiacion: cue(5, 'radiación'), puta: cue(5, 'puta'),
    polvo: cue(6, 'polvo'), crias: cue(6, 'crías'), turra: cue(6, 'turra'),
    pisas: cue(7, 'pisás'), caminando: cue(7, 'caminando'), sorprendido: cue(7, 'sorprendido'), cabeza: cue(7, 'cabeza'),
  };
  const BROWN = '#7A3E1E', BDARK = '#3A1A0A';
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 110) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const motas = (ctx, t, col = '#fff', n = 22, alpha = 0.22) => { for (let i = 0; i < n; i++) { const x = (i * 157) % 1080 + Math.sin(t + i) * 30, y = 560 + ((i * 97 + t * 40) % 900);
    ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, Math.max(0, 3 + (i % 3)), 0, 7); ctx.fill(); ctx.restore(); } };

  function kitchen(ctx, t, night = false) {
    C.bg(ctx, night ? '#141A3A' : '#F3E2C2', night ? '#2A2F5A' : '#E2C79A');
    for (let i = 0; i < 4; i++) G.rrect(ctx, 60 + i * 250, 520, 210, 300, 16, { fill: night ? '#2E3566' : '#FFF4DE', lw: 5, seed: 400 + i });
    G.poly(ctx, [[-60, 1200], [1140, 1200], [1140, 2000], [-60, 2000]], { fill: night ? '#3A3F70' : '#C9A26E', lw: 6, seed: 410 });
    for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) { const x = -40 + c * 200 + (r % 2) * 100, y = 1240 + r * 170;
      G.rrect(ctx, x, y, 180, 150, 10, { fill: (r + c) % 2 ? (night ? '#454A80' : '#D8B27E') : (night ? '#3D4278' : '#CFA36A'), lw: 3, seed: 420 + r * 6 + c }); }
    motas(ctx, t, night ? '#C8D0FF' : '#fff', 18, 0.25);
  }

  // cucaracha vista de arriba (la misma de la parte 1). o: { head, walk, mood, alpha, rot, sx (aplastada), cheeks, glow }
  function cuca(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s * (o.sx ?? 1), s); ctx.globalAlpha = o.alpha ?? 1;
    const step = o.walk === false ? 0 : Math.sin(t * (o.fast ? 40 : 16));
    for (const side of [-1, 1]) for (let k = 0; k < 3; k++) { const ly = -40 + k * 80, sw = step * (k % 2 ? 1 : -1) * side * 18;
      G.limb(ctx, [[side * 60, ly], [side * 150, ly - 40 + sw], [side * 200, ly + 40 + sw]], { color: BDARK, lw: 14, ink: '#120600', outline: 3, seed: 500 + k + side * 5 }); }
    if (o.glow) C.glow(ctx, 0, 0, 320, '140,255,90', 0.45);
    G.ellipse(ctx, 0, 40, 105, 170, { fill: BROWN, lw: 6, seed: 510 });
    G.line(ctx, [[0, -100], [0, 200]], { color: BDARK, lw: 6, seed: 511 });
    for (let k = 0; k < 4; k++) G.line(ctx, [[-90, -20 + k * 55], [90, -20 + k * 55]], { color: 'rgba(40,15,5,0.45)', lw: 4, seed: 512 + k });
    G.ellipse(ctx, -40, -40, 22, 60, { fill: 'rgba(255,220,180,0.35)', lw: 0, seed: 516 });
    G.ellipse(ctx, 0, -140, 85, 55, { fill: '#5A2A12', lw: 6, seed: 540 });
    if (o.head !== false) {
      G.ellipse(ctx, 0, -205, 55, 42, { fill: BDARK, lw: 5, seed: 541 });
      const a1 = Math.sin(t * 5) * 0.25, a2 = Math.cos(t * 4.3) * 0.25;
      G.line(ctx, [[-20, -235], [-90 + 40 * a1, -330], [-170 + 60 * a1, -470]], { color: BDARK, lw: 7, seed: 542 });
      G.line(ctx, [[20, -235], [90 + 40 * a2, -330], [170 + 60 * a2, -470]], { color: BDARK, lw: 7, seed: 543 });
      for (const ex of [-24, 24]) { G.ellipse(ctx, ex, -215, 17, 17, { fill: '#fff', lw: 3, seed: 544 + ex }); G.ellipse(ctx, ex + 3, -212, 8, 8, { fill: '#111', lw: 0, seed: 546 + ex }); }
      G.line(ctx, [[-44, -244], [-10, -232]], { lw: 6, seed: 548 }); G.line(ctx, [[44, -244], [10, -232]], { lw: 6, seed: 549 });
      if (o.cheeks) { G.ellipse(ctx, -50, -190, 26, 22, { fill: '#C0602E', lw: 3, seed: 550 }); G.ellipse(ctx, 50, -190, 26, 22, { fill: '#C0602E', lw: 3, seed: 551 }); }
      else G.line(ctx, [[-16, -186], [0, -178], [18, -190]], { lw: 5, seed: 552 });
    } else {
      G.ellipse(ctx, 0, -175, 40, 16, { fill: '#C9E86A', lw: 4, seed: 553 });
    }
    ctx.restore();
  }
  function trebol(ctx, x, y, r, rot) { // símbolo de radiación
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    G.ellipse(ctx, 0, 0, r, r, { fill: '#FFD22E', lw: 8, seed: 700 });
    ctx.fillStyle = '#111';
    for (let k = 0; k < 3; k++) { const a0 = k * 2.094 - 0.52; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, Math.max(0, r * 0.82), a0, a0 + 1.05); ctx.closePath(); ctx.fill(); }
    G.ellipse(ctx, 0, 0, r * 0.22, r * 0.22, { fill: '#FFD22E', lw: 0, seed: 701 });
    G.ellipse(ctx, 0, 0, r * 0.14, r * 0.14, { fill: '#111', lw: 0, seed: 702 });
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      kitchen(ctx, t);
      const [sx, sy] = shake(t, ev.volvio, 26);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.volvio - 0.05) G.rays(ctx, CX, 1060, { n: 18, r0: 360, r1: 1300, color: '#FF6A3A', lw: 10, alpha: 0.28, spin: t * 0.4 });
      const ent = out(t, a, 0.8);
      cuca(ctx, lerp(-200, CX, ent) + Math.sin(t * 1.4) * 30, 1150, 1.2, t, { walk: ent < 1 || Math.sin(t) > 0 });
      ctx.restore();
      BIG(ctx, t, ev.volvio, '¡VOLVIÓ!', CX, 610, '#FFD22E', 120);
      return ['El bicho más hdp #1', 'La hija de p#ta *volvió*'];
    },
    function hambre(ctx, t, a) {
      kitchen(ctx, t, true);
      G.rrect(ctx, 650, 560, 360, 660, 30, { fill: '#DDE6F2', lw: 6, seed: 660 }); G.line(ctx, [[650, 790], [1010, 790]], { lw: 6, seed: 661 });
      const open = t > ev.heladera - 0.1;
      if (open) { C.glow(ctx, 830, 900, 260, '255,250,200', 0.6); G.rrect(ctx, 680, 820, 300, 360, 16, { fill: '#FFF8D8', lw: 4, seed: 662 }); }
      cuca(ctx, 320 + Math.sin(t * 2) * 20, 1180, 0.85 * pop(t, a, 0.5), t, { walk: false, rot: Math.sin(t * 1.2) * 0.12 });
      const pc = pop(t, ev.mes - 0.2, 0.4);
      if (pc > 0) { ctx.save(); ctx.translate(320, 760); ctx.rotate(Math.sin(t * 2) * 0.05); ctx.scale(pc, pc);
        G.rrect(ctx, -130, -120, 260, 240, 24, { fill: '#fff', lw: 6, seed: 670 }); G.rrect(ctx, -130, -120, 260, 70, 24, { fill: '#E8324A', lw: 6, seed: 671 });
        const dd = Math.min(30, 1 + Math.floor((t - ev.mes + 0.2) * 20)); C.text(ctx, dd + '', 0, 60, { size: 120, color: '#0b1030', shadow: false }); C.text(ctx, 'DÍAS', 0, -70, { size: 40, color: '#fff', shadow: false }); ctx.restore(); }
      C.pill(ctx, t, ev.heladera, 'vos: 2 horas', 830, 700, '#FFD22E');
      return ['Aguanta sin comer', 'un *mes* entero'];
    },
    function aplasta(ctx, t, a) {
      C.bg(ctx, '#E9D6B4', '#C9A57A');
      motas(ctx, t, '#fff', 14, 0.2);
      const gap = 40;
      G.rrect(ctx, -40, 560, CX - gap / 2 + 40, 780, 10, { fill: '#B5835A', lw: 6, seed: 680 });
      G.rrect(ctx, CX + gap / 2, 560, 600, 780, 10, { fill: '#B5835A', lw: 6, seed: 681 });
      for (let k = 0; k < 6; k++) { G.line(ctx, [[0, 640 + k * 120], [CX - gap / 2 - 10, 640 + k * 120]], { color: 'rgba(90,50,20,0.35)', lw: 4, seed: 682 + k });
        G.line(ctx, [[CX + gap / 2 + 10, 700 + k * 120], [1080, 700 + k * 120]], { color: 'rgba(90,50,20,0.35)', lw: 4, seed: 690 + k }); }
      const sq = out(t, ev.aplasta, 0.6), go = out(t, ev.rendija, 1.4);
      const y = lerp(1250, 700, go);
      cuca(ctx, CX, y, 0.8, t, { sx: lerp(1, 0.16, sq), alpha: 1 - clamp((go - 0.85) / 0.15) });
      if (sq > 0.5) C.text(ctx, '¡SQUISH!', 280, 760, { size: 70 * pop(t, ev.aplasta + 0.2, 0.3), color: '#fff', stroke: '#0b1030', strokeW: 10 });
      if (t > ev.tres - 0.2) C.count(ctx, t, ev.tres - 0.2, 3, 830, 900, { suf: ' MM', size: 110 });
      return ['Se mete por', 'una rendija de *3 mm*'];
    },
    function corre(ctx, t, a) {
      C.bg(ctx, '#2A3A8A', '#0A1040');
      for (let i = 0; i < 26; i++) { const y = 580 + (i * 37) % 760, x = 1200 - ((t * 1400 + i * 211) % 1500);
        ctx.save(); ctx.globalAlpha = 0.45; G.line(ctx, [[x, y], [x + 160 + (i % 4) * 60, y]], { color: '#BFD8FF', lw: 6, seed: 710 + i }); ctx.restore(); }
      const p = ((t - a) * 0.9) % 1;
      const [sx, sy] = shake(t, ev.trescientos, 20);
      ctx.save(); ctx.translate(sx, sy);
      cuca(ctx, lerp(1250, -170, p), 1180, 0.75, t, { rot: -Math.PI / 2, fast: true });
      ctx.restore();
      C.pill(ctx, t, ev.cincuenta, '50 cuerpos por segundo', CX, 680, '#7FD4FF');
      if (t > ev.trescientos - 0.2) C.count(ctx, t, ev.trescientos - 0.2, 300, CX, 900, { suf: ' KM/H', size: 120 });
      return ['Si fueras vos, irías a', '*300 km/h*'];
    },
    function come(ctx, t, a) {
      kitchen(ctx, t);
      const cosas = [[ev.pegamento, 230, 'PEGAMENTO', '#E8E8F0'], [ev.jabon, 540, 'JABÓN', '#FF9AC4'], [ev.pelo, 850, 'PELO', '#5A3A1A']];
      for (const [t0, x, nom, col] of cosas) {
        const ap = pop(t, t0 - 0.3, 0.35), eat = out(t, t0 + 0.6, 0.6);
        if (ap <= 0 || eat >= 1) continue;
        ctx.save(); ctx.translate(x, 860 + Math.sin(t * 3 + x) * 10); ctx.scale(ap * (1 - eat), ap * (1 - eat));
        if (nom === 'PELO') for (let k = 0; k < 7; k++) G.line(ctx, [[-60 + k * 20, 60], [-50 + k * 20 + Math.sin(t * 3 + k) * 20, -60]], { color: col, lw: 8, seed: 720 + k });
        else G.rrect(ctx, -90, -60, 180, 120, 22, { fill: col, lw: 6, seed: 730 + x });
        ctx.restore();
        C.pill(ctx, t, t0 - 0.2, nom, x, 990, '#FFD22E');
      }
      if (t > ev.libros - 0.2) { const k = 1 - out(t, ev.libros + 0.7, 0.6); if (k > 0) { ctx.save(); ctx.translate(CX, 860); ctx.scale(k * pop(t, ev.libros - 0.2, 0.35), k * pop(t, ev.libros - 0.2, 0.35));
        for (let j = 0; j < 3; j++) G.rrect(ctx, -170, -60 - j * 50, 340, 46, 8, { fill: ['#3A7ACC', '#CC4A3A', '#4AAA5A'][j], lw: 5, seed: 740 + j }); ctx.restore(); } }
      cuca(ctx, CX + Math.sin(t * 2.4) * 260, 1220, 0.7 * pop(t, a, 0.5), t, { cheeks: true, rot: Math.cos(t * 2.4) * 0.5 });
      BIG(ctx, t, ev.aspiradora, 'ASPIRADORA CON PATAS', CX, 700, '#FFD22E', 70);
      return ['Come de todo:', 'hasta *pegamento*'];
    },
    function radiacion(ctx, t, a) {
      C.bg(ctx, '#0E2A12', '#03100A');
      motas(ctx, t, '#9CFF6A', 26, 0.3);
      const [sx, sy] = shake(t, ev.puta, 24, 0.6);
      ctx.save(); ctx.translate(sx, sy);
      trebol(ctx, 800, 780, 150 * pop(t, ev.radiacion - 0.4, 0.4), t * 0.8);
      cuca(ctx, 360, 1130 + Math.sin(t * 1.5) * 15, 0.95 * pop(t, a, 0.5), t, { glow: true, walk: false, rot: Math.sin(t) * 0.1 });
      ctx.restore();
      if (t > ev.seis - 0.2) C.text(ctx, '6 VECES', 800, 1070, { size: 100 * pop(t, ev.seis - 0.2, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      C.pill(ctx, t, ev.radiacion + 0.3, 'la que te mata a vos', 800, 1180, '#9CFF6A');
      return ['Aguanta la radiación', '*6 veces* más que vos'];
    },
    function crias(ctx, t, a) {
      kitchen(ctx, t, true);
      cuca(ctx, CX, 1110, 0.8 * pop(t, a, 0.5), t, { walk: false, cheeks: t > ev.polvo });
      const n = t < ev.crias ? 0 : Math.min(16, Math.floor((t - ev.crias) * 9));
      for (let i = 0; i < n; i++) { const ang = i * 0.785 + (i > 7 ? 0.39 : 0), r = i > 7 ? 400 : 290;
        cuca(ctx, CX + Math.cos(ang + t * 0.4) * r, 1110 + Math.sin(ang + t * 0.4) * r * 0.45, 0.22 * pop(t, ev.crias + i / 9, 0.3), t + i, { rot: ang + t * 0.4 + 1.57 }); }
      if (t > ev.polvo && t < ev.turra - 0.1) C.pill(ctx, t, ev.polvo, 'un solo polvo', CX, 600, '#FF5FA8');
      BIG(ctx, t, ev.turra, '¡NO PARA!', CX, 600, '#FF5FA8', 100);
      return ['Con un solo polvo,', 'crías *toda la vida*'];
    },
    function cierre(ctx, t, a) {
      kitchen(ctx, t);
      const st = out(t, ev.pisas - 0.4, 0.35), up = out(t, ev.caminando - 0.4, 0.4);
      const shoeY = lerp(300, 980, st) - lerp(0, 700, up);
      const cut = t > ev.caminando - 0.3;
      const cx = cut ? CX + out(t, ev.caminando - 0.3, 2.5) * 360 : CX;
      cuca(ctx, cx, 1150, 0.9 * pop(t, a, 0.4), t, { head: !cut, walk: cut, sx: st > 0.9 && !cut ? 1.2 : 1 });
      const [sx, sy] = shake(t, ev.pisas - 0.05, 30);
      ctx.save(); ctx.translate(CX - 40 + sx, shoeY + sy);
      G.rrect(ctx, -220, -110, 440, 160, 60, { fill: '#2A2A3A', lw: 7, seed: 760 }); G.rrect(ctx, -120, -330, 220, 240, 40, { fill: '#3A3A5A', lw: 7, seed: 761 });
      G.rrect(ctx, -230, 30, 460, 40, 16, { fill: '#111', lw: 5, seed: 762 }); ctx.restore();
      BIG(ctx, t, ev.cabeza - 0.4, '¡SIN CABEZA!', CX, 760, '#FFD22E', 110);
      return ['La pisás y se va:', 'es la hija de p#ta *sin cabeza*'];
    },
  ]);
})();
