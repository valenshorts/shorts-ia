// El rape abisal: la hembra con la caña luminosa, el macho diminuto que la muerde, se funde, se atrofia y queda de saquito; varios a la vez.
// Zona útil: y 560-1340. Titular con curvas GSAP. Fondo del mar negro con nieve marina.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    fondo: cue(0, 'fondo'), toxico: cue(0, 'tóxico'),
    luz: cue(1, 'luz'), cana: cue(1, 'caña'), lucecita: cue(1, 'lucecita'), pescar: cue(1, 'pescar'),
    hembra: cue(2, 'hembra'), macho: cue(2, 'macho'), diminuto: cue(2, 'diminuto'),
    encuentra: cue(3, 'encuentra'), muerde: cue(3, 'muerde'), suelta: cue(3, 'suelta'),
    funde: cue(4, 'funde'), sangre: cue(4, 'sangre'),
    ojos: cue(5, 'ojos'), organos: cue(5, 'órganos'), saquito: cue(5, 'saquito'),
    varios: cue(6, 'varios'), turra: cue(6, 'turra'),
    mina: cue(7, 'mina'), personalidad: cue(7, 'personalidad'), pollerudo: cue(7, 'pollerudo'),
  };
  const INK = '#0b1030', PIEL = '#5A4A6A', PIEL2 = '#3A2E48';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };

  function abismo(ctx, t, rgb = '0,0,0') {
    C.bg(ctx, '#0A1838', '#1E3468'); C.glow(ctx, CX, 600, 500, '90,140,255', 0.18);
    for (let i = 0; i < 40; i++) { const x = (i * 137) % 1080 + Math.sin(t * 0.5 + i) * 20, y = ((i * 211) + t * 25) % 1920;
      ctx.save(); ctx.globalAlpha = 0.25 + 0.2 * Math.sin(i); ctx.fillStyle = '#C8D8FF'; ctx.beginPath(); ctx.arc(x, y, 2 + (i % 3), 0, 7); ctx.fill(); ctx.restore(); }
  }
  // la hembra de rape mirando a la izquierda: boca enorme con dientes, caña con lucecita
  const Z = 1.35, zx = (x) => CX + (x - CX) * Z, zy = (y) => 1060 + (y - 1060) * Z;
  function hembra(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    x = zx(x); y = zy(y); s *= Z;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 1.4) * 10); ctx.scale(s, s);
    // aletas y cola
    G.poly(ctx, [[180, 0], [300, -70 + Math.sin(t * 3) * 14], [300, 70 - Math.sin(t * 3) * 14]], { fill: PIEL2, lw: 6, seed: 10 });
    G.poly(ctx, [[40, 120], [10, 200 + Math.sin(t * 4) * 10], [-40, 130]], { fill: PIEL2, lw: 5, seed: 11 });
    // cuerpo
    G.ellipse(ctx, 0, 0, 220, 170, { fill: PIEL, lw: 7, seed: 12 });
    // boca abierta con dientes
    const ab = 0.7 + 0.3 * Math.sin(t * 2);
    G.poly(ctx, [[-210, -60], [-60, 10], [-210, 90 * ab]], { fill: '#1A0A14', lw: 6, seed: 13 });
    for (let k = 0; k < 5; k++) { G.poly(ctx, [[-200 + k * 28, -50 + k * 12], [-188 + k * 28, -10 + k * 8], [-176 + k * 28, -44 + k * 12]], { fill: '#F4F0E0', lw: 2, seed: 14 + k });
      G.poly(ctx, [[-200 + k * 28, 80 * ab - k * 14], [-188 + k * 28, 40 * ab - k * 8], [-176 + k * 28, 76 * ab - k * 14]], { fill: '#F4F0E0', lw: 2, seed: 20 + k }); }
    // ojo chiquito
    G.ellipse(ctx, -60, -80, 18, 18, { fill: '#DDD', lw: 4, seed: 30 }); G.ellipse(ctx, -64, -80, 8, 8, { fill: INK, lw: 0, seed: 31 });
    // caña y lucecita
    const lx = -260 + Math.sin(t * 2) * 20, ly = -260 + Math.cos(t * 1.7) * 14;
    G.line(ctx, [[-40, -150], [-140, -260], [lx, ly]], { color: '#8A7A9A', lw: 7, seed: 32 });
    if (o.luz !== 0) { C.glow(ctx, lx, ly, 120, '120,255,230', 0.8); G.ellipse(ctx, lx, ly, 22, 22, { fill: '#B8FFF0', lw: 3, seed: 33 }); }
    ctx.restore();
  }
  // el macho: pececito con cara de enamorado. fusion 0..1 (se derrite), saquito 0..1
  function macho(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    if (!o.noZ) { x = zx(x); y = zy(y); s *= Z; }
    C.glow(ctx, x, y, 90 * s, '255,140,200', 0.25);
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s); ctx.rotate(o.rot || 0);
    const f = o.fusion || 0, q = o.saquito || 0;
    if (q > 0) { // saquito colgando
      G.ellipse(ctx, 0, 30 + 20 * q, 60 - 10 * q, 50 + 20 * q, { fill: '#7A6A8A', lw: 5, seed: 40 });
      G.line(ctx, [[0, -20], [0, 10]], { color: '#7A6A8A', lw: 14, seed: 41 });
    } else {
      G.poly(ctx, [[60, 0], [110, -30 + Math.sin(t * 12) * 8], [110, 30 - Math.sin(t * 12) * 8]], { fill: '#8A7A9A', lw: 4, seed: 42 });
      G.ellipse(ctx, 0, 0, 70 * (1 - 0.3 * f), 44, { fill: '#9A8AAA', lw: 5, seed: 43 });
      if (f < 0.7) { G.ellipse(ctx, -30, -10, 16 * (1 - f), 16 * (1 - f), { fill: '#fff', lw: 3, seed: 44 }); G.ellipse(ctx, -34, -10, 7 * (1 - f), 7 * (1 - f), { fill: INK, lw: 0, seed: 45 });
        if (o.amor) G.heart(ctx, -30, -60 - Math.sin(t * 5) * 6, 1.4, { fill: '#FF6A9A', seed: 46 }); }
    }
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      abismo(ctx, t);
      hembra(ctx, 620, 1000, 1.1 * pop(t, a, 0.5), t);
      macho(ctx, 620 + 230, 1000 + 120, 0.6, t, { amor: true, rot: -0.3 });
      if (t > ev.toxico) { for (let k = 0; k < 3; k++) { const p = ((t * 0.8) + k / 3) % 1; G.heart(ctx, 760 + k * 60, 950 - p * 260, 2.4, { fill: `rgba(140,220,60,${1 - p})`, seed: 50 + k }); }
        C.cartel(ctx, t, ev.toxico, 'AMOR TÓXICO', CX, 700, { col: '#5AB030', size: 60 }); }
      return ['Del fondo del mar', 'Este hijo de p#ta *es un tóxico*'];
    },
    function cana(ctx, t, a) {
      abismo(ctx, t);
      hembra(ctx, 640, 1020, 1.25, t, { luz: t > ev.lucecita - 0.4 ? 1 : 0 });
      // pececitos que se acercan a la luz
      for (let k = 0; k < 3; k++) { const p = ((t - a) * 0.25 + k / 3) % 1; ctx.save(); ctx.translate(lerp(-60, 300, p), 700 + k * 40); G.ellipse(ctx, 0, 0, 30, 16, { fill: '#5A8ACF', lw: 3, seed: 60 + k }); ctx.restore(); }
      if (t > ev.luz) C.pill(ctx, t, ev.luz, 'no llega la luz', 760, 640, '#3A4A8A');
      if (t > ev.cana) C.pill(ctx, t, ev.cana, 'caña con lucecita', 330, 1290, '#78FFE6');
      return ['Pesca con', 'una *lucecita en la cabeza*'];
    },
    function chiquito(ctx, t, a) {
      abismo(ctx, t);
      hembra(ctx, 700, 1000, 1.25, t);
      // lupa sobre el machito
      const mx = 220 + Math.sin(t * 1.5) * 30, my = 760 + Math.cos(t * 1.2) * 20;
      if (t > ev.macho) { G.ellipse(ctx, mx, my, 120, 120, { fill: 'rgba(200,230,255,0.15)', lw: 8, seed: 70 }); G.line(ctx, [[mx + 85, my + 85], [mx + 170, my + 170]], { color: '#C8B070', lw: 18, seed: 71 });
        macho(ctx, mx, my, 0.9 * pop(t, ev.macho, 0.4), t, { amor: true, noZ: true }); }
      if (t > ev.hembra) C.pill(ctx, t, ev.hembra, 'la hembra', 700, 1290, '#B8FFF0');
      if (t > ev.diminuto) C.cartel(ctx, t, ev.diminuto, 'EL MACHO', 240, 600, { col: '#8A7A9A', size: 48 });
      return ['Ella grandota', 'y él *diminuto*'];
    },
    function muerde(ctx, t, a) {
      abismo(ctx, t);
      hembra(ctx, 560, 1000, 1.2, t);
      const p = out(t, a, Math.max(0.3, ev.muerde - a));
      macho(ctx, lerp(1100, 800, p), lerp(800, 1150, p), 0.7, t, { amor: true, rot: lerp(0, -0.6, p) });
      if (t > ev.muerde) { C.globo(ctx, t, ev.muerde, 'ÑAC', 900, 860, { size: 52 }); }
      if (t > ev.suelta) C.pill(ctx, t, ev.suelta, 'no la suelta nunca más', CX, 640, '#E8324A');
      return ['Le muerde la panza', 'y *no la suelta más*'];
    },
    function funde(ctx, t, a) {
      abismo(ctx, t);
      hembra(ctx, 560, 1000, 1.2, t);
      const f = out(t, ev.funde, 1.5);
      macho(ctx, 800, 1150, 0.7, t, { fusion: f, rot: -0.6 });
      if (t > ev.funde) { ctx.save(); ctx.globalAlpha = 0.6 * f; G.ellipse(ctx, 770, 1130, 60, 40, { fill: PIEL, lw: 0, seed: 80 }); ctx.restore(); }
      // gotitas de sangre que circulan entre los dos
      if (t > ev.sangre) for (let k = 0; k < 6; k++) { const q = ((t - ev.sangre) * 0.8 + k / 6) % 1; G.ellipse(ctx, lerp(560, 800, q), lerp(1000, 1150, q) + Math.sin(q * 6) * 30, 9, 9, { fill: '#E8324A', lw: 2, seed: 81 + k }); }
      if (t > ev.funde) C.pill(ctx, t, ev.funde, 'se funden', 800, 640, '#9A8AAA');
      if (t > ev.sangre) C.cartel(ctx, t, ev.sangre, 'HASTA LA SANGRE', 330, 760, { col: '#E8324A', size: 50 });
      return ['Se le funde el cuerpo', 'con *el de ella*'];
    },
    function saquito(ctx, t, a) {
      abismo(ctx, t);
      hembra(ctx, 560, 980, 1.2, t);
      const q = out(t, ev.saquito - 0.4, 1.0);
      macho(ctx, 790, 1160, 0.8, t, { fusion: 1, saquito: q, rot: 0 });
      if (t > ev.ojos) C.pill(ctx, t, ev.ojos, 'sin ojos', 300, 640, '#9A8AAA');
      if (t > ev.organos) C.pill(ctx, t, ev.organos, 'sin órganos', 760, 640, '#9A8AAA');
      if (t > ev.saquito) BIG(ctx, t, ev.saquito, 'UN SAQUITO', CX, 1290, '#FFD22E', 90);
      return ['Queda colgando', 'como *un saquito*'];
    },
    function varios(ctx, t, a) {
      abismo(ctx, t);
      hembra(ctx, 540, 980, 1.2, t);
      const pos = [[790, 1160], [560, 1200], [330, 1130], [700, 780]];
      pos.forEach(([x, y], i) => { const k = t > ev.varios ? pop(t, ev.varios + i * 0.15, 0.3) : (i === 0 ? 1 : 0); macho(ctx, x, y, 0.6 * k, t, { fusion: 1, saquito: 1 }); });
      if (t > ev.varios) C.cartel(ctx, t, ev.varios, 'VARIOS A LA VEZ', CX, 680, { col: '#7A2ACF', size: 54 });
      return ['Y ella', 'tiene *varios colgados*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE0EA', '#FFB0C8');
      // pareja: ella y el saquito con corazones; él dice "SÍ, AMOR"
      hembra(ctx, 540, 1000, 1.05, t);
      macho(ctx, 760, 1150, 0.7, t, { fusion: 1, saquito: 1 });
      if (t > ev.personalidad) C.globo(ctx, t, ev.personalidad, 'SÍ, AMOR', 820, 820, { size: 50, cola: -1 });
      BIG(ctx, t, ev.pollerudo, 'POLLERUDO', CX, 680, '#E8324A', 100);
      return ['Se le borró', '*la personalidad*'];
    },
  ], { titular: 'gsap' });
})();
