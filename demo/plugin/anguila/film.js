// La anguila europea: nadie la vio reproducirse; Freud abrió 400. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    misteriosa: cue(0, 'misteriosa'), nadie: cue(0, 'nadie'), reproducirse: cue(0, 'reproducirse'),
    aristoteles: cue(1, 'aristóteles'), barro: cue(1, 'barro'), carajo: cue(1, 'carajo'),
    pibe: cue(2, 'pibe'), cuatrocientas: cue(2, 'cuatrocientas'), testiculos: cue(2, 'testículos'), uno: cue(2, 'uno'), freud: cue(2, 'freud'),
    nadan: cue(3, 'nadan'), kilometros: cue(3, 'kilómetros'), sargazos: cue(3, 'sargazos'), atlantico: cue(3, 'atlántico'),
    ojos: cue(4, 'ojos'), estomago: cue(4, 'estómago'), comen: cue(4, 'comen'),
    crias: cue(5, 'crías'), europa: cue(5, 'europa'), hojitas: cue(5, 'hojitas'), anios: cue(5, 'años'),
    nadie2: cue(6, 'nadie'), huevos: cue(6, 'huevos'), satelites: cue(6, 'satélites'),
    ganaron: cue(7, 'ganaron'), alfajor: cue(7, 'alfajor'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  function mar(ctx, t, top = '#2A6C9A', bot = '#061A34') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 12; i++) { const p = ((t * (0.08 + (i % 3) * 0.03) + i * 0.17) % 1 + 1) % 1; G.ellipse(ctx, (i * 211) % 1080, 1450 - p * 1000, 7 + (i % 3) * 4, 7 + (i % 3) * 4, { fill: 'rgba(230,250,255,0.3)', lw: 3, seed: 30 + i }); }
  }
  // anguila: serpiente ondulante de cabeza (izquierda) a cola. o: { eyes (grande), len, mood }
  function anguila(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    const n = 14, L = o.len || 620, pts = [];
    for (let k = 0; k <= n; k++) { const u = k / n; pts.push([-L / 2 + u * L, Math.sin(t * 4 - u * 7) * 50 * u]); }
    G.line(ctx, pts, { color: '#2A2A1A', lw: 74, seed: 10 });
    G.line(ctx, pts, { color: o.silver ? '#B8C4D0' : '#7A7A3A', lw: 60, seed: 11 });
    G.line(ctx, pts.map(([px, py]) => [px, py + 12]), { color: o.silver ? '#E8ECF0' : '#C8B860', lw: 22, seed: 12 });
    G.ellipse(ctx, -L / 2, 0, 50, 36, { fill: o.silver ? '#B8C4D0' : '#7A7A3A', lw: 6, seed: 13 });
    const er = o.eyes ? 24 : 11;
    G.ellipse(ctx, -L / 2 - 14, -10, er, er, { fill: '#fff', lw: 4, seed: 14 }); G.ellipse(ctx, -L / 2 - 16, -9, er * 0.5, er * 0.5, { fill: '#111', lw: 0, seed: 15 });
    if (o.mood === 'smug') G.line(ctx, [[-L / 2 - 40, -36], [-L / 2 + 4, -28]], { lw: 5, seed: 16 });
    G.line(ctx, [[-L / 2 - 48, 14], [-L / 2 - 20, 18]], { lw: 5, seed: 17 });
    ctx.restore();
  }
  function lepto(ctx, x, y, s, t, seed) { // cría transparente con forma de hoja
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 2 + seed) * 0.2);
    G.poly(ctx, [[-70, 0], [0, -26], [70, 0], [0, 26]], { fill: 'rgba(220,245,255,0.45)', lw: 4, seed });
    G.ellipse(ctx, -54, -2, 6, 6, { fill: '#111', lw: 0, seed: seed + 1 }); ctx.restore();
  }
  function mapa(ctx, t, k) { // Atlántico esquemático: Europa a la derecha, América a la izquierda
    C.bg(ctx, '#2A7CB8', '#1A5A90');
    G.poly(ctx, [[-60, 560], [220, 560], [260, 760], [200, 960], [260, 1150], [160, 1380], [-60, 1380]], { fill: '#8AC07A', lw: 6, seed: 50 });
    G.poly(ctx, [[1140, 560], [820, 560], [760, 700], [860, 820], [800, 960], [900, 1100], [1140, 1100]], { fill: '#8AC07A', lw: 6, seed: 51 });
    C.text(ctx, 'EUROPA', 960, 760, { size: 44, color: '#2A4A1A', shadow: false, libre: false });
    // Sargazos
    ctx.save(); ctx.globalAlpha = 0.5 + 0.2 * Math.sin(t * 2); G.ellipse(ctx, 420, 1150, 150, 90, { fill: '#C8A040', lw: 5, seed: 52 }); ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      mar(ctx, t, '#1A2A4A', '#04060E');
      const [sx, sy] = shake(t, ev.misteriosa, 24);
      ctx.save(); ctx.translate(sx, sy);
      C.glow(ctx, CX, 1000, 420, '120,160,255', 0.25);
      anguila(ctx, CX + 40, 1000, 1.25, t, { mood: 'smug' });
      ctx.restore();
      BIG(ctx, t, ev.misteriosa, '???', CX, 700, '#FFD22E', 150);
      if (t > ev.nadie) C.pill(ctx, t, ev.nadie, 'nadie la vio', CX, 1280, '#E8324A');
      return ['Nadie la vio nunca', 'Esta hija de p#ta *se esconde*'];
    },
    function aristoteles(ctx, t, a) {
      C.bg(ctx, '#F4E8C8', '#E8D0A0');
      for (let i = 0; i < 4; i++) G.rrect(ctx, 80 + i * 270, 560, 60, 700, 8, { fill: '#F4F1EA', lw: 6, seed: 60 + i });
      G.poly(ctx, [[-60, 1230], [1140, 1220], [1140, 2000], [-60, 2000]], { fill: '#7A5A3A', lw: 6, seed: 65 });
      C.person(ctx, 300, 1300, 0.95 * pop(t, a, 0.4), { eyes: 'normal', mouth: 'smirk', facialHair: 'beard', style: { shirt: '#F4F1EA', hair: '#E6E6E6', facialHair: 'beard', outfit: 'tee' } });
      const p = out(t, ev.barro, 0.8);
      G.ellipse(ctx, 760, 1230, 180, 50, { fill: '#5A3A22', lw: 6, seed: 66 });
      if (p > 0) anguila(ctx, 760, 1230 - 140 * p, 0.45, t, {});
      C.pill(ctx, t, ev.aristoteles, 'Aristóteles', 300, 700, '#19B8B2');
      BIG(ctx, t, ev.barro, 'DEL BARRO', 760, 860, '#7A5A3A', 90);
      return ['Aristóteles decía', 'que nacían del *barro*'];
    },
    function freud(ctx, t, a) {
      C.bg(ctx, '#E8E0D0', '#C8B8A0');
      G.rrect(ctx, 60, 1100, 960, 60, 10, { fill: '#7A4A22', lw: 6, seed: 70 });
      const n = t < ev.cuatrocientas ? 0 : Math.min(400, Math.round(400 * out(t, ev.cuatrocientas, 1.6)));
      for (let i = 0; i < Math.min(8, Math.ceil(n / 50)); i++) anguila(ctx, 640 + (i % 2) * 60, 1080 - i * 40, 0.32, 0, { len: 600 });
      if (n) C.text(ctx, String(n), 820, 760, { size: 120, color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      const isF = t > ev.freud;
      C.person(ctx, 260, 1300, 0.95 * pop(t, a, 0.4), { eyes: t > ev.uno ? 'wide' : 'focus', mouth: t > ev.uno ? 'o' : 'flat', brows: 'worried', style: { shirt: '#3A3A4A', hair: '#2B211E', facialHair: isF ? 'beard' : undefined, glasses: isF ? 'round' : undefined } });
      if (t > ev.testiculos && !isF) C.pill(ctx, t, ev.testiculos, 'buscaba los huevos', 640, 900, '#E8324A');
      if (isF) C.text(ctx, 'FREUD', 640, 920, { size: 110 * pop(t, ev.freud, 0.35), color: '#E8324A', stroke: '#fff', strokeW: 12 });
      C.pill(ctx, t, ev.pibe, '1876, 20 años', 260, 640, '#19B8B2');
      return ['Un pibe abrió 400', 'y no encontró *ni uno*'];
    },
    function viaje(ctx, t, a) {
      mapa(ctx, t);
      const p = out(t, ev.nadan - 0.2, 2.6);
      const path = (u) => [lerp(820, 420, u), 900 + Math.sin(u * Math.PI) * 150 + u * 250];
      ctx.save(); ctx.setLineDash([22, 18]); ctx.strokeStyle = '#FFD22E'; ctx.lineWidth = 8; ctx.beginPath();
      for (let k = 0; k <= 30; k++) { const u = (k / 30) * p, [px, py] = path(u); k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.stroke(); ctx.restore();
      const [ax, ay] = path(p); anguila(ctx, ax, ay, 0.22, t, {});
      if (t > ev.kilometros) C.text(ctx, 'MILES DE KM', CX, 680, { size: 90 * pop(t, ev.kilometros, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      C.pill(ctx, t, ev.sargazos, 'Mar de los Sargazos', 420, 1290, '#C8A040');
      return ['Nadan miles de km', 'hasta los *Sargazos*'];
    },
    function cambio(ctx, t, a) {
      mar(ctx, t, '#1A3A6A', '#04081A');
      const big = out(t, ev.ojos, 0.6) > 0.5;
      anguila(ctx, CX + 60, 950, 1.25 * pop(t, a, 0.4), t, { eyes: big, silver: big });
      if (t > ev.estomago) { const k = pop(t, ev.estomago, 0.3); ctx.save(); ctx.translate(CX + 80, 1180); ctx.scale(k, k);
        G.ellipse(ctx, 0, 0, 70, 46, { fill: '#FFB0A0', lw: 5, seed: 80, alpha: 1 - out(t, ev.estomago + 0.3, 1.2) * 0.8 }); G.line(ctx, [[-100, -70], [100, 70]], { color: '#E8324A', lw: 12, seed: 81 }); ctx.restore(); }
      C.pill(ctx, t, ev.ojos, 'ojos gigantes', 300, 700, '#FFD22E');
      BIG(ctx, t, ev.comen, 'NO COMEN NADA', CX, 1300, '#E8324A', 76);
      return ['Se les deshace', 'el *estómago*'];
    },
    function crias(ctx, t, a) {
      mapa(ctx, t);
      for (let i = 0; i < 9; i++) { const p = (((t - a) * 0.12 + i / 9) % 1); lepto(ctx, lerp(440, 880, p) + Math.sin(i * 3) * 50, lerp(1130, 760, p) + Math.cos(i * 2) * 60, 0.9 * pop(t, ev.crias + i * 0.08, 0.3), t, 90 + i * 3); }
      C.pill(ctx, t, ev.hojitas, 'hojitas transparentes', CX, 680, '#9AD8F0');
      BIG(ctx, t, ev.anios, 'AÑOS', 300, 860, '#FFD22E', 110);
      return ['Las crías vuelven', 'como *hojitas*'];
    },
    function nadie(ctx, t, a) {
      C.space(ctx, t);
      C.earth(ctx, CX, 1180, 260 * pop(t, a, 0.5), t);
      const ang = (t - a) * 0.8;
      ctx.save(); ctx.translate(CX + Math.cos(ang) * 380, 1180 + Math.sin(ang) * 140 - 80); ctx.rotate(ang);
      G.rrect(ctx, -30, -24, 60, 48, 6, { fill: '#C8CCD8', lw: 5, seed: 100 }); G.rrect(ctx, -110, -14, 70, 28, 4, { fill: '#3A6AB0', lw: 4, seed: 101 }); G.rrect(ctx, 40, -14, 70, 28, 4, { fill: '#3A6AB0', lw: 4, seed: 102 }); ctx.restore();
      if (t > ev.satelites) C.text(ctx, '¿?', CX, 1100, { size: 140 * pop(t, ev.satelites, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 14 });
      BIG(ctx, t, ev.nadie2, 'NADIE LA VIO', CX, 700, '#E8324A', 100);
      return ['Ni con *satélites*', 'la vieron poner huevos'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F4D0A0');
      const vs = t > ev.alfajor - 0.5;
      if (!vs) { anguila(ctx, CX, 1000, 1.0, t, { mood: 'smug' }); BIG(ctx, t, ev.ganaron, 'ARISTÓTELES 0', CX, 700, '#E8324A', 64); BIG(ctx, t, ev.ganaron + 0.4, 'FREUD 0', CX, 790, '#E8324A', 64); }
      else { C.person(ctx, 380, 1300, 0.95 * pop(t, ev.alfajor - 0.5, 0.4), { eyes: 'wide', mouth: 'grin', sweat: true, style: { shirt: '#19B8B2' } });
        G.rrect(ctx, 520, 1000, 120, 50, 20, { fill: '#5A3A22', lw: 5, seed: 110 }); for (let i = 0; i < 5; i++) G.ellipse(ctx, 440 + i * 20, 960 + (i % 2) * 10, 5, 5, { fill: '#5A3A22', lw: 0, seed: 111 + i });
        anguila(ctx, 800, 1150, 0.4, t, { mood: 'smug' });
        BIG(ctx, t, ev.alfajor, 'TE VIERON', CX, 700, '#FFD22E', 100); }
      return ['Le ganó a Freud', 'y vos ni con el *alfajor*'];
    },
  ]);
})();
