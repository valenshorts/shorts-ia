// La lamprea: ventosa redonda llena de dientes, chupa sangre, 300+ millones de años, sin huesos, el rey que murió por comerlas, pastel de la reina.
// Zona útil: y 560-1340. Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    fea: cue(0, 'fea'), hoy: cue(0, 'hoy'),
    mandibula: cue(1, 'mandíbula'), ventosa: cue(1, 'ventosa'), dientes: cue(1, 'dientes'), circulos: cue(1, 'círculos'),
    pega: cue(2, 'pega'), raspa: cue(2, 'raspa'), chupa: cue(2, 'chupa'), vampira: cue(2, 'vampira'),
    existe: cue(3, 'existe'), millones: cue(3, 'millones'), dinosaurios: cue(3, 'dinosaurios'),
    huesos: cue(4, 'huesos'), cartilago: cue(4, 'cartílago'), oreja: cue(4, 'oreja'),
    rey: cue(5, 'rey'), inglaterra: cue(5, 'inglaterra'), murio: cue(5, 'murió'), lampreas: cue(5, 'lampreas'),
    coronacion: cue(6, 'coronación'), reina: cue(6, 'reina'), pastel: cue(6, 'pastel'),
    fea2: cue(7, 'fea'), reyes: cue(7, 'reyes'), ex: cue(7, 'ex'), papafrita: cue(7, 'papafrita'),
  };
  const INK = '#0b1030', PIEL = '#6A7A6A', PIEL2 = '#4A5A4A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  function rio(ctx, t, top = '#4A8A8A', bot = '#1A3A3A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = 0.1; ctx.fillStyle = '#fff'; const x = 120 + i * 220 + Math.sin(t * 0.6 + i) * 30; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 50, 0); ctx.lineTo(x - 90, 1920); ctx.lineTo(x - 150, 1920); ctx.fill(); ctx.restore(); }
    G.poly(ctx, [[-60, 1280], [1140, 1260], [1140, 2100], [-60, 2100]], { fill: '#5A4A3A', lw: 6, seed: 10 });
    for (let i = 0; i < 8; i++) G.ellipse(ctx, 80 + i * 130, 1290 + (i % 2) * 12, 40, 18, { fill: '#7A6A5A', lw: 3, seed: 11 + i });
  }
  // lamprea ondulando, cuerpo de anguila mirando a la derecha; cabeza con disco
  function lamprea(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s); ctx.rotate(o.rot || 0);
    const pts = []; for (let k = 0; k <= 16; k++) { const u = k / 16; pts.push([-520 + u * 520, Math.sin(t * 4 - u * 5) * 30 * (1 - u * 0.6)]); }
    G.limb(ctx, pts, { color: PIEL, lw: 90, outline: 6, seed: 20 });
    // aleta dorsal
    G.line(ctx, pts.slice(3, 10).map(([px, py]) => [px, py - 48]), { color: PIEL2, lw: 10, seed: 21 });
    // agujeritos de branquias
    for (let k = 0; k < 7; k++) G.ellipse(ctx, -120 + k * 22, -6 + Math.sin(t * 4 - (0.77 + k * 0.04) * 5) * 8, 6, 6, { fill: '#2A3A2A', lw: 0, seed: 22 + k });
    // cabeza
    G.ellipse(ctx, 30, 0, 80, 60, { fill: PIEL, lw: 6, seed: 30 });
    G.ellipse(ctx, 10, -30, 12, 12, { fill: '#DDE8C0', lw: 3, seed: 31 }); G.ellipse(ctx, 12, -30, 5, 5, { fill: INK, lw: 0, seed: 32 });
    // disco boca (de costado)
    G.ellipse(ctx, 100, 4, 26, 58, { fill: '#C88A8A', lw: 5, seed: 33 });
    ctx.restore();
  }
  // la ventosa de frente: anillos de dientes que giran
  function ventosa(ctx, x, y, r, t, k = 1) {
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
    G.ellipse(ctx, 0, 0, r, r, { fill: '#C88A8A', lw: 7, seed: 40 });
    G.ellipse(ctx, 0, 0, r * 0.82, r * 0.82, { fill: '#8A3A4A', lw: 4, seed: 41 });
    for (let ring = 0; ring < 4; ring++) { const rr = r * (0.75 - ring * 0.17), n = 12 - ring * 2, sp = (ring % 2 ? -1 : 1) * t * 0.6;
      for (let i = 0; i < n; i++) { const an = sp + i * 2 * Math.PI / n, cx = Math.cos(an) * rr, cy = Math.sin(an) * rr, dx = -Math.cos(an) * 40, dy = -Math.sin(an) * 40;
        G.poly(ctx, [[cx - dy * 0.4, cy + dx * 0.4], [cx + dy * 0.4, cy - dx * 0.4], [cx + dx, cy + dy]], { fill: '#FFF6D8', lw: 2, seed: 42 + ring * 20 + i }); } }
    G.ellipse(ctx, 0, 0, r * 0.12, r * 0.12, { fill: '#3A0A14', lw: 3, seed: 99 });
    ctx.restore();
  }
  function pez(ctx, x, y, s, t, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.poly(ctx, [[-170, 0], [-240, -60 + Math.sin(t * 8) * 10], [-240, 60 - Math.sin(t * 8) * 10]], { fill: '#E8B040', lw: 5, seed: 50 });
    G.ellipse(ctx, 0, 0, 180, 90, { fill: '#F2C850', lw: 6, seed: 51 });
    G.ellipse(ctx, 110, -20, 20, 20, { fill: '#fff', lw: 4, seed: 52 });
    if (o.susto) G.ellipse(ctx, 110, -20, 6, 6, { fill: INK, lw: 0, seed: 53 }); else G.ellipse(ctx, 114, -20, 10, 10, { fill: INK, lw: 0, seed: 53 });
    G.ellipse(ctx, 160, 20, 10, 8 + (o.susto ? 10 : 0), { fill: '#8A2A2A', lw: 3, seed: 54 });
    ctx.restore();
  }
  function corona(ctx, x, y, s, t, seed = 60) {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 3) * 6); ctx.scale(s, s);
    G.poly(ctx, [[-80, 40], [-80, -30], [-40, 10], [0, -50], [40, 10], [80, -30], [80, 40]], { fill: '#FFD22E', lw: 6, seed });
    for (const cx of [-40, 0, 40]) G.ellipse(ctx, cx, 22, 10, 10, { fill: '#E8324A', lw: 3, seed: seed + cx });
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      rio(ctx, t);
      lamprea(ctx, 760, 1060, 1.4 * pop(t, a, 0.5), t);
      if (t > ev.fea) { ventosa(ctx, 820, 740, 150, t, pop(t, ev.fea, 0.4)); C.cartel(ctx, t, ev.fea, 'FEA', 300, 720, { col: '#5A8A3A', size: 80 }); }
      return ['La más fea de hoy', 'Esta hija de p#ta *es horrible*'];
    },
    function boca(ctx, t, a) {
      C.bg(ctx, '#3A1A2A', '#1A0A14');
      C.glow(ctx, CX, 980, 450, '200,120,140', 0.25);
      ventosa(ctx, CX, 990, 330, t, pop(t, a, 0.5));
      if (t > ev.mandibula) C.pill(ctx, t, ev.mandibula, 'sin mandíbula', CX, 600, '#C88A8A');
      if (t > ev.circulos) C.pill(ctx, t, ev.circulos, 'dientes en círculos', CX, 1290, '#FFF6D8');
      return ['Una ventosa', '*llena de dientes*'];
    },
    function chupa(ctx, t, a) {
      rio(ctx, t);
      const [sx, sy] = shake(t, ev.pega, 14);
      ctx.save(); ctx.translate(sx, sy);
      pez(ctx, 640, 900, 1.2, t, { susto: t > ev.pega });
      lamprea(ctx, 520, 1080, 0.75, t, { rot: -0.5 });
      if (t > ev.chupa) for (let k = 0; k < 5; k++) { const p = ((t - ev.chupa) * 1.1 + k / 5) % 1; G.ellipse(ctx, lerp(620, 380, p), lerp(990, 1240, p), 10, 13, { fill: '#E8324A', lw: 2, seed: 70 + k }); }
      ctx.restore();
      if (t > ev.raspa) C.pill(ctx, t, ev.raspa, 'le raspa la piel', 760, 650, '#C88A8A');
      if (t > ev.vampira) C.cartel(ctx, t, ev.vampira, 'VAMPIRA', 300, 690, { col: '#8A1A2A', size: 64 });
      return ['Se le pega a un pez', 'y *le chupa la sangre*'];
    },
    function vieja(ctx, t, a) {
      C.bg(ctx, '#FFE6B8', '#E8B070');
      // dinosaurio de fondo y la lamprea adelante con bastón
      ctx.save(); ctx.globalAlpha = 0.85; ctx.translate(760, 1050);
      G.ellipse(ctx, 0, 0, 200, 110, { fill: '#7AB050', lw: 6, seed: 80 });
      G.limb(ctx, [[150, -60], [220, -220], [300, -280]], { color: '#7AB050', lw: 60, outline: 6, seed: 81 });
      G.ellipse(ctx, 320, -290, 70, 44, { fill: '#7AB050', lw: 6, seed: 82 }); G.ellipse(ctx, 330, -300, 10, 10, { fill: INK, lw: 0, seed: 83 });
      G.limb(ctx, [[-180, 0], [-320, 40 + Math.sin(t * 2) * 20]], { color: '#7AB050', lw: 50, outline: 6, seed: 84 });
      for (const lx of [-90, 90]) G.limb(ctx, [[lx, 80], [lx, 200]], { color: '#7AB050', lw: 50, outline: 6, seed: 85 + lx });
      ctx.restore();
      lamprea(ctx, 520, 1240, 0.7, t);
      if (t > ev.millones) BIG(ctx, t, ev.millones, '+300 MILLONES', CX, 700, '#8A3A1A', 80);
      if (t > ev.dinosaurios) C.pill(ctx, t, ev.dinosaurios, 'más vieja que los dinosaurios', CX, 820, '#5A8A3A');
      return ['Existe hace', '*300 millones de años*'];
    },
    function huesos(ctx, t, a) {
      C.bg(ctx, '#1A2A4A', '#0A1428');
      // rayos X: la lamprea sin esqueleto (cartílago azulado)
      ctx.save(); ctx.globalAlpha = 0.9; lamprea(ctx, 700, 960, 1.1, t); ctx.restore();
      ctx.save(); ctx.globalAlpha = 0.6 + 0.2 * Math.sin(t * 6); G.line(ctx, [[150, 960 + Math.sin(t * 4 - 0.5) * 20], [430, 960 + Math.sin(t * 4 - 2) * 20], [700, 960]], { color: '#9AD8FF', lw: 10, seed: 90 }); ctx.restore();
      if (t > ev.huesos) C.cartel(ctx, t, ev.huesos, 'CERO HUESOS', 330, 720, { col: '#E8324A', size: 56 });
      if (t > ev.oreja) { const k = pop(t, ev.oreja, 0.4); ctx.save(); ctx.translate(820, 1220); ctx.scale(k, k); G.ellipse(ctx, 0, 0, 60, 90, { fill: '#F2C8A0', lw: 6, seed: 91 }); G.ellipse(ctx, 6, 0, 30, 56, { fill: '#E0A888', lw: 4, seed: 92 }); ctx.restore();
        C.pill(ctx, t, ev.oreja, 'como tu oreja', 600, 1290, '#9AD8FF'); }
      return ['No tiene huesos', '*todo cartílago*'];
    },
    function rey(ctx, t, a) {
      C.bg(ctx, '#5A2A4A', '#2A1028');
      // banquete: el rey con la panza llena y una pila de lampreas
      const [sx, sy] = shake(t, ev.murio, 16);
      ctx.save(); ctx.translate(sx, sy);
      G.rrect(ctx, 80, 1150, 920, 60, 14, { fill: '#8A5A30', lw: 6, seed: 100 });
      G.ellipse(ctx, 380, 980, 150, 170, { fill: '#C83A4A', lw: 6, seed: 101 });
      G.ellipse(ctx, 380, 760, 90, 90, { fill: '#F2C8A0', lw: 6, seed: 102 });
      corona(ctx, 380, 670, 0.9, t);
      const dead = t > ev.murio;
      for (const ex of [350, 410]) { if (dead) { G.line(ctx, [[ex - 14, 750], [ex + 14, 770]], { lw: 5, seed: 103 + ex }); G.line(ctx, [[ex + 14, 750], [ex - 14, 770]], { lw: 5, seed: 105 + ex }); } else G.ellipse(ctx, ex, 760, 9, 9, { fill: INK, lw: 0, seed: 103 + ex }); }
      G.ellipse(ctx, 380, 805, 24, dead ? 6 : 16, { fill: '#8A2A2A', lw: 4, seed: 107 });
      for (let k = 0; k < 4; k++) lamprea(ctx, 780, 1120 - k * 40, 0.32, t + k);
      ctx.restore();
      if (t > ev.inglaterra) C.pill(ctx, t, ev.inglaterra, 'rey de Inglaterra', 760, 650, '#FFD22E');
      if (t > ev.murio) C.cartel(ctx, t, ev.murio, 'SE MURIÓ', 760, 790, { col: '#0b1030', size: 56 });
      return ['Dicen que un rey', '*se murió de lampreas*'];
    },
    function reina(ctx, t, a) {
      C.bg(ctx, '#E8E0FF', '#C8B8F0');
      // el pastel con la corona arriba
      ctx.save(); ctx.translate(CX, 1060 + Math.sin(t * 2) * 6);
      G.rrect(ctx, -300, -60, 600, 220, 30, { fill: '#E8B060', lw: 7, seed: 110 });
      for (let k = 0; k < 6; k++) G.line(ctx, [[-260 + k * 100, -40], [-220 + k * 100, 130]], { color: '#B07A30', lw: 5, seed: 111 + k });
      G.rrect(ctx, -320, -80, 640, 50, 20, { fill: '#D89A40', lw: 6, seed: 118 });
      for (let k = 0; k < 3; k++) { const p = ((t * 0.7) + k / 3) % 1; ctx.save(); ctx.globalAlpha = 1 - p; G.line(ctx, [[-60 + k * 60, -100 - p * 120], [-50 + k * 60 + Math.sin(t * 3 + k) * 10, -160 - p * 120]], { color: '#fff', lw: 6, seed: 119 + k }); ctx.restore(); }
      ctx.restore();
      corona(ctx, CX, 900, 1.1 * (t > ev.reina ? pop(t, ev.reina, 0.4) : 0.01), t, 120);
      if (t > ev.coronacion) C.pill(ctx, t, ev.coronacion, 'coronación de Isabel', CX, 640, '#7A4AFF');
      if (t > ev.pastel) C.cartel(ctx, t, ev.pastel, 'PASTEL DE LAMPREA', CX, 1250, { col: '#8A5A30', size: 48 });
      return ['Para la reina', '*pastel de lamprea*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFD8E0', '#F8A8B8');
      lamprea(ctx, 700, 1060, 1.3, t);
      corona(ctx, 720, 880, 0.8, t, 130);
      if (t > ev.ex) { C.globo(ctx, t, ev.ex, 'HOLA, ¿CÓMO ESTÁS?', 420, 720, { size: 44 }); }
      BIG(ctx, t, ev.papafrita, 'COMO TU EX', CX, 1250, '#E8324A', 90);
      return ['Fea, chupasangre', '*y con éxito*'];
    },
  ], { titular: 'gsap' });
})();
