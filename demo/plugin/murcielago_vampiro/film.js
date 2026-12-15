// El murciélago vampiro común (Desmodus rotundus). Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    convida: cue(0, 'convida'), vomitandoles: cue(0, 'vomitándoles'), sangre: cue(0, 'sangre'),
    latino: cue(1, 'latinoamérica'), argentina: cue(1, 'argentina'), vacas: cue(1, 'vacas'), caballos: cue(1, 'caballos'),
    sensor: cue(2, 'sensor'), calor: cue(2, 'calor'), nariz: cue(2, 'nariz'),
    corte: cue(3, 'cortecito'), saliva: cue(3, 'saliva'), gato: cue(3, 'gato'),
    volar: cue(4, 'volar'), mea: cue(4, 'mea'), alivianarse: cue(4, 'alivianarse'),
    noches: cue(5, 'noches'), muere: cue(5, 'muere'),
    companeros: cue(6, 'compañeros'), vomitan: cue(6, 'vomitan'), salvarlo: cue(6, 'salvarlo'), acuerdan: cue(6, 'acuerdan'),
    codigos: cue(7, 'códigos'), amigos: cue(7, 'amigos'), taper: cue(7, 'táper'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  function noche(ctx, t, top = '#1A1440', bot = '#06061A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 50; i++) { ctx.globalAlpha = 0.35 + 0.35 * Math.sin(t * 2 + i); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc((i * 137) % 1080, 520 + (i * 71) % 500, 2, 0, 7); ctx.fill(); } ctx.globalAlpha = 1;
    C.glow(ctx, 880, 640, 160, '255,250,220', 0.35); G.ellipse(ctx, 880, 640, 70, 70, { fill: '#F4F0D8', lw: 5, seed: 5 });
  }
  function campo(ctx, t) { noche(ctx, t); G.poly(ctx, [[-60, 1230], [1140, 1210], [1140, 2000], [-60, 2000]], { fill: '#2A4A2A', lw: 6, seed: 6 }); }
  // murciélago de frente. o: { open (alas 0..1), mood, fat, blood (boca con sangre), drip }
  function murci(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const op = o.open === undefined ? 1 : o.open, fl = Math.sin(t * (o.flap ? 14 : 2)) * (o.flap ? 0.35 : 0.08);
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (const sg of [-1, 1]) { ctx.save(); ctx.scale(sg, 1); ctx.rotate(fl);
      const w = 60 + 260 * op;
      G.poly(ctx, [[30, -40], [w * 0.5, -110], [w, -60], [w * 0.85, 20], [w * 0.65, -5], [w * 0.45, 40], [w * 0.25, 10], [40, 50]], { fill: '#4A3A5A', lw: 7, seed: 10 + (sg + 1) });
      ctx.restore(); }
    const fat = o.fat || 0;
    G.ellipse(ctx, 0, 20, 80 + fat * 50, 95 + fat * 40, { fill: '#6A5A4A', lw: 7, seed: 20 });
    G.poly(ctx, [[-60, -100], [-80, -190], [-20, -120]], { fill: '#6A5A4A', lw: 6, seed: 21 }); G.poly(ctx, [[60, -100], [80, -190], [20, -120]], { fill: '#6A5A4A', lw: 6, seed: 22 });
    G.ellipse(ctx, 0, -80, 75, 62, { fill: '#7A6A5A', lw: 7, seed: 23 });
    G.ellipse(ctx, 0, -70, 22, 15, { fill: '#C88A8A', lw: 4, seed: 24 }); // nariz (sensor)
    G.ellipse(ctx, -32, -100, 13, 15, { fill: '#FFD22E', lw: 3, seed: 25 }); G.ellipse(ctx, 32, -100, 13, 15, { fill: '#FFD22E', lw: 3, seed: 26 });
    G.ellipse(ctx, -32, -98, 5, 8, { fill: '#111', lw: 0, seed: 27 }); G.ellipse(ctx, 32, -98, 5, 8, { fill: '#111', lw: 0, seed: 28 });
    if (o.mood === 'smug') { G.line(ctx, [[-52, -122], [-14, -114]], { lw: 5, seed: 29 }); G.line(ctx, [[52, -122], [14, -114]], { lw: 5, seed: 30 }); }
    G.ellipse(ctx, 0, -40, 26, o.vomit ? 20 : 8, { fill: '#5A0A1A', lw: 4, seed: 31 });
    G.poly(ctx, [[-14, -46], [-8, -24], [-2, -46]], { fill: '#fff', lw: 2, seed: 32 }); G.poly(ctx, [[2, -46], [8, -24], [14, -46]], { fill: '#fff', lw: 2, seed: 33 });
    if (o.blood) G.ellipse(ctx, 0, -28, 14, 6, { fill: '#C8102A', lw: 0, seed: 34 });
    if (o.vomit) for (let i = 0; i < 5; i++) { const p = ((t * 2 + i / 5) % 1); G.ellipse(ctx, o.vomit * p * 150, -30 + Math.sin(p * 3) * 10, 10, 8, { fill: '#C8102A', lw: 2, seed: 35 + i, alpha: 1 - p * 0.3 }); }
    if (o.hungry) { G.line(ctx, [[-50, -125], [-14, -110]], { lw: 5, seed: 40 }); }
    ctx.restore();
  }
  function vaca(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (const lx of [-130, -70, 90, 150]) G.limb(ctx, [[lx, 60], [lx, 190]], { color: '#F4F1EA', lw: 34, outline: 5, seed: 50 + lx });
    G.ellipse(ctx, 0, 0, 220, 120, { fill: '#F4F1EA', lw: 7, seed: 60 });
    G.ellipse(ctx, -60, -30, 60, 40, { fill: '#2A2A2A', lw: 0, seed: 61 }); G.ellipse(ctx, 90, 30, 50, 34, { fill: '#2A2A2A', lw: 0, seed: 62 });
    ctx.save(); ctx.translate(-230, -50); ctx.rotate(Math.sin(t * 1.3) * 0.08);
    G.ellipse(ctx, 0, 0, 80, 70, { fill: '#F4F1EA', lw: 7, seed: 63 }); G.ellipse(ctx, -50, 30, 46, 34, { fill: '#FFB0B8', lw: 5, seed: 64 });
    G.ellipse(ctx, 10, -10, 8, 10, { fill: '#111', lw: 0, seed: 65 }); G.poly(ctx, [[20, -60], [40, -110], [50, -60]], { fill: '#E8E0C8', lw: 4, seed: 66 }); ctx.restore();
    ctx.restore();
  }
  C.film([
    function hook(ctx, t, a) {
      noche(ctx, t, '#3A0A1A', '#0A0208');
      const [sx, sy] = shake(t, ev.sangre, 24);
      ctx.save(); ctx.translate(sx, sy);
      if (t > ev.sangre - 0.1) G.rays(ctx, CX, 1000, { n: 16, r0: 300, r1: 1200, color: '#E8324A', lw: 10, alpha: 0.22, spin: t * 0.4 });
      murci(ctx, 330, 1000 + Math.sin(t * 2) * 15, 0.95, t, { mood: 'smug', vomit: t > ev.vomitandoles ? 1 : 0, open: 0.6 });
      murci(ctx, 760, 1010 + Math.sin(t * 2 + 1) * 15, 0.85, t + 1, { open: 0.6, blood: t > ev.sangre });
      ctx.restore();
      BIG(ctx, t, ev.sangre, 'SANGRE', CX, 680, '#E8324A', 120);
      return ['Así comparte la cena', 'Este hijo de p#ta *vomita sangre*'];
    },
    function argentina(ctx, t, a) {
      campo(ctx, t);
      vaca(ctx, 640, 1080, 0.85 * pop(t, ev.vacas - 0.2, 0.4), t);
      murci(ctx, lerp(-100, 260, out(t, a, 1.2)), 820 + Math.sin(t * 3) * 30, 0.5, t, { flap: true });
      C.pill(ctx, t, ev.latino, 'Latinoamérica', 330, 660, '#19B8B2');
      if (t > ev.argentina) C.text(ctx, 'NORTE ARGENTINO', CX, 1000, { size: 70 * pop(t, ev.argentina, 0.35), color: '#FFD22E', stroke: '#0b1030', strokeW: 12 });
      if (t > ev.caballos) C.pill(ctx, t, ev.caballos, 'vacas y caballos', 640, 1280, '#FFD22E');
      return ['Vive también', 'en el *norte argentino*'];
    },
    function nariz(ctx, t, a) {
      C.bg(ctx, '#140A2A', '#04020A');
      // visión térmica de la vaca
      ctx.save(); ctx.globalAlpha = out(t, ev.calor - 0.2, 0.6);
      C.glow(ctx, 650, 1080, 320, '255,90,40', 0.8); C.glow(ctx, 520, 1060, 160, '255,230,90', 0.8); C.glow(ctx, 760, 1180, 120, '255,230,90', 0.6);
      ctx.restore();
      murci(ctx, 280, 900, 1.0 * pop(t, a, 0.4), t, { open: 0.5 });
      if (t > ev.nariz) { C.glow(ctx, 280, 830, 70 + 20 * Math.sin(t * 8), '255,120,120', 0.8); for (let i = 0; i < 3; i++) { const r = ((t * 120 + i * 60) % 180); ctx.save(); ctx.globalAlpha = 1 - r / 180; ctx.strokeStyle = '#FF8A8A'; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(280, 830, 40 + r, -0.6, 0.6); ctx.stroke(); ctx.restore(); } }
      C.pill(ctx, t, ev.sensor, 'sensor de calor', 280, 640, '#FF8A3A');
      BIG(ctx, t, ev.nariz, 'EN LA NARIZ', 680, 760, '#FFD22E', 80);
      return ['Ve el calor', 'con la *nariz*'];
    },
    function corte(ctx, t, a) {
      campo(ctx, t);
      vaca(ctx, 620, 1060, 0.9, t);
      const lap = t > ev.gato ? Math.abs(Math.sin(t * 9)) : 0;
      murci(ctx, 300, 1220 + lap * 8, 0.45 * pop(t, a, 0.4), t, { open: 0.3, blood: t > ev.corte });
      if (t > ev.corte) { G.line(ctx, [[360, 1200], [380, 1190]], { color: '#C8102A', lw: 8, seed: 70 }); for (let i = 0; i < 3; i++) { const p = ((t + i / 3) % 1); G.ellipse(ctx, 372, 1200 + p * 60, 6, 9, { fill: '#C8102A', lw: 0, seed: 71 + i }); } }
      C.pill(ctx, t, ev.saliva, 'saliva anticoagulante', CX, 660, '#7AD88A');
      BIG(ctx, t, ev.gato, 'LENGÜETAZOS', CX, 780, '#FFD22E', 80);
      return ['No chupa:', 'toma como un *gato*'];
    },
    function mea(ctx, t, a) {
      noche(ctx, t);
      const f = out(t, a, 1.5);
      const [sx, sy] = shake(t, ev.volar, 10, 1.2);
      murci(ctx, CX + sx, 980 + Math.sin(t * 6) * 20 + sy, 0.9 * pop(t, a, 0.4), t, { fat: f, flap: true, blood: true });
      if (t > ev.mea) for (let i = 0; i < 12; i++) { const p = ((t * 1.6 + i / 12) % 1); G.ellipse(ctx, CX + Math.sin(i) * 10, 1100 + p * 300, 8, 11, { fill: '#F2D23A', lw: 2, seed: 80 + i, alpha: 1 - p }); }
      C.pill(ctx, t, ev.volar, 'muy pesado para volar', CX, 660, '#C8CCD8');
      BIG(ctx, t, ev.mea, 'MEA COMIENDO', CX, 1290, '#F2D23A', 80);
      return ['Para alivianarse', '*mea mientras come*'];
    },
    function muere(ctx, t, a) {
      noche(ctx, t, '#2A2A3A', '#0A0A14');
      ctx.save(); ctx.translate(CX, 640); G.line(ctx, [[-400, 0], [400, 0]], { color: '#5A4A3A', lw: 26, seed: 90 }); ctx.restore();
      ctx.save(); ctx.translate(CX, 840); ctx.rotate(Math.PI + Math.sin(t * 1.5) * 0.06); murci(ctx, 0, 0, 0.85 * pop(t, a, 0.4), t, { open: 0.15, hungry: true }); ctx.restore();
      for (let i = 0; i < 3; i++) { const on = t > ev.noches + i * 0.3; G.ellipse(ctx, 330 + i * 210, 1180, 60, 60, { fill: on ? '#F4F0D8' : '#3A3A4A', lw: 5, seed: 91 + i }); }
      BIG(ctx, t, ev.muere, 'SE MUERE', CX, 1290, '#E8324A', 100);
      return ['Tres noches sin comer', 'y *se muere*'];
    },
    function vomita(ctx, t, a) {
      noche(ctx, t, '#3A1A2A', '#0A0408');
      ctx.save(); ctx.translate(CX, 640); G.line(ctx, [[-420, 0], [420, 0]], { color: '#5A4A3A', lw: 26, seed: 100 }); ctx.restore();
      ctx.save(); ctx.translate(320, 860); ctx.rotate(Math.PI); murci(ctx, 0, 0, 0.75, t, { open: 0.2, fat: 0.3, vomit: t > ev.vomitan ? -1 : 0 }); ctx.restore();
      const saved = t > ev.salvarlo;
      ctx.save(); ctx.translate(700, 860); ctx.rotate(Math.PI); murci(ctx, 0, 0, 0.75 * pop(t, a, 0.4), t + 2, { open: 0.2, hungry: !saved, blood: saved }); ctx.restore();
      if (saved) for (let i = 0; i < 5; i++) G.heart(ctx, 500 + Math.sin(i * 2 + t) * 120, 1150 - ((t * 60 + i * 40) % 200), 1, { fill: '#FF6A8A', seed: 110 + i });
      C.pill(ctx, t, ev.acuerdan, 'y se acuerdan', CX, 1280, '#FFD22E');
      BIG(ctx, t, ev.vomitan, 'TOMÁ, AMIGO', CX, 1130, '#E8324A', 70);
      return ['Los amigos le vomitan sangre', 'para *salvarlo*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE8C8', '#F4D0A0');
      murci(ctx, 280, 950 + Math.sin(t * 2) * 15, 0.7 * pop(t, a, 0.4), t, { mood: 'smug', open: 0.7 });
      C.pill(ctx, t, ev.codigos, 'códigos', 280, 700, '#7AD88A');
      const vs = t > ev.amigos - 0.1;
      if (vs) { C.person(ctx, 760, 1300, 0.85 * pop(t, ev.amigos - 0.1, 0.4), { eyes: 'normal', mouth: 'smirk', style: { shirt: '#E8A23A' } });
        G.rrect(ctx, 830, 1040, 130, 80, 14, { fill: 'rgba(200,230,255,0.85)', lw: 5, seed: 120 }); G.rrect(ctx, 820, 1020, 150, 26, 8, { fill: '#5FB8FF', lw: 5, seed: 121 }); }
      BIG(ctx, t, ev.taper, 'DEVOLVÉ EL TÁPER', CX, 700, '#E8324A', 70);
      return ['Más códigos', 'que *tus amigos*'];
    },
  ]);
})();
