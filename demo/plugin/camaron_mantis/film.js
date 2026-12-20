// El camarón mantis: piña con la aceleración de una bala, burbuja que explota, rompe peceras, 16 receptores y ve colores peor que vos.
// Zona útil: y 560-1340. Titular con curvas GSAP. Camarón de costado mirando a la derecha, con el "martillo" plegado.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    diez: cue(0, 'diez'), vidrio: cue(0, 'vidrio'), sopapo: cue(0, 'sopapo'),
    pina: cue(1, 'piña'), bala: cue(1, 'bala'), calibre: cue(1, 'calibre'),
    rapida: cue(2, 'rápida'), burbuja: cue(2, 'burbuja'), explota: cue(2, 'explota'), grados: cue(2, 'grados'),
    caracol: cue(3, 'caracol'), dos: cue(3, 'dos'), lapina: cue(3, 'piña'), explosion: cue(3, 'explosión'),
    acuarios: cue(4, 'acuarios'), peceras: cue(4, 'peceras'), revienta: cue(4, 'revienta'),
    dieciseis: cue(5, 'dieciséis'), ojos: cue(5, 'ojos'), tres: cue(5, 'tres'),
    estudio: cue(6, 'estudio'), peor: cue(6, 'peor'), chanta: cue(6, 'chanta'),
    rojo: cue(7, 'rojo'), trompadas: cue(7, 'trompadas'),
  };
  const INK = '#0b1030';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  // golpe: 0 plegado, 1 estirado (sale de golpe y vuelve)
  const golpe = (t, t0) => (t < t0 - 0.05 ? 0 : t < t0 + 0.08 ? 1 : Math.max(0, 1 - (t - t0 - 0.08) / 0.35));

  function mar(ctx, t, top = '#3AA6C8', bot = '#0A3A5A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 6; i++) { ctx.save(); ctx.globalAlpha = 0.12; ctx.fillStyle = '#fff'; ctx.beginPath(); const x = 100 + i * 190 + Math.sin(t * 0.7 + i) * 30;
      ctx.moveTo(x, 0); ctx.lineTo(x + 60, 0); ctx.lineTo(x - 80, 1920); ctx.lineTo(x - 150, 1920); ctx.fill(); ctx.restore(); }
    G.poly(ctx, [[-60, 1260], [1140, 1230], [1140, 2100], [-60, 2100]], { fill: '#D8C08A', lw: 6, seed: 10 });
    for (let i = 0; i < 10; i++) { const p = ((t * 0.25) + i / 10) % 1; G.ellipse(ctx, (i * 113) % 1080 + Math.sin(t + i) * 20, 1250 - p * 700, 8 + (i % 3) * 3, 8 + (i % 3) * 3, { fill: 'rgba(255,255,255,0.25)', lw: 2, seed: 11 + i }); }
  }
  // camarón mantis de costado (mira a la derecha). o: g (0..1 golpe), flip, ojos ('normal'|'confuso')
  function mantis(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 2.4) * 6); ctx.scale(o.flip ? -s : s, s);
    const g = o.g || 0;
    // patitas de nadar
    for (let k = 0; k < 5; k++) G.limb(ctx, [[-180 + k * 50, 50], [-190 + k * 50 + Math.sin(t * 10 + k) * 12, 100]], { color: '#F28C28', lw: 14, outline: 3, seed: 20 + k });
    // cola de abanico
    G.poly(ctx, [[-260, 0], [-370, -60 + Math.sin(t * 3) * 10], [-390, 20], [-370, 90 - Math.sin(t * 3) * 10]], { fill: '#2EB8A0', lw: 6, seed: 30 });
    G.ellipse(ctx, -380, 20, 18, 50, { fill: '#E8324A', lw: 4, seed: 31 });
    // cuerpo segmentado verde
    for (let k = 0; k < 6; k++) G.ellipse(ctx, -220 + k * 52, 10 - k * 3, 46, 58 - k * 2, { fill: k % 2 ? '#3EC06A' : '#58D47E', lw: 5, seed: 40 + k });
    // cabeza
    G.ellipse(ctx, 110, -10, 70, 54, { fill: '#2E9A9A', lw: 6, seed: 50 });
    // antenas
    G.line(ctx, [[150, -40], [230, -130 + Math.sin(t * 5) * 14], [330, -150]], { color: '#F2B830', lw: 5, seed: 51 });
    G.line(ctx, [[150, -30], [260, -80 + Math.cos(t * 4) * 14], [340, -60]], { color: '#F2B830', lw: 5, seed: 52 });
    G.ellipse(ctx, 170, -65, 28, 20, { fill: '#F2B830', lw: 4, seed: 53 });
    // ojos con pedúnculo, cada uno mira para otro lado
    for (const [ex, ey, ph] of [[140, -110, 0], [180, -100, 1.6]]) {
      G.line(ctx, [[130, -50], [ex, ey]], { color: '#2E9A9A', lw: 12, seed: 54 + ph });
      G.ellipse(ctx, ex, ey, 26, 20, { fill: '#5A2A8A', lw: 4, seed: 56 + ph });
      G.line(ctx, [[ex - 22, ey], [ex + 22, ey]], { color: '#FFD22E', lw: 5, seed: 58 + ph });
      if (o.ojos === 'confuso') G.ellipse(ctx, ex + Math.sin(t * 6 + ph) * 8, ey - 2, 7, 7, { fill: '#fff', lw: 0, seed: 59 + ph });
      else G.ellipse(ctx, ex + 8 * Math.cos(t * 1.2 + ph), ey - 2, 7, 7, { fill: '#fff', lw: 0, seed: 59 + ph });
    }
    // el martillo: brazo que se estira hacia adelante
    const L = lerp(60, 240, g);
    G.limb(ctx, [[90, 40], [130 + L * 0.4, 70 - g * 20], [130 + L, 50 - g * 10]], { color: '#E8324A', lw: 30, outline: 5, seed: 60 });
    G.ellipse(ctx, 130 + L + 10, 50 - g * 10, 34, 30, { fill: '#F27A30', lw: 5, seed: 61 });
    ctx.restore();
    return { x: x + (o.flip ? -1 : 1) * s * (130 + L + 30), y: y + s * 40 };
  }
  function grietas(ctx, x, y, r, seed, k = 1) {
    for (let i = 0; i < 9; i++) { const an = i * 0.7 + seed, L = r * (0.6 + 0.4 * Math.sin(i * 3 + seed)) * k;
      G.line(ctx, [[x, y], [x + Math.cos(an) * L * 0.5 + 10, y + Math.sin(an) * L * 0.5], [x + Math.cos(an) * L, y + Math.sin(an) * L]], { color: '#fff', lw: 4, seed: seed + i }); }
  }
  function caracol(ctx, x, y, s, t, rota = 0) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, -20, 50, 110, 30, { fill: '#C89A6A', lw: 5, seed: 70 });
    G.ellipse(ctx, 0, 0, 90, 80, { fill: '#E8B86A', lw: 6, seed: 71 });
    ctx.save(); ctx.strokeStyle = '#8A5A2A'; ctx.lineWidth = 6; ctx.beginPath(); for (let k = 0; k < 60; k++) { const an = k * 0.3, r = k * 1.3; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.stroke(); ctx.restore();
    if (rota) grietas(ctx, 0, 0, 100, 77, rota);
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      mar(ctx, t);
      const [sx, sy] = shake(t, ev.sopapo, 28);
      ctx.save(); ctx.translate(sx, sy);
      // vidrio de pecera a la derecha
      ctx.save(); ctx.globalAlpha = 0.35; ctx.fillStyle = '#DFF6FF'; ctx.fillRect(780, 560, 40, 760); ctx.restore();
      G.line(ctx, [[780, 560], [780, 1320]], { color: '#fff', lw: 6, seed: 80 });
      const p = mantis(ctx, 420, 1010, 1.15 * pop(t, a, 0.5), t, { g: golpe(t, ev.sopapo) });
      if (t > ev.sopapo) { grietas(ctx, 785, 990, 260, 81, out(t, ev.sopapo, 0.3)); C.glow(ctx, 785, 990, 160, '255,255,255', 0.6 * clamp(1 - (t - ev.sopapo) * 2)); }
      ctx.restore();
      if (t > ev.diez && t < ev.sopapo) C.pill(ctx, t, ev.diez, '10 cm', 380, 760, '#3EC06A');
      if (t > ev.sopapo) C.cartel(ctx, t, ev.sopapo, 'CRACK', 560, 690, { col: '#E8324A', size: 64 });
      return ['Diez centímetros', 'Este hijo de p#ta *rompe vidrios*'];
    },
    function pina(ctx, t, a) {
      C.bg(ctx, '#FFF2D8', '#F8D8A8');
      // la bala y el martillo, carrera en paralelo
      const p = ((t - a) * 0.8) % 1.2;
      const bx = lerp(-100, 1180, clamp(p));
      ctx.save(); ctx.translate(bx, 760); G.rrect(ctx, -60, -18, 90, 36, 18, { fill: '#C8A040', lw: 5, seed: 90 }); G.ellipse(ctx, 30, 0, 26, 18, { fill: '#B08A30', lw: 4, seed: 91 }); ctx.restore();
      for (let k = 1; k < 5; k++) G.line(ctx, [[bx - 80 - k * 40, 750 + k * 4], [bx - 120 - k * 40, 750 + k * 4]], { color: '#C8A040', lw: 4, seed: 92 + k });
      const gg = (Math.floor((t - a) * 1.6) % 2 === 0) ? golpe(t, a + Math.floor((t - a) * 1.6) / 1.6 + 0.1) : 0;
      mantis(ctx, 400, 1080, 0.95, t, { g: gg });
      if (t > ev.bala) C.pill(ctx, t, ev.bala, 'como una bala', 400, 640, '#C8A040');
      if (t > ev.calibre) C.cartel(ctx, t, ev.calibre, 'CALIBRE 22', 780, 900, { col: '#0b1030', size: 52 });
      return ['La piña', 'acelera como *una bala*'];
    },
    function explota(ctx, t, a) {
      mar(ctx, t, '#1A6A8A', '#061A2A');
      const tip = mantis(ctx, 400, 1040, 0.85, t, { g: golpe(t, ev.burbuja) });
      const bx = 640, by = 1000;
      if (t > ev.burbuja && t < ev.explota) { const k = out(t, ev.burbuja, 0.5); G.ellipse(ctx, bx, by, 80 * k, 80 * k, { fill: 'rgba(220,250,255,0.35)', lw: 5, seed: 100 }); }
      if (t > ev.explota) { const k = clamp((t - ev.explota) / 0.6); C.glow(ctx, bx, by, 420 * (0.4 + k), '255,200,80', 0.9 * (1 - k * 0.6));
        for (let i = 0; i < 10; i++) { const an = i * 0.63 + t, r = 120 + 200 * k; G.line(ctx, [[bx + Math.cos(an) * r * 0.6, by + Math.sin(an) * r * 0.6], [bx + Math.cos(an) * r, by + Math.sin(an) * r]], { color: '#FFD22E', lw: 8, seed: 101 + i }); } }
      if (t > ev.burbuja) C.pill(ctx, t, ev.burbuja, 'burbuja', bx, 760, '#7AD8FF');
      if (t > ev.grados) BIG(ctx, t, ev.grados, 'MILES DE °C', CX, 680, '#FF8A30', 100);
      return ['Tan rápido', 'que *el agua explota*'];
    },
    function doble(ctx, t, a) {
      mar(ctx, t);
      const [sx, sy] = shake(t, ev.explosion, 24);
      ctx.save(); ctx.translate(sx, sy);
      mantis(ctx, 380, 1040, 0.8, t, { g: Math.max(golpe(t, ev.lapina), golpe(t, ev.explosion)) });
      caracol(ctx, 760, 1110, 1.0, t, t > ev.lapina ? (t > ev.explosion ? 1 : 0.5) : 0);
      if (t > ev.explosion) C.glow(ctx, 700, 1100, 260, '255,220,120', 0.7 * clamp(1 - (t - ev.explosion) * 1.5));
      ctx.restore();
      if (t > ev.lapina) C.cartel(ctx, t, ev.lapina, '1. LA PIÑA', 760, 680, { col: '#E8324A', size: 50 });
      if (t > ev.explosion) C.cartel(ctx, t, ev.explosion, '2. LA EXPLOSIÓN', 760, 820, { col: '#FF8A30', size: 50 });
      return ['El caracol cobra', '*dos veces*'];
    },
    function pecera(ctx, t, a) {
      C.bg(ctx, '#F4F0E8', '#D8CCB8');
      // pecera grande con el bicho adentro y el vidrio que se raja
      G.rrect(ctx, 120, 640, 840, 640, 20, { fill: '#7AC8E0', lw: 8, seed: 110 });
      ctx.save(); ctx.beginPath(); ctx.rect(128, 648, 824, 624); ctx.clip();
      for (let i = 0; i < 8; i++) { const p = ((t * 0.4) + i / 8) % 1; G.ellipse(ctx, 200 + i * 90, 1260 - p * 580, 8, 8, { fill: 'rgba(255,255,255,0.4)', lw: 2, seed: 111 + i }); }
      const n = Math.floor((t - a) * 1.4);
      mantis(ctx, 520, 1000, 0.85, t, { g: golpe(t, a + 0.3 + n / 1.4) });
      ctx.restore();
      const rk = clamp((t - a) / (ev.revienta - a + 0.5));
      grietas(ctx, 900, 980, 180, 112, rk); grietas(ctx, 905, 860, 120, 113, clamp(rk * 1.3 - 0.3));
      if (t > ev.peceras) C.pill(ctx, t, ev.peceras, 'pecera especial', CX, 600, '#0b1030');
      if (t > ev.revienta) C.cartel(ctx, t, ev.revienta, 'REVIENTA EL VIDRIO', CX, 1200, { col: '#E8324A', size: 50 });
      return ['En los acuarios', '*le tienen miedo*'];
    },
    function ojos(ctx, t, a) {
      C.bg(ctx, '#1A0A3A', '#3A1A6A');
      // ojo gigante con 16 franjas de colores contra el ojo de una persona con 3
      ctx.save(); ctx.translate(330, 950 + Math.sin(t * 2) * 10);
      G.ellipse(ctx, 0, 0, 200, 150, { fill: '#5A2A8A', lw: 7, seed: 120 });
      const cols = ['#E8324A', '#FF8A30', '#FFD22E', '#9AE070', '#3EC06A', '#19B8B2', '#3A8AFF', '#7A4AFF', '#D04CFF', '#FF6AB0', '#fff', '#C0FF60', '#60E0FF', '#FFB0A0', '#A0A0FF', '#FFE0A0'];
      const nb = t > ev.dieciseis ? Math.min(16, Math.floor((t - ev.dieciseis) * 26) + 1) : 0;
      ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 192, 142, 0, 0, 7); ctx.clip();
      for (let k = 0; k < nb; k++) { ctx.fillStyle = cols[k]; ctx.fillRect(-200 + k * 25, -20 + Math.sin(t * 3 + k) * 3, 25, 40); }
      ctx.restore(); ctx.restore();
      if (t > ev.dieciseis) BIG(ctx, t, ev.dieciseis, '16', 330, 720, '#FFD22E', 140);
      // el ojo humano
      ctx.save(); ctx.translate(800, 980);
      G.ellipse(ctx, 0, 0, 120, 70, { fill: '#fff', lw: 6, seed: 121 });
      G.ellipse(ctx, Math.sin(t) * 20, 0, 50, 50, { fill: '#6A4A2A', lw: 4, seed: 122 }); G.ellipse(ctx, Math.sin(t) * 20, 0, 22, 22, { fill: INK, lw: 0, seed: 123 });
      ctx.restore();
      if (t > ev.tres) { BIG(ctx, t, ev.tres, '3', 800, 780, '#fff', 120); C.pill(ctx, t, ev.tres, 'vos', 800, 1110, '#19B8B2'); }
      return ['Receptores de color', '*16 contra 3*'];
    },
    function chanta(ctx, t, a) {
      C.bg(ctx, '#FFF6E0', '#FFE0B0');
      // test de colores: dos cartones, rojo y naranja; el bicho no sabe cuál es cuál
      const c1 = [300, 760], c2 = [780, 760];
      G.rrect(ctx, c1[0] - 130, c1[1] - 90, 260, 180, 16, { fill: '#E8324A', lw: 6, seed: 130 });
      G.rrect(ctx, c2[0] - 130, c2[1] - 90, 260, 180, 16, { fill: '#F25A30', lw: 6, seed: 131 });
      mantis(ctx, 520, 1120, 0.8, t, { ojos: 'confuso' });
      for (let k = 0; k < 3; k++) { const p = ((t * 0.9) + k / 3) % 1; C.text(ctx, '?', 700 + k * 60, 1000 - p * 120, { size: 70, color: `rgba(11,16,48,${1 - p})`, libre: false }); }
      if (t > ev.peor) C.pill(ctx, t, ev.peor, 've peor que vos', CX, 1270, '#E8324A');
      if (t > ev.chanta) BIG(ctx, t, ev.chanta, 'CHANTA', CX, 940, '#FFD22E', 90);
      return ['Pero un estudio dice', 'que *ve peor que vos*'];
    },
    function cierre(ctx, t, a) {
      mar(ctx, t, '#E8506A', '#6A1030');
      const [sx, sy] = shake(t, ev.trompadas, 30);
      ctx.save(); ctx.translate(sx, sy);
      const n = Math.floor((t - a) * 2.2);
      mantis(ctx, 480, 1040, 1.0, t, { g: t > ev.trompadas ? golpe(t, a + n / 2.2 + 0.1) : 0 });
      ctx.restore();
      if (t > ev.rojo) C.pill(ctx, t, ev.rojo, '¿qué es el rojo?', 420, 680, '#E8324A');
      BIG(ctx, t, ev.trompadas, 'PIÑAS', 780, 860, '#FFD22E', 110);
      return ['No sabe qué es el rojo', '*y te caga a trompadas*'];
    },
  ], { titular: 'gsap' });
})();
