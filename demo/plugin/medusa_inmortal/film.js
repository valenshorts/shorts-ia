// La medusa inmortal (El bicho más hijo de puta #3) — PRUEBA DE LOOP (15/12).
// El último segundo vuelve a dibujar la escena 0 con el reloj "t - T": en t = T el cuadro es idéntico al cuadro 0,
// la voz termina en "…otra vez, porque" y arranca "La medusa inmortal es…". C.film(..., { loop: true }).
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    inmortal: cue(0, 'inmortal'), nunca: cue(0, 'nunca'),
    centimetro: cue(1, 'centímetro'), forra: cue(1, 'forra'), muerte: cue(1, 'muerte'),
    vieja: cue(2, 'vieja'), lastimas: cue(2, 'lastimás'), encoge: cue(2, 'encoge'), bebe: cue(2, 'bebé'), chanta: cue(2, 'chanta'),
    crece: cue(3, 'crece'), vida: cue(3, 'vida'), concha: cue(3, 'concha'),
    una: cue(4, 'una'), otra: cue(4, 'otra'), vez: cue(4, 'vez'), limite: cue(4, 'límite'),
    viaja: cue(5, 'viaja'), barcos: cue(5, 'barcos'), mares: cue(5, 'mares'), mundo: cue(5, 'mundo'),
    invencible: cue(6, 'invencible'), pescado: cue(6, 'pescado'), morfa: cue(6, 'morfa'), chau: cue(6, 'chau'), vieja2: cue(6, 'vieja'),
    envejecer: cue(7, 'envejecer'), morir: cue(7, 'morir'), pelotudo: cue(7, 'pelotudo'), bebe2: cue(7, 'bebé'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const PINK = 'rgba(255,170,215,0.9)', PINK2 = '#FF7FB8', RED = '#E8324A';
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  // fondo de mar: degradé, rayos de luz y burbujas (todo depende solo de t: sirve para el empalme)
  function mar(ctx, t, top = '#2A9CC8', bot = '#05244A') {
    C.bg(ctx, top, bot);
    ctx.save();
    for (let i = 0; i < 5; i++) { ctx.globalAlpha = 0.08 + 0.05 * Math.sin(t * 0.9 + i * 1.7);
      ctx.fillStyle = '#E8FBFF'; ctx.beginPath(); const x = 120 + i * 220 + Math.sin(t * 0.4 + i) * 40;
      ctx.moveTo(x - 30, -50); ctx.lineTo(x + 50, -50); ctx.lineTo(x + 220, 1700); ctx.lineTo(x + 60, 1700); ctx.fill(); }
    ctx.restore();
    for (let i = 0; i < 16; i++) { const sp = 0.09 + (i % 4) * 0.03, p = ((t * sp + i * 0.137) % 1 + 1) % 1;
      const x = (i * 197) % 1080 + Math.sin(t * 2 + i) * 18, y = 1500 - p * 1100;
      G.ellipse(ctx, x, y, 8 + (i % 3) * 5, 8 + (i % 3) * 5, { fill: 'rgba(220,250,255,0.35)', lw: 3, seed: 40 + i }); }
  }
  // la medusa. o: { mood: 'smug'|'angry'|'happy'|'scared', old, baby, tongue, alpha }
  function medusa(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.globalAlpha = o.alpha === undefined ? 1 : o.alpha;
    const sq = 1 + Math.sin(t * 3.2) * 0.06; // late como si nadara
    // tentáculos
    for (let i = 0; i < 9; i++) { const bx = -150 + i * 37.5, pts = [];
      for (let k = 0; k <= 6; k++) pts.push([bx + Math.sin(t * 2.4 + i + k * 0.8) * (10 + k * 5), 40 + k * 42]);
      G.line(ctx, pts, { color: i % 2 ? '#FF9ACB' : '#FFC2DF', lw: 6, seed: 100 + i }); }
    for (let i = 0; i < 4; i++) { const bx = -50 + i * 33, pts = [];
      for (let k = 0; k <= 4; k++) pts.push([bx + Math.sin(t * 2 + i * 2 + k) * 14, 40 + k * 38]);
      G.line(ctx, pts, { color: '#FFE3F0', lw: 16, seed: 120 + i }); }
    // campana
    ctx.save(); ctx.scale(1 / sq, sq);
    const dome = []; for (let k = 0; k <= 20; k++) { const a = Math.PI + (k / 20) * Math.PI; dome.push([Math.cos(a) * 175, Math.sin(a) * 160 + 40]); }
    for (let k = 0; k <= 10; k++) dome.push([175 - k * 35, 40 + (k % 2 ? 22 : 0)]);
    G.poly(ctx, dome, { fill: o.old ? 'rgba(220,200,215,0.92)' : PINK, lw: 7, seed: 130 });
    G.ellipse(ctx, 0, 10, 120, 26, { fill: "rgba(255,120,180,0.45)", lw: 0, seed: 131 }); // borde interno
    // cara
    const m = o.mood || 'smug';
    G.ellipse(ctx, -60, -60, 22, 26, { fill: '#fff', lw: 4, seed: 132 }); G.ellipse(ctx, 60, -60, 22, 26, { fill: '#fff', lw: 4, seed: 133 });
    const lk = Math.sin(t * 1.3) * 5;
    G.ellipse(ctx, -58 + lk, -56, 10, 12, { fill: '#111', lw: 0, seed: 134 }); G.ellipse(ctx, 62 + lk, -56, 10, 12, { fill: '#111', lw: 0, seed: 135 });
    if (m === 'smug' || m === 'angry') { G.line(ctx, [[-90, -100], [-35, m === 'angry' ? -82 : -94]], { lw: 7, seed: 136 }); G.line(ctx, [[90, -100], [35, m === 'angry' ? -82 : -94]], { lw: 7, seed: 137 }); }
    if (m === 'scared') G.ellipse(ctx, 0, 0, 22, 26, { fill: '#3A0A1A', lw: 4, seed: 138 });
    else if (m === 'happy') G.line(ctx, [[-40, -6], [0, 14], [40, -6]], { lw: 7, seed: 139 });
    else G.line(ctx, [[-36, 0], [10, 8], [44, -10]], { lw: 7, seed: 140 });
    if (o.tongue) G.ellipse(ctx, 18, 18 + Math.sin(t * 9) * 4, 18, 26, { fill: '#FF5A7A', lw: 4, seed: 141 });
    if (o.old) { G.line(ctx, [[-120, -110], [-80, -120]], { lw: 4, seed: 142 }); G.line(ctx, [[80, -120], [120, -110]], { lw: 4, seed: 143 });
      G.line(ctx, [[-30, -140], [30, -140]], { lw: 4, seed: 144 }); G.line(ctx, [[-20, -128], [20, -128]], { lw: 4, seed: 145 }); }
    ctx.restore();
    if (o.old) { G.line(ctx, [[200, -40], [205, 250]], { color: '#7A4A22', lw: 12, seed: 146 }); G.line(ctx, [[200, -40], [160, -60]], { color: '#7A4A22', lw: 12, seed: 147 }); }
    if (o.baby) { G.ellipse(ctx, 10, 30, 26, 18, { fill: '#5FB8FF', lw: 4, seed: 148 }); G.ellipse(ctx, 10, 48, 12, 12, { fill: '#FFD22E', lw: 4, seed: 149 }); }
    ctx.restore();
  }
  // pólipo: el "bebé" pegado a una piedra
  function polipo(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 40, 170, 60, { fill: '#6B6A7A', lw: 6, seed: 160 });
    const h = o.h || 1;
    G.limb(ctx, [[0, 0], [Math.sin(t * 2) * 12, -120 * h], [Math.sin(t * 2 + 1) * 18, -220 * h]], { color: '#FFB6D6', lw: 34, outline: 5, seed: 161 });
    const tx = Math.sin(t * 2 + 1) * 18, ty = -220 * h;
    for (let i = 0; i < 8; i++) { const a = -Math.PI + (i / 7) * Math.PI;
      G.line(ctx, [[tx, ty], [tx + Math.cos(a) * 70, ty + Math.sin(a) * 60 + Math.sin(t * 4 + i) * 8]], { color: '#FF9ACB', lw: 7, seed: 162 + i }); }
    G.ellipse(ctx, tx, ty, 34, 26, { fill: '#FFC2DF', lw: 5, seed: 171 });
    G.ellipse(ctx, tx - 12, ty - 4, 5, 6, { fill: '#111', lw: 0, seed: 172 }); G.ellipse(ctx, tx + 12, ty - 4, 5, 6, { fill: '#111', lw: 0, seed: 173 });
    if (o.chupete) { G.ellipse(ctx, tx, ty + 14, 14, 9, { fill: '#5FB8FF', lw: 3, seed: 174 }); G.ellipse(ctx, tx, ty + 24, 7, 7, { fill: '#FFD22E', lw: 3, seed: 175 }); }
    ctx.restore();
  }
  function calavera(ctx, x, y, s, t) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 2.5) * 8); ctx.scale(s, s);
    G.poly(ctx, [[-110, -40], [-130, 260], [130, 260], [110, -40]], { fill: '#2A2440', lw: 6, seed: 180 });
    G.ellipse(ctx, 0, -80, 90, 95, { fill: '#F4F1EA', lw: 6, seed: 181 });
    G.ellipse(ctx, -34, -90, 24, 28, { fill: '#111', lw: 0, seed: 182 }); G.ellipse(ctx, 34, -90, 24, 28, { fill: '#111', lw: 0, seed: 183 });
    G.poly(ctx, [[0, -60], [-10, -40], [10, -40]], { fill: '#111', lw: 0, seed: 184 });
    for (let i = -2; i <= 2; i++) G.line(ctx, [[i * 14, -20], [i * 14, 0]], { lw: 4, seed: 185 + i });
    G.line(ctx, [[150, -200], [150, 260]], { color: '#7A4A22', lw: 12, seed: 190 });
    G.poly(ctx, [[150, -200], [-40, -250], [40, -200]], { fill: '#C8CCD8', lw: 5, seed: 191 });
    ctx.restore();
  }
  function barco(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y + Math.sin(t * 1.8) * 8); ctx.rotate(Math.sin(t * 1.4) * 0.03); ctx.scale(s, s);
    G.poly(ctx, [[-300, 0], [300, 0], [240, 110], [-250, 110]], { fill: '#C8323A', lw: 7, seed: 200 });
    G.rrect(ctx, -260, -70, 330, 70, 8, { fill: '#2F6FB0', lw: 6, seed: 201 });
    for (let i = 0; i < 4; i++) G.rrect(ctx, -250 + i * 80, -130, 70, 60, 6, { fill: ['#FFD22E', '#4CC05A', '#19B8B2', '#FF8A3A'][i], lw: 5, seed: 202 + i });
    G.rrect(ctx, 110, -160, 120, 160, 10, { fill: '#F4F1EA', lw: 6, seed: 206 });
    G.rrect(ctx, 140, -210, 40, 50, 6, { fill: '#22232B', lw: 5, seed: 207 });
    ctx.restore();
  }
  function pescado(ctx, x, y, s, t, boca) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.poly(ctx, [[160, 0], [260, -80], [250, 80]], { fill: '#FF8A3A', lw: 6, seed: 220 });
    G.ellipse(ctx, 0, 0, 190, 120, { fill: '#FFB020', lw: 7, seed: 221 });
    G.ellipse(ctx, -90, -40, 28, 28, { fill: '#fff', lw: 5, seed: 222 }); G.ellipse(ctx, -94, -40, 12, 12, { fill: '#111', lw: 0, seed: 223 });
    const ab = 10 + 60 * boca;
    G.poly(ctx, [[-190, -ab], [-80, 0], [-190, ab]], { fill: '#7A1A2A', lw: 6, seed: 224 });
    for (let i = 0; i < 3; i++) G.line(ctx, [[-20 + i * 50, -90], [10 + i * 50, 0], [-20 + i * 50, 90]], { color: '#E07A10', lw: 5, seed: 225 + i });
    ctx.restore();
  }

  // escena 0 entera (fondo + medusa), con un reloj que puede ser negativo: la usa el cierre para empalmar
  function hookDibujo(ctx, t) {
    mar(ctx, t);
    G.rays(ctx, CX, 1000, { n: 16, r0: 300, r1: 1200, color: '#FFE3F0', lw: 10, alpha: 0.18, spin: t * 0.3 });
    C.glow(ctx, CX, 1000, 420, '255,150,210', 0.35);
    const [sx, sy] = shake(t, ev.inmortal, 24);
    medusa(ctx, CX + Math.sin(t * 1.2) * 40 + sx, 960 + Math.sin(t * 1.9) * 30 + sy, 1.35, t, { mood: t > ev.nunca ? 'happy' : 'smug' });
  }
  const HEAD = ['El bicho más hdp #3', 'La hija de p#ta *inmortal*'];

  C.film([
    function hook(ctx, t) {
      hookDibujo(ctx, t);
      BIG(ctx, t, ev.inmortal, 'INMORTAL', CX, 640, '#FFD22E', 120);
      return [HEAD[0], HEAD[1], -5]; // ya visible en el cuadro 0 (igual que en el último)
    },
    function chica(ctx, t, a) {
      mar(ctx, t, '#2A8CC0', '#0A2A50');
      // regla
      ctx.save(); ctx.translate(CX, 1250);
      G.rrect(ctx, -420, -40, 840, 80, 10, { fill: '#FFE08A', lw: 6, seed: 300 });
      for (let i = 0; i <= 20; i++) G.line(ctx, [[-400 + i * 40, -40], [-400 + i * 40, i % 5 ? -15 : 5]], { lw: 4, seed: 301 + i });
      ctx.restore();
      const zm = out(t, ev.centimetro - 0.2, 0.6);
      medusa(ctx, lerp(CX, 300, zm), lerp(980, 1150, zm), lerp(1.1, 0.22, zm), t, { mood: 'smug', tongue: t > ev.muerte + 0.2 });
      if (zm > 0.5) { ctx.save(); G.ellipse(ctx, 300, 1140, 110, 110, { fill: 'rgba(255,255,255,0.15)', lw: 8, seed: 330 }); G.line(ctx, [[380, 1220], [470, 1310]], { color: '#5A3A22', lw: 20, seed: 331 }); ctx.restore(); }
      C.pill(ctx, t, ev.centimetro, 'menos de 5 mm', 300, 940, '#FF7FB8');
      const k = pop(t, ev.muerte - 0.1, 0.5);
      calavera(ctx, 780, 1000, 1.5 * k, t);
      if (t > ev.muerte + 0.2) BIG(ctx, t, ev.muerte + 0.2, '¡JA!', 300, 820, '#FF7FB8', 90);
      return ['Chiquitita y forra:', 'se ríe de la *muerte*'];
    },
    function vuelve(ctx, t, a) {
      mar(ctx, t, '#3A86B8', '#102848');
      const sh = out(t, ev.encoge, 0.8);
      medusa(ctx, CX, lerp(950, 1150, sh), 1.15 * (1 - sh) * pop(t, a, 0.4), t, { mood: t > ev.lastimas ? 'scared' : 'smug', old: true, alpha: 1 - sh * 0.3 });
      for (let i = 0; i < 6 && sh > 0 && sh < 1; i++) { const ang = i * 1.05 + t * 3, r = 200 * (1 - sh);
        G.star(ctx, CX + Math.cos(ang) * r, 1050 + Math.sin(ang) * r, 22, { fill: '#FFD22E', rot: t * 4 }); }
      polipo(ctx, CX, 1260, 1.0 * out(t, ev.bebe - 0.3, 0.6), t, { chupete: true });
      if (t < ev.encoge) C.pill(ctx, t, ev.vieja, 'vieja', CX, 640, '#C8CCD8');
      BIG(ctx, t, ev.bebe, 'BEBÉ', CX, 680, '#FFD22E', 120);
      return ['En vez de morirse,', 'vuelve a ser *bebé*'];
    },
    function crece(ctx, t, a) {
      mar(ctx, t, '#2AA8B8', '#0A3048');
      const g = out(t, ev.crece - 0.2, 1.2);
      polipo(ctx, CX, 1280, 1.0, t, { h: 0.7 + 0.6 * g });
      for (let i = 0; i < 5; i++) { const t0 = ev.vida + i * 0.25, p = clamp((t - t0) / 2.2);
        if (t > t0) medusa(ctx, CX + Math.sin(i * 2.3) * 260 * p + Math.sin(t * 2 + i) * 20, 1000 - p * 420, 0.32 * pop(t, t0, 0.4), t + i, { mood: 'happy', baby: true }); }
      if (t > ev.vida) for (let i = 0; i < 8; i++) G.star(ctx, 160 + i * 110, 700 + Math.sin(t * 3 + i) * 60, 14 + (i % 3) * 6, { fill: '#FFF2A0', rot: t * 2 + i });
      BIG(ctx, t, ev.vida, 'VIDA NUEVA', CX, 1200, '#FFD22E', 90);
      return ['Y crece de nuevo', 'como si *nada*'];
    },
    function otra(ctx, t, a) {
      mar(ctx, t, '#2A6CB8', '#0A1A48');
      const cx = CX, cy = 1000, R = 260, rot = (t - a) * 2.2;
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot);
      ctx.strokeStyle = '#FFD22E'; ctx.lineWidth = 14; ctx.setLineDash([40, 24]); ctx.beginPath(); ctx.arc(0, 0, R, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
      G.poly(ctx, [[R - 40, -10], [R + 40, -10], [R, 50]], { fill: '#FFD22E', lw: 5, seed: 400 });
      ctx.restore();
      const ang = -Math.PI / 2 + rot;
      medusa(ctx, cx + Math.cos(ang) * R, cy + Math.sin(ang) * R, 0.42 * pop(t, a, 0.4), t, { mood: 'happy' });
      polipo(ctx, cx + Math.cos(ang + Math.PI) * R, cy + Math.sin(ang + Math.PI) * R + 60, 0.42 * pop(t, a, 0.4), t, { chupete: true });
      const n = t < ev.una ? 0 : t < ev.otra ? 1 : t < ev.vez ? 2 : 3 + Math.floor((t - ev.vez) * 6);
      if (n > 0) C.text(ctx, 'x' + Math.min(n, 999), cx, cy + 30, { size: 110, color: '#fff', stroke: '#0b1030', strokeW: 12, libre: false });
      BIG(ctx, t, ev.limite, '∞', cx, 660, '#FFD22E', 170);
      return ['Una y otra vez:', '*sin límite*'];
    },
    function barcos(ctx, t, a) {
      C.bg(ctx, '#9AD8F0', '#2A7CB0');
      G.poly(ctx, [[-60, 820], [1140, 820], [1140, 2000], [-60, 2000]], { fill: '#1E6CA0', lw: 6, seed: 500 });
      for (let i = 0; i < 8; i++) G.line(ctx, [[i * 150 - 40 + Math.sin(t * 2 + i) * 10, 822], [i * 150 + 40 + Math.sin(t * 2 + i) * 10, 822]], { color: '#BFEFFF', lw: 6, seed: 501 + i });
      const bx = lerp(-300, 420, out(t, a, 2.4));
      barco(ctx, bx, 760, 0.9 * pop(t, a, 0.4), t);
      for (let i = 0; i < 7; i++) { const t0 = ev.barcos + i * 0.18; if (t < t0) continue; const p = clamp((t - t0) / 1.6);
        medusa(ctx, bx + 120 + p * (120 + i * 60), 900 + p * (120 + (i % 3) * 90), 0.16, t + i, { mood: 'happy' }); }
      const ep = pop(t, ev.mares - 0.1, 0.5);
      if (t > ev.mares - 0.1) { C.earth(ctx, 830, 1160, 150 * ep, t);
        for (let i = 0; i < 6; i++) if (t > ev.mundo + i * 0.12) G.ellipse(ctx, 830 + Math.cos(i * 1.7) * 100, 1160 + Math.sin(i * 2.3) * 90, 14, 14, { fill: PINK2, lw: 4, seed: 520 + i }); }
      C.pill(ctx, t, ev.viaja, 'viaja gratis', 300, 640, '#FFD22E');
      return ['Viaja de garrón', 'en el agua de los *barcos*'];
    },
    function pez(ctx, t, a) {
      mar(ctx, t, '#2A8CC0', '#0A2A50');
      const come = out(t, ev.morfa - 0.35, 0.35);
      const gone = t > ev.morfa;
      if (!gone) medusa(ctx, 650, 1000 + Math.sin(t * 2) * 20, 0.55 * pop(t, a, 0.4), t, { mood: t > ev.pescado ? 'scared' : 'smug' });
      const boca = gone ? Math.abs(Math.sin((t - ev.morfa) * 14)) * 0.4 : 0.3 + 0.7 * clamp((t - ev.pescado) / 0.4);
      pescado(ctx, lerp(1400, 760, out(t, ev.pescado - 0.3, 0.6)) - come * 150, 1000, 1.0, t, t > ev.pescado - 0.3 ? boca : 0.1);
      const [sx, sy] = shake(t, ev.chau, 20);
      ctx.save(); ctx.translate(sx, sy); BIG(ctx, t, ev.chau, 'CHAU', 330, 760, '#E8324A', 130); ctx.restore();
      if (t > ev.vieja2) C.pill(ctx, t, ev.vieja2, 'de vieja: nunca', 330, 1240, '#FF7FB8');
      C.pill(ctx, t, ev.invencible, 'no es invencible', CX, 640, '#C8CCD8');
      return ['Un pescado sí', 'se la puede *morfar*'];
    },
    function cierre(ctx, t, a, b) {
      mar(ctx, t, '#3A6A98', '#101A38');
      // vos (a la izquierda) envejeciendo y la medusa (derecha) volviendo a ser bebé
      const old = out(t, ev.envejecer, 1.0), dead = t > ev.morir + 0.3;
      if (!dead) C.person(ctx, 300, 1300, 0.9 * pop(t, a, 0.4), { eyes: old > 0.5 ? 'normal' : 'wide', mouth: old > 0.5 ? 'wavy' : 'o', brows: 'worried',
        style: { shirt: '#19B8B2', hair: old > 0.5 ? '#E6E6E6' : '#2B211E', hairStyle: old > 0.5 ? 'bald' : 'short' } });
      else { const p = pop(t, ev.morir + 0.3, 0.5); ctx.save(); ctx.translate(300, 1300); ctx.scale(p, p);
        G.rrect(ctx, -120, -300, 240, 300, 110, { fill: '#9AA0B0', lw: 7, seed: 700 }); C.text(ctx, 'RIP', 0, -170, { size: 70, color: '#3A3A4A', shadow: false, libre: false }); ctx.restore(); }
      const bb = out(t, ev.bebe2 - 0.2, 0.6);
      medusa(ctx, 780, 1000 + Math.sin(t * 2) * 20, lerp(0.7, 0.45, bb), t, { mood: 'happy', baby: bb > 0.5 });
      if (t > ev.pelotudo && t < ev.bebe2) C.pill(ctx, t, ev.pelotudo, 'vos: chau', 300, 820, '#C8CCD8');
      if (t > ev.bebe2) C.pill(ctx, t, ev.bebe2, 'ella: otra vez', 780, 720, '#FF7FB8');
      // EMPALME: el último tramo se funde con la escena 0 dibujada con el reloj t - T (en t = T queda idéntico al cuadro 0)
      const k = ease.inOutQuad(clamp((t - (b - 0.9)) / 0.85));
      if (k > 0) { ctx.save(); ctx.globalAlpha = k; hookDibujo(ctx, t - b); ctx.restore(); }
      return [HEAD[0], HEAD[1]];
    },
  ], { loop: true });
})();
