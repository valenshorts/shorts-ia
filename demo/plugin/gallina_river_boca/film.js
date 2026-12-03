// La gallina y River (pedido de Agustín y loncho624). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    loncho: cue(0, 'loncho'), agustin: cue(0, 'agustín'), futbol: cue(0, 'fútbol'), gallinas: cue(0, 'gallinas'),
    dinosaurio: cue(1, 'dinosaurio'), tiranosaurio: cue(1, 'tiranosaurio'), nuggets: cue(1, 'nuggets'),
    huevos: cue(2, 'huevos'), gallo: cue(2, 'gallo'), pollito: cue(2, 'pollito'), proyectos: cue(2, 'proyectos'),
    river: cue(3, 'river'), libertadores: cue(3, 'libertadores'), cuatro: cue(3, 'cuatro'), penarol: cue(3, 'peñarol'), banfield: cue(3, 'banfield'), cancha: cue(3, 'cancha'),
    vengo: cue(4, 'vengó'), gallardo: cue(4, 'gallardo'), cinco: cue(4, 'cinco'), mamerto: cue(4, 'mamerto'), mano: cue(4, 'mano'),
    pesada: cue(5, 'pesada'), madrid: cue(5, 'madrid'), tres: cue(5, 'tres'), bernabeu: cue(5, 'bernabéu'), superclasico: cue(5, 'superclásico'),
    historial: cue(6, 'historial'), trece: cue(6, 'trece'), paternidad: cue(6, 'paternidad'), bosteros: cue(6, 'bosteros'), agustin6: cue(6, 'agustín'), putean: cue(6, 'putean'),
  };
  const RED = '#E8303A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  // golpe de cámara: zoom que pega y se suelta + sacudón, en cada palabra fuerte
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.09 * e; sh += 14 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  function speed(ctx, t, col = 'rgba(255,255,255,0.35)') { for (let i = 0; i < 10; i++) { const p = (t * 2.2 + i * 0.13) % 1, y = 600 + (i * 83) % 740; G.line(ctx, [[1120 - p * 1400, y], [1120 - p * 1400 + 160, y]], { color: col, lw: 6, seed: 500 + i }); } }
  // pollito con la camiseta azul y oro (el hijo)
  function chick(ctx, x, y, s, t, o = {}) { if (s <= 0.01) return; const b = Math.abs(Math.sin(t * 7 + (o.ph || 0))) * 10; ctx.save(); ctx.translate(x, y - b); ctx.scale(s, s);
    G.ellipse(ctx, 0, -50, 60, 52, { fill: '#2A4AA0', lw: 5, seed: 520 }); G.rrect(ctx, -60, -60, 120, 22, 6, { fill: '#F2C230', lw: 0, seed: 521 });
    G.ellipse(ctx, 20, -110, 36, 34, { fill: '#FFE04A', lw: 5, seed: 522 }); G.poly(ctx, [[50, -114], [72, -106], [50, -98]], { fill: '#F2A030', lw: 3, seed: 523 });
    if (o.cry) { G.line(ctx, [[22, -122], [36, -116]], { lw: 4, seed: 524 }); const p = (t * 1.6) % 1; G.ellipse(ctx, 30, -100 + p * 60, 6, 9, { fill: '#7AC8FF', lw: 0, seed: 525, alpha: 1 - p }); }
    else G.ellipse(ctx, 30, -118, 5, 6, { fill: '#111', lw: 0, seed: 526 });
    G.line(ctx, [[-14, 0], [-14, -8]], { color: '#F2A030', lw: 6, seed: 527 }); G.line(ctx, [[14, 0], [14, -8]], { color: '#F2A030', lw: 6, seed: 528 }); ctx.restore(); }
  function farm(ctx, t) {
    C.bg(ctx, '#7AC8F0', '#CFEFFF');
    for (let i = 0; i < 3; i++) { const x = ((t * 30 + i * 400) % 1400) - 200; G.ellipse(ctx, x, 620 + i * 40, 110, 40, { fill: '#fff', lw: 4, seed: 10 + i }); }
    G.poly(ctx, [[-60, 1150], [1140, 1130], [1140, 2000], [-60, 2000]], { fill: '#6CC04A', lw: 6, seed: 20 });
  }
  function pitch(ctx, t) {
    C.bg(ctx, '#1A2A4A', '#2A3A6A');
    for (let r = 0; r < 3; r++) for (let i = 0; i < 18; i++) { const j = Math.sin(t * 8 + i * 1.7 + r) * 4; G.ellipse(ctx, 30 + i * 60 + (r % 2) * 30, 600 + r * 50 + j, 18, 20, { fill: ['#E8303A', '#F4F4F4', '#3A5AA8', '#F2C230'][(i + r) % 4], lw: 0, seed: 30 + r * 20 + i }); }
    G.poly(ctx, [[-60, 760], [1140, 750], [1140, 2000], [-60, 2000]], { fill: '#3E9A3A', lw: 6, seed: 90 });
    for (let i = 0; i < 4; i++) G.rrect(ctx, -60, 820 + i * 160, 1200, 80, 0, { fill: 'rgba(255,255,255,0.06)', lw: 0, seed: 91 + i });
    G.line(ctx, [[-20, 1060], [1100, 1060]], { color: 'rgba(255,255,255,0.6)', lw: 6, seed: 96 });
  }
  // gallina mirando a la derecha; (x,y) = patas. o: { peck, sash, crown, sit, talk, dir, ph }
  function hen(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const ph = o.ph || 0, pk = o.peck ? Math.max(0, Math.sin(t * 5 + ph)) : 0, bob = Math.sin(t * 3 + ph) * 6;
    ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.dir || 1), s);
    if (!o.sit) for (const lx of [-30, 30]) { G.line(ctx, [[lx, -90], [lx, 0]], { color: '#F2A030', lw: 10, seed: 200 + lx }); G.line(ctx, [[lx - 22, 0], [lx + 28, 0]], { color: '#F2A030', lw: 8, seed: 202 + lx }); }
    const by = o.sit ? -60 : -150;
    G.poly(ctx, [[-110, by - 20], [-190, by - 120 + bob], [-150, by + 20]], { fill: '#F4F0E8', lw: 6, seed: 210 }); // cola
    G.ellipse(ctx, 0, by + bob * 0.3, 130, 100, { fill: '#F8F6F0', lw: 7, seed: 211 });
    ctx.save(); ctx.translate(-10, by + 10); ctx.rotate(Math.sin(t * 2 + ph) * 0.08); G.ellipse(ctx, 0, 0, 70, 46, { fill: '#E8E2D4', lw: 5, seed: 212 }); ctx.restore();
    if (o.sash) G.poly(ctx, [[-90, by - 60], [-50, by - 80], [100, by + 50], [60, by + 80]], { fill: RED, lw: 5, seed: 213 });
    // cabeza (picotea)
    ctx.save(); ctx.translate(90, by - 60); ctx.rotate(pk * 0.9);
    G.ellipse(ctx, 20, -40, 50, 50, { fill: '#F8F6F0', lw: 6, seed: 214 });
    G.poly(ctx, [[-4, -86], [8, -112], [22, -92], [36, -118], [48, -88]], { fill: RED, lw: 5, seed: 215 }); // cresta
    if (o.crown) G.poly(ctx, [[-10, -96], [-4, -150], [18, -118], [30, -160], [44, -118], [62, -150], [60, -96]], { fill: '#F2C230', lw: 5, seed: 216 });
    const m = clamp(o.talk || 0);
    G.poly(ctx, [[62, -50], [100, -38 + 6 * m], [62, -28]], { fill: '#F2A030', lw: 4, seed: 217 });
    if (m > 0.2) G.poly(ctx, [[62, -30], [92, -20 + 12 * m], [62, -18]], { fill: '#E08A20', lw: 3, seed: 218 });
    G.ellipse(ctx, 70, -10, 12, 18, { fill: RED, lw: 3, seed: 219 }); // barbilla
    G.ellipse(ctx, 36, -50, 8, 9, { fill: '#111', lw: 0, seed: 220 });
    if (o.angry) G.line(ctx, [[20, -72], [50, -62]], { lw: 5, seed: 221 });
    ctx.restore();
    ctx.restore();
  }
  function trex(ctx, x, y, s, t) {
    if (s <= 0.01) return; const col = '#4FAF5A', dk = '#1F5A28', bob = Math.sin(t * 2) * 8;
    ctx.save(); ctx.translate(x, y); ctx.scale(-s, s);
    G.limb(ctx, [[-150, -140], [-330, -100], [-460, -160]], { color: col, lw: 60, ink: dk, outline: 5, seed: 600 });
    for (const lx of [-80, 60]) G.limb(ctx, [[lx, -80], [lx, 0]], { color: col, lw: 56, ink: dk, outline: 5, seed: 601 + lx });
    G.ellipse(ctx, 0, -140, 200, 130, { fill: col, lw: 6, seed: 603 });
    G.limb(ctx, [[150, -170], [210, -130]], { color: col, lw: 22, ink: dk, outline: 4, seed: 609 });
    G.ellipse(ctx, 230, -320 + bob, 130, 80, { fill: col, lw: 6, seed: 605 });
    G.line(ctx, [[130, -290 + bob], [350, -290 + bob]], { lw: 6, seed: 606 });
    G.ellipse(ctx, 250, -350 + bob, 14, 14, { fill: '#fff', lw: 3, seed: 607 }); G.ellipse(ctx, 254, -348 + bob, 6, 6, { fill: '#111', lw: 0, seed: 608 });
    ctx.restore();
  }
  function egg(ctx, x, y, s, t, o = {}) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.rotate(o.wob ? Math.sin(t * 10) * 0.15 : 0); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 60, 78, { fill: '#F6E8C8', lw: 6, seed: 230 }); ctx.restore(); }
  function ball(ctx, x, y, r, rot) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); G.ellipse(ctx, 0, 0, r, r, { fill: '#fff', lw: 6, seed: 240 });
    for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; G.ellipse(ctx, Math.cos(a) * r * 0.55, Math.sin(a) * r * 0.55, r * 0.2, r * 0.2, { fill: '#111', lw: 0, seed: 241 + i }); }
    G.ellipse(ctx, 0, 0, r * 0.24, r * 0.24, { fill: '#111', lw: 0, seed: 247 }); ctx.restore(); }
  function board(ctx, x, y, l, r, a, b, flash) {
    G.rrect(ctx, x - 300, y - 80, 600, 160, 24, { fill: '#111522', lw: 6, seed: 250 });
    C.text(ctx, l, x - 190, y + 22, { size: 54, color: '#fff' }); C.text(ctx, r, x + 190, y + 22, { size: 54, color: '#fff' });
    C.text(ctx, a + ' - ' + b, x, y + 26, { size: 76, color: flash ? '#FF5A5A' : '#FFD22E' });
  }
  function cup(ctx, x, y, s, t) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 3) * 0.06);
    G.poly(ctx, [[-90, -160], [90, -160], [60, -20], [-60, -20]], { fill: '#F2C230', lw: 6, seed: 260 });
    G.rrect(ctx, -20, -20, 40, 80, 8, { fill: '#D8A020', lw: 5, seed: 261 }); G.rrect(ctx, -70, 60, 140, 40, 10, { fill: '#8A5A2A', lw: 5, seed: 262 });
    G.ellipse(ctx, 40, -120, 12, 26, { fill: '#FFF2B0', lw: 0, seed: 263, alpha: 0.7 }); ctx.restore(); }

  C.film([
    function hook(ctx, t, a) {
      punch(ctx, t, [ev.loncho, ev.agustin, ev.gallinas]);
      farm(ctx, t);
      hen(ctx, lerp(-250, CX - 150, out(t, a, 0.5)), 1180, 1.25, t, { peck: t < ev.gallinas, talk: Math.abs(Math.sin(t * 9)) * 0.6 });
      if (t > ev.futbol - 0.4) { const p = out(t, ev.futbol - 0.4, 0.6); ball(ctx, lerp(1250, 800, p), 1110 - Math.abs(Math.sin(p * 9)) * 120 * (1 - p), 70, -t * 6); }
      C.pill(ctx, t, ev.loncho, 'pedido de loncho', CX, 640, '#FFD22E');
      if (t > ev.agustin - 0.1) C.pill(ctx, t, ev.agustin, 'y de agustín', CX, 720, RED);
      if (t > ev.gallinas - 0.1) { hen(ctx, lerp(1300, 860, out(t, ev.gallinas - 0.1, 0.4)), 1180, 0.8, t, { sash: true, dir: -1, ph: 2, talk: 1 }); BIG(ctx, t, ev.gallinas, 'LAS DOS GALLINAS', CX, 840, '#fff', 84); }
      return ['Pará de scrollear, gil de goma:', 'las dos *gallinas*'];
    },
    function dino(ctx, t, a) {
      punch(ctx, t, [ev.dinosaurio, ev.tiranosaurio, ev.nuggets]);
      C.bg(ctx, '#FF9A4A', '#B8402A');
      G.poly(ctx, [[-60, 1160], [1140, 1150], [1140, 2000], [-60, 2000]], { fill: '#8A6A3A', lw: 6, seed: 270 });
      hen(ctx, 260, 1170, 0.9, t, { talk: Math.abs(Math.sin(t * 9)) * 0.5 });
      if (t > ev.dinosaurio - 0.3) trex(ctx, lerp(1300, 700, out(t, ev.dinosaurio - 0.3, 0.4)), 1170, 0.85, t);
      if (t > ev.tiranosaurio - 0.1) { ctx.save(); ctx.globalAlpha = 0.6 + 0.4 * Math.sin(t * 8); C.text(ctx, '=', CX - 30, 960, { size: 140, color: '#FFD22E', stroke: '#0b1030', strokeW: 12 }); ctx.restore(); C.pill(ctx, t, ev.tiranosaurio, 'proteínas parecidas', CX, 760, '#FFD22E'); }
      if (t < ev.nuggets) BIG(ctx, t, ev.dinosaurio, 'DINOSAURIO', CX, 660, '#fff', 100);
      else { BIG(ctx, t, ev.nuggets, 'NUGGETS DE T-REX', CX, 660, '#FFD22E', 80);
        for (let i = 0; i < 12; i++) { const p = ((t - ev.nuggets) * 1.1 + i / 12) % 1; ctx.save(); ctx.translate(80 + (i * 131) % 940, 700 + p * 620); ctx.rotate(t * 4 + i); G.rrect(ctx, -34, -24, 68, 48, 20, { fill: '#D8902A', lw: 4, seed: 280 + i }); ctx.restore(); } }
      return ['La gallina es', 'un *dinosaurio*'];
    },
    function huevo(ctx, t, a) {
      punch(ctx, t, [ev.huevos, ev.gallo, ev.pollito, ev.proyectos]);
      farm(ctx, t);
      G.ellipse(ctx, 360, 1180, 220, 50, { fill: '#E8C860', lw: 5, seed: 290 });
      hen(ctx, 360, 1170, 1.0, t, { sit: true, talk: Math.abs(Math.sin(t * 9)) * 0.4 });
      if (t > ev.huevos - 0.2) { const p = out(t, ev.huevos - 0.2, 0.5); egg(ctx, lerp(380, 700, p), 1110 - Math.sin(p * Math.PI) * 220, pop(t, ev.huevos - 0.2, 0.4), t, { wob: t > ev.pollito }); }
      if (t > ev.gallo - 0.2 && t < ev.pollito) { const s = pop(t, ev.gallo - 0.2, 0.4); ctx.save(); ctx.translate(820, 820); ctx.scale(s, s); ctx.rotate(Math.sin(t * 12) * 0.1);
        G.ellipse(ctx, 0, 0, 90, 90, { fill: '#F4E0C0', lw: 6, seed: 291 }); G.poly(ctx, [[-30, -80], [-10, -130], [10, -90], [30, -140], [50, -80]], { fill: RED, lw: 5, seed: 292 }); G.ellipse(ctx, 20, -20, 9, 10, { fill: '#111', lw: 0, seed: 293 });
        G.line(ctx, [[-110, -110], [110, 110]], { color: RED, lw: 18, seed: 294 }); G.line(ctx, [[110, -110], [-110, 110]], { color: RED, lw: 18, seed: 295 }); ctx.restore();
        C.pill(ctx, t, ev.gallo, 'sin gallo', 820, 980, RED); }
      if (t > ev.pollito - 0.1) BIG(ctx, t, ev.pollito, '0 POLLITOS', CX, 760, '#fff', 100);
      if (t > ev.proyectos - 0.1) C.pill(ctx, t, ev.proyectos, 'como tus proyectos', CX, 880, '#FFD22E');
      return ['Pone huevos', 'sin *gallo*'];
    },
    function apodo(ctx, t, a) {
      punch(ctx, t, [ev.cuatro, ev.banfield, ev.cancha]);
      pitch(ctx, t);
      C.pill(ctx, t, ev.libertadores, 'final libertadores 1966', CX, 830, '#FFD22E');
      const lost = t > ev.cuatro - 0.1;
      board(ctx, CX, 960, 'RIV', 'PEÑ', 2, lost ? 4 : 0, lost && Math.sin(t * 10) > 0);
      if (lost && t < ev.banfield) BIG(ctx, t, ev.cuatro, 'LO DIO VUELTA', CX, 1200, '#FF8A8A', 80);
      if (t > ev.banfield - 0.3) { const p = out(t, ev.banfield - 0.3, 0.6); hen(ctx, lerp(900, 560, p), lerp(560, 1300, p) - Math.abs(Math.sin(t * 5)) * 30 * p, 0.7, t, { sash: true, dir: -1, talk: 1, angry: true }); }
      if (t > ev.cancha - 0.1) C.pill(ctx, t, ev.cancha, 'hinchas de banfield', CX, 1120, '#7AE07A');
      return ['¿Por qué gallina?', 'la final del *66*'];
    },
    function cinco(ctx, t, a) {
      punch(ctx, t, [ev.vengo, ev.cinco, ev.mamerto, ev.mano]);
      C.bg(ctx, '#7A0E18', '#1A0408'); speed(ctx, t);
      hen(ctx, lerp(-200, 300, out(t, a, 0.4)), 1220, 1.05, t, { sash: true, crown: t > ev.vengo, talk: Math.abs(Math.sin(t * 9)) * 0.7 });
      C.pill(ctx, t, ev.gallardo, 'era gallardo', 760, 660, '#FFD22E');
      const n = t > ev.cinco - 0.3 ? Math.min(5, 1 + Math.floor((t - ev.cinco + 0.3) / 0.22)) : 0;
      if (n) C.text(ctx, String(n), 760, 880, { size: 200 * pop(t, ev.cinco - 0.3 + (n - 1) * 0.22, 0.25), color: '#FFD22E', stroke: '#0b1030', strokeW: 14 });
      for (let i = 0; i < n; i++) { const t0 = ev.cinco - 0.3 + i * 0.22, s = pop(t, t0, 0.3), x = 600 + (i % 3) * 120, y = 1000 + Math.floor(i / 3) * 130;
        ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 6 + i) * 0.1); G.ellipse(ctx, 0, 0, 50, 50, { fill: '#2A4AA0', lw: 5, seed: 310 + i }); G.rrect(ctx, -50, -12, 100, 24, 6, { fill: '#F2C230', lw: 0, seed: 316 + i });
        G.line(ctx, [[-40, -40], [40, 40]], { color: RED, lw: 12, seed: 320 + i }); G.line(ctx, [[40, -40], [-40, 40]], { color: RED, lw: 12, seed: 326 + i }); ctx.restore(); }
      if (t > ev.mano - 0.1) C.pill(ctx, t, ev.mano, 'series seguidas', 740, 1255, '#fff');
      return ['Eliminó a Boca', '*5 veces* seguidas'];
    },
    function madrid(ctx, t, a) {
      punch(ctx, t, [ev.madrid, ev.tres, ev.superclasico]);
      C.bg(ctx, '#3A1A4A', '#8A2A5A');
      for (let i = 0; i < 24; i++) { const p = ((t - a) * 0.6 + i / 24) % 1; ctx.save(); ctx.translate((i * 61) % 1080, 560 + p * 800); ctx.rotate(t * 3 + i); G.rrect(ctx, -9, -14, 18, 28, 4, { fill: [RED, '#fff', '#FFD22E'][i % 3], lw: 0, seed: 300 + i }); ctx.restore(); }
      hen(ctx, 300, 1220 - Math.abs(Math.sin(t * 4)) * 40, 1.0, t, { sash: true, crown: true, talk: Math.abs(Math.sin(t * 9)) * 0.7 });
      cup(ctx, 760, 900, 1.1 * pop(t, ev.madrid - 0.2, 0.4), t);
      C.pill(ctx, t, ev.madrid, 'madrid · bernabéu', 760, 660, '#FFD22E');
      if (t > ev.tres - 0.1) BIG(ctx, t, ev.tres, 'RIVER 3 - 1 BOCA', CX, 1180, '#fff', 84);
      if (t > ev.superclasico - 0.1) C.pill(ctx, t, ev.superclasico, 'el más importante de la historia', CX, 1270, RED);
      return ['La final de Madrid:', '*3 a 1*'];
    },
    function cierre(ctx, t, a) {
      punch(ctx, t, [ev.trece, ev.paternidad, ev.putean]);
      C.bg(ctx, '#2A3A6A', '#0A1030');
      ctx.save(); ctx.globalAlpha = 0.3; G.rrect(ctx, -20, 560, 1120, 820, 0, { fill: RED, lw: 0, seed: 330 }); ctx.restore();
      const yell = t > ev.putean - 0.1;
      hen(ctx, CX - 180, 1240, 1.15 * pop(t, a, 0.5), t, { sash: true, crown: true, talk: Math.abs(Math.sin(t * 9)) * (yell ? 1 : 0.5), angry: yell });
      if (t > ev.paternidad - 0.3) chick(ctx, lerp(1250, 720, out(t, ev.paternidad - 0.3, 0.5)), 1250, 1.1, t, { cry: true });
      if (t < ev.agustin6 - 0.1) {
        C.pill(ctx, t, ev.historial, 'mano a mano', CX, 640, '#FFD22E');
        if (t > ev.trece - 0.2) { C.count(ctx, t, ev.trece - 0.2, 13, CX - 150, 800, { size: 130, color: '#FF6A6A' }); C.text(ctx, '-', CX, 790, { size: 110 }); C.count(ctx, t, ev.trece - 0.2, 8, CX + 150, 800, { size: 130, color: '#7AB0FF' }); }
        if (t > ev.paternidad - 0.1) BIG(ctx, t, ev.paternidad, 'PATERNIDAD', CX, 920, '#FFD22E', 110);
      } else C.pill(ctx, t, ev.agustin6 - 0.1, 'pedido de agustín y loncho', CX, 680, '#FFD22E');
      if (yell) for (let i = 0; i < 5; i++) { const p = ((t - ev.putean) * 0.9 + i / 5) % 1; C.text(ctx, '#@%!', 960 - p * 220, 820 + (i * 70) % 260, { size: 54, color: '#7AB0FF', alpha: 1 - p * 0.5, stroke: '#0b1030', strokeW: 8 }); }
      return [yell ? 'Me voy, que' : 'River le gana', yell ? '*me putean*' : 'el historial *13 a 8*'];
    },
  ], { zoom: 0.1 });
})();
