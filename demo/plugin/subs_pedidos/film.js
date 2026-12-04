// La oficina de pedidos del Profe (video para FIJAR en el perfil de TikTok; promo de suscripciones).
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
// El Profe = cara de frente del perro verde con birrete (igual que la foto del grupo "Aula Boludatos").
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    forro0: cue(0, 'forro'), pedidos: cue(0, 'pedidos'), dia0: cue(0, 'día'), mil: cue(0, 'mil'), pucha: cue(0, 'pucha'),
    hago: cue(1, 'hago'), cuatro: cue(1, 'cuatro'), cuenta: cue(1, 'cuenta'), termo1: cue(1, 'termo'), doscientos: cue(1, 'doscientos'), dias1: cue(1, 'días'),
    termino: cue(2, 'terminó'), ornito: cue(2, 'ornitorrinco'), fila: cue(2, 'fila'), precio: cue(2, 'precio'), papafrita: cue(2, 'papafrita'),
    salame: cue(3, 'salame'), aula: cue(3, 'aula'), chat: cue(3, 'chat'), stickers: cue(3, 'stickers'), exclusivos: cue(3, 'exclusivos'),
    cabeza: cue(4, 'cabeza'), cuela: cue(4, 'cuela'), todos: cue(4, 'todos'), nombro: cue(4, 'nombro'), video4: cue(4, 'video'),
    forro5: cue(5, 'forro'), oro: cue(5, 'oro'), sale: cue(5, 'sale'), puteada: cue(5, 'puteada'), regalo: cue(5, 'regalo'),
    sub: cue(6, 'sub'), gil: cue(6, 'gil'), capaz: cue(6, 'capaz'), boton: cue(6, 'botón'), perfil: cue(6, 'perfil'), clase: cue(6, 'clase'),
  };
  const VERDE = '#3FE07A', VERDE2 = '#2a8a4a', HOCICO = '#9ff0b8', AMA = '#FFD22E', ORO = '#F2C230', ORO2 = '#B8860B', ROJO = '#E8384F', AZUL = '#1d4ed8';
  const BIG = (ctx, t, t0, s, x, y, color = AMA, size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };

  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.08 * e; sh += 12 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  function rays(ctx, t, color = AMA, alpha = 0.14, cy = 940) { G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 }); }

  // ---------- el Profe (cara de frente). (x,y) = centro de la cabeza. o: { mood:'smug'|'shock'|'angry', color, cap, crown, glasses, tongue }
  function profe(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const col = o.color || VERDE, dark = o.dark || VERDE2, snout = o.snout || HOCICO, mood = o.mood || 'smug';
    const bob = Math.sin(t * 4 + (o.ph || 0)) * 8, tilt = Math.sin(t * 2.6 + (o.ph || 0)) * 0.05;
    ctx.save(); ctx.translate(x, y + bob); ctx.rotate(tilt); ctx.scale(s, s);
    const ear = Math.sin(t * 6 + (o.ph || 0)) * 0.08;
    ctx.save(); ctx.translate(-190, -120); ctx.rotate(ear); G.poly(ctx, [[0, 0], [-80, 40], [-110, 190], [-70, 280], [-20, 250], [10, 130]], { fill: dark, lw: 7, seed: 900 }); ctx.restore();
    ctx.save(); ctx.translate(190, -120); ctx.rotate(-ear); G.poly(ctx, [[0, 0], [80, 40], [110, 190], [70, 280], [20, 250], [-10, 130]], { fill: dark, lw: 7, seed: 901 }); ctx.restore();
    G.ellipse(ctx, 0, 0, 235, 215, { fill: col, lw: 8, seed: 902 });
    G.ellipse(ctx, 0, 100, 125, 88, { fill: snout, lw: 0, seed: 903 });
    // ojos bizcos (parpadean de vez en cuando)
    const blink = ((t + (o.ph || 0)) % 3.1) < 0.12;
    const er = mood === 'shock' ? 64 : 56;
    for (const ex of [-85, 85]) {
      G.ellipse(ctx, ex, -25, er, blink ? 8 : er, { fill: '#fff', lw: 6, seed: 904 + (ex > 0) });
      if (!blink) { const px = ex > 0 ? ex - 28 : ex + 28; G.ellipse(ctx, px, -14, mood === 'shock' ? 18 : 25, mood === 'shock' ? 18 : 25, { fill: '#111', lw: 0, seed: 906 + (ex > 0) }); G.ellipse(ctx, px + 7, -22, 7, 7, { fill: '#fff', lw: 0, seed: 908 }); }
    }
    if (o.glasses) { G.rrect(ctx, -160, -70, 140, 80, 24, { fill: '#111', lw: 4, seed: 940 }); G.rrect(ctx, 20, -70, 140, 80, 24, { fill: '#111', lw: 4, seed: 941 }); G.line(ctx, [[-20, -40], [20, -40]], { lw: 8, seed: 942 });
      G.line(ctx, [[-130, -55], [-90, -55]], { lw: 5, color: '#fff', seed: 943 }); }
    // cejas
    const by = mood === 'shock' ? -130 : -98, bt = mood === 'angry' ? 22 : mood === 'shock' ? -14 : 12;
    G.line(ctx, [[-145, by - bt], [-35, by + bt]], { lw: 14, seed: 910 });
    G.line(ctx, [[145, by - bt], [35, by + bt]], { lw: 14, seed: 911 });
    G.ellipse(ctx, 0, 65, 40, 27, { fill: '#111', lw: 0, seed: 912 });
    if (mood === 'shock') { G.ellipse(ctx, 0, 150, 40, 48 + Math.sin(t * 9) * 6, { fill: '#5A1A1A', lw: 6, seed: 913 });
      for (const sx of [-210, 215]) { const p = (t * 1.4 + (sx > 0 ? 0.5 : 0)) % 1; G.ellipse(ctx, sx, -60 + p * 120, 12, 20, { fill: '#7AC8FF', lw: 3, seed: 914, alpha: 1 - p }); } }
    else if (mood === 'angry') { G.line(ctx, [[-60, 145], [0, 125], [60, 145]], { lw: 10, seed: 915 }); }
    else { G.line(ctx, [[-60, 125], [0, 168], [70, 118]], { lw: 10, seed: 916 });
      if (o.tongue !== false) { const w = Math.sin(t * 7) * 6; G.ellipse(ctx, 32, 168 + w * 0.3, 26, 34 + w, { fill: '#ff5a7a', lw: 6, seed: 917 }); } }
    if (o.crown) { const cy = -235; G.poly(ctx, [[-120, cy + 40], [-130, cy - 70], [-65, cy - 10], [0, cy - 95], [65, cy - 10], [130, cy - 70], [120, cy + 40]], { fill: ORO, lw: 7, seed: 920 });
      for (const [gx, gc] of [[-70, ROJO], [0, '#3AA0FF'], [70, ROJO]]) G.ellipse(ctx, gx, cy + 10, 15, 15, { fill: gc, lw: 4, seed: 921 }); }
    else if (o.cap !== false) {
      G.poly(ctx, [[-130, -185], [-130, -250], [0, -275], [130, -250], [130, -185], [0, -210]], { fill: '#141414', lw: 6, seed: 925 });
      G.poly(ctx, [[0, -375], [250, -290], [0, -210], [-250, -290]], { fill: '#1c1c1c', lw: 8, seed: 926 });
      G.ellipse(ctx, 0, -292, 14, 14, { fill: AMA, lw: 0, seed: 927 });
      const sw = Math.sin(t * 5) * 14;
      G.line(ctx, [[0, -292], [110, -280], [160 + sw * 0.3, -250], [160 + sw, -170]], { lw: 10, color: AMA, seed: 928 });
      G.poly(ctx, [[146 + sw, -175], [174 + sw, -175], [182 + sw, -115], [138 + sw, -115]], { fill: AMA, lw: 3, seed: 929 });
    }
    ctx.restore();
  }

  // perrito de la fila (el verde de perfil, de color variable). (x,y) = panza
  function pup(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const col = o.color || '#9AA0AA', leg = o.leg || '#6A707A', ph = o.ph || 0, hop = o.hop ? Math.abs(Math.sin(t * 9 + ph)) * 30 : Math.abs(Math.sin(t * 5 + ph)) * 6;
    ctx.save(); ctx.translate(x, y - hop); ctx.scale(s * (o.flip ? -1 : 1), s);
    for (const lx of [-50, 40]) G.line(ctx, [[lx, 30], [lx + Math.sin(t * 9 + ph + lx) * (o.run ? 12 : 3), 80]], { lw: 12, color: leg, seed: 950 });
    G.line(ctx, [[-78, -8], [-104, -30 + Math.sin(t * 10 + ph) * 10]], { lw: 9, color: leg, seed: 951 });
    G.ellipse(ctx, 0, 0, 80, 46, { fill: col, lw: 5, seed: 952 });
    if (o.termo) { // cabeza de termo
      G.rrect(ctx, 40, -120, 64, 110, 18, { fill: '#C83A3A', lw: 5, seed: 953 }); G.rrect(ctx, 46, -142, 52, 28, 8, { fill: '#2A2A2A', lw: 4, seed: 954 });
      G.ellipse(ctx, 82, -78, 6, 6, { fill: '#111', lw: 0, seed: 955 }); G.rrect(ctx, 46, -60, 52, 10, 3, { fill: '#F4F1EA', lw: 0, seed: 956 });
    } else {
      G.ellipse(ctx, 70, -40, 40, 34, { fill: col, lw: 5, seed: 957 });
      G.ellipse(ctx, 82, -46, 6, 6, { fill: '#111', lw: 0, seed: 958 });
      if (o.crown) G.poly(ctx, [[42, -66], [40, -104], [62, -82], [76, -112], [90, -82], [112, -104], [106, -66]], { fill: ORO, lw: 4, seed: 959 });
    }
    ctx.restore();
  }

  function bubble(ctx, x, y, s, str, color = '#fff', tc = '#0b1030', seed = 1) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const w = Math.max(220, str.length * 25 + 60);
    G.rrect(ctx, -w / 2, -42, w, 84, 28, { fill: color, lw: 5, seed });
    G.poly(ctx, [[-w / 2 + 40, 38], [-w / 2 + 30, 76], [-w / 2 + 80, 38]], { fill: color, lw: 5, seed: seed + 1 });
    C.text(ctx, str, 0, 14, { size: 38, color: tc });
    ctx.restore();
  }
  // tarjeta de nivel
  function card(ctx, t, t0, x, y, name, fill, tc = '#fff', sub = '') {
    if (t <= t0) return;
    const s = pop(t, t0, 0.4);
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.04 + Math.sin(t * 3) * 0.02); ctx.scale(s, s);
    G.rrect(ctx, -330, -75, 660, 150, 28, { fill, lw: 9, seed: 970 });
    C.text(ctx, name, 0, sub ? 4 : 24, { size: 76, color: tc, stroke: '#0b1030', strokeW: 10 });
    if (sub) C.text(ctx, sub, 0, 56, { size: 34, color: tc });
    ctx.restore();
  }
  function perk(ctx, t, t0, x, y, str, i) {
    if (t <= t0) return;
    const s = pop(t, t0, 0.3), dx = (1 - clamp((t - t0) / 0.35)) * 300;
    ctx.save(); ctx.translate(x + dx, y + Math.sin(t * 4 + i) * 5); ctx.scale(s, s);
    G.rrect(ctx, -300, -44, 600, 88, 22, { fill: 'rgba(11,16,48,0.85)', lw: 5, seed: 980 + i });
    G.ellipse(ctx, -250, 0, 26, 26, { fill: VERDE, lw: 4, seed: 990 + i });
    G.line(ctx, [[-262, 0], [-252, 12], [-234, -12]], { lw: 7, color: '#0b1030', seed: 995 + i });
    C.text(ctx, str, 30, 14, { size: 42, color: '#fff' });
    ctx.restore();
  }

  C.film([
    // 0 — más de mil pedidos por día
    function hook(ctx, t, a) {
      punch(ctx, t, [ev.forro0, ev.mil, ev.pucha]);
      C.bg(ctx, '#2A1060', '#0A1030');
      rays(ctx, t, AMA, 0.1);
      // celular que explota de notificaciones
      const ph = pop(t, a, 0.4), jig = t > ev.pedidos ? Math.sin(t * 40) * 6 : 0;
      ctx.save(); ctx.translate(300 + jig, 1010); ctx.scale(ph, ph); ctx.rotate(-0.08);
      G.rrect(ctx, -150, -280, 300, 560, 44, { fill: '#111522', lw: 8, seed: 800 });
      G.rrect(ctx, -126, -250, 252, 500, 26, { fill: '#2B3A6A', lw: 0, seed: 801 });
      const n = t > ev.pedidos ? Math.floor((t - ev.pedidos) * 9) : 0;
      for (let i = 0; i < 6; i++) { const k = (n + i) % 6; G.rrect(ctx, -110, -230 + i * 78, 220, 60, 14, { fill: ['#fff', '#FFE68A', '#BDEBFF'][k % 3], lw: 3, seed: 802 + i }); G.ellipse(ctx, -84, -200 + i * 78, 16, 16, { fill: [ROJO, VERDE, AZUL][k % 3], lw: 0, seed: 810 + i }); }
      ctx.restore();
      // pedidos que salen volando
      const pedidos = ['hacé el pulpo', '¿y el ornitorrinco?', 'hacé de mi gato', 'PEDIDO URGENTE', 'hacé de Boca', 'el carpincho 2', 'dato de mi abuela', 'hacé de mí'];
      if (t > ev.pedidos - 0.1) for (let i = 0; i < pedidos.length; i++) {
        const t0 = ev.pedidos + i * 0.22; if (t < t0) continue;
        const p = ((t - t0) * 0.35) % 1, x = 540 + ((i * 173) % 480), y = 1240 - p * 640;
        ctx.save(); ctx.globalAlpha = clamp(1.2 - p); bubble(ctx, Math.min(x, 1080 - 30 - pedidos[i].length * 13), y, 0.8 * pop(t, t0, 0.25), pedidos[i], ['#fff', '#FFE68A', '#BDEBFF'][i % 3], '#0b1030', 820 + i * 2); ctx.restore();
      }
      if (t > ev.mil - 0.15) { C.text(ctx, '+', 600, 700, { size: 110 * pop(t, ev.mil - 0.15, 0.3), color: AMA, stroke: '#0b1030', strokeW: 12 }); C.count(ctx, t, ev.mil - 0.15, 1000, 800, 720, { size: 140, color: AMA }); C.pill(ctx, t, ev.mil, 'pedidos por día', 790, 830, '#fff'); }
      else C.pill(ctx, t, ev.pedidos, '¿cuántos pedidos?', 760, 680, '#fff');
      profe(ctx, 820, 1180, 0.42 * pop(t, ev.dia0 - 0.4, 0.4), t, { mood: 'shock' });
      return ['Escuchame, forro:', 'más de *mil* pedidos'];
    },
    // 1 — 4 videos por día → 250 días
    function cuenta(ctx, t, a) {
      punch(ctx, t, [ev.cuatro, ev.doscientos]);
      C.bg(ctx, '#123A5A', '#0A1030');
      // pizarrón
      G.rrect(ctx, 90, 590, 900, 470, 24, { fill: '#5A3A1A', lw: 8, seed: 830 });
      G.rrect(ctx, 115, 615, 850, 420, 12, { fill: '#1F4A34', lw: 0, seed: 831 });
      C.text(ctx, '1000 pedidos', CX, 700, { size: 64, color: '#F4F1EA' });
      if (t > ev.cuatro - 0.1) C.text(ctx, '÷ 4 videos', CX, 800, { size: 64 * pop(t, ev.cuatro - 0.1, 0.3), color: '#FF8A8A' });
      if (t > ev.cuenta - 0.1) G.line(ctx, [[260, 840], [lerp(260, 820, clamp((t - ev.cuenta) / 0.5)), 840]], { lw: 8, color: '#F4F1EA', seed: 832 });
      if (t > ev.doscientos - 0.15) BIG(ctx, t, ev.doscientos - 0.15, '250 DÍAS', CX, 960, AMA, 120);
      // hojas de calendario que vuelan
      if (t > ev.doscientos) for (let i = 0; i < 7; i++) { const p = ((t - ev.doscientos) * 0.8 + i / 7) % 1;
        ctx.save(); ctx.translate(140 + i * 130 + Math.sin(t * 3 + i) * 30, 1080 + p * 260); ctx.rotate(t * 2 + i); ctx.globalAlpha = 1 - p;
        G.rrect(ctx, -40, -46, 80, 92, 8, { fill: '#fff', lw: 4, seed: 840 + i }); G.rrect(ctx, -40, -46, 80, 24, 6, { fill: ROJO, lw: 0, seed: 848 + i }); ctx.restore(); }
      // el Profe con la tiza
      profe(ctx, t > ev.doscientos ? 840 : 880, 1210, 0.36, t, { mood: t > ev.doscientos ? 'shock' : 'angry', ph: 1 });
      if (t > ev.hago - 0.1 && t < ev.cuenta) C.pill(ctx, t, ev.hago, 'videos por día', 330, 1130, '#fff');
      return t > ev.doscientos ? ['Hacé la cuenta:', '*250 días* de pedidos'] : ['¿Y cuántos hago?', 'solo *cuatro*'];
    },
    // 2 — los pedidos tienen fila y la fila tiene precio
    function fila(ctx, t, a) {
      punch(ctx, t, [ev.ornito, ev.fila, ev.precio]);
      C.bg(ctx, '#3A1A4A', '#100818');
      const queue = t > ev.fila - 0.2;
      if (!queue) {
        bubble(ctx, CX, 860, 1.4 * pop(t, a, 0.35), 'hacé uno del ornitorrinco', '#fff', '#0b1030', 860);
        if (t > ev.ornito) { const k = clamp((t - ev.ornito) / 0.3); G.line(ctx, [[180, 760], [lerp(180, 900, k), lerp(760, 960, k)]], { lw: 22, color: ROJO, seed: 862 }); G.line(ctx, [[900, 760], [lerp(900, 180, k), lerp(760, 960, k)]], { lw: 22, color: ROJO, seed: 863 }); }
        profe(ctx, CX, 1180, 0.4, t, { mood: 'angry' });
      } else {
        // puerta del aula + soga de terciopelo + fila
        G.rrect(ctx, 760, 640, 260, 640, 18, { fill: '#6A3A1A', lw: 8, seed: 870 }); G.rrect(ctx, 790, 680, 200, 140, 10, { fill: '#2B3A6A', lw: 4, seed: 871 });
        C.text(ctx, 'AULA', 890, 770, { size: 50, color: AMA });
        for (const px of [250, 700]) { G.rrect(ctx, px - 12, 1100, 24, 180, 6, { fill: ORO, lw: 4, seed: 872 }); G.ellipse(ctx, px, 1095, 22, 22, { fill: ORO, lw: 4, seed: 873 }); }
        ctx.save(); ctx.strokeStyle = '#B0123A'; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(250, 1110); ctx.quadraticCurveTo(475, 1170 + Math.sin(t * 3) * 10, 700, 1110); ctx.stroke(); ctx.restore();
        for (let i = 0; i < 6; i++) pup(ctx, lerp(1300, 130 + i * 110, out(t, ev.fila - 0.2 + i * 0.08, 0.5)), 1270, 0.55, t, { color: ['#9AA0AA', '#B8A890', '#A0B8C8'][i % 3], ph: i });
        profe(ctx, 560, 900, 0.33 * pop(t, ev.fila, 0.3), t, { mood: 'smug', glasses: true, tongue: false });
        if (t > ev.precio - 0.1) { const s = pop(t, ev.precio - 0.1, 0.35); ctx.save(); ctx.translate(560, 650); ctx.rotate(Math.sin(t * 4) * 0.05); ctx.scale(s, s);
          G.rrect(ctx, -250, -50, 500, 100, 18, { fill: ROJO, lw: 7, seed: 880 }); C.text(ctx, 'SOLO SUBS', 0, 20, { size: 64, color: '#fff' }); ctx.restore(); }
      }
      return queue ? ['Desde hoy:', 'la fila tiene *precio*'] : ['Se terminó el', '"hacé uno del *ornitorrinco*"'];
    },
    // 3 — Salame
    function salame(ctx, t, a) {
      punch(ctx, t, [ev.salame, ev.aula]);
      C.bg(ctx, '#1A4A3A', '#0A1A12');
      rays(ctx, t, VERDE, 0.12);
      card(ctx, t, ev.salame - 0.15, CX, 650, 'SALAME', '#C8505A', '#fff', 'nivel 1');
      // salame con birrete
      const s = pop(t, ev.salame - 0.15, 0.4);
      ctx.save(); ctx.translate(230, 1110 + Math.sin(t * 4) * 10); ctx.rotate(-0.3 + Math.sin(t * 3) * 0.08); ctx.scale(s, s);
      G.ellipse(ctx, 0, 0, 70, 160, { fill: '#B8404A', lw: 7, seed: 885 });
      for (let i = 0; i < 9; i++) G.ellipse(ctx, Math.sin(i * 2.3) * 36, -110 + i * 26, 10, 8, { fill: '#F4D8C8', lw: 0, seed: 886 + i });
      G.ellipse(ctx, -22, -60, 9, 11, { fill: '#111', lw: 0, seed: 896 }); G.ellipse(ctx, 22, -60, 9, 11, { fill: '#111', lw: 0, seed: 897 });
      G.line(ctx, [[-20, -24], [0, -14], [22, -26]], { lw: 5, seed: 898 });
      ctx.restore();
      perk(ctx, t, ev.chat - 0.1, 640, 820, 'chat de grupo', 0);
      perk(ctx, t, ev.stickers - 0.1, 640, 930, 'stickers del Profe', 1);
      perk(ctx, t, ev.exclusivos - 0.1, 640, 1040, 'videos exclusivos', 2);
      pup(ctx, lerp(500, 800, (t * 0.3) % 1), 1250, 0.6, t, { color: VERDE, leg: VERDE2, run: true });
      return ['Si sos Salame:', 'entrás al *aula*'];
    },
    // 4 — Cabeza de Termo
    function termo(ctx, t, a) {
      punch(ctx, t, [ev.cuela, ev.nombro]);
      C.bg(ctx, '#5A2A1A', '#1A0A06');
      rays(ctx, t, '#FF8A5A', 0.12);
      card(ctx, t, ev.cabeza - 0.1, CX, 640, 'CABEZA DE TERMO', '#E8703A', '#fff', 'nivel 2 · el más elegido');
      // fila: el termo se cuela adelante
      const k = out(t, ev.cuela, 0.6);
      for (let i = 0; i < 5; i++) pup(ctx, 160 + i * 150 + (t > ev.cuela ? 150 * clamp(k) : 0), 1260, 0.5, t, { color: '#9AA0AA', ph: i, flip: true });
      const tx = lerp(1050, 160 - 40, k), ty = 1260 - Math.sin(clamp(k) * Math.PI) * 180;
      pup(ctx, t > ev.cuela - 0.2 ? tx : 1050, ty, 0.62, t, { termo: true, color: '#3FA0E0', leg: '#2A6A9A', flip: true, run: true });
      if (t > ev.todos - 0.1) C.pill(ctx, t, ev.todos, 'pedido primero', 300, 1010, AMA);
      // tele con tu nombre
      if (t > ev.nombro - 0.15) { const s = pop(t, ev.nombro - 0.15, 0.35); ctx.save(); ctx.translate(780, 930); ctx.scale(s, s); ctx.rotate(Math.sin(t * 3) * 0.04);
        G.rrect(ctx, -170, -110, 340, 220, 20, { fill: '#111522', lw: 8, seed: 900 }); G.rrect(ctx, -148, -90, 296, 180, 10, { fill: '#2B3A6A', lw: 0, seed: 901 });
        C.text(ctx, '@vos', 0, 0, { size: 62, color: AMA, stroke: '#0b1030', strokeW: 8 }); C.text(ctx, 'en el video', 0, 56, { size: 32, color: '#fff' });
        G.line(ctx, [[-60, 110], [-90, 160]], { lw: 8, seed: 902 }); G.line(ctx, [[60, 110], [90, 160]], { lw: 8, seed: 903 }); ctx.restore(); }
      return ['Si sos Cabeza de Termo:', 'te *colás* adelante'];
    },
    // 5 — Forro de Oro
    function oro(ctx, t, a) {
      punch(ctx, t, [ev.oro, ev.sale, ev.puteada]);
      C.bg(ctx, '#4A3A0A', '#120A04');
      C.glow(ctx, CX, 980, 560, '255,210,110', 0.25 + 0.1 * Math.sin(t * 3));
      rays(ctx, t, ORO, 0.2, 980);
      card(ctx, t, ev.forro5 - 0.1, CX, 640, 'FORRO DE ORO', ORO, '#0b1030', 'nivel 3 · VIP total');
      // lluvia de monedas
      for (let i = 0; i < 14; i++) { const p = ((t - a) * 0.5 + i / 14) % 1; ctx.save(); ctx.translate(60 + (i * 79) % 980, 740 + p * 600); ctx.scale(Math.cos(t * 5 + i), 1); G.ellipse(ctx, 0, 0, 22, 22, { fill: ORO, lw: 4, seed: 910 + i }); ctx.restore(); }
      profe(ctx, 330, 1060, 0.48 * pop(t, ev.oro - 0.2, 0.4), t, { color: ORO, dark: ORO2, snout: '#FFE9A0', crown: true, mood: 'smug' });
      if (t > ev.sale - 0.1) { const s = pop(t, ev.sale - 0.1, 0.3); ctx.save(); ctx.translate(780, 860); ctx.rotate(-0.18); ctx.scale(s, s);
        G.rrect(ctx, -200, -55, 400, 110, 14, { fill: '#FFF4D6', lw: 10, seed: 920 }); C.text(ctx, 'SÍ O SÍ', 0, 24, { size: 72, color: ROJO }); ctx.restore(); }
      if (t > ev.puteada - 0.15) { const s = pop(t, ev.puteada - 0.15, 0.35); bubble(ctx, 760, 1080 + Math.sin(t * 6) * 6, 1.25 * s, '#@%!  tu nombre', '#fff', ROJO, 925);
        C.pill(ctx, t, ev.regalo, 'puteada personal', 760, 1220, ORO); }
      return ['Si sos Forro de Oro:', 'sale *sí o sí*'];
    },
    // 6 — si no sos sub... capaz. El botón está en el perfil.
    function cierre(ctx, t, a) {
      punch(ctx, t, [ev.gil, ev.capaz, ev.clase]);
      C.bg(ctx, '#2A3A6A', '#0A1030');
      const end = t > ev.boton - 0.2;
      if (!end) {
        // el que no es sub: comenta y comenta, y los comentarios van al tacho
        pup(ctx, 260, 1200, 0.75, t, { color: '#9AA0AA', ph: 2 });
        for (let i = 0; i < 5; i++) { const p = ((t - a) * 0.6 + i / 5) % 1; ctx.save(); ctx.globalAlpha = 1 - p * 0.6;
          bubble(ctx, lerp(360, 780, p), 1040 - Math.sin(p * Math.PI) * 260, 0.55, 'hacé el pulpo', '#fff', '#0b1030', 930 + i); ctx.restore(); }
        G.poly(ctx, [[700, 1060], [880, 1060], [860, 1290], [720, 1290]], { fill: '#6A707A', lw: 7, seed: 940 }); G.rrect(ctx, 680, 1030, 220, 36, 10, { fill: '#8A909A', lw: 6, seed: 941 });
        C.pill(ctx, t, ev.sub, 'sin suscripción', CX, 650, '#fff');
        if (t > ev.capaz - 0.1) { C.pill(ctx, t, ev.capaz, 'turno n° 1.237.512', CX, 760, AMA); profe(ctx, 820, 800, 0.24, t, { mood: 'smug', ph: 2 }); }
      } else {
        rays(ctx, t, AMA, 0.16);
        // botón gigante de suscribirse
        const pulse = 1 + Math.sin(t * 7) * 0.05, s = pop(t, ev.boton - 0.2, 0.4) * pulse;
        ctx.save(); ctx.translate(CX, 1000); ctx.scale(s, s);
        G.rrect(ctx, -330, -90, 660, 180, 90, { fill: ROJO, lw: 10, seed: 950 });
        C.text(ctx, 'SUSCRIBIRSE', 0, 26, { size: 84, color: '#fff' });
        ctx.restore();
        // flecha
        if (t > ev.perfil - 0.1) { const y = 760 + Math.sin(t * 8) * 22; G.poly(ctx, [[CX - 40, y - 100], [CX + 40, y - 100], [CX + 40, y], [CX + 90, y], [CX, y + 90], [CX - 90, y], [CX - 40, y]], { fill: AMA, lw: 7, seed: 955 });
          C.pill(ctx, t, ev.perfil, 'en mi perfil', CX, 620, '#fff'); }
        profe(ctx, 230, 1230, 0.32, t, { mood: 'smug', ph: 3 });
        if (t > ev.clase - 0.1) BIG(ctx, t, ev.clase, 'CLASE TERMINADA', CX, 1240, AMA, 70);
      }
      return end ? ['El botón está acá:', '*suscribite*, salame'] : ['¿Y si no sos sub?', 'capaz algún día... *capaz*'];
    },
  ], { zoom: 0.1 });
})();
