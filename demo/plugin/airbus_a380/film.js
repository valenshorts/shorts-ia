// Airbus A380 (pedido de Cotorrabicho). Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    cotorra0: cue(0, 'cotorrabicho'), airbus: cue(0, 'airbus'), grande: cue(0, 'grande'), edificio: cue(0, 'edificio'),
    pisos: cue(1, 'pisos'), ochocientas: cue(1, 'ochocientas'), prima: cue(1, 'prima'),
    alas: cue(2, 'alas'), setenta: cue(2, 'setenta'), gol: cue(2, 'gol'),
    emirates: cue(3, 'emirates'), duchas: cue(3, 'duchas'), tierra: cue(3, 'tierra'), sorete: cue(3, 'sorete'),
    fracaso: cue(4, 'fracaso'), veintiuno: cue(4, 'veintiuno'), doscientos: cue(4, 'doscientos'), motores: cue(4, 'motores'),
    cotorra5: cue(5, 'cotorrabicho'), grandote: cue(5, 'grandote'), caro: cue(5, 'caro'), nadie: cue(5, 'nadie'),
  };
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  const BODY = '#F4F7FB', WING = '#C9D6E8', TAIL = '#2B4A9A', WIN = '#2B4A7A';

  function sky(ctx, t, top = '#2B6FD6', bot = '#9FD3FF', speed = 60) {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 6; i++) {
      const x = ((i * 290 - t * speed) % 1500 + 1500) % 1500 - 200, y = 600 + (i % 3) * 260;
      G.ellipse(ctx, x, y, 120, 44, { fill: '#FFFFFF', lw: 4, seed: 10 + i }); G.ellipse(ctx, x + 70, y - 25, 80, 40, { fill: '#FFFFFF', lw: 4, seed: 20 + i });
    }
  }
  // A380 de costado mirando a la derecha: panza gorda de dos pisos y 4 motores. o: { tear, sad }
  function a380(ctx, x, y, s, t, r = 0, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
    // ala de atrás + motores de atrás
    G.poly(ctx, [[-40, 10], [-170, -110], [-120, -110], [60, 10]], { fill: '#AFC0D8', lw: 5, seed: 101 });
    // cola
    G.poly(ctx, [[-300, -40], [-370, -230], [-290, -230], [-200, -50]], { fill: TAIL, lw: 6, seed: 102 });
    G.poly(ctx, [[-330, 10], [-400, -10], [-390, 30], [-300, 30]], { fill: WING, lw: 5, seed: 103 });
    // fuselaje alto (dos pisos)
    G.rrect(ctx, -360, -80, 680, 150, 70, { fill: BODY, lw: 7, seed: 104 });
    G.ellipse(ctx, 300, -10, 80, 75, { fill: BODY, lw: 7, seed: 105 });
    G.rrect(ctx, -355, -70, 660, 130, 60, { fill: BODY, lw: 0, seed: 106 });
    G.poly(ctx, [[300, -50], [345, -42], [360, -20], [316, -24]], { fill: '#1E3360', lw: 4, seed: 107 });
    G.line(ctx, [[-350, 40], [330, 40]], { color: TAIL, lw: 8, seed: 108 });
    for (let i = 0; i < 11; i++) { G.ellipse(ctx, -260 + i * 50, -38, 10, 12, { fill: WIN, lw: 3, seed: 110 + i }); G.ellipse(ctx, -260 + i * 50, 8, 10, 12, { fill: WIN, lw: 3, seed: 130 + i }); }
    // ala de adelante
    G.poly(ctx, [[-60, 30], [80, 180], [150, 180], [80, 30]], { fill: WING, lw: 6, seed: 150 });
    // 4 motores (2 por ala que se ven)
    const spin = t * 18;
    for (const [ex, ey, sd] of [[20, 110, 160], [85, 150, 165]]) {
      G.rrect(ctx, ex - 45, ey - 22, 90, 44, 22, { fill: '#DDE3EC', lw: 5, seed: sd });
      G.ellipse(ctx, ex + 45, ey, 8, 20, { fill: '#555', lw: 3, seed: sd + 1 });
      G.line(ctx, [[ex + 45, ey - 16 * Math.cos(spin)], [ex + 45, ey + 16 * Math.cos(spin)]], { color: '#ddd', lw: 3, seed: sd + 2 });
    }
    // carita (ojo en la cabina)
    G.ellipse(ctx, 330, -10, 11, o.sad ? 8 : 13, { fill: '#111', lw: 2, seed: 170 });
    if (o.sad) G.line(ctx, [[310, -34], [350, -24]], { lw: 5, seed: 171 });
    if (o.tear) { const p = (t * 0.9) % 1; ctx.save(); ctx.globalAlpha = 1 - p; G.ellipse(ctx, 330, 14 + p * 80, 7, 11, { fill: '#7FD0FF', lw: 2, seed: 172 }); ctx.restore(); }
    ctx.restore();
  }
  function plane2(ctx, x, y, s, t) { // avión bimotor chiquito
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.poly(ctx, [[-60, 0], [-160, -120], [-110, -120], [20, 0]], { fill: '#C9D6E8', lw: 5, seed: 31 });
    G.rrect(ctx, -280, -48, 560, 96, 48, { fill: '#F4F7FB', lw: 6, seed: 30 });
    G.poly(ctx, [[-250, -40], [-300, -150], [-230, -150], [-180, -40]], { fill: '#19B8B2', lw: 5, seed: 32 });
    for (let i = 0; i < 7; i++) G.ellipse(ctx, -150 + i * 55, -12, 13, 16, { fill: '#2B4A7A', lw: 3, seed: 40 + i });
    G.poly(ctx, [[-40, 10], [60, 130], [120, 130], [60, 10]], { fill: '#C9D6E8', lw: 5, seed: 33 });
    G.rrect(ctx, 30, 100, 80, 40, 20, { fill: '#DDE3EC', lw: 4, seed: 34 });
    ctx.restore();
  }
  function car(ctx, x, y, s, col, seed, r = 0) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(s, s);
    G.rrect(ctx, -22, -12, 44, 24, 8, { fill: col, lw: 3, seed });
    G.rrect(ctx, -10, -9, 18, 18, 4, { fill: '#BFE6FF', lw: 2, seed: seed + 1 });
    ctx.restore();
  }
  const CARS = ['#E04848', '#FFD22E', '#3EA0E0', '#4CC07A', '#F08A3A', '#B060D0', '#FFFFFF'];

  C.film([
    function hook(ctx, t, a) {
      sky(ctx, t, '#2B6FD6', '#9FD3FF', 120);
      const k = out(t, a, 1.2);
      a380(ctx, lerp(-500, CX, k), 980 + Math.sin(t * 1.6) * 14, 1.25 * (t > ev.grande ? 1 + 0.06 * Math.sin(t * 5) : 1), t, -0.04);
      C.pill(ctx, t, ev.cotorra0, 'pedido de cotorrabicho', CX, 640, '#FFD22E');
      if (t > ev.airbus - 0.1 && t < ev.edificio) BIG(ctx, t, ev.airbus, 'AIRBUS A380', CX, 760, '#fff', 96);
      if (t > ev.edificio - 0.1) BIG(ctx, t, ev.edificio, 'UN EDIFICIO CON ALAS', CX, 760, '#FFD22E', 80);
      if (t > ev.grande) C.pill(ctx, t, ev.grande, 'el más grande del mundo', CX, 1250, '#fff');
      return ['Prestá atención, cabeza de termo:', 'el *Airbus A380*'];
    },
    function pisos(ctx, t, a) {
      C.bg(ctx, '#1E3360', '#0A1030');
      // corte del fuselaje: dos pisos llenos de cabecitas
      const x0 = 120, w = 840, y1 = 780, y2 = 1000, h = 190;
      G.rrect(ctx, x0 - 20, y1 - 40, w + 40, 2 * h + 100, 90, { fill: '#F4F7FB', lw: 8, seed: 200 });
      G.rrect(ctx, x0, y1, w, h, 20, { fill: '#DCE6F4', lw: 5, seed: 201 });
      G.rrect(ctx, x0, y2 + 10, w, h, 20, { fill: '#DCE6F4', lw: 5, seed: 202 });
      C.pill(ctx, t, ev.pisos, 'piso de arriba', 300, y1 + 20, '#fff');
      C.pill(ctx, t, ev.pisos + 0.3, 'piso de abajo', 300, y2 + 30, '#fff');
      const fill = clamp((t - ev.ochocientas + 0.3) / 1.6);
      const cols = 14, n = Math.floor(fill * cols * 4);
      for (let i = 0; i < n; i++) {
        const row = Math.floor(i / cols), c = i % cols, fl = row < 2 ? y1 : y2 + 10;
        const hx = x0 + 40 + c * 58, hy = fl + 80 + (row % 2) * 60 + Math.sin(t * 6 + i) * 4;
        G.ellipse(ctx, hx, hy, 18, 18, { fill: ['#F2C9A0', '#C68B5E', '#8A5A3A'][i % 3], lw: 3, seed: 300 + i });
      }
      C.count(ctx, t, ev.ochocientas - 0.2, 853, CX, 650, { suf: ' PERSONAS', size: 84 });
      if (t > ev.prima - 0.1) C.pill(ctx, t, ev.prima, 'más que el cumple de 15 de tu prima', CX, 1250, '#FFD22E');
      return ['Adentro tiene', '*dos pisos* enteros'];
    },
    function alas(ctx, t, a) {
      C.bg(ctx, '#3A4A5A', '#1A2230');
      // ala vista de arriba
      const sw = pop(t, a, 0.6);
      ctx.save(); ctx.translate(CX, 980); ctx.scale(sw, sw);
      G.poly(ctx, [[-120, -260], [120, -260], [440, 220], [460, 290], [-460, 290], [-440, 220]], { fill: '#C9D6E8', lw: 8, seed: 400 });
      G.line(ctx, [[0, -260], [0, 290]], { color: '#9AAAC0', lw: 5, seed: 401 });
      ctx.restore();
      const n = Math.floor(clamp((t - ev.setenta + 0.2) / 1.6) * 70);
      for (let i = 0; i < n; i++) {
        const row = Math.floor(i / 10), c = i % 10;
        const wr = 120 + row * 52, x = CX - wr + (c + 0.5) * (2 * wr / 10), y = 760 + row * 70;
        car(ctx, x, y + Math.sin(t * 4 + i) * 2, 0.95 * pop(t, ev.setenta - 0.2 + i * 0.022, 0.25), CARS[i % CARS.length], 500 + i * 2);
      }
      C.count(ctx, t, ev.setenta - 0.2, 70, CX, 650, { suf: ' AUTOS', size: 90 });
      if (t > ev.gol - 0.1) {
        ctx.save(); ctx.fillStyle = 'rgba(10,16,48,0.6)'; ctx.fillRect(0, 1120, 1080, 160); ctx.restore();
        car(ctx, CX + Math.sin(t * 7) * 30, 1200, 2.4, '#E04848', 600, 0.6 + Math.sin(t * 5) * 0.25);
        C.pill(ctx, t, ev.gol, 'vos no estacionás ni un gol', CX, 1120, '#FFB0C0');
      }
      return ['En las alas entran', 'unos *70 autos*'];
    },
    function ducha(ctx, t, a) {
      C.bg(ctx, '#3A2A1A', '#120A06');
      // ventanita con nubes pasando
      G.rrect(ctx, 700, 700, 220, 300, 100, { fill: '#9FD3FF', lw: 7, seed: 700 });
      for (let i = 0; i < 3; i++) { const y = 760 + i * 90, x = 700 + ((i * 70 - t * 160) % 260 + 260) % 260; ctx.save(); ctx.beginPath(); ctx.rect(705, 705, 210, 290); ctx.clip(); G.ellipse(ctx, x, y, 60, 22, { fill: '#fff', lw: 3, seed: 710 + i }); ctx.restore(); }
      // ducha
      G.line(ctx, [[260, 640], [260, 700], [380, 700]], { color: '#C0A060', lw: 10, seed: 720 });
      G.ellipse(ctx, 380, 715, 50, 18, { fill: '#D8B870', lw: 5, seed: 721 });
      if (t > ev.duchas - 0.3) for (let i = 0; i < 18; i++) { const p = ((t - ev.duchas) * 1.4 + i * 0.055) % 1; ctx.save(); ctx.globalAlpha = 0.85; G.line(ctx, [[340 + (i % 6) * 16, 740 + p * 500], [342 + (i % 6) * 16, 770 + p * 500]], { color: '#8FD8FF', lw: 4, seed: 730 + i }); ctx.restore(); }
      C.person(ctx, 380, 1250, 0.95, { pose: 'stand', style: { shirt: '#F4F4F4' } });
      for (let i = 0; i < 5; i++) { const p = (t * 0.5 + i * 0.2) % 1; ctx.save(); ctx.globalAlpha = 0.5 * (1 - p); G.ellipse(ctx, 300 + i * 40, 1100 - p * 300, 22, 22, { fill: '#fff', lw: 2, seed: 760 + i }); ctx.restore(); }
      C.pill(ctx, t, ev.emirates, 'emirates', 810, 650, '#FFD22E');
      if (t > ev.duchas) C.pill(ctx, t, ev.duchas, 'duchas en primera clase', CX, 1110, '#fff');
      if (t > ev.sorete - 0.1) BIG(ctx, t, ev.sorete, '¿Y VOS? NI EN TIERRA', 700 - 80, 1220, '#FFB0C0', 64);
      return ['Duchas en pleno vuelo', 'en *primera clase*'];
    },
    function fracaso(ctx, t, a) {
      sky(ctx, t, '#5A6A80', '#B8C4D0', 40);
      const drop = out(t, ev.fracaso - 0.2, 2.5);
      const big = !(t > ev.motores - 0.1);
      if (big) a380(ctx, CX + Math.sin(t) * 20, 940 + drop * 120 + Math.sin(t * 2) * 8, 1.0, t, 0.08 * drop, { sad: t > ev.fracaso });
      else {
        const k = out(t, ev.motores - 0.1, 0.9);
        a380(ctx, lerp(CX, -500, k), 1060, 0.8, t, 0.15, { sad: true, tear: true });
        plane2(ctx, lerp(1500, CX + 80, k), 900 + Math.sin(t * 3) * 10, 0.9, t);
        C.pill(ctx, t, ev.motores, '2 motores: más barato', CX + 80, 1180, '#FFD22E');
      }
      if (t > ev.fracaso - 0.1 && t < ev.veintiuno - 0.1) BIG(ctx, t, ev.fracaso, 'FRACASO', CX, 690, '#FF5A5A', 120);
      if (t > ev.veintiuno - 0.1 && t < ev.doscientos - 0.1) BIG(ctx, t, ev.veintiuno, 'FIN: 2021', CX, 690, '#fff', 110);
      if (t > ev.doscientos - 0.2) C.count(ctx, t, ev.doscientos - 0.2, 251, CX, 690, { suf: ' ENTREGADOS', size: 76 });
      return ['Y aun así fue', 'un *fracaso*'];
    },
    function cierre(ctx, t, a) {
      sky(ctx, t, '#2A3A6A', '#7A90C0', 50);
      a380(ctx, CX + Math.sin(t * 0.8) * 30, 1000 + Math.sin(t * 1.5) * 16, 1.05, t, Math.sin(t) * 0.04, { sad: t > ev.nadie - 0.2, tear: t > ev.nadie - 0.2 });
      C.pill(ctx, t, ev.cotorra5, 'ahí tenés, cotorrabicho', CX, 650, '#FFD22E');
      if (t > ev.grandote - 0.1) BIG(ctx, t, ev.grandote, 'GRANDOTE', 300, 1180, '#fff', 64);
      if (t > ev.caro - 0.1) BIG(ctx, t, ev.caro, 'CARO', 780, 1180, '#FFD22E', 70);
      if (t > ev.nadie - 0.1) BIG(ctx, t, ev.nadie, 'NADIE ME QUIERE', CX, 1270, '#FFB0C0', 70);
      return ['Yo soy como el A380:', '*grandote y caro*'];
    },
  ]);
})();
