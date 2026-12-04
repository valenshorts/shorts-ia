// Messi, el papá eterno de Cristiano. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
// Jugadores genéricos (camiseta 10 celeste y blanca = papá, camiseta 7 roja = hijo), sin caras reales.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    messi: cue(0, 'messi'), papa: cue(0, 'papá'), numeros: cue(0, 'números'), concha: cue(0, 'concha'),
    treinta: cue(1, 'treinta'), dieciseis: cue(1, 'dieciséis'), once: cue(1, 'once'), nueve: cue(1, 'nueve'), paternidad: cue(1, 'paternidad'),
    veintidos: cue(2, 'veintidós'), doce: cue(2, 'doce'), sola: cue(2, 'sola'), neuronas: cue(2, 'neuronas'),
    balones: cue(3, 'balones'), ocho: cue(3, 'ocho'), record: cue(3, 'récord'), cinco: cue(3, 'cinco'), dedos: cue(3, 'dedos'),
    mundial: cue(4, 'mundial'), qatar: cue(4, 'qatar'), seis: cue(4, 'seis'), eliminacion: cue(4, 'eliminación'), cero: cue(4, 'cero'),
    goles: cue(5, 'goles'), cincuenta: cue(5, 'cincuenta'), ciento: cue(5, 'ciento'), mandados: cue(5, 'mandados'),
    diez: cue(6, 'diez'), siete: cue(6, 'siete'), primo: cue(6, 'primo'), play: cue(6, 'play'),
  };
  const CEL = '#7EC8F2', RED = '#D8303A', GOLD = '#F2C230';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.08 * e; sh += 12 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  function pitch(ctx, t) {
    C.bg(ctx, '#14203E', '#24345E');
    for (let r = 0; r < 3; r++) for (let i = 0; i < 18; i++) { const j = Math.sin(t * 8 + i * 1.7 + r) * 4; G.ellipse(ctx, 30 + i * 60 + (r % 2) * 30, 600 + r * 50 + j, 18, 20, { fill: [CEL, '#F4F4F4', RED, GOLD][(i + r) % 4], lw: 0, seed: 30 + r * 20 + i }); }
    G.poly(ctx, [[-60, 760], [1140, 750], [1140, 2000], [-60, 2000]], { fill: '#3E9A3A', lw: 6, seed: 90 });
    for (let i = 0; i < 4; i++) G.rrect(ctx, -60, 820 + i * 160, 1200, 80, 0, { fill: 'rgba(255,255,255,0.06)', lw: 0, seed: 91 + i });
  }
  function ball(ctx, x, y, r, rot) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); G.ellipse(ctx, 0, 0, r, r, { fill: '#fff', lw: 6, seed: 240 });
    for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; G.ellipse(ctx, Math.cos(a) * r * 0.55, Math.sin(a) * r * 0.55, r * 0.2, r * 0.2, { fill: '#111', lw: 0, seed: 241 + i }); }
    G.ellipse(ctx, 0, 0, r * 0.24, r * 0.24, { fill: '#111', lw: 0, seed: 247 }); ctx.restore(); }
  function cup(ctx, x, y, s, t) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 3) * 0.06);
    G.poly(ctx, [[-60, -200], [60, -200], [40, -80], [70, -20], [-70, -20], [-40, -80]], { fill: GOLD, lw: 6, seed: 260 });
    G.ellipse(ctx, 0, -210, 56, 40, { fill: '#FFD84A', lw: 6, seed: 264 });
    G.rrect(ctx, -70, -20, 140, 50, 10, { fill: '#2A8A4A', lw: 5, seed: 262 });
    G.ellipse(ctx, 20, -150, 10, 30, { fill: '#FFF2B0', lw: 0, seed: 263, alpha: 0.7 }); ctx.restore(); }
  // pelota dorada (balón de oro)
  function gold(ctx, x, y, s, t, i) { if (s <= 0.01) return; ctx.save(); ctx.translate(x, y + Math.sin(t * 4 + i) * 8); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 46, 46, { fill: GOLD, lw: 5, seed: 700 + i });
    for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2 + t; G.ellipse(ctx, Math.cos(a) * 26, Math.sin(a) * 26, 8, 8, { fill: '#C8901A', lw: 0, seed: 710 + k }); }
    G.ellipse(ctx, -14, -16, 8, 12, { fill: '#FFF2B0', lw: 0, seed: 720 + i, alpha: 0.8 }); ctx.restore(); }

  // jugador genérico; (x,y) = pies. o: { kid, num, shirt, stripes, mood:'happy'|'sad'|'smug'|'cry', wave, kick, ph, dir }
  function player(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const ph = o.ph || 0, kid = !!o.kid, bob = Math.abs(Math.sin(t * 5 + ph)) * (kid ? 12 : 6);
    ctx.save(); ctx.translate(x, y - bob); ctx.scale(s * (o.dir || 1), s);
    const skin = '#F2C8A0', ink = '#0b1030';
    const kk = o.kick ? Math.sin(t * 9 + ph) * 0.5 : Math.sin(t * 5 + ph) * 0.12;
    // piernas + medias
    G.limb(ctx, [[-28, -150], [-36 - 30 * kk, -70], [-40 - 40 * kk, 0]], { color: skin, lw: 30, ink, outline: 4, seed: 400 });
    G.limb(ctx, [[28, -150], [36 + 30 * kk, -70], [40 + 40 * kk, 0]], { color: skin, lw: 30, ink, outline: 4, seed: 401 });
    G.ellipse(ctx, -44 - 40 * kk, 0, 30, 14, { fill: '#111', lw: 3, seed: 402 }); G.ellipse(ctx, 44 + 40 * kk, 0, 30, 14, { fill: '#111', lw: 3, seed: 403 });
    G.rrect(ctx, -66, -190, 132, 60, 14, { fill: o.shorts || '#1A1A2A', lw: 5, seed: 404 });
    // brazos
    const wv = o.wave ? Math.sin(t * 10 + ph) * 0.6 : 0;
    G.limb(ctx, [[-70, -350], [-120, -280], [-130, -210]], { color: skin, lw: 24, ink, outline: 4, seed: 405 });
    const arm = o.wave ? [[70, -350], [140, -400 - 30 * wv], [150 + 20 * wv, -490]] : [[70, -350], [120, -280], [130, -210]];
    G.limb(ctx, arm, { color: skin, lw: 24, ink, outline: 4, seed: 406 });
    // camiseta
    G.rrect(ctx, -78, -380, 156, 200, 26, { fill: o.shirt || '#fff', lw: 6, seed: 407 });
    if (o.stripes) for (const sx of [-48, 0, 48]) G.rrect(ctx, sx - 13, -374, 26, 188, 6, { fill: CEL, lw: 0, seed: 408 + sx });
    C.text(ctx, String(o.num || ''), 0, -250, { size: 74, color: o.stripes ? '#0b1030' : '#fff', stroke: o.stripes ? '#fff' : '#0b1030', strokeW: 8 });
    // cabeza
    G.ellipse(ctx, 0, -460, 72, 78, { fill: skin, lw: 6, seed: 410 });
    G.poly(ctx, [[-74, -480], [-66, -540], [-20, -556], [40, -552], [74, -500], [70, -470], [40, -510], [-40, -512]], { fill: o.hair || '#4A2A14', lw: 5, seed: 411 });
    const m = o.mood || 'happy';
    if (m === 'cry') { G.line(ctx, [[-36, -470], [-14, -464]], { lw: 5, seed: 412 }); G.line(ctx, [[14, -464], [36, -470]], { lw: 5, seed: 413 });
      for (const ex of [-26, 26]) { const p = (t * 1.6 + (ex > 0 ? 0.5 : 0)) % 1; G.ellipse(ctx, ex, -450 + p * 90, 7, 10, { fill: '#7AC8FF', lw: 0, seed: 414, alpha: 1 - p }); } }
    else { G.ellipse(ctx, -26, -468, 8, m === 'smug' ? 4 : 10, { fill: '#111', lw: 0, seed: 415 }); G.ellipse(ctx, 26, -468, 8, m === 'smug' ? 4 : 10, { fill: '#111', lw: 0, seed: 416 }); }
    if (m === 'happy' || m === 'smug') G.line(ctx, [[-28, -420], [0, -406], [28, -420]], { lw: 6, seed: 417 });
    else if (m === 'sad') G.line(ctx, [[-24, -408], [0, -420], [24, -408]], { lw: 6, seed: 418 });
    if (kid && o.chupete) { G.ellipse(ctx, 0, -414, 26, 18, { fill: '#FF8AB0', lw: 4, seed: 419 }); G.ellipse(ctx, 0, -414, 10, 10, { fill: '#fff', lw: 3, seed: 420 }); }
    else if (m === 'cry' || m === 'shock') G.ellipse(ctx, 0, -414, 14, 18, { fill: '#5A1A1A', lw: 4, seed: 421 });
    ctx.restore();
  }
  const papa = (ctx, x, y, s, t, o = {}) => player(ctx, x, y, s, t, Object.assign({ num: 10, shirt: '#fff', stripes: true }, o));
  const hijo = (ctx, x, y, s, t, o = {}) => player(ctx, x, y, s, t, Object.assign({ kid: true, num: 7, shirt: RED, shorts: '#1A6A3A', hair: '#1A1008', ph: 2 }, o));
  function vs(ctx, t, t0, a, b, y, ca = CEL, cb = '#FF6A6A', size = 150) {
    if (t <= t0) return;
    C.count(ctx, t, t0, a, CX - 200, y, { size, color: ca }); C.text(ctx, '-', CX, y - 10, { size: size * 0.8 }); C.count(ctx, t, t0, b, CX + 200, y, { size, color: cb });
  }

  C.film([
    function hook(ctx, t, a) {
      punch(ctx, t, [ev.messi, ev.papa, ev.concha]);
      pitch(ctx, t);
      const spin = -t * 6;
      papa(ctx, lerp(-200, 340, out(t, a, 0.5)), 1300, 1.25, t, { mood: 'smug', kick: true });
      if (t > ev.papa - 0.3) hijo(ctx, lerp(1300, 790, out(t, ev.papa - 0.3, 0.5)), 1300, 0.85, t, { chupete: true });
      ball(ctx, 520 + Math.sin(t * 3) * 30, 1250 - Math.abs(Math.sin(t * 5)) * 140, 44, spin);
      BIG(ctx, t, ev.messi, '10', 340, 660, CEL, 120);
      if (t > ev.papa - 0.1) BIG(ctx, t, ev.papa, 'EL PAPÁ', CX, 800, '#FFD22E', 110);
      if (t > ev.numeros - 0.1) C.pill(ctx, t, ev.numeros, 'con números', CX, 920, '#fff');
      return ['Pará la pelota, forro:', 'el papá *eterno*'];
    },
    function mano(ctx, t, a) {
      punch(ctx, t, [ev.dieciseis, ev.once, ev.paternidad]);
      C.bg(ctx, '#1A2A5A', '#0A1030');
      C.pill(ctx, t, ev.treinta, '36 partidos oficiales', CX, 630, '#FFD22E');
      vs(ctx, t, ev.dieciseis - 0.1, 16, 11, 820);
      if (t > ev.nueve - 0.1) C.pill(ctx, t, ev.nueve, '9 empates', CX, 920, '#fff');
      papa(ctx, 300, 1320, 0.95, t, { mood: 'smug', wave: t > ev.dieciseis });
      hijo(ctx, 790, 1320, 0.7, t, { mood: t > ev.once ? 'sad' : 'happy', chupete: t < ev.once });
      if (t > ev.paternidad - 0.1) { const s = pop(t, ev.paternidad - 0.1, 0.35); ctx.save(); ctx.translate(CX, 1060); ctx.rotate(-0.08 + Math.sin(t * 6) * 0.03); ctx.scale(s, s);
        G.rrect(ctx, -300, -60, 600, 120, 20, { fill: RED, lw: 8, seed: 500 }); C.text(ctx, 'PATERNIDAD', 0, 22, { size: 74, color: '#fff' }); ctx.restore(); }
      return ['Mano a mano:', '*16 a 11*'];
    },
    function asist(ctx, t, a) {
      punch(ctx, t, [ev.doce, ev.sola, ev.neuronas]);
      pitch(ctx, t);
      // goles que entran
      if (t > ev.veintidos - 0.2) { C.count(ctx, t, ev.veintidos - 0.2, 22, 300, 880, { size: 130, color: CEL }); C.text(ctx, 'goles', 300, 960, { size: 46, color: '#fff' }); }
      if (t > ev.doce - 0.2) { C.count(ctx, t, ev.doce - 0.2, 12, 780, 880, { size: 130, color: '#FFD22E' }); C.text(ctx, 'asistencias', 780, 960, { size: 46, color: '#fff' }); }
      papa(ctx, 300, 1320, 0.8, t, { mood: 'happy', kick: true });
      for (let i = 0; i < 3; i++) { const p = ((t - a) * 0.9 + i / 3) % 1; ball(ctx, lerp(380, 1000, p), 1240 - Math.sin(p * Math.PI) * 200, 30, -t * 8); }
      if (t > ev.sola - 0.1) { ctx.save(); ctx.globalAlpha = 0.85; G.rrect(ctx, 80, 640, 920, 380, 30, { fill: '#2A0A10', lw: 6, seed: 510 }); ctx.restore();
        BIG(ctx, t, ev.sola, '1', CX, 860, '#FF6A6A', 260); C.text(ctx, 'asistencia del 7', CX, 960, { size: 52, color: '#fff' });
        hijo(ctx, 800, 1320, 0.75, t, { mood: 'sad' }); }
      if (t > ev.neuronas - 0.1) C.pill(ctx, t, ev.neuronas, 'como tus neuronas', CX, 1080, '#FFD22E');
      return ['En esos partidos:', '*12 asistencias* a 1'];
    },
    function balon(ctx, t, a) {
      punch(ctx, t, [ev.ocho, ev.record, ev.cinco]);
      C.bg(ctx, '#3A2A0A', '#120A04');
      C.glow(ctx, CX, 900, 520, '255,210,110', 0.25 + 0.1 * Math.sin(t * 3));
      const n8 = t > ev.ocho - 0.3 ? Math.min(8, 1 + Math.floor((t - ev.ocho + 0.3) / 0.12)) : 0;
      for (let i = 0; i < n8; i++) gold(ctx, 150 + (i % 4) * 110, 700 + Math.floor(i / 4) * 110, 0.9 * pop(t, ev.ocho - 0.3 + i * 0.12, 0.25), t, i);
      const n5 = t > ev.cinco - 0.3 ? Math.min(5, 1 + Math.floor((t - ev.cinco + 0.3) / 0.12)) : 0;
      for (let i = 0; i < n5; i++) gold(ctx, 650 + (i % 3) * 120, 700 + Math.floor(i / 3) * 110, 0.9 * pop(t, ev.cinco - 0.3 + i * 0.12, 0.25), t, i + 10);
      if (n8) C.text(ctx, String(n8), 315, 990, { size: 120, color: CEL, stroke: '#0b1030', strokeW: 12 });
      if (n5) C.text(ctx, String(n5), 770, 990, { size: 120, color: '#FF6A6A', stroke: '#0b1030', strokeW: 12 });
      if (t > ev.record - 0.1) C.pill(ctx, t, ev.record, 'récord histórico', 315, 1070, '#FFD22E');
      C.pill(ctx, t, ev.balones, 'balones de oro', CX, 610, '#FFD22E');
      papa(ctx, 300, 1330, 0.55, t, { mood: 'smug', wave: true });
      hijo(ctx, 790, 1330, 0.45, t, { mood: t > ev.dedos ? 'sad' : 'happy' });
      return ['Balones de Oro:', '*8 a 5*'];
    },
    function mundial(ctx, t, a) {
      punch(ctx, t, [ev.qatar, ev.cero]);
      const sad = t > ev.seis - 0.1;
      C.bg(ctx, sad ? '#2A1A3A' : '#1A3A6A', sad ? '#0A0610' : '#7EC8F2');
      if (!sad) {
        for (let i = 0; i < 26; i++) { const p = ((t - a) * 0.6 + i / 26) % 1; ctx.save(); ctx.translate((i * 61) % 1080, 560 + p * 800); ctx.rotate(t * 3 + i); G.rrect(ctx, -9, -14, 18, 28, 4, { fill: [CEL, '#fff', GOLD][i % 3], lw: 0, seed: 300 + i }); ctx.restore(); }
        papa(ctx, 380, 1320 - Math.abs(Math.sin(t * 4)) * 50, 1.0, t, { mood: 'happy', wave: true });
        cup(ctx, 760, 1000, 1.3 * pop(t, ev.qatar - 0.2, 0.4), t);
        C.pill(ctx, t, ev.mundial, 'el mundial', CX, 630, '#FFD22E');
        if (t > ev.qatar - 0.1) BIG(ctx, t, ev.qatar, 'CAMPEÓN', 760, 740, '#FFD22E', 100);
      } else {
        hijo(ctx, CX, 1330, 1.0, t, { mood: t > ev.cero ? 'cry' : 'sad' });
        C.pill(ctx, t, ev.seis, '6 mundiales', CX, 640, '#fff');
        if (t > ev.eliminacion - 0.1) C.pill(ctx, t, ev.eliminacion, 'en eliminación directa', CX, 730, '#FF8A8A');
        if (t > ev.cero - 0.1) BIG(ctx, t, ev.cero, '0 GOLES', CX, 860, '#FF6A6A', 130);
        for (let i = 0; i < 6; i++) { const p = ((t - ev.seis) * 0.5 + i / 6) % 1; G.ellipse(ctx, 100 + i * 180, 560 + p * 760, 4, 18, { fill: '#7AC8FF', lw: 0, seed: 600 + i, alpha: 0.6 }); }
      }
      return sad ? ['Y el 7 en mundiales:', '*0 goles* en mata-mata'] : ['Y el Mundial:', 'campeón en *Qatar*'];
    },
    function goles(ctx, t, a) {
      punch(ctx, t, [ev.cincuenta, ev.ciento, ev.mandados]);
      pitch(ctx, t);
      const flip = t > ev.ciento - 0.1;
      if (!flip) {
        C.pill(ctx, t, ev.goles, 'goles totales', CX, 640, '#fff');
        if (t > ev.cincuenta - 0.1) BIG(ctx, t, ev.cincuenta, '+50 GOLES', 760, 800, '#FF6A6A', 90);
        hijo(ctx, 780, 1320, 0.85, t, { mood: 'smug', kick: true });
        papa(ctx, 300, 1320, 0.9, t, { mood: 'happy' });
      } else {
        BIG(ctx, t, ev.ciento, '+150', 330, 790, CEL, 130); C.text(ctx, 'asistencias', 330, 870, { size: 50, color: '#fff' });
        papa(ctx, 300, 1320, 0.9, t, { mood: 'smug', kick: true });
        hijo(ctx, 780, 1320, 0.85, t, { mood: 'happy' });
        for (let i = 0; i < 3; i++) { const p = ((t - ev.ciento) * 1.2 + i / 3) % 1; ball(ctx, lerp(380, 740, p), 1230 - Math.sin(p * Math.PI) * 260, 32, -t * 8); }
        if (t > ev.mandados - 0.1) C.pill(ctx, t, ev.mandados, 'le hace los mandados', CX, 1000, '#FFD22E');
      }
      return flip ? ['Pero el 10 dio', '*150 asistencias* más'] : ['¿Más goles?', 'sí, unos *50* más'];
    },
    function cierre(ctx, t, a) {
      punch(ctx, t, [ev.diez, ev.siete, ev.play]);
      C.bg(ctx, '#2A3A6A', '#0A1030');
      const end = t > ev.primo - 0.1;
      if (!end) {
        papa(ctx, 360, 1320, 1.15 * pop(t, a, 0.5), t, { mood: 'smug', wave: true });
        if (t > ev.siete - 0.3) hijo(ctx, lerp(1250, 760, out(t, ev.siete - 0.3, 0.5)), 1320, 0.75, t, { chupete: true });
        if (t > ev.diez - 0.1) C.pill(ctx, t, ev.diez, 'el 10: papá', 360, 650, CEL);
        if (t > ev.siete - 0.1) C.pill(ctx, t, ev.siete, 'el 7: hijo', 760, 740, '#FF8A8A');
      } else {
        // el narrador pierde a la play
        G.rrect(ctx, 190, 640, 700, 420, 30, { fill: '#111522', lw: 8, seed: 520 });
        G.rrect(ctx, 220, 670, 640, 360, 18, { fill: '#2E8A3A', lw: 0, seed: 521 });
        C.text(ctx, '0 - 7', CX, 860 + Math.sin(t * 8) * 6, { size: 120, color: '#FF6A6A', stroke: '#0b1030', strokeW: 12 });
        C.text(ctx, 'GAME OVER', CX, 960, { size: 56, color: '#fff' });
        player(ctx, CX, 1340, 0.62, t, { num: '', shirt: '#888', mood: 'cry', hair: '#2A2A2A', ph: 4 });
        if (t > ev.play - 0.1) for (let i = 0; i < 5; i++) { const p = ((t - ev.play) * 0.9 + i / 5) % 1; C.text(ctx, '#@%!', 860 - p * 220, 1100 + (i * 50) % 160, { size: 50, color: '#FFD22E', alpha: 1 - p * 0.5, stroke: '#0b1030', strokeW: 8 }); }
      }
      return end ? ['Y yo pierdo', 'hasta en la *play*'] : ['El 10 es el papá,', 'el 7 es el *hijo*'];
    },
  ], { zoom: 0.1 });
})();
