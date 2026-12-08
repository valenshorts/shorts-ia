// La tortuga caimán (pedido de pendulòó). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    tortuga: cue(0, 'tortuga'), chanta: cue(0, 'chanta'), lengua: cue(0, 'lengua'),
    rosado: cue(1, 'rosado'), gusano: cue(1, 'gusano'), boca: cue(1, 'boca'), pescado: cue(1, 'pescado'), clac: cue(1, 'clac'),
    vaga: cue(2, 'vaga'), algas: cue(2, 'algas'), huerta: cue(2, 'huerta'),
    ochenta: cue(3, 'ochenta'), kilos: cue(3, 'kilos'), cincuenta: cue(3, 'cincuenta'), agua: cue(3, 'agua'),
    dedo: cue(4, 'dedo'), arranca: cue(4, 'arranca'), ocurra: cue(4, 'ocurra'),
    sexo: cue(5, 'sexo'), temperatura: cue(5, 'temperatura'), nido: cue(5, 'nido'), clima: cue(5, 'clima'),
    pinches: cue(6, 'pinches'), dinosaurio: cue(6, 'dinosaurio'), vago: cue(6, 'vago'), trucho: cue(6, 'trucho'),
    pidio: cue(7, 'pidió'), regalos: cue(7, 'regalos'), gratis: cue(7, 'gratis'), rata: cue(7, 'rata'),
  };
  const SH = '#5A5A34', SHD = '#3A3A20', SK = '#7A7448';
  // tortuga caimán de costado mirando a la derecha. o.boca = apertura 0-1, o.algas = 0-1, o.ojos = 'sleep'
  function tortuga(ctx, x, y, s, t, seed, o = {}) {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 1.4 + seed) * 6); ctx.scale(s, s);
    const paw = Math.sin(t * 2.2 + seed) * 10;
    // patas y cola
    G.limb(ctx, [[-170, 40], [-260, 90]], { color: SK, lw: 40, outline: SHD });
    for (const lx of [-120, 120]) G.limb(ctx, [[lx, 50], [lx + 20 + paw * (lx > 0 ? 1 : -1), 140]], { color: SK, lw: 54, outline: SHD });
    // caparazón con tres filas de pinches
    G.ellipse(ctx, 0, 0, 230, 120, { fill: SH, lw: 7, seed });
    G.poly(ctx, [[-230, 10], [230, 10], [200, 60], [-200, 60]], { fill: SHD, lw: 6, seed: seed + 1 });
    for (let r = 0; r < 3; r++) for (let k = 0; k < 6; k++) { const px = -170 + k * 68 + r * 10, py = -40 - (r === 1 ? 70 : 20) + Math.abs(px) * (r === 1 ? 0.15 : 0.05);
      const hi = o.pinches || 0, sz = 26 + 10 * hi * Math.max(0, Math.sin(t * 6 + k));
      G.poly(ctx, [[px - 18, py + 10], [px, py - sz], [px + 18, py + 10]], { fill: hi > 0 ? '#C9B84A' : '#6E6C40', lw: 4, seed: seed + 10 + r * 6 + k }); }
    // algas
    const al = o.algas || 0;
    if (al > 0) for (let i = 0; i < 9; i++) { const ax = -180 + i * 45, ay = -70 - Math.cos(ax / 230 * 1.5) * 50, L = (60 + (i % 3) * 30) * al;
      G.line(ctx, [[ax, ay], [ax + Math.sin(t * 2 + i) * 18, ay - L * 0.5], [ax + Math.sin(t * 2.4 + i) * 30, ay - L]], { color: i % 2 ? '#3AA05A' : '#5AC07A', lw: 12, seed: seed + 40 + i }); }
    // cabeza enorme con pico de gancho
    const b = clamp(o.boca || 0);
    ctx.save(); ctx.translate(230, -10); ctx.rotate(Math.sin(t * 1.2 + seed) * 0.04);
    G.limb(ctx, [[-40, 10], [30, 0]], { color: SK, lw: 90, outline: SHD });
    // mandíbula de abajo
    ctx.save(); ctx.translate(30, 20); ctx.rotate(0.65 * b);
    G.poly(ctx, [[0, -10], [150, -6], [160, 10], [10, 40]], { fill: SK, lw: 6, seed: seed + 60 });
    if (b > 0.15) { G.poly(ctx, [[10, -6], [140, -4], [10, 20]], { fill: '#C46A6A', lw: 3, seed: seed + 61 });
      if (o.lure !== false) { const w = Math.sin(t * 9) * 10; G.line(ctx, [[70, -8], [84, -24 + w], [100, -12 - w], [114, -26 + w]], { color: '#FF7AA8', lw: 12, seed: seed + 62 }); } }
    ctx.restore();
    // mandíbula de arriba con gancho
    ctx.save(); ctx.translate(30, 10); ctx.rotate(-0.25 * b);
    G.poly(ctx, [[-60, -70], [110, -50], [175, -10], [160, 30], [130, 0], [0, 0], [-60, -10]], { fill: SK, lw: 6, seed: seed + 63 });
    if (o.ojos === 'sleep') G.line(ctx, [[20, -42], [50, -38]], { lw: 6, seed: seed + 64 });
    else { G.ellipse(ctx, 36, -40, 16, 14, { fill: '#E8D23A', lw: 4, seed: seed + 64 }); G.ellipse(ctx, 40, -40, 5, 10, { fill: '#111', lw: 0, seed: seed + 65 }); }
    ctx.restore();
    ctx.restore();
    ctx.restore();
  }
  function pez(ctx, x, y, s, t, seed, flip = false, col = '#F2A03A') {
    ctx.save(); ctx.translate(x, y); ctx.scale(flip ? -s : s, s); ctx.rotate(Math.sin(t * 6 + seed) * 0.08);
    G.poly(ctx, [[-70, 0], [-110, -34 + Math.sin(t * 12 + seed) * 8], [-110, 34 + Math.sin(t * 12 + seed) * 8]], { fill: col, lw: 4, seed: seed + 1 });
    G.ellipse(ctx, 0, 0, 80, 40, { fill: col, lw: 5, seed });
    G.ellipse(ctx, 44, -8, 10, 10, { fill: '#fff', lw: 3, seed: seed + 2 }); G.ellipse(ctx, 47, -8, 4, 4, { fill: '#111', lw: 0, seed: seed + 3 });
    ctx.restore();
  }
  function rio(ctx, t) {
    C.bg(ctx, '#1A5A5A', '#06201E');
    for (let i = 0; i < 6; i++) { ctx.save(); ctx.globalAlpha = 0.07; ctx.translate(200 + i * 160 + Math.sin(t * 0.7 + i) * 40, 0); ctx.rotate(0.25);
      ctx.fillStyle = '#BFFFF0'; ctx.fillRect(-30, -200, 60, 2400); ctx.restore(); }
    for (let i = 0; i < 14; i++) { const p = (t * 0.22 + i * 0.071) % 1; G.ellipse(ctx, (i * 151) % 1080 + Math.sin(t * 2 + i) * 20, 1350 - p * 800, 8 + (i % 3) * 4, 8 + (i % 3) * 4, { fill: 'rgba(200,255,240,0.25)', lw: 2, seed: 900 + i }); }
    G.poly(ctx, [[-100, 1290], [1180, 1270], [1180, 2000], [-100, 2000]], { fill: '#3A3020', lw: 6, seed: 950 });
    for (let i = 0; i < 7; i++) G.line(ctx, [[60 + i * 160, 1290], [60 + i * 160 + Math.sin(t * 1.8 + i) * 30, 1190], [70 + i * 160 + Math.sin(t * 2 + i) * 40, 1100]], { color: '#2E7A4A', lw: 14, seed: 960 + i });
  }
  function dino(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const col = '#4FAF5A', dk = '#1F5A28', bob = Math.sin(t * 2) * 8;
    G.limb(ctx, [[-150, 0], [-330, 40], [-460, -20]], { color: col, lw: 60, ink: dk, outline: 5, seed: 600 });
    for (const lx of [-80, 60]) G.limb(ctx, [[lx, 60], [lx, 230]], { color: col, lw: 56, ink: dk, outline: 5, seed: 601 + lx });
    G.ellipse(ctx, 0, 0, 200, 130, { fill: col, lw: 6, seed: 603 });
    G.limb(ctx, [[130, -50], [210, -220 + bob], [230, -380 + bob]], { color: col, lw: 64, ink: dk, outline: 5, seed: 604 });
    G.ellipse(ctx, 280, -400 + bob, 100, 62, { fill: col, lw: 6, seed: 605 });
    G.ellipse(ctx, 300, -425 + bob, 16, 16, { fill: '#fff', lw: 3, seed: 608 }); G.ellipse(ctx, 304, -422 + bob, 7, 7, { fill: '#111', lw: 0, seed: 609 });
    for (let k = 0; k < 5; k++) G.poly(ctx, [[-120 + k * 60, -120], [-95 + k * 60, -175], [-70 + k * 60, -120]], { fill: '#F2C230', lw: 4, seed: 610 + k });
    ctx.restore();
  }
  function regalo(ctx, x, y, s, t, seed, col) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 3 + seed) * 0.1); ctx.scale(s, s);
    G.rrect(ctx, -60, -50, 120, 100, 10, { fill: col, lw: 6, seed });
    G.rrect(ctx, -70, -70, 140, 30, 8, { fill: col, lw: 6, seed: seed + 1 });
    G.line(ctx, [[0, -70], [0, 50]], { color: '#FFD22E', lw: 16, seed: seed + 2 });
    G.ellipse(ctx, -22, -82, 22, 14, { fill: '#FFD22E', lw: 4, seed: seed + 3 }); G.ellipse(ctx, 22, -82, 22, 14, { fill: '#FFD22E', lw: 4, seed: seed + 4 });
    ctx.restore();
  }
  function rata(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 4) * 0.05);
    G.line(ctx, [[-60, 20], [-130, 30 + Math.sin(t * 5) * 14], [-170, 0]], { color: '#E89AA0', lw: 8, seed: 700 });
    G.ellipse(ctx, 0, 0, 70, 44, { fill: '#9AA0AA', lw: 5, seed: 701 });
    G.ellipse(ctx, 60, -20, 40, 32, { fill: '#9AA0AA', lw: 5, seed: 702 });
    G.ellipse(ctx, 50, -54, 18, 18, { fill: '#E8B0B8', lw: 4, seed: 703 });
    G.ellipse(ctx, 74, -24, 5, 6, { fill: '#111', lw: 0, seed: 704 }); G.ellipse(ctx, 100, -14, 7, 6, { fill: '#E87A90', lw: 0, seed: 705 });
    // celular
    G.rrect(ctx, 90, -10, 34, 56, 6, { fill: '#222', lw: 3, seed: 706 }); G.rrect(ctx, 94, -6, 26, 46, 4, { fill: '#7AC8F0', lw: 0, seed: 707 });
    ctx.restore();
  }
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.09 * e; sh += 14 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  const rays = (ctx, t, color, alpha = 0.12, cy = 960) => G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 });
  const confeti = (ctx, t, t0) => { if (t < t0) return; for (let i = 0; i < 40; i++) { const d = t - t0, x = (i * 97) % 1080 + Math.sin(t * 2 + i) * 30, y = 520 + ((d * (220 + (i % 5) * 60) + i * 37) % 900);
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 4 + i); ctx.fillStyle = ['#FFD22E', '#FF5FA8', '#19B8B2', '#ff5a3a'][i % 4]; ctx.fillRect(-10, -5, 20, 10); ctx.restore(); } };
  // boca que se abre y se cierra de golpe en "t0"
  const mordida = (t, t0) => t < t0 ? 1 : clamp((t - t0 - 0.9) / 0.6);
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.chanta, ev.lengua]);
      rio(ctx, t);
      C.glow(ctx, CX, 960, 520, '120,255,200', 0.12);
      const k = pop(t, ev.tortuga - 0.3, 0.5);
      tortuga(ctx, CX - 120, 1000, 1.25 * k, t, 10, { boca: out(t, ev.lengua - 0.3, 0.5) });
      for (let i = 0; i < 3; i++) { const a = t * 0.8 + i * 2.1; pez(ctx, CX + Math.cos(a) * 380, 700 + Math.sin(a * 1.3) * 80 + i * 40, 0.6, t, 30 + i * 5, Math.sin(a) > 0, ['#F2A03A', '#E8D23A', '#7AC8F0'][i]); }
      C.pill(ctx, t, ev.chanta, 'la más chanta del río', CX, 620, '#FFD22E');
      C.pill(ctx, t, ev.lengua, 'pesca con la lengua', CX, 1250, '#FF7AA8');
      return ['La tortuga caimán', 'pesca con la *lengua*'];
    },
    function dato1(ctx, t) {
      punch(ctx, t, [ev.gusano, ev.clac]);
      rio(ctx, t);
      const bo = t < ev.boca - 0.2 ? out(t, ev.rosado - 0.4, 0.5) * 0.7 : mordida(t, ev.clac);
      tortuga(ctx, 240, 1020, 1.5, t, 40, { boca: bo });
      // pescado boludo que se acerca y desaparece en el clac
      const pa = out(t, ev.pescado - 0.3, 1.0);
      if (t < ev.clac + 0.05) pez(ctx, lerp(1250, 720, pa), 960 + Math.sin(t * 3) * 20, 0.8, t, 50, true);
      if (t > ev.clac && t < ev.clac + 0.9) { const d = (t - ev.clac) / 0.9; C.text(ctx, '¡CLAC!', 760, 760 - 60 * d, { size: 120 * (1 + 0.2 * (1 - d)), color: '#FFD22E', stroke: '#0b1030', strokeW: 12, alpha: 1 - d * 0.6 });
        for (let i = 0; i < 8; i++) G.ellipse(ctx, 700 + Math.cos(i) * 120 * d, 960 - d * 260 + Math.sin(i * 2) * 60, 12, 12, { fill: 'rgba(220,255,240,0.6)', lw: 2, seed: 60 + i }); }
      if (t > ev.clac + 0.8) G.ellipse(ctx, 560, 900, 14, 10, { fill: '#F2A03A', lw: 3, seed: 70 });
      C.pill(ctx, t, ev.gusano, 'gusano trucho', 760, 640, '#FF7AA8');
      return ['Un gusano trucho', 'en la *lengua*'];
    },
    function dato2(ctx, t) {
      punch(ctx, t, [ev.algas, ev.huerta]);
      rio(ctx, t);
      tortuga(ctx, CX - 60, 1060, 1.3, t, 80, { boca: 0.1 + 0.05 * Math.sin(t * 2), algas: out(t, ev.algas - 0.3, 1.2), ojos: 'sleep', lure: false });
      for (let i = 0; i < 3; i++) { const p = (t * 0.5 + i / 3) % 1; C.text(ctx, 'z', 820 + p * 80, 820 - p * 200, { size: 50 + 30 * p, color: '#fff', alpha: 1 - p }); }
      // huerta: zanahorias y lechugas que brotan
      for (let i = 0; i < 5; i++) { const k = pop(t, ev.huerta + i * 0.12, 0.35); if (k <= 0) continue;
        ctx.save(); ctx.translate(320 + i * 90, 840 - (i % 2) * 30 + Math.sin(t * 3 + i) * 5); ctx.scale(k, k);
        if (i % 2) { G.poly(ctx, [[-18, 0], [18, 0], [0, 70]], { fill: '#F28A2A', lw: 4, seed: 90 + i }); G.line(ctx, [[0, 0], [-10, -40]], { color: '#3AA05A', lw: 8, seed: 95 + i }); G.line(ctx, [[0, 0], [12, -36]], { color: '#3AA05A', lw: 8, seed: 98 + i }); }
        else G.ellipse(ctx, 0, 0, 40, 30, { fill: '#7ACA5A', lw: 4, seed: 90 + i });
        ctx.restore(); }
      C.pill(ctx, t, ev.vaga, 'ni se mueve', 300, 640, '#19B8B2');
      C.pill(ctx, t, ev.huerta, 'una huerta en la espalda', CX, 1250, '#5AC07A');
      return ['Tan vaga que', 'le crecen *algas*'];
    },
    function dato3(ctx, t) {
      punch(ctx, t, [ev.kilos, ev.agua]);
      rio(ctx, t);
      const sk = out(t, ev.cincuenta - 0.3, 0.6);
      // balanza y 80 kg
      ctx.save(); ctx.globalAlpha = 1 - sk * 0.85;
      G.rrect(ctx, 200, 1140, 680, 50, 12, { fill: '#C9CED8', lw: 6, seed: 110 });
      G.rrect(ctx, 460, 1190, 160, 90, 10, { fill: '#8A9098', lw: 6, seed: 111 });
      ctx.restore();
      tortuga(ctx, CX - 80, 1040 - 200 * sk, 1.0 + 0.04 * Math.sin(t * 2), t, 120, { boca: 0.15 });
      C.count(ctx, t, ev.ochenta - 0.3, 80, 300, 720, { size: 170, dur: 0.9, pre: '+', suf: ' kg' });
      // cronómetro de 50 minutos con burbujitas
      if (sk > 0) { ctx.save(); ctx.translate(760, 1050); ctx.scale(sk, sk);
        G.ellipse(ctx, 0, 0, 130, 130, { fill: '#F4F7FB', lw: 8, seed: 130 }); G.rrect(ctx, -24, -170, 48, 40, 8, { fill: '#C9CED8', lw: 5, seed: 131 });
        const a = t * 2.5; G.line(ctx, [[0, 0], [Math.sin(a) * 100, -Math.cos(a) * 100]], { color: '#D8303A', lw: 9, seed: 132 });
        C.text(ctx, '50', 0, 60, { size: 60, color: '#0b1030', shadow: false }); ctx.restore();
        C.pill(ctx, t, ev.cincuenta, 'casi 50 min sin respirar', 760, 1260, '#19B8B2'); }
      return ['Pesa más de 80 kilos', 'y aguanta sin *respirar*'];
    },
    function dato4(ctx, t) {
      punch(ctx, t, [ev.arranca, ev.arranca + 0.3]);
      C.bg(ctx, '#3A1A1A', '#14080A');
      rays(ctx, t, '#ff5a3a', 0.06 + 0.1 * fade(t, ev.arranca));
      const bo = t < ev.arranca ? out(t, ev.dedo - 0.4, 0.4) : clamp((t - ev.arranca - 1.2) / 0.5) * 0.5;
      tortuga(ctx, 300, 1060, 1.35, t, 150, { boca: bo, lure: false });
      // mano que mete el dedo
      const mk = out(t, ev.dedo - 0.3, 0.7), back = out(t, ev.arranca, 0.4);
      const hx = lerp(1250, 820, mk) + 260 * back, hy = 940 + Math.sin(t * 3) * 8;
      const fl = t > ev.arranca ? 40 : 120;
      G.limb(ctx, [[hx + 300, hy + 40], [hx + 40, hy]], { color: '#E9B48A', lw: 90, outline: '#7a4a30' });
      G.limb(ctx, [[hx, hy], [hx - fl, hy - 4]], { color: '#E9B48A', lw: 34, outline: '#7a4a30' });
      if (t > ev.arranca) { G.ellipse(ctx, hx - fl, hy - 4, 16, 18, { fill: '#D8303A', lw: 3, seed: 160 });
        for (let i = 0; i < 6; i++) { const d = t - ev.arranca; if (d < 0.8) G.star(ctx, hx - 60 + Math.cos(i) * 120 * d, hy + Math.sin(i * 1.7) * 120 * d, 24 * (1 - d), { fill: '#FFD22E', rot: t + i }); } }
      if (t > ev.ocurra - 0.1) { const k = pop(t, ev.ocurra - 0.1, 0.35); ctx.save(); ctx.translate(CX, 680); ctx.rotate(-0.08 + Math.sin(t * 4) * 0.03); ctx.scale(k, k);
        G.rrect(ctx, -230, -60, 460, 120, 20, { fill: '#D8303A', lw: 7, seed: 170 }); C.text(ctx, 'NI SE TE OCURRA', 0, 20, { size: 52, color: '#fff', shadow: false }); ctx.restore(); }
      C.pill(ctx, t, ev.arranca, 'te arranca el dedo', CX, 1250, '#ff5a3a');
      return ['Le metés el dedo', 'y te lo *arranca*'];
    },
    function dato5(ctx, t) {
      punch(ctx, t, [ev.temperatura, ev.clima]);
      const hot = 0.5 + 0.5 * Math.sin((t - ev.temperatura) * 2.2);
      const on = fade(t, ev.temperatura - 0.2, 0.5);
      C.bg(ctx, on ? `rgb(${lerp(40, 120, hot * on) | 0},${lerp(70, 60, hot * on) | 0},${lerp(110, 40, hot * on) | 0})` : '#284A6A', '#0A1420');
      // arena y nido con huevos
      G.poly(ctx, [[-100, 1150], [1180, 1120], [1180, 2000], [-100, 2000]], { fill: '#D8B878', lw: 6, seed: 190 });
      const nk = pop(t, ev.nido - 0.3, 0.4);
      for (let i = 0; i < 7; i++) { const k = pop(t, ev.sexo - 0.2 + i * 0.08, 0.35); if (k <= 0) continue;
        const ex = 330 + (i % 4) * 80 + (i > 3 ? 40 : 0), ey = 1110 - (i > 3 ? 60 : 0) + Math.sin(t * 4 + i) * 4;
        G.ellipse(ctx, ex, ey, 34 * k, 40 * k, { fill: '#F4EDE0', lw: 5, seed: 200 + i });
        if (on > 0) C.text(ctx, hot > 0.5 ? 'H' : 'M', ex, ey + 14, { size: 34 * k * on, color: hot > 0.5 ? '#D8306A' : '#3E6FD8', shadow: false }); }
      if (nk > 0) G.ellipse(ctx, 450, 1150, 230 * nk, 40 * nk, { fill: 'rgba(0,0,0,0)', lw: 8, seed: 210 });
      // termómetro que sube y baja
      if (on > 0) { ctx.save(); ctx.translate(860, 900); ctx.scale(on, on);
        G.rrect(ctx, -26, -220, 52, 300, 26, { fill: '#F4F7FB', lw: 6, seed: 220 }); G.ellipse(ctx, 0, 100, 50, 50, { fill: '#D8303A', lw: 6, seed: 221 });
        G.rrect(ctx, -12, lerp(40, -190, hot), 24, lerp(60, 290, hot), 12, { fill: '#D8303A', lw: 0, seed: 222 }); ctx.restore(); }
      // sol y nube que se turnan
      const ck = fade(t, ev.clima - 0.2, 0.4);
      if (ck > 0) { G.ellipse(ctx, 220, 680, 60 * ck, 60 * ck, { fill: '#FFD22E', lw: 5, seed: 230, alpha: hot });
        G.ellipse(ctx, 330, 700, 80 * ck, 46 * ck, { fill: '#E8EEF4', lw: 5, seed: 231, alpha: 1 - hot }); }
      C.pill(ctx, t, ev.temperatura, 'lo decide la temperatura', CX, 1250, '#FFD22E');
      return ['Machos o hembras', 'lo decide el *clima*'];
    },
    function dato6(ctx, t) {
      punch(ctx, t, [ev.pinches, ev.dinosaurio, ev.trucho]);
      C.bg(ctx, '#FF9A4A', '#8A3A2A');
      rays(ctx, t, '#FFD22E', 0.1);
      const dk = out(t, ev.dinosaurio - 0.3, 0.6);
      if (dk > 0) dino(ctx, lerp(1400, 820, dk), 1050, 0.75, t);
      tortuga(ctx, lerp(CX - 60, 330, dk), 1110, 1.05, t, 250, { boca: t > ev.trucho - 0.2 ? out(t, ev.trucho - 0.2, 0.4) : 0.1, pinches: fade(t, ev.pinches - 0.2, 0.4), ojos: t > ev.vago && t < ev.trucho ? 'sleep' : undefined });
      C.pill(ctx, t, ev.pinches, '3 filas de pinches', 330, 640, '#FFD22E');
      C.pill(ctx, t, ev.trucho, 'dino vago con gusano', CX, 1250, '#FF7AA8');
      return ['Tres filas de pinches', 'como un *dinosaurio*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.regalos, ev.rata]);
      C.bg(ctx, '#2A1A4A', '#0A0618');
      rays(ctx, t, '#FFD22E', 0.1 + 0.08 * fade(t, ev.regalos));
      const ck = pop(t, ev.pidio - 0.2, 0.4);
      ctx.save(); ctx.translate(CX, 660); ctx.scale(ck, ck); ctx.rotate(Math.sin(t * 2.5) * 0.04);
      G.rrect(ctx, -300, -76, 600, 152, 28, { fill: '#F4F7FB', lw: 7, seed: 300 });
      C.text(ctx, 'PENDULÒÓ', 0, 26, { size: 74, color: '#0b1030', shadow: false }); ctx.restore();
      for (let i = 0; i < 4; i++) { const k = pop(t, ev.regalos + i * 0.12, 0.4); if (k > 0) regalo(ctx, 180 + i * 240, 890 + Math.abs(Math.sin(t * 4 + i)) * -40, 0.8 * k, t, 310 + i * 7, ['#FF5FA8', '#19B8B2', '#ff5a3a', '#7A5AD8'][i]); }
      confeti(ctx, t, ev.regalos);
      tortuga(ctx, 380, 1180, 0.6, t, 340, { boca: 0.3 + 0.2 * Math.sin(t * 5) });
      const rk = pop(t, ev.gratis - 0.2, 0.4);
      if (rk > 0) rata(ctx, 820, 1200, 0.9 * rk, t);
      C.pill(ctx, t, ev.rata, 'mira gratis', 820, 1050, '#9AA0AA');
      return ['Me la pidió pendulòó', 'y mandó *regalos*'];
    },
  ]);
})();
