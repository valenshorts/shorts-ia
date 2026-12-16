// Rana incubadora gástrica (Rheobatrachus): se tragaba los huevos, apagaba el ácido y paría a los hijos por la boca. Extinta.
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530). Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    rana: cue(0, 'rana'), vomitaba: cue(0, 'vomitaba'), hijos: cue(0, 'hijos'),
    australia: cue(1, 'australia'), tragaba: cue(1, 'tragaba'), decenas: cue(1, 'decenas'),
    digerirlos: cue(2, 'digerirlos'), acido: cue(2, 'ácido'), apagaba: cue(2, 'apagaba'),
    seis: cue(3, 'seis'), pibes: cue(3, 'pibes'), respirar: cue(3, 'respirar'),
    boca: cue(4, 'boca'), saltando: cue(4, 'saltando'), vomito: cue(4, 'vómito'),
    setenta: cue(5, 'setenta'), ochenta: cue(5, 'ochenta'), extinta: cue(5, 'extinta'),
    cientificos: cue(6, 'científicos'), clones: cue(6, 'clones'), prioridades: cue(6, 'prioridades'),
    vieja: cue(7, 'vieja'), nueve: cue(7, 'nueve'), vomito2: cue(7, 'vomitó'), gil: cue(7, 'gil'),
  };
  const INK = '#0b1030', FROG = '#8A9A5B', FROG2 = '#5E6B3A', BELLY = '#E8E0B8';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };

  function arroyo(ctx, t) {
    C.bg(ctx, '#CFEFD8', '#8FCB9E');
    G.poly(ctx, [[-60, 1180], [1140, 1180], [1140, 1600], [-60, 1600]], { fill: '#6AB8C8', lw: 6, seed: 40 });
    for (let i = 0; i < 6; i++) G.ellipse(ctx, 120 + i * 180, 1180 + (i % 2) * 20, 90, 30, { fill: '#9A9A8A', lw: 5, seed: 41 + i });
    for (let i = 0; i < 8; i++) { const x = ((i * 151 + t * 50) % 1200) - 60; G.line(ctx, [[x, 1240 + (i * 37) % 120], [x + 50, 1232 + (i * 37) % 120]], { color: 'rgba(255,255,255,0.7)', lw: 5, seed: 50 + i }); }
  }
  // la rana de frente. o: panza (0..1 inflada), boca (0..1 abierta), xray (ver adentro: 'huevos'|'pibes'), mood, gris
  function rana(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const pz = o.panza || 0, col = o.gris ? '#9A9A9A' : FROG, col2 = o.gris ? '#6E6E6E' : FROG2;
    for (const d of [-1, 1]) { G.limb(ctx, [[d * 120, 80], [d * 210, 140], [d * 180, 190]], { color: col2, lw: 26, ink: '#1A2010', outline: 3, seed: 60 + d });
      G.ellipse(ctx, d * 190, 195, 40, 16, { fill: col2, lw: 4, seed: 62 + d }); }
    const bw = 170 + 70 * pz, bh = 150 + 60 * pz;
    G.ellipse(ctx, 0, 40, bw, bh, { fill: col, lw: 8, seed: 64 });
    G.ellipse(ctx, 0, 70, bw * 0.7, bh * 0.68, { fill: o.gris ? '#C8C8C8' : BELLY, lw: 5, seed: 65 });
    if (o.xray) { ctx.save(); ctx.globalAlpha = 0.9; G.ellipse(ctx, 0, 80, bw * 0.55, bh * 0.5, { fill: '#F4B8B8', lw: 5, seed: 66 }); ctx.restore();
      for (let k = 0; k < 7; k++) { const an = k * 0.9 + t * (o.xray === 'pibes' ? 2 : 0.6), r = 30 + (k % 3) * 22;
        const px = Math.cos(an) * r * (bw / 170), py = 80 + Math.sin(an) * r * 0.7 * (bh / 150);
        if (o.xray === 'huevos') G.ellipse(ctx, px, py, 16, 16, { fill: '#FFFFF0', lw: 4, seed: 67 + k });
        else { G.ellipse(ctx, px, py, 22, 16, { fill: '#6E7E4A', lw: 4, seed: 67 + k }); G.ellipse(ctx, px + 8, py - 6, 5, 5, { fill: '#111', lw: 0, seed: 80 + k }); } } }
    // cabeza con ojos arriba
    G.ellipse(ctx, 0, -110, 150, 90, { fill: col, lw: 8, seed: 90 });
    for (const d of [-1, 1]) { G.ellipse(ctx, d * 80, -185, 48, 48, { fill: col, lw: 7, seed: 91 + d });
      G.ellipse(ctx, d * 80, -185, 30, 30, { fill: '#FFF6D0', lw: 4, seed: 93 + d });
      if (o.mood === 'dead') { G.line(ctx, [[d * 80 - 14, -199], [d * 80 + 14, -171]], { lw: 6, seed: 95 + d }); G.line(ctx, [[d * 80 + 14, -199], [d * 80 - 14, -171]], { lw: 6, seed: 97 + d }); }
      else G.ellipse(ctx, d * 80 + 4, -182, 13, 15, { fill: '#111', lw: 0, seed: 99 + d }); }
    if (o.mood === 'smug') for (const d of [-1, 1]) G.line(ctx, [[d * 110, -238], [d * 50, -226]], { lw: 7, seed: 101 + d });
    if (o.mood === 'tired') for (const d of [-1, 1]) G.line(ctx, [[d * 110, -220], [d * 50, -220]], { lw: 7, seed: 103 + d });
    const b = o.boca || 0;
    if (b > 0.05) G.ellipse(ctx, 0, -70, 110 * (0.5 + 0.5 * b), 60 * b, { fill: '#5A1A28', lw: 7, seed: 105 });
    else G.line(ctx, [[-110, -75], [0, -60], [110, -75]], { lw: 7, seed: 106 });
    if (o.sudor) for (let k = 0; k < 2; k++) { const p = ((t * 1.2) + k / 2) % 1; G.ellipse(ctx, 140 + k * 30, -150 + p * 120, 9, 13, { fill: '#7FD4FF', lw: 2, seed: 107 + k, alpha: 1 - p }); }
    ctx.restore();
  }
  // ranita que sale saltando de la boca: arco desde (x0,y0)
  function ranita(ctx, x0, y0, t, t0, k) {
    const p = clamp((t - t0) / 0.9); if (p <= 0) return;
    const x = x0 + (k % 2 ? 1 : -1) * (120 + k * 40) * p, y = y0 - Math.sin(p * Math.PI) * 260 + p * 380;
    rana(ctx, x, y, 0.18, t, { boca: 0.2 });
  }

  C.film([
    function hook(ctx, t, a) {
      arroyo(ctx, t);
      const b = t > ev.vomitaba - 0.2 ? 0.6 + 0.4 * Math.abs(Math.sin(t * 6)) : 0.1;
      rana(ctx, CX, 1060, 1.15 * pop(t, a - 0.4, 0.4), t, { boca: b, mood: 'smug', panza: 0.3 });
      for (let k = 0; k < 4; k++) ranita(ctx, CX, 920, t, ev.vomitaba - 0.1 + k * 0.35, k);
      if (t > ev.vomitaba) for (let k = 0; k < 3; k++) G.line(ctx, [[CX - 50 + k * 50, 960], [CX - 70 + k * 70, 860]], { color: '#B8E070', lw: 8, seed: 110 + k });
      return ['El bicho más hdp #8', 'Esta hija de p#ta *vomitaba a los hijos*'];
    },
    function traga(ctx, t, a) {
      arroyo(ctx, t);
      // huevos que vuelan a la boca
      const swallow = out(t, ev.tragaba - 0.2, 1.2);
      for (let k = 0; k < 8; k++) { const p = clamp(swallow * 1.4 - k * 0.07); if (p >= 1) continue;
        G.ellipse(ctx, lerp(120 + k * 110, CX, p), lerp(1230, 960, p) - Math.sin(p * Math.PI) * 120, 22, 22, { fill: '#FFFFF0', lw: 4, seed: 120 + k }); }
      rana(ctx, CX, 1060, 1.0, t, { boca: swallow < 1 ? 0.7 : 0.1, panza: 0.3 * swallow, xray: swallow >= 1 ? 'huevos' : null, mood: 'smug' });
      if (t > ev.australia) C.cartel(ctx, t, ev.australia, 'AUSTRALIA', 280, 660, { col: '#E8743A', size: 52 });
      if (t > ev.decenas) C.pill(ctx, t, ev.decenas, 'decenas de huevos', 790, 660, '#19B8B2');
      return ['Se tragaba', '*los huevos*'];
    },
    function acido(ctx, t, a) {
      C.bg(ctx, '#FFE3E3', '#F4B8B8');
      rana(ctx, 380, 1080, 0.95, t, { xray: 'huevos', panza: 0.35 });
      // la llave del ácido: ON → OFF
      const off = out(t, ev.apagaba - 0.2, 0.3);
      G.rrect(ctx, 720, 820, 220, 320, 26, { fill: '#2A2F5A', lw: 7, seed: 130 });
      G.rrect(ctx, 790, lerp(860, 1010, off), 80, 100, 16, { fill: off > 0.5 ? '#E8324A' : '#5CFF9A', lw: 6, seed: 131 });
      C.text(ctx, off > 0.5 ? 'OFF' : 'ON', 830, 1190, { size: 56, color: off > 0.5 ? '#E8324A' : '#5CFF9A', stroke: INK, strokeW: 8, libre: false });
      if (t > ev.acido) C.pill(ctx, t, ev.acido, 'ácido de la panza', 830, 760, '#0b1030');
      if (t < ev.apagaba) for (let k = 0; k < 4; k++) { const p = ((t * 1.6) + k / 4) % 1; G.ellipse(ctx, 330 + k * 30, 1000 + p * 120, 8, 12, { fill: `rgba(170,255,90,${1 - p})`, lw: 2, seed: 132 + k }); }
      return ['La panza', '*se apagaba*'];
    },
    function semanas(ctx, t, a) {
      arroyo(ctx, t);
      const g = out(t, a, 3.0);
      rana(ctx, CX, 1030, 1.0, t, { panza: g, xray: 'pibes', mood: 'tired', sudor: t > ev.respirar });
      // contador de semanas
      const n = Math.min(6, 1 + Math.floor(out(t, ev.seis - 0.3, 1.5) * 6));
      if (t > ev.seis - 0.3) C.cartel(ctx, t, ev.seis - 0.3, `SEMANA ${n}`, 820, 640, { col: '#E8743A', size: 50 });
      if (t > ev.respirar) C.pill(ctx, t, ev.respirar, 'ni respirar podía', 260, 660, '#E8324A');
      return ['Seis semanas', 'con *los pibes adentro*'];
    },
    function vomito(ctx, t, a) {
      arroyo(ctx, t);
      const b = t > ev.boca - 0.1 ? 0.75 + 0.25 * Math.abs(Math.sin(t * 5)) : 0.1;
      rana(ctx, CX, 1060, 1.05, t, { boca: b, panza: lerp(1, 0.2, out(t, ev.saltando, 2)), mood: 'tired' });
      for (let k = 0; k < 6; k++) ranita(ctx, CX, 950, t, ev.saltando - 0.2 + k * 0.3, k);
      if (t > ev.vomito) C.cartel(ctx, t, ev.vomito, 'PARTO POR VÓMITO', CX, 640, { col: '#9AE070', size: 52 });
      return ['Y los paría', '*por la boca*'];
    },
    function extinta(ctx, t, a) {
      C.bg(ctx, '#D8D8D8', '#9A9A9A');
      const gone = out(t, ev.extinta - 0.3, 0.8);
      ctx.save(); ctx.globalAlpha = 1 - 0.55 * gone; rana(ctx, CX, 1080, 1.0, t, { gris: gone > 0.3, mood: gone > 0.5 ? 'dead' : 'tired' }); ctx.restore();
      if (t > ev.setenta) C.pill(ctx, t, ev.setenta, '1972: la descubren', CX, 620, '#19B8B2');
      if (t > ev.ochenta) C.pill(ctx, t, ev.ochenta, '1983: la última', CX, 700, '#0b1030');
      if (t > ev.extinta) BIG(ctx, t, ev.extinta, 'EXTINTA', CX, 1250, '#E8324A', 110);
      return ['Duró', '*diez años*'];
    },
    function clon(ctx, t, a) {
      C.bg(ctx, '#E6F6FF', '#B8DCF0');
      G.rrect(ctx, 80, 1150, 920, 40, 10, { fill: '#C8D0D8', lw: 6, seed: 140 });
      for (let k = 0; k < 3; k++) { G.rrect(ctx, 600 + k * 120, 920, 70, 230, 30, { fill: ['#9AE070', '#C88CFF', '#7FD4FF'][k], lw: 6, seed: 141 + k });
        const p = ((t * 0.9) + k / 3) % 1; G.ellipse(ctx, 635 + k * 120, 920 - p * 120, 10, 10, { fill: 'rgba(255,255,255,0.8)', lw: 2, seed: 145 + k, alpha: 1 - p }); }
      C.person(ctx, 300, 1320, 0.85 * pop(t, a, 0.4), { eyes: 'normal', mouth: 'smile', style: { shirt: '#FFFFFF' } });
      G.rrect(ctx, 400, 1000, 140, 150, 20, { fill: 'rgba(200,240,255,0.6)', lw: 6, seed: 150 });
      rana(ctx, 470, 1095, 0.25, t, { mood: 'smug' });
      if (t > ev.clones) C.pill(ctx, t, ev.clones, 'quieren clonarla', 760, 680, '#19B8B2');
      if (t > ev.prioridades) BIG(ctx, t, ev.prioridades, 'PRIORIDADES', 760, 800, '#E8324A', 72);
      return ['La quieren', '*revivir*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE7F0', '#F4C2D6');
      C.person(ctx, 330, 1320, 0.95 * pop(t, a, 0.4), { eyes: 'normal', mouth: 'wavy', brows: 'worried', style: { shirt: '#C88CFF', hairStyle: 'bun', hair: '#5A3A2A' } });
      if (t > ev.nueve && t < ev.gil) C.globo(ctx, t, ev.nueve, '¡9 MESES TE TUVE!', 360, 700, { size: 40 });
      rana(ctx, 790, 1160, 0.6 * pop(t, ev.vomito2 - 0.4, 0.4), t, { mood: 'smug', boca: t > ev.vomito2 ? 0.6 : 0.1 });
      if (t > ev.vomito2) C.pill(ctx, t, ev.vomito2, 'y no te vomitó', 790, 860, '#9AE070');
      if (t > ev.gil) BIG(ctx, t, ev.gil, 'AGRADECÉ', 360, 700, '#FFD22E', 90);
      return ['Tu vieja se queja...', '*y no te vomitó*'];
    },
  ], { titular: 'gsap' });
})();
