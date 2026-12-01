// Los flamencos — PRUEBA de estilo: cámara que golpea en los remates, caras que reaccionan, golpe en cada puteada.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    termo: cue(0, 'termo'), grises: cue(0, 'grises'), vida: cue(0, 'vida'),
    camarones: cue(1, 'camarones'), pigmento: cue(1, 'pigmento'), milanesa: cue(1, 'milanesa'), madre: cue(1, 'madre'),
    destinen: cue(2, 'destiñen'), fantasma: cue(2, 'fantasma'), pelotudo: cue(2, 'pelotudo'),
    vuelta: cue(3, 'vuelta'), forro: cue(3, 'forro'),
    pata: cue(4, 'pata'), colectivo: cue(4, 'colectivo'), salamin: cue(4, 'salamín'),
    extrav: cue(5, 'extravagancia'), tia: cue(5, 'tía'), compartilo: cue(5, 'compartilo'), lora: cue(5, 'lora'),
  };
  const HITS = [ev.termo, ev.vida, ev.madre, ev.pelotudo, ev.forro, ev.salamin, ev.lora, ev.grises, ev.milanesa, ev.fantasma, ev.colectivo, ev.extrav];
  const INSULTS = [ev.termo, ev.vida, ev.madre, ev.pelotudo, ev.forro, ev.salamin, ev.lora];
  const PINK = '#FF7AA8', PINKD = '#E0507E', GREY = '#A8A8B0', WHITE = '#F4F4F8';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.3), color, stroke: '#0b1030', strokeW: 14 }); };

  // ---- cámara: empuje lento + golpe de zoom y sacudida en cada remate ----
  function cam(ctx, t, a) {
    let z = 1 + 0.025 * Math.min(1, (t - a) / 4), sx = 0, sy = 0, rot = 0;
    for (const h of HITS) { const d = t - h; if (d >= 0 && d < 0.45) { const k = 1 - d / 0.45; z += 0.13 * k * k; sx += Math.sin(t * 90) * 22 * k; sy += Math.cos(t * 77) * 16 * k; rot += Math.sin(t * 60) * 0.02 * k; } }
    ctx.save(); ctx.translate(CX + sx, 950 + sy); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-CX, -950);
  }
  const uncam = (ctx) => ctx.restore();

  // ---- carita que reacciona (como streamer): se ríe en cada puteada ----
  function reactor(ctx, t) {
    let mood = 'calm';
    for (const h of INSULTS) { const d = t - h; if (d > -0.05 && d < 1.2) mood = d < 0.25 ? 'shock' : 'laugh'; }
    const x = 960, y = 615, r = 52, bob = mood === 'laugh' ? Math.abs(Math.sin(t * 18)) * 10 : 0;
    ctx.save(); ctx.translate(x, y - bob); if (mood === 'laugh') ctx.rotate(Math.sin(t * 20) * 0.12);
    G.ellipse(ctx, 0, 0, r, r, { fill: '#FFD22E', lw: 6, seed: 50 });
    if (mood === 'laugh') {
      G.line(ctx, [[-34, -14], [-20, -22], [-8, -14]], { lw: 6, seed: 51 }); G.line(ctx, [[8, -14], [20, -22], [34, -14]], { lw: 6, seed: 52 });
      G.poly(ctx, [[-36, 8], [36, 8], [24, 38], [0, 46], [-24, 38]], { fill: '#7A2A3A', lw: 5, seed: 53 });
      ctx.globalAlpha = 0.9; G.ellipse(ctx, -44, 4 + (t * 80) % 30, 7, 11, { fill: '#7FD4FF', lw: 0, seed: 54 }); G.ellipse(ctx, 44, 4 + (t * 80 + 15) % 30, 7, 11, { fill: '#7FD4FF', lw: 0, seed: 55 }); ctx.globalAlpha = 1;
    } else if (mood === 'shock') {
      G.ellipse(ctx, -20, -14, 11, 15, { fill: '#fff', lw: 4, seed: 56 }); G.ellipse(ctx, 20, -14, 11, 15, { fill: '#fff', lw: 4, seed: 57 });
      G.ellipse(ctx, -20, -12, 4, 4, { fill: '#111', lw: 0, seed: 58 }); G.ellipse(ctx, 20, -12, 4, 4, { fill: '#111', lw: 0, seed: 59 });
      G.ellipse(ctx, 0, 28, 14, 18, { fill: '#7A2A3A', lw: 4, seed: 60 });
    } else {
      G.ellipse(ctx, -20, -12, 6, 8, { fill: '#111', lw: 0, seed: 61 }); G.ellipse(ctx, 20, -12, 6, 8, { fill: '#111', lw: 0, seed: 62 });
      G.line(ctx, [[-20, 24], [0, 30], [20, 24]], { lw: 5, seed: 63 });
    }
    ctx.restore();
  }

  // ---- flamenco mirando a la derecha. o: { col, mood, upside, oneLeg, sleep, alpha, s } ----
  function flamingo(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const col = o.col || PINK, dark = o.dark || PINKD;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); if (o.alpha !== undefined) ctx.globalAlpha = o.alpha;
    // patas
    G.limb(ctx, [[-10, 60], [-10, 230], [-10, 380]], { color: dark, lw: 14, ink: '#111', outline: 4, seed: 70 });
    if (o.oneLeg) G.limb(ctx, [[20, 60], [70, 170], [10, 200]], { color: dark, lw: 14, ink: '#111', outline: 4, seed: 71 });
    else G.limb(ctx, [[20, 60], [30, 230], [40, 380]], { color: dark, lw: 14, ink: '#111', outline: 4, seed: 71 });
    // cuerpo
    G.ellipse(ctx, 0, 0, 150, 95, { fill: col, lw: 7, seed: 72 });
    G.poly(ctx, [[-120, -30], [-210, -60], [-150, 20]], { fill: dark, lw: 6, seed: 73 });
    // cuello y cabeza
    const sw = Math.sin(t * 2) * 8;
    if (o.upside) {
      G.limb(ctx, [[110, -30], [190, -150], [240, 0], [250, 170]], { color: col, lw: 34, ink: '#111', outline: 6, seed: 74 });
      ctx.save(); ctx.translate(250, 200); ctx.rotate(Math.PI);
    } else {
      G.limb(ctx, [[110, -30], [180, -150 + sw], [100, -260], [150, -360]], { color: col, lw: 34, ink: '#111', outline: 6, seed: 74 });
      ctx.save(); ctx.translate(160, -380);
    }
    G.ellipse(ctx, 0, 0, 52, 44, { fill: col, lw: 6, seed: 75 });
    G.poly(ctx, [[36, -10], [110, 10], [100, 40], [40, 22]], { fill: '#F4F0E0', lw: 5, seed: 76 }); G.poly(ctx, [[86, 14], [110, 10], [100, 40], [84, 34]], { fill: '#222', lw: 0, seed: 77 });
    const m = o.mood || 'smug';
    if (o.sleep || m === 'sleep') G.line(ctx, [[-4, -10], [18, -8]], { lw: 5, seed: 78 });
    else { G.ellipse(ctx, 8, -10, 10, m === 'shock' ? 14 : 10, { fill: '#fff', lw: 3, seed: 79 }); G.ellipse(ctx, 11, -9, 5, 5, { fill: '#111', lw: 0, seed: 80 });
      if (m === 'angry') G.line(ctx, [[-8, -28], [26, -18]], { lw: 6, seed: 81 }); if (m === 'smug') G.line(ctx, [[-6, -24], [24, -26]], { lw: 5, seed: 82 }); }
    ctx.restore();
    ctx.restore();
  }
  const lake = (ctx, top = '#BFE6FF', bot = '#7FC8E8') => { C.bg(ctx, top, '#E8F6FF'); G.poly(ctx, [[-60, 1230], [1140, 1215], [1140, 1360], [-60, 1360]], { fill: bot, lw: 6, seed: 90 }); };
  function shrimp(ctx, x, y, s, seed) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); G.limb(ctx, [[-30, 0], [0, -14], [26, 0], [20, 22]], { color: '#FF8A5A', lw: 20, ink: '#111', outline: 4, seed }); ctx.restore(); }

  C.film([
    function hook(ctx, t, a) {
      lake(ctx); cam(ctx, t, a);
      const grow = out(t, ev.grises - 0.6, 0.8);
      if (t < ev.grises - 0.4) { // huevo que se rompe
        const wob = Math.sin(t * 25) * 0.08 * clamp((t - a - 0.5) / 1);
        ctx.save(); ctx.translate(CX, 1080); ctx.rotate(wob); G.ellipse(ctx, 0, 0, 110, 140, { fill: '#FFF8E8', lw: 7, seed: 100 }); G.line(ctx, [[-80, -10], [-30, 20], [0, -20], [40, 15], [85, -5]], { lw: 5, seed: 101 }); ctx.restore();
      } else flamingo(ctx, CX - 80, 850, lerp(0.5, 1, grow), t, { col: GREY, dark: '#7A7A84', mood: t > ev.vida ? 'angry' : 'shock' });
      BIG(ctx, t, ev.grises, 'GRISES', CX, 690, '#C8C8D0', 120);
      uncam(ctx); reactor(ctx, t);
      return ['Los flamencos', 'nacen *grises*'];
    },
    function come(ctx, t, a) {
      lake(ctx); cam(ctx, t, a);
      const k = out(t, ev.pigmento, 1.6), col = k > 0.5 ? PINK : GREY;
      flamingo(ctx, 360, 860, 0.95, t, { col: k > 0.98 ? PINK : (k > 0.5 ? '#E8A0B8' : GREY), dark: k > 0.5 ? PINKD : '#7A7A84', mood: 'smug' });
      if (t > ev.camarones - 0.3) for (let i = 0; i < 6; i++) { const p = ((t - ev.camarones) * 0.8 + i / 6) % 1; shrimp(ctx, lerp(900, 520, p), 1180 - Math.sin(p * Math.PI) * 420 - i * 8, 1.2, 110 + i); }
      if (t > ev.milanesa - 0.2) { ctx.save(); ctx.translate(760, 820); const s = pop(t, ev.milanesa - 0.2, 0.35); ctx.scale(s, s);
        G.ellipse(ctx, 0, 30, 170, 50, { fill: '#fff', lw: 6, seed: 120 }); G.ellipse(ctx, -30, 10, 110, 50, { fill: '#D89A4A', lw: 6, seed: 121 });
        for (let i = 0; i < 6; i++) G.rrect(ctx, 50 + (i % 3) * 22, -30 + Math.floor(i / 3) * 20, 14, 70, 4, { fill: '#FFD45A', lw: 3, seed: 122 + i }); ctx.restore();
        C.pill(ctx, t, ev.milanesa, 'vos', 760, 940, '#FFD22E'); }
      uncam(ctx); reactor(ctx, t);
      return ['Se ponen rosados', 'por lo que *comen*'];
    },
    function destine(ctx, t, a) {
      lake(ctx, '#D8E8F0', '#A8C8D8'); cam(ctx, t, a);
      const k = out(t, ev.destinen - 0.2, 1.4), ghost = t > ev.fantasma - 0.2;
      const col = k < 0.5 ? PINK : WHITE;
      ctx.save(); if (ghost) ctx.translate(0, Math.sin(t * 4) * 20);
      flamingo(ctx, CX - 80, 860, 1, t, { col, dark: k < 0.5 ? PINKD : '#D0D0DA', mood: ghost ? 'shock' : 'smug', alpha: ghost ? 0.75 : 1 });
      ctx.restore();
      BIG(ctx, t, ev.fantasma, '¡BUUU!', 700, 760, '#fff', 100);
      uncam(ctx); reactor(ctx, t);
      return ['Si no comen eso', 'se *destiñen*'];
    },
    function cabeza(ctx, t, a) {
      lake(ctx); cam(ctx, t, a);
      flamingo(ctx, 380, 820, 1, t, { upside: t > ev.vuelta - 0.4, mood: t > ev.forro ? 'angry' : 'smug' });
      if (t > ev.vuelta) for (let i = 0; i < 5; i++) { const p = ((t - ev.vuelta) * 0.7 + i / 5) % 1; ctx.save(); ctx.globalAlpha = 1 - p; ctx.strokeStyle = '#fff'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(640, 1225, 10 + p * 90, Math.PI, 2 * Math.PI); ctx.stroke(); ctx.restore(); }
      C.pill(ctx, t, ev.vuelta, 'cabeza para abajo', 620, 720, '#FF7AA8');
      uncam(ctx); reactor(ctx, t);
      return ['Comen con la cabeza', '*dada vuelta*'];
    },
    function pata(ctx, t, a) {
      const bus = t > ev.colectivo - 0.3;
      if (!bus) { lake(ctx, '#2A3A6A', '#3A5A8A'); cam(ctx, t, a);
        flamingo(ctx, CX - 60, 850, 1, t, { oneLeg: true, sleep: true });
        for (let i = 0; i < 3; i++) { const p = (t * 0.6 + i / 3) % 1; C.text(ctx, 'Z', 700 + p * 80, 700 - p * 120, { size: 40 + 40 * p, color: '#fff', alpha: 1 - p, stroke: '#0b1030', strokeW: 6 }); }
        C.pill(ctx, t, ev.pata, 'una pata sola', CX, 1290, '#FFD22E');
      } else { C.bg(ctx, '#F4E0A8', '#E8C878'); cam(ctx, t, a);
        G.rrect(ctx, 120, 760, 840, 520, 30, { fill: '#5A8ADA', lw: 8, seed: 130 }); for (let i = 0; i < 3; i++) G.rrect(ctx, 170 + i * 260, 800, 200, 150, 16, { fill: '#BFE6FF', lw: 6, seed: 131 + i });
        C.person(ctx, 420, 1260, 1.05, { pose: 'sit', eyes: 'sleep', mouth: 'open', style: { shirt: '#E8324A' } });
        const d = ((t - ev.colectivo) * 0.5) % 1; G.ellipse(ctx, 470, 1010 + d * 60, 8, 14, { fill: '#7FD4FF', lw: 2, seed: 140 });
        C.pill(ctx, t, ev.colectivo, 'vos en el colectivo', CX, 700, '#FFD22E'); }
      uncam(ctx); reactor(ctx, t);
      return bus ? ['Y vos', 'te *babeás*'] : ['Duermen', 'en *una pata*'];
    },
    function cierre(ctx, t, a) {
      lake(ctx, '#FFB4D0', '#FF8AB8'); cam(ctx, t, a);
      if (t > ev.extrav - 0.1) G.rays(ctx, CX, 1000, { n: 18, r0: 300, r1: 1300, color: '#FFD22E', lw: 10, alpha: 0.25, spin: t * 0.6 });
      for (let i = 0; i < 5; i++) { const x = 160 + i * 190, bounce = Math.abs(Math.sin(t * 6 + i)) * 30; flamingo(ctx, x, 1000 - bounce, 0.45 * pop(t, a + i * 0.12, 0.4), t + i, { oneLeg: i % 2 === 0, mood: 'smug' }); }
      if (t > ev.extrav) for (let i = 0; i < 24; i++) { const p = ((t - ev.extrav) * 0.5 + i / 24) % 1; G.rrect(ctx, (i * 97) % 1080, 580 + p * 700, 14, 22, 3, { fill: ['#FFD22E', '#19B8B2', '#E8324A', '#fff'][i % 4], lw: 0, seed: 150 + i }); }
      BIG(ctx, t, ev.extrav, 'EXTRAVAGANCIA', CX - 30, 760, '#fff', 80);
      BIG(ctx, t, ev.compartilo, 'COMPARTILO', CX, 1290, '#FFD22E', 90);
      uncam(ctx); reactor(ctx, t);
      return ['Un grupo de flamencos', 'es una *extravagancia*'];
    },
  ]);
})();
