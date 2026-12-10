// El Bora 1.8T. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, cue } = C;
  const ev = {
    contador: cue(0, 'contador'), bora: cue(0, 'bora'), turbo: cue(0, 'turbo'), capo: cue(0, 'capó'),
    ochenta: cue(1, 'ochenta'), concha: cue(1, 'concha'), sedanes: cue(1, 'sedanes'), cincuenta: cue(1, 'cincuenta'),
    veinte: cue(2, 'veinte'), cinco: cue(2, 'cinco'), cuatro: cue(2, 'cuatro'), pobre: cue(2, 'pobre'), cheto: cue(2, 'cheto'),
    cien: cue(3, 'cien'), nueve: cue(3, 'nueve'), doscientos: cue(3, 'doscientos'), computadora: cue(3, 'computadora'), mierda: cue(3, 'mierda'),
    bobinas: cue(4, 'bobinas'), estados: cue(4, 'estados'), quinientos: cue(4, 'quinientos'), autos: cue(4, 'autos'),
    viento: cue(5, 'viento'), adriatico: cue(5, 'adriático'), mexico: cue(5, 'méxico'), chanta: cue(5, 'chanta'),
    catorce: cue(6, 'catorce'), kilometros: cue(6, 'kilómetros'), comentan: cue(6, 'comentan'), dubai: cue(6, 'dubái'),
    queres: cue(7, 'querés'), termo: cue(7, 'termo'), bobina: cue(7, 'bobina'), hijo: cue(7, 'hijo'),
  };
  const INK = '#0b1030', PLATA = '#B9C4CF', PLATAD = '#7E8A96', VIDRIO = '#9FD8F2';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.08 * e; sh += 14 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  const rays = (ctx, t, color, alpha = 0.1, cy = 980) => G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 });
  const estrellitas = (ctx, t, t0, x, y, col = '#FFD22E') => { const d = t - t0; if (d < 0 || d > 0.8) return;
    for (let i = 0; i < 8; i++) G.star(ctx, x + Math.cos(i * 0.8) * 180 * d, y + Math.sin(i * 0.8) * 180 * d, 26 * (1 - d), { fill: col, rot: t + i }); };
  const confeti = (ctx, t, t0) => { if (t < t0) return; for (let i = 0; i < 40; i++) { const d = t - t0, x = (i * 97) % 1080 + Math.sin(t * 2 + i) * 30, y = 520 + ((d * (220 + (i % 5) * 60) + i * 37) % 900);
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 4 + i); ctx.fillStyle = ['#FFD22E', '#FF5FA8', '#19B8B2', '#ff5a3a'][i % 4]; ctx.fillRect(-10, -5, 20, 10); ctx.restore(); } };
  // nubecita de humo
  function humo(ctx, t, x, y, n = 4, dir = -1, col = 'rgba(200,205,215,0.8)', seed = 300) {
    for (let i = 0; i < n; i++) { const p = (t * 1.2 + i / n) % 1;
      G.ellipse(ctx, x + dir * p * 220, y - p * 90 + Math.sin(t * 5 + i) * 6, 20 + p * 45, 16 + p * 36, { fill: col, lw: 3, seed: seed + i, alpha: 1 - p }); }
  }
  function calle(ctx, t, top = '#24305E', bot = '#0A1030', vel = 0) {
    C.bg(ctx, top, bot);
    // edificios de fondo
    for (let i = 0; i < 7; i++) { const x = ((i * 190 - t * vel * 0.25) % 1330 + 1330) % 1330 - 160, h = 260 + (i * 73) % 220;
      G.rrect(ctx, x, 1180 - h, 150, h, 6, { fill: '#1A2348', lw: 4, seed: 200 + i });
      for (let k = 0; k < 3; k++) for (let j = 0; j < 2; j++) if ((i + k + j) % 3) G.rrect(ctx, x + 22 + j * 60, 1180 - h + 26 + k * 70, 40, 40, 4, { fill: (Math.sin(t * 0.7 + i + k) > 0.2) ? '#FFD86A' : '#2E3A6A', lw: 2, seed: 210 + i * 7 + k * 2 + j }); }
    G.poly(ctx, [[-100, 1180], [1180, 1180], [1180, 2000], [-100, 2000]], { fill: '#2F3340', lw: 5, seed: 230 });
    for (let i = 0; i < 6; i++) { const x = ((i * 240 - t * vel) % 1440 + 1440) % 1440 - 180; G.rrect(ctx, x, 1290, 120, 14, 7, { fill: '#E8E2C8', lw: 0, seed: 231 + i }); }
  }
  // Bora de costado mirando a la derecha; (x,y) = centro de la carrocería, ruedas en y+70.
  // o: { vel (giro de ruedas), capo 0-1, turbo (brillo), ojo: 'chanta'|'triste'|'feliz'|'lentes', humo, bobinas 0-1 (saltan), sombrero 0-1, tiembla }
  function bora(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    const tb = o.tiembla ? Math.sin(t * 70) * o.tiembla : 0;
    ctx.save(); ctx.translate(x + tb, y + Math.sin(t * 9) * 2.5 + (o.vel ? Math.sin(t * 23) * 2 : 0)); ctx.scale(s, s);
    if (o.humo) humo(ctx, t, -380, 40, 4, -1, 'rgba(210,214,224,0.75)', 310);
    // motor abajo del capó (se ve cuando se abre)
    const cp = clamp(o.capo || 0);
    if (cp > 0.02) {
      G.rrect(ctx, 220, -80, 120, 50, 10, { fill: '#3A3F4A', lw: 5, seed: 100 });
      if (o.turbo) { const gl = 0.6 + 0.4 * Math.sin(t * 8); C.glow(ctx, 290, -90, 120 * gl, '255,170,60', 0.55); }
      // caracol del turbo
      ctx.save(); ctx.translate(290, -95); ctx.rotate(t * (o.turbo ? 14 : 2));
      G.ellipse(ctx, 0, 0, 38, 38, { fill: '#C9CED6', lw: 5, seed: 101 });
      G.line(ctx, [[0, 0], [14, -6], [18, 10], [0, 22], [-22, 10], [-24, -18], [0, -32]], { lw: 4, seed: 102 });
      ctx.restore();
      // bobinas
      const bb = o.bobinas || 0;
      for (let k = 0; k < 4; k++) { const jump = bb > 0 ? Math.max(0, Math.sin(t * 9 + k * 1.7)) * 60 * bb : 0;
        G.rrect(ctx, 232 + k * 26, -62 - jump, 18, 34, 5, { fill: k === 2 && bb ? '#E04A3A' : '#2A2A30', lw: 3, seed: 103 + k });
        if (bb && k === 2) for (let q = 0; q < 3; q++) G.star(ctx, 241 + k * 26 + Math.cos(t * 12 + q) * 30, -80 - jump + Math.sin(t * 15 + q) * 24, 12, { fill: '#FFE14A', rot: t * 5 + q }); }
    }
    // ruedas
    for (const wx of [-225, 225]) {
      G.ellipse(ctx, wx, 70, 66, 66, { fill: '#1C1C22', lw: 6, seed: 110 + (wx > 0) });
      G.ellipse(ctx, wx, 70, 36, 36, { fill: '#D8DEE6', lw: 4, seed: 112 + (wx > 0) });
      ctx.save(); ctx.translate(wx, 70); ctx.rotate(t * (o.vel || 0.6));
      for (let k = 0; k < 5; k++) { const a = k * Math.PI * 0.4; G.line(ctx, [[0, 0], [Math.cos(a) * 32, Math.sin(a) * 32]], { color: '#7E8A96', lw: 5, seed: 114 + k }); }
      ctx.restore();
    }
    // carrocería: baúl atrás, capó adelante (sedán de 3 cuerpos)
    G.poly(ctx, [[-370, -30], [-340, -55], [-230, -60], [230, -55], [345, -40], [372, 0], [370, 55], [-370, 55]], { fill: PLATA, lw: 7, seed: 120 });
    // habitáculo
    G.poly(ctx, [[-235, -58], [-150, -160], [105, -160], [225, -55]], { fill: PLATA, lw: 7, seed: 121 });
    G.poly(ctx, [[-208, -64], [-140, -146], [-22, -146], [-22, -64]], { fill: VIDRIO, lw: 5, seed: 122 });
    G.poly(ctx, [[-2, -64], [-2, -146], [98, -146], [192, -64]], { fill: VIDRIO, lw: 5, seed: 123 });
    G.line(ctx, [[-130, -110], [-90, -140]], { color: 'rgba(255,255,255,0.8)', lw: 6, seed: 124 });
    // línea de puertas y manijas
    G.line(ctx, [[-12, -60], [-12, 45]], { color: PLATAD, lw: 4, seed: 125 });
    G.rrect(ctx, -110, -30, 40, 10, 5, { fill: PLATAD, lw: 2, seed: 126 }); G.rrect(ctx, 60, -30, 40, 10, 5, { fill: PLATAD, lw: 2, seed: 127 });
    // óptica trasera
    G.rrect(ctx, -372, -40, 30, 36, 8, { fill: '#E04A3A', lw: 4, seed: 128 });
    // capó (se abre para arriba desde el parabrisas)
    ctx.save(); ctx.translate(225, -55); ctx.rotate(-1.0 * cp);
    G.poly(ctx, [[0, 0], [120, 15], [148, 22], [148, 30], [0, 12]], { fill: PLATA, lw: 6, seed: 129 });
    ctx.restore();
    // logo 1.8T en el baúl
    ctx.save(); ctx.translate(-300, -8); C.text(ctx, '1.8T', 0, 0, { size: 30, color: '#E04A3A', shadow: false, libre: false }); ctx.restore();
    // cara: el faro es el ojo, el paragolpes la boca
    const oj = o.ojo || 'chanta';
    G.ellipse(ctx, 340, -10, 30, 24, { fill: '#FFF6D0', lw: 5, seed: 130 });
    if (oj === 'lentes') { G.rrect(ctx, 300, -32, 80, 40, 12, { fill: '#111', lw: 4, seed: 131 }); G.line(ctx, [[310, -22], [330, -28]], { color: '#fff', lw: 4, seed: 132 }); }
    else {
      const dx = Math.sin(t * 1.3) * 5;
      G.ellipse(ctx, 346 + dx, -8, 12, 12, { fill: '#111', lw: 0, seed: 133 });
      if (oj === 'chanta') G.poly(ctx, [[308, -36], [372, -30], [372, -8], [308, -14]], { fill: PLATA, lw: 4, seed: 134 });   // párpado a media asta
      if (oj === 'triste') G.line(ctx, [[312, -40], [366, -30]], { lw: 6, seed: 135 });
      if (oj === 'feliz') G.line(ctx, [[314, -40], [340, -46], [366, -38]], { lw: 6, seed: 136 });
    }
    if (oj === 'triste') G.line(ctx, [[315, 40], [338, 30], [360, 40]], { lw: 6, seed: 137 });
    else G.line(ctx, [[312, 30], [338, 42], [362, 28]], { lw: 6, seed: 138 });
    // sombrero mexicano
    const sb = o.sombrero || 0;
    if (sb > 0.01) { ctx.save(); ctx.translate(-20, -165 - (1 - sb) * 500); ctx.rotate(Math.sin(t * 3) * 0.05);
      G.ellipse(ctx, 0, 0, 220, 34, { fill: '#E8B84A', lw: 6, seed: 140 });
      G.poly(ctx, [[-80, -4], [-55, -110], [55, -110], [80, -4]], { fill: '#E8B84A', lw: 6, seed: 141 });
      G.line(ctx, [[-75, -28], [75, -28]], { color: '#D8303A', lw: 10, seed: 142 });
      ctx.restore(); }
    ctx.restore();
  }
  // caballito que galopa mirando a la derecha; (x,y) = panza
  function caballo(ctx, x, y, s, t, seed, col = '#8A5A34') {
    ctx.save(); ctx.translate(x, y + Math.abs(Math.sin(t * 10 + seed)) * -14); ctx.scale(s, s);
    for (const [lx, ph] of [[-50, 0], [-30, 2], [40, 1], [60, 3]]) { const sw = Math.sin(t * 10 + ph + seed) * 22;
      G.limb(ctx, [[lx, 10], [lx + sw, 60], [lx + sw * 1.4, 100]], { color: col, lw: 16, ink: INK, outline: 3, seed: seed + ph }); }
    G.ellipse(ctx, 0, 0, 85, 42, { fill: col, lw: 5, seed: seed + 5 });
    G.limb(ctx, [[60, -10], [95, -60], [110, -80]], { color: col, lw: 34, ink: INK, outline: 4, seed: seed + 6 });
    G.rrect(ctx, 95, -100, 70, 36, 16, { fill: col, lw: 5, seed: seed + 7 });
    G.ellipse(ctx, 120, -88, 6, 6, { fill: INK, lw: 0, seed: seed + 8 });
    G.line(ctx, [[85, -95], [50, -50 + Math.sin(t * 10) * 8], [70, -70]], { color: '#3A2A1A', lw: 10, seed: seed + 9 });
    G.line(ctx, [[-85, -5], [-130, 10 + Math.sin(t * 9 + seed) * 18]], { color: '#3A2A1A', lw: 12, seed: seed + 10 });
    ctx.restore();
  }
  // velocímetro: v en km/h (0-240)
  function velocimetro(ctx, x, y, r, v, t) {
    G.ellipse(ctx, x, y, r, r, { fill: '#121a3a', lw: 8, seed: 400 });
    for (let k = 0; k <= 12; k++) { const a = Math.PI * 0.75 + (k / 12) * Math.PI * 1.5, r0 = r * 0.78, r1 = r * 0.92;
      G.line(ctx, [[x + Math.cos(a) * r0, y + Math.sin(a) * r0], [x + Math.cos(a) * r1, y + Math.sin(a) * r1]], { color: k >= 10 ? '#E04A3A' : '#fff', lw: 5, seed: 401 + k }); }
    const a = Math.PI * 0.75 + (clamp(v / 240)) * Math.PI * 1.5;
    G.line(ctx, [[x, y], [x + Math.cos(a) * r * 0.72, y + Math.sin(a) * r * 0.72]], { color: '#FF5A3A', lw: 10, seed: 420 });
    G.ellipse(ctx, x, y, 18, 18, { fill: '#fff', lw: 4, seed: 421 });
    C.text(ctx, String(Math.round(v)), x, y + r * 0.6, { size: 36, color: '#FFD22E', shadow: false, libre: false });
  }
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.turbo]);
      calle(ctx, t, '#24305E', '#0A1030', t < ev.contador ? 600 : 0);
      rays(ctx, t, '#FFB84A', 0.03 + 0.12 * fade(t, ev.turbo, 0.3));
      const ent = clamp((t + 0.1) / 0.9), x = lerp(-500, CX - 40, 1 - Math.pow(1 - ent, 3));
      bora(ctx, x, 1100, 1.15, t, { vel: ent < 1 ? 14 : 0.8, capo: clamp((t - ev.turbo + 0.25) / 0.35), turbo: t > ev.turbo, humo: ent < 1 });
      estrellitas(ctx, t, ev.turbo, CX + 330, 930, '#FFB84A');
      C.pill(ctx, t, ev.contador, 'cara de auto de contador', CX, 640, '#19B8B2');
      C.pill(ctx, t, ev.turbo, 'turbo escondido', CX + 160, 800, '#FFB84A');
      return ['El Bora 1.8T', 'Este hijo de p#ta *esconde un turbo*'];
    },
    function caballos(ctx, t) {
      punch(ctx, t, [ev.ochenta]);
      C.bg(ctx, '#3A2A6A', '#120A30');
      rays(ctx, t, '#FFD22E', 0.05 + 0.1 * fade(t, ev.ochenta, 0.3));
      // manada de caballos corriendo atrás del auto
      if (t > ev.ochenta - 0.2) for (let i = 0; i < 6; i++) { const x = ((i * 200 + t * 380) % 1400) - 200;
        caballo(ctx, x, 1180 - (i % 2) * 60, 0.55, t, 500 + i * 20, ['#8A5A34', '#5A3A24', '#C8A070'][i % 3]); }
      const otros = t > ev.sedanes;
      bora(ctx, otros ? CX + 170 : CX, 1040, otros ? 0.62 : 0.85, t, { vel: 6, ojo: t > ev.cincuenta ? 'lentes' : 'chanta', humo: true });
      if (otros) { ctx.save(); ctx.translate(CX - 260, 1110); ctx.scale(0.42 * pop(t, ev.sedanes, 0.4), 0.42 * pop(t, ev.sedanes, 0.4));
        ctx.filter = 'grayscale(1)'; bora(ctx, 0, 0, 1, t, { vel: 1, ojo: 'triste' }); ctx.restore(); }
      C.count(ctx, t, ev.ochenta, 180, CX, 720, { suf: ' CV', size: 140 });
      C.pill(ctx, t, ev.cincuenta, 'los demás: 150', CX - 260, 1250, '#9AA0AA');
      C.pill(ctx, t, ev.cincuenta + 0.3, 'el bora: 180', CX + 200, 1250, '#FFD22E');
      return ['Potencia', '*180 caballos*'];
    },
    function valvulas(ctx, t) {
      punch(ctx, t, [ev.veinte, ev.pobre]);
      C.bg(ctx, '#2A4A5A', '#0A1A24');
      // bloque de 4 cilindros con 5 válvulas cada uno
      G.rrect(ctx, 150, 820, 780, 330, 30, { fill: '#5A6270', lw: 8, seed: 600 });
      let n = 0;
      for (let c = 0; c < 4; c++) {
        const cx = 250 + c * 195, up = Math.sin(t * 8 + c * 1.6) * 16;
        G.rrect(ctx, cx - 70, 880, 140, 220, 20, { fill: '#2A2E36', lw: 5, seed: 610 + c });
        G.rrect(ctx, cx - 58, 990 + up, 116, 90, 14, { fill: '#C9CED6', lw: 5, seed: 620 + c });
        for (let v = 0; v < 5; v++) { const t0 = ev.veinte + n * 0.06; n++;
          if (t > t0) { const k = pop(t, t0, 0.25), vx = cx - 48 + v * 24, vy = 920 + (v % 2) * 26 + Math.sin(t * 12 + v + c) * 5;
            G.ellipse(ctx, vx, vy, 11 * k, 11 * k, { fill: v === 4 && t > ev.cinco ? '#FFD22E' : '#E8ECF2', lw: 3, seed: 630 + c * 5 + v }); } }
      }
      BIG(ctx, t, ev.veinte, '20 VÁLVULAS', CX, 740, '#FFD22E', 96);
      C.cartel(ctx, t, ev.pobre, '4 ES DE POBRE', CX, 1240, { col: '#D8303A', size: 60 });
      return ['El motor', '*5 por cilindro*'];
    },
    function velocidad(ctx, t) {
      punch(ctx, t, [ev.cien, ev.computadora]);
      const fren = t > ev.computadora;
      calle(ctx, t, '#2A1E4E', '#0A0A24', 1400);
      // líneas de velocidad
      for (let i = 0; i < 12; i++) { const y = 640 + (i * 53) % 560, x = ((i * 337 - t * 2600) % 1600 + 1600) % 1600 - 260;
        G.line(ctx, [[x, y], [x + 220, y]], { color: 'rgba(255,255,255,0.35)', lw: 6, seed: 700 + i }); }
      let v = 0;
      if (t > ev.cien - 0.6) v = lerp(0, 100, clamp((t - (ev.cien - 0.6)) / 0.6));
      if (t > ev.doscientos - 0.6) v = lerp(100, 200, clamp((t - (ev.doscientos - 0.6)) / 0.6));
      if (fren) v = 200 + Math.sin(t * 40) * 3;
      velocimetro(ctx, CX, 790, 170, v, t);
      bora(ctx, CX - 20, 1150, 0.8, t, { vel: 30, humo: true, tiembla: fren ? 6 : 2, ojo: fren ? 'triste' : 'feliz' });
      C.pill(ctx, t, ev.nueve, '0 a 100: 8,9 seg', CX - 220, 1000, '#19B8B2');
      C.cartel(ctx, t, ev.computadora, 'LIMITADO A 200', CX + 180, 1000, { col: '#D8303A', size: 46 });
      return ['De 0 a 100', 'en *8,9 segundos*'];
    },
    function bobinas(ctx, t) {
      punch(ctx, t, [ev.bobinas, ev.quinientos]);
      calle(ctx, t, '#4A2430', '#1A0A12', 0);
      const bb = t > ev.bobinas ? 1 : 0;
      ctx.save(); ctx.translate(CX - 40, 1110); ctx.rotate(Math.sin(t * 2) * 0.01);
      bora(ctx, 0, 0, 1.1, t, { vel: 0, capo: 1, bobinas: bb, ojo: bb ? 'triste' : 'chanta' });
      ctx.restore();
      if (bb) humo(ctx, t, CX + 290, 960, 5, 0.3, 'rgba(90,90,100,0.7)', 760);
      C.count(ctx, t, ev.quinientos, 530000, CX, 700, { size: 120, suf: ' AUTOS' });
      C.pill(ctx, t, ev.estados, 'solo en Estados Unidos', CX, 830, '#5FB8FF');
      return ['El problema', 'las *bobinas*'];
    },
    function viento(ctx, t) {
      C.bg(ctx, '#7AC8F0', '#2A6AA0');
      // mar Adriático
      G.poly(ctx, [[-100, 1060], [1180, 1040], [1180, 2000], [-100, 2000]], { fill: '#1E5A9A', lw: 6, seed: 800 });
      for (let i = 0; i < 6; i++) { const x = ((i * 220 + t * 90) % 1320) - 120; G.line(ctx, [[x, 1100 + (i % 2) * 40], [x + 50, 1085 + (i % 2) * 40], [x + 100, 1100 + (i % 2) * 40]], { color: '#BFE9FF', lw: 6, seed: 801 + i }); }
      G.poly(ctx, [[-100, 1210], [1180, 1200], [1180, 2000], [-100, 2000]], { fill: '#D8C08A', lw: 6, seed: 810 });
      // ráfagas de viento helado
      const w = fade(t, ev.viento, 0.3);
      for (let i = 0; i < 7; i++) { const y = 640 + i * 70, x = ((i * 290 + t * 900) % 1500) - 300; ctx.save(); ctx.globalAlpha = 0.85 * w;
        G.line(ctx, [[x, y], [x + 140, y - 12], [x + 220, y + 6], [x + 250, y - 20]], { color: '#fff', lw: 7, seed: 820 + i }); ctx.restore(); }
      const sb = t > ev.mexico ? clamp((t - ev.mexico) / 0.45) : 0;
      bora(ctx, CX - 20 + Math.sin(t * 3) * 8 * w, 1130, 0.9, t, { vel: 0.5, sombrero: 1 - Math.pow(1 - sb, 3), ojo: t > ev.chanta ? 'chanta' : 'feliz' });
      C.pill(ctx, t, ev.adriatico, 'viento del Adriático', CX, 640, '#5FB8FF');
      C.cartel(ctx, t, ev.mexico, 'HECHO EN MÉXICO', CX, 800, { col: '#2A8A4A', size: 58 });
      return ['El nombre', 'un *viento* helado'];
    },
    function dubai(ctx, t) {
      punch(ctx, t, [ev.dubai]);
      const db = t > ev.dubai;
      C.bg(ctx, db ? '#F4C060' : '#4A4A5A', db ? '#C86A2A' : '#1A1A24');
      if (db) { rays(ctx, t, '#FFF2B0', 0.25, 1000); G.ellipse(ctx, CX, 830, 110, 110, { fill: '#FFE07A', lw: 6, seed: 900 });
        for (const px of [130, 950]) { G.limb(ctx, [[px, 1260], [px + 10, 1100], [px - 5, 960]], { color: '#8A5A2A', lw: 30, ink: INK, outline: 4, seed: 901 + px });
          for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + (k - 2) * 0.6 + Math.sin(t * 2 + k) * 0.05; G.limb(ctx, [[px - 5, 960], [px - 5 + Math.cos(a) * 80, 960 + Math.sin(a) * 50], [px - 5 + Math.cos(a) * 140, 960 + Math.sin(a) * 30 + 40]], { color: '#3A8A3A', lw: 16, ink: INK, outline: 3, seed: 910 + k + px }); } } }
      // pedestal con alfombra roja
      G.rrect(ctx, CX - 380, 1210, 760, 70, 14, { fill: db ? '#D8303A' : '#555A66', lw: 6, seed: 930 });
      ctx.save(); ctx.translate(CX, 1120); ctx.rotate(db ? Math.sin(t * 1.5) * 0.03 : 0);
      bora(ctx, 0, 0, 0.92, t, { vel: 0.3, ojo: db ? 'lentes' : 'chanta' });
      ctx.restore();
      for (let i = 0; i < 5; i++) { const p = (t * 0.8 + i / 5) % 1; G.star(ctx, CX - 300 + i * 150, 1000 - p * 120, 14 + 8 * Math.sin(t * 6 + i), { fill: '#FFF6C0', rot: t * 3 + i }); }
      if (!db) { C.pill(ctx, t, ev.catorce, 'se dejó de vender en 2014', CX, 640, '#9AA0AA');
        C.pill(ctx, t, ev.kilometros, 'pocos kilómetros', CX, 760, '#19B8B2'); }
      confeti(ctx, t, ev.dubai);
      C.cartel(ctx, t, ev.dubai, 'BORA DE DUBÁI', CX, 640, { col: '#C8961E', size: 64 });
      return ['Los usados', 'el *Bora de Dubái*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.termo]);
      calle(ctx, t, '#24305E', '#0A1030', t > ev.hijo ? 900 : 0);
      // el que lo mira con amor
      C.person(ctx, 250, 1300, 0.8, { pose: 'stand', eyes: 'wide', mouth: 'grin', blush: 1, style: { shirt: '#19B8B2' } });
      for (let i = 0; i < 4; i++) { const p = (t * 0.6 + i / 4) % 1; ctx.save(); ctx.globalAlpha = 1 - p; G.heart(ctx, 230 + Math.sin(t * 3 + i) * 40, 920 - p * 260, 0.9, { fill: '#E8324A' }); ctx.restore(); }
      // bobinas que se funden y caen, una "por mes"
      const fu = t > ev.bobina;
      const sale = t > ev.hijo ? clamp((t - ev.hijo) / 0.6) : 0;
      bora(ctx, 690 + sale * 900, 1150, 0.62, t, { vel: sale ? 20 : 0.5, capo: fu && !sale ? 1 : 0, bobinas: fu && !sale ? 1 : 0, ojo: sale ? 'feliz' : 'chanta', humo: sale > 0 });
      if (fu && !sale) humo(ctx, t, 890, 1040, 4, 0.2, 'rgba(90,90,100,0.7)', 960);
      C.pill(ctx, t, ev.termo, 'cabeza de termo', 250, 680, '#FF5FA8');
      if (fu) C.text(ctx, '1 BOBINA POR MES', CX + 150, 820, { size: 64 * pop(t, ev.bobina, 0.35), color: '#FFD22E', stroke: INK, strokeW: 12 });
      return ['Y vos', 'lo querés *igual*'];
    },
  ]);
})();
