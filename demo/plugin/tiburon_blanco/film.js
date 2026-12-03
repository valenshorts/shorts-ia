// El tiburón blanco (pedido de Indominus). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    indominus: cue(0, 'indominus'), gladiador: cue(0, 'gladiador'), tiburon0: cue(0, 'tiburón'), cesar: cue(0, 'césar'),
    nadar: cue(1, 'nadar'), quieto: cue(1, 'quieto'), branquias: cue(1, 'branquias'), sillon: cue(1, 'sillón'),
    sensores: cue(2, 'sensores'), electricidad: cue(2, 'electricidad'), arena: cue(2, 'arena'), seguir: cue(2, 'seguir'),
    trescientos: cue(3, 'trescientos'), miles: cue(3, 'miles'), dentista: cue(3, 'dentista'),
    orcas: cue(4, 'orcas'), sudafrica: cue(4, 'sudáfrica'), higado: cue(4, 'hígado'), palos: cue(4, 'palos'),
    setenta: cue(5, 'setenta'), indominus5: cue(5, 'indominus'), coliseo: cue(5, 'coliseo'), pancho: cue(5, 'pancho'),
  };
  const SK = '#7A8A9A', SD = '#2A3440';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function sea(ctx, t, top = '#1E6AA8', bot = '#041C3A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = 0.07; ctx.fillStyle = '#BFF0FF'; ctx.beginPath(); const x = 120 + i * 220 + Math.sin(t * 0.6 + i) * 30; ctx.moveTo(x, 520); ctx.lineTo(x + 60, 520); ctx.lineTo(x + 200, 1360); ctx.lineTo(x + 80, 1360); ctx.fill(); ctx.restore(); }
    for (let i = 0; i < 14; i++) { const p = (t * 0.25 + i * 0.137) % 1; const x = (i * 83.7) % 1080 + Math.sin(t * 2 + i) * 10, y = 1340 - p * 780; ctx.save(); ctx.globalAlpha = 0.5 * (1 - p); ctx.strokeStyle = '#CFF6FF'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, Math.max(0, 6 + (i % 3) * 4), 0, 7); ctx.stroke(); ctx.restore(); }
  }
  // tiburón blanco mirando a la derecha. o: { mood, jaw 0..1, helmet, flip, rot }
  function shark(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s * (o.flip ? -1 : 1), s);
    const tw = Math.sin(t * (o.fast ? 6 : 2.4)) * 0.22;
    ctx.save(); ctx.translate(-300, 0); ctx.rotate(tw); G.poly(ctx, [[0, 0], [-170, -130], [-130, 0], [-170, 120]], { fill: SK, lw: 6, seed: 910 }); ctx.restore();
    G.poly(ctx, [[-300, -10], [-120, -100], [160, -95], [330, -20], [340, 20], [160, 95], [-120, 80], [-300, 15]], { fill: SK, lw: 7, seed: 911 });
    G.poly(ctx, [[-40, -92], [10, -190], [70, -94]], { fill: SK, lw: 6, seed: 912 });
    G.poly(ctx, [[20, 70], [-40, 160], [100, 80]], { fill: SK, lw: 6, seed: 913 });
    G.poly(ctx, [[-260, 20], [160, 20], [320, 6], [334, 22], [160, 90], [-120, 78], [-280, 18]], { fill: '#F4F4F4', lw: 0, seed: 914 });
    for (let k = 0; k < 4; k++) G.line(ctx, [[120 + k * 22, -36], [130 + k * 22, 26]], { color: SD, lw: 4, seed: 950 + k });
    const jaw = o.jaw || 0;
    if (jaw > 0.05) { G.poly(ctx, [[200, 30], [340, 20], [330, 30 + 70 * jaw], [210, 60 + 40 * jaw]], { fill: '#8A2A3A', lw: 5, seed: 958 });
      for (let k = 0; k < 6; k++) { G.poly(ctx, [[220 + k * 20, 28], [230 + k * 20, 48], [240 + k * 20, 26]], { fill: '#fff', lw: 2, seed: 970 + k }); G.poly(ctx, [[220 + k * 18, 56 + 40 * jaw], [229 + k * 18, 36 + 40 * jaw], [238 + k * 18, 54 + 40 * jaw]], { fill: '#fff', lw: 2, seed: 980 + k }); } }
    else G.line(ctx, [[220, 40], [290, 46], [334, 26]], { lw: 6, seed: 962 });
    const m = o.mood || 'smug';
    G.ellipse(ctx, 250, -30, 16, m === 'shock' ? 20 : 14, { fill: '#111', lw: 3, seed: 960 });
    if (m === 'angry' || m === 'smug') G.line(ctx, [[225, -58], [278, -44]], { lw: 6, seed: 961 });
    if (o.helmet) { G.poly(ctx, [[150, -90], [210, -150], [300, -120], [320, -50], [160, -60]], { fill: '#D8A830', lw: 6, seed: 990 }); G.poly(ctx, [[200, -150], [240, -220 + Math.sin(t * 6) * 6], [270, -140]], { fill: '#E04040', lw: 5, seed: 991 }); }
    ctx.restore();
  }
  function orca(ctx, x, y, s, t, o = {}) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s); const tw = Math.sin(t * 4) * 0.2;
    ctx.save(); ctx.translate(-280, 0); ctx.rotate(tw); G.poly(ctx, [[0, 0], [-120, -90], [-80, 0], [-120, 90]], { fill: '#111', lw: 6, seed: 1000 }); ctx.restore();
    G.ellipse(ctx, 0, 0, 300, 110, { fill: '#121418', lw: 7, seed: 1001 });
    G.poly(ctx, [[-30, -100], [10, -260], [60, -100]], { fill: '#121418', lw: 6, seed: 1002 });
    G.ellipse(ctx, 40, 60, 200, 46, { fill: '#F4F4F4', lw: 0, seed: 1003 }); G.ellipse(ctx, 170, -40, 50, 22, { fill: '#F4F4F4', lw: 0, seed: 1004 });
    G.ellipse(ctx, 150, -30, 10, 10, { fill: '#000', lw: 0, seed: 1005 });
    G.line(ctx, [[220, 30], [290, 20]], { color: '#F4F4F4', lw: 5, seed: 1006 });
    ctx.restore(); }

  C.film([
    function hook(ctx, t, a) {
      sea(ctx, t);
      const sx = lerp(-300, CX - 40, out(t, a, 1.0));
      shark(ctx, sx, 1000 + Math.sin(t * 2) * 12, 1.0, t, { helmet: t > ev.gladiador - 0.1, jaw: t > ev.cesar ? Math.abs(Math.sin(t * 6)) * 0.8 : 0 });
      C.pill(ctx, t, ev.indominus, 'pedido de indominus', CX, 640, '#FFD22E');
      if (t > ev.gladiador - 0.1 && t < ev.cesar) BIG(ctx, t, ev.gladiador, 'GLADIADOR ROMANO', CX, 760, '#fff', 74);
      if (t > ev.cesar - 0.1) BIG(ctx, t, ev.cesar, '¡AVE, CÉSAR!', CX, 760, '#FFD22E', 96);
      return ['Pará de scrollear, sorete:', 'el *tiburón blanco*'];
    },
    function nadar(ctx, t, a) {
      sea(ctx, t);
      const stop = t > ev.quieto - 0.2 && t < ev.sillon;
      const loop = ((t - a) * 260) % 1500 - 300;
      shark(ctx, stop ? CX : loop, 980, 0.8, t, { fast: !stop, mood: stop ? 'shock' : 'smug' });
      if (stop) BIG(ctx, t, ev.quieto, 'SE AHOGA', CX, 760, '#FF8A8A', 100);
      if (t > ev.branquias - 0.2 && t < ev.sillon) { for (let i = 0; i < 4; i++) { ctx.save(); ctx.globalAlpha = 0.8; G.line(ctx, [[CX + 60 + i * 18, 940], [CX + 70 + i * 18, 1010]], { color: '#FF5A5A', lw: 6, seed: 1010 + i }); ctx.restore(); } C.pill(ctx, t, ev.branquias, 'sin agua en las branquias', CX, 1200, '#FFB0C0'); }
      if (!stop) C.pill(ctx, t, ev.nadar, 'no puede parar de nadar', CX, 650, '#FFD22E');
      if (t > ev.sillon - 0.2) { const s = pop(t, ev.sillon - 0.2, 0.4); ctx.save(); ctx.translate(CX, 1220); ctx.scale(s, s); G.rrect(ctx, -180, -60, 360, 100, 30, { fill: '#9A5A3A', lw: 6, seed: 1020 }); G.rrect(ctx, -200, -110, 60, 150, 26, { fill: '#8A4A2A', lw: 6, seed: 1021 }); G.rrect(ctx, 140, -110, 60, 150, 26, { fill: '#8A4A2A', lw: 6, seed: 1022 }); ctx.restore(); BIG(ctx, t, ev.sillon, 'Y VOS AHÍ', CX, 780, '#fff', 90); }
      return ['No puede', 'dejar de *nadar*'];
    },
    function sensores(ctx, t, a) {
      sea(ctx, t, '#0E3A6A', '#020818');
      G.poly(ctx, [[-60, 1180], [1140, 1170], [1140, 2000], [-60, 2000]], { fill: '#D8C090', lw: 6, seed: 1030 });
      shark(ctx, 380, 900, 0.75, t, { mood: 'angry' });
      // pez escondido en la arena con corazón que late
      const beat = 1 + 0.25 * Math.max(0, Math.sin(t * 8));
      if (t > ev.arena - 0.3) { G.ellipse(ctx, 820, 1190, 70, 26, { fill: '#C8A870', lw: 5, seed: 1031 }); G.ellipse(ctx, 800, 1176, 8, 8, { fill: '#111', lw: 0, seed: 1032 }); }
      if (t > ev.electricidad - 0.2) { ctx.save(); ctx.translate(830, 1170); ctx.scale(beat, beat); G.heart(ctx, 0, 0, 2, { fill: '#FF5A7A', seed: 1033 }); ctx.restore();
        for (let i = 0; i < 4; i++) { const r = ((t * 120 + i * 60) % 240); ctx.save(); ctx.globalAlpha = 1 - r / 240; ctx.strokeStyle = '#FFE04A'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(830, 1170, Math.max(0, r), Math.PI, Math.PI * 2); ctx.stroke(); ctx.restore(); } }
      C.pill(ctx, t, ev.sensores, 'sensores en el hocico', CX, 650, '#FFD22E');
      if (t > ev.electricidad - 0.1 && t < ev.seguir) BIG(ctx, t, ev.electricidad, 'DETECTA LATIDOS', CX, 760, '#FFE04A', 80);
      if (t > ev.seguir - 0.1) BIG(ctx, t, ev.seguir, 'TE DEJARON DE SEGUIR', CX, 760, '#FF8A8A', 66);
      return ['Detecta la *electricidad*', 'de un corazón'];
    },
    function dientes(ctx, t, a) {
      sea(ctx, t);
      shark(ctx, 420, 1000, 1.05, t, { jaw: 0.6 + 0.3 * Math.sin(t * 3), mood: 'angry' });
      C.count(ctx, t, ev.trescientos - 0.2, 300, 800, 690, { suf: ' DIENTES', size: 70 });
      if (t > ev.miles - 0.2) { for (let i = 0; i < 12; i++) { const p = ((t - ev.miles) * 0.7 + i * 0.083) % 1; ctx.save(); ctx.translate(560 + (i * 47) % 300, 900 + p * 400); ctx.rotate(t * 3 + i); G.poly(ctx, [[-12, 10], [0, -20], [12, 10]], { fill: '#fff', lw: 3, seed: 1040 + i }); ctx.restore(); } C.pill(ctx, t, ev.miles, 'miles en su vida', 800, 800, '#FFD22E'); }
      if (t > ev.dentista - 0.2) { const s = pop(t, ev.dentista - 0.2, 0.4); ctx.save(); ctx.translate(820, 1180); ctx.scale(s, s); G.poly(ctx, [[-50, -60], [50, -60], [40, 30], [20, 70], [0, 30], [-20, 70], [-40, 30]], { fill: '#F4F0D8', lw: 6, seed: 1060 }); G.ellipse(ctx, 18, -20, 12, 12, { fill: '#5A4A2A', lw: 0, seed: 1061 }); ctx.restore(); }
      return ['Unos *300 dientes*', 'y los cambia toda la vida'];
    },
    function orcas(ctx, t, a) {
      sea(ctx, t, '#2A4A7A', '#061428');
      const flee = t > ev.palos - 0.3 ? out(t, ev.palos - 0.3, 0.8) : 0;
      shark(ctx, lerp(360, 1400, flee), 1060, 0.7, t, { mood: 'shock', fast: true });
      orca(ctx, lerp(1400, 760, out(t, ev.orcas - 0.3, 0.8)), 820 + Math.sin(t * 2) * 10, 0.75, t, { flip: true });
      C.pill(ctx, t, ev.sudafrica, 'sudáfrica', CX, 650, '#FFD22E');
      if (t > ev.higado - 0.2 && t < ev.palos) { const s = pop(t, ev.higado - 0.2, 0.4); ctx.save(); ctx.translate(560, 1220); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 80, 46, { fill: '#8A2A2A', lw: 6, seed: 1070 }); ctx.restore(); C.pill(ctx, t, ev.higado, 'le comen el hígado', 560, 1120, '#FFB0C0'); }
      if (t > ev.palos - 0.1) BIG(ctx, t, ev.palos, 'EL REY, A LOS PALOS', CX, 1250, '#fff', 66);
      return ['Su enemigo:', 'las *orcas*'];
    },
    function cierre(ctx, t, a) {
      const col = t > ev.coliseo - 0.2;
      if (col) { C.bg(ctx, '#F2C070', '#FFE8B0');
        for (let i = 0; i < 6; i++) { G.rrect(ctx, 40 + i * 175, 640, 120, 360, 50, { fill: '#E8D0A0', lw: 6, seed: 1080 + i }); G.rrect(ctx, 70 + i * 175, 700, 60, 120, 30, { fill: '#B08A50', lw: 4, seed: 1090 + i }); }
        G.poly(ctx, [[-60, 1040], [1140, 1030], [1140, 2000], [-60, 2000]], { fill: '#E8C890', lw: 6, seed: 1100 }); }
      else sea(ctx, t);
      shark(ctx, CX - 40, 980 + Math.sin(t * 2.5) * 12, 0.85 * pop(t, a, 0.5), t, { helmet: true, jaw: t > ev.pancho ? 0.9 : 0 });
      if (!col) { C.count(ctx, t, ev.setenta - 0.2, 70, CX, 660, { suf: ' AÑOS', size: 84 }); if (t > ev.indominus5 - 0.1) C.pill(ctx, t, ev.indominus5, 'bien ahí, indominus', CX, 770, '#FFD22E'); }
      if (t > ev.pancho - 0.2) { const s = pop(t, ev.pancho - 0.2, 0.4); ctx.save(); ctx.translate(CX + 280, 1000); ctx.scale(s, s); G.rrect(ctx, -90, -24, 180, 48, 24, { fill: '#E8B060', lw: 5, seed: 1110 }); G.rrect(ctx, -100, -12, 200, 24, 12, { fill: '#C04A3A', lw: 4, seed: 1111 }); ctx.restore(); }
      if (col) BIG(ctx, t, ev.coliseo, 'YO EN EL COLISEO', CX, 720, '#fff', 76);
      return [col ? 'Yo en el Coliseo' : 'Vive más de', col ? 'duro lo que un *pancho*' : '*70 años*'];
    },
  ]);
})();
