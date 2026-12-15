// El sapo de Surinam (Pipa pipa): las crías salen por la espalda. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    pare: cue(0, 'pare'), espalda: cue(0, 'espalda'), joda: cue(0, 'joda'),
    chato: cue(1, 'chato'), hoja: cue(1, 'hoja'), colectivo: cue(1, 'colectivo'),
    huevos: cue(2, 'huevos'), macho: cue(2, 'macho'), uno: cue(2, 'uno'), espalda2: cue(2, 'espalda'),
    piel: cue(3, 'piel'), enterrado: cue(3, 'enterrado'), agujerito: cue(3, 'agujerito'),
    crias: cue(4, 'crías'), meses: cue(4, 'meses'), vagas: cue(4, 'vagas'),
    reventar: cue(5, 'reventar'), sapitos: cue(5, 'sapitos'), decenas: cue(5, 'decenas'),
    lengua: cue(6, 'lengua'), chupando: cue(6, 'chupando'),
    granito: cue(7, 'granito'), asco: cue(7, 'asco'), tarde: cue(7, 'tarde'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  const SK = '#8A7A5A', SK2 = '#6A5A3A';
  function agua(ctx, t, top = '#6AA88A', bot = '#1A3A2A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 6; i++) { const x = 90 + i * 190; const pts = []; for (let k = 0; k <= 6; k++) pts.push([x + Math.sin(t * 1.2 + i + k * 0.7) * 18, 1500 - k * 140]);
      G.line(ctx, pts, { color: 'rgba(90,150,80,0.6)', lw: 14, seed: 10 + i }); }
    for (let i = 0; i < 10; i++) { const p = ((t * 0.1 + i * 0.19) % 1 + 1) % 1; G.ellipse(ctx, (i * 233) % 1080, 1450 - p * 1000, 8, 8, { fill: 'rgba(230,255,240,0.3)', lw: 3, seed: 20 + i }); }
  }
  // sapo visto de arriba, chato. holes: 0..1 (agujeros visibles), eggs: cuántos huevos, bebes: 0..1 (salen)
  function sapo(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 0.8) * 0.04);
    const kick = Math.sin(t * 3) * 0.3;
    G.limb(ctx, [[-150, 120], [-280, 220 + kick * 60], [-330, 330]], { color: SK, lw: 40, outline: 6, seed: 30 });
    G.limb(ctx, [[150, 120], [280, 220 - kick * 60], [330, 330]], { color: SK, lw: 40, outline: 6, seed: 31 });
    G.limb(ctx, [[-150, -90], [-260, -40], [-300, 20]], { color: SK, lw: 26, outline: 5, seed: 32 });
    G.limb(ctx, [[150, -90], [260, -40], [300, 20]], { color: SK, lw: 26, outline: 5, seed: 33 });
    for (const sg of [-1, 1]) for (let k = 0; k < 4; k++) G.ellipse(ctx, sg * 300 + (k - 1.5) * 18, 30 + Math.abs(k - 1.5) * 5, 8, 8, { fill: '#C8B890', lw: 3, seed: 34 + k + (sg + 1) * 4 });
    G.poly(ctx, [[0, -300], [120, -230], [190, -100], [200, 80], [150, 200], [0, 240], [-150, 200], [-200, 80], [-190, -100], [-120, -230]], { fill: SK, lw: 8, seed: 50 });
    G.ellipse(ctx, -60, -250, 12, 10, { fill: '#2A2A1A', lw: 0, seed: 51 }); G.ellipse(ctx, 60, -250, 12, 10, { fill: '#2A2A1A', lw: 0, seed: 52 });
    // panal de la espalda
    let n = 0;
    for (let r = 0; r < 5; r++) for (let c = 0; c < 5; c++) { const hx = -110 + c * 55 + (r % 2) * 27, hy = -120 + r * 60; if (Math.hypot(hx * 0.9, hy) > 170) continue; n++;
      if (o.eggs && n <= o.eggs) G.ellipse(ctx, hx, hy, 20, 20, { fill: '#F4E8B8', lw: 4, seed: 60 + n });
      if (o.holes) { G.ellipse(ctx, hx, hy, 20 * o.holes, 20 * o.holes, { fill: SK2, lw: 4, seed: 90 + n });
        G.ellipse(ctx, hx, hy, 12 * o.holes, 12 * o.holes, { fill: '#2A2418', lw: 0, seed: 120 + n }); }
      if (o.bebes) { const p = clamp(o.bebes * 1.6 - (n % 7) * 0.12); if (p > 0) { const by = hy - p * 40;
        G.ellipse(ctx, hx, by, 16 * p, 13 * p, { fill: '#9A8A6A', lw: 3, seed: 150 + n }); G.ellipse(ctx, hx - 5 * p, by - 5 * p, 3, 3, { fill: '#111', lw: 0, seed: 180 + n }); G.ellipse(ctx, hx + 5 * p, by - 5 * p, 3, 3, { fill: '#111', lw: 0, seed: 210 + n }); } } }
    ctx.restore();
  }
  function sapito(ctx, x, y, s, t, seed) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 3 + seed) * 0.4);
    G.ellipse(ctx, 0, 0, 40, 32, { fill: '#9A8A6A', lw: 4, seed });
    G.limb(ctx, [[-30, 20], [-60, 45]], { color: '#9A8A6A', lw: 10, outline: 3, seed: seed + 1 }); G.limb(ctx, [[30, 20], [60, 45]], { color: '#9A8A6A', lw: 10, outline: 3, seed: seed + 2 });
    G.ellipse(ctx, -12, -14, 5, 5, { fill: '#111', lw: 0, seed: seed + 3 }); G.ellipse(ctx, 12, -14, 5, 5, { fill: '#111', lw: 0, seed: seed + 4 });
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      agua(ctx, t);
      const [sx, sy] = shake(t, ev.espalda, 24);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.espalda - 0.1) G.rays(ctx, CX, 1000, { n: 16, r0: 300, r1: 1200, color: '#E8F0A0', lw: 10, alpha: 0.2, spin: t * 0.4 });
      sapo(ctx, CX, 1000, 1.25, t, { holes: 1, bebes: 0.35 + 0.15 * Math.sin(t * 2) });
      ctx.restore();
      BIG(ctx, t, ev.espalda, 'POR LA ESPALDA', CX, 660, '#FFD22E', 95);
      return ['Mirale la espalda', 'Esta f#rra *pare por acá*'];
    },
    function chato(ctx, t, a) {
      C.bg(ctx, '#C8D8E8', '#E8E0D0');
      G.poly(ctx, [[-60, 1150], [1140, 1150], [1140, 2000], [-60, 2000]], { fill: '#5A5A64', lw: 6, seed: 300 });
      for (let i = 0; i < 6; i++) G.rrect(ctx, 40 + i * 180, 1260, 100, 16, 4, { fill: '#F4F1EA', lw: 0, seed: 301 + i });
      const bx = lerp(1300, -500, clamp((t - ev.colectivo + 0.6) / 1.6));
      ctx.save(); ctx.translate(CX, 1150); ctx.scale(1, lerp(1, 0.25, out(t, ev.chato, 0.4))); sapo(ctx, 0, -60, 0.8 * pop(t, a, 0.4), t, {}); ctx.restore();
      if (t > ev.colectivo - 0.6) { ctx.save(); ctx.translate(bx, 980); G.rrect(ctx, 0, 0, 560, 200, 26, { fill: '#FFD22E', lw: 8, seed: 310 }); for (let i = 0; i < 4; i++) G.rrect(ctx, 30 + i * 130, 30, 100, 70, 8, { fill: '#9AD8F0', lw: 5, seed: 311 + i });
        G.ellipse(ctx, 110, 200, 46, 46, { fill: '#222', lw: 6, seed: 315 }); G.ellipse(ctx, 450, 200, 46, 46, { fill: '#222', lw: 6, seed: 316 }); ctx.restore(); }
      C.pill(ctx, t, ev.hoja, 'chato como una hoja', CX, 680, '#9A8A6A');
      return ['Chato como si', 'lo pisó un *colectivo*'];
    },
    function acomoda(ctx, t, a) {
      agua(ctx, t);
      const n = t < ev.uno ? 0 : Math.min(18, Math.floor((t - ev.uno) * 7));
      sapo(ctx, CX, 1080, 1.05 * pop(t, a, 0.4), t, { eggs: n });
      // macho arriba "acomodando"
      ctx.save(); ctx.translate(CX + Math.sin(t * 4) * 30, 760); ctx.scale(0.45, 0.45); ctx.rotate(Math.PI); sapo(ctx, 0, 0, 1, t, {}); ctx.restore();
      if (t > ev.uno) { const p = ((t - ev.uno) * 7) % 1; G.ellipse(ctx, CX + Math.sin(t * 4) * 30, lerp(830, 980, p), 18, 18, { fill: '#F4E8B8', lw: 4, seed: 320 }); }
      C.pill(ctx, t, ev.macho, 'el macho', 820, 700, '#5FB8FF');
      if (t > ev.uno) C.text(ctx, String(n), 200, 1000, { size: 110, color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      return ['Le pega los huevos', '*uno por uno*'];
    },
    function piel(ctx, t, a) {
      agua(ctx, t, '#5A8A7A', '#18302A');
      const cov = out(t, ev.piel, 1.2);
      ctx.save(); ctx.translate(CX, 1030); ctx.scale(2.1, 2.1); ctx.translate(-CX, -1030);
      sapo(ctx, CX, 1100, 1.0, t, { eggs: cov < 0.95 ? 30 : 0, holes: cov });
      ctx.restore();
      C.pill(ctx, t, ev.enterrado, 'enterrados en la piel', CX, 660, '#C8B890');
      BIG(ctx, t, ev.agujerito, 'AGUJERITOS', CX, 1270, '#FFD22E', 90);
      return ['La piel los tapa', 'en *agujeritos*'];
    },
    function meses(ctx, t, a) {
      agua(ctx, t);
      sapo(ctx, 400, 1080, 0.9 * pop(t, a, 0.4), t, { holes: 1 });
      // calendario que pasa hojas
      ctx.save(); ctx.translate(820, 860); G.rrect(ctx, -130, -150, 260, 300, 16, { fill: '#fff', lw: 7, seed: 330 }); G.rrect(ctx, -130, -150, 260, 70, 16, { fill: '#E8324A', lw: 7, seed: 331 });
      const mes = ['ENE', 'FEB', 'MAR', 'ABR'][Math.min(3, Math.floor(Math.max(0, t - ev.meses) * 2.5))];
      C.text(ctx, mes, 0, 40, { size: 80, color: '#222', shadow: false, libre: false }); ctx.restore();
      for (let i = 0; i < 3; i++) C.text(ctx, 'z', 400 + i * 40 - 60, 880 - i * 50 - ((t * 30) % 20), { size: 50 + i * 10, color: '#fff', shadow: false });
      C.pill(ctx, t, ev.vagas, 'ni salen, las vagas', 820, 1100, '#9A8A6A');
      return ['Crecen ahí adentro', 'durante *meses*'];
    },
    function salen(ctx, t, a) {
      agua(ctx, t, '#7AA88A', '#1A3A2A');
      const [sx, sy] = shake(t, ev.reventar, 26, 0.8);
      ctx.save(); ctx.translate(sx, sy);
      const b = out(t, ev.reventar, 1.6);
      sapo(ctx, CX, 1060, 1.15, t, { holes: 1, bebes: b });
      ctx.restore();
      if (t > ev.sapitos) for (let i = 0; i < 12; i++) { const t0 = ev.sapitos + i * 0.12; if (t < t0) continue; const p = clamp((t - t0) / 1.4);
        sapito(ctx, CX + Math.cos(i * 0.53) * (150 + p * 330), 1040 + Math.sin(i * 0.53) * (100 + p * 220) - Math.sin(p * Math.PI) * 80, 0.8, t, 400 + i * 6); }
      BIG(ctx, t, ev.decenas, 'DECENAS', CX, 660, '#FFD22E', 110);
      return ['La espalda revienta', 'y salen *sapitos*'];
    },
    function lengua(ctx, t, a) {
      agua(ctx, t);
      ctx.save(); ctx.translate(CX, 1000); ctx.rotate(-Math.PI / 2 * 0); sapo(ctx, 0, 60, 1.0 * pop(t, a, 0.4), t, {}); ctx.restore();
      // bichitos que son chupados de golpe a la boca
      for (let i = 0; i < 4; i++) { const p = t > ev.chupando ? clamp((t - ev.chupando - i * 0.15) / 0.25) : 0; if (p >= 1) continue;
        G.ellipse(ctx, lerp(300 + i * 160, CX, p), lerp(720, 760, p), 14, 10, { fill: '#E8803A', lw: 3, seed: 500 + i }); }
      if (t > ev.lengua) { const k = pop(t, ev.lengua, 0.3); G.line(ctx, [[CX - 160, 1260], [CX + 160, 1100]], { color: '#E8324A', lw: 16 * k, seed: 510 }); }
      C.pill(ctx, t, ev.lengua, 'sin lengua', CX, 1280, '#E8324A');
      BIG(ctx, t, ev.chupando, '¡SLURP!', 820, 680, '#FF8AB0', 90);
      return ['Ni lengua tiene:', 'come *chupando*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#F4E0C8', '#E8C8A8');
      const vs = t < ev.asco;
      if (vs) { C.person(ctx, 320, 1300, 0.9 * pop(t, a, 0.4), { eyes: 'normal', mouth: 'wavy', brows: 'worried', style: { shirt: '#19B8B2' } });
        if (t > ev.granito) { G.ellipse(ctx, 400, 1030, 16, 16, { fill: '#FF6A6A', lw: 4, seed: 600 }); C.pill(ctx, t, ev.granito, 'un granito', 420, 900, '#FF6A6A'); }
        sapo(ctx, 800, 1050, 0.5, t, { holes: 1, bebes: 0.4 }); }
      else { sapo(ctx, CX, 1050, 1.2, t, { holes: 1 }); }
      BIG(ctx, t, ev.tarde, 'YA ES TARDE', CX, 680, '#E8324A', 100);
      return ['Vos te quejás', 'de un *granito*'];
    },
  ]);
})();
