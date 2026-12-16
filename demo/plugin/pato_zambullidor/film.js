// Pato zambullidor (Oxyura vittata): el de Córdoba la tiene de 42,5 cm, en tirabuzón y con cepillito; la pata cierra con candado.
// Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530). Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    pato: cue(0, 'pato'), argentino: cue(0, 'argentino'), cuerpo: cue(0, 'cuerpo'),
    cordoba: cue(1, 'córdoba'), midieron: cue(1, 'midieron'), cuarenta: cue(1, 'cuarenta'), concha: cue(1, 'concha'),
    mide: cue(2, 'mide'), colgando: cue(2, 'colgando'),
    tirabuzon: cue(3, 'tirabuzón'), espinitas: cue(3, 'espinitas'),
    cepillo: cue(4, 'cepillo'), barrer: cue(4, 'barrer'), anterior: cue(4, 'anterior'),
    pata: cue(5, 'pata'), espiral: cue(5, 'espiral'), otro: cue(5, 'otro'),
    gusta: cue(6, 'gusta'), palos: cue(6, 'palos'), cerrajera: cue(6, 'cerrajera'),
    metro: cue(7, 'metro'), pata2: cue(7, 'pata'), pelotudo: cue(7, 'pelotudo'),
  };
  const INK = '#0b1030', PINK = '#F59AB4', PINK2 = '#D9607F';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };

  // laguna: cielo, juncos y agua con olitas que se mueven siempre
  function laguna(ctx, t, y0 = 1080) {
    C.bg(ctx, '#BFE6FF', '#E8F6FF');
    for (let i = 0; i < 9; i++) { const x = 40 + i * 125, h = 160 + (i * 53) % 90, sw = Math.sin(t * 1.5 + i) * 10;
      G.line(ctx, [[x, y0], [x + sw, y0 - h]], { color: '#4E8A3A', lw: 7, seed: 50 + i });
      G.ellipse(ctx, x + sw, y0 - h, 9, 30, { fill: '#7A4E2A', lw: 3, seed: 60 + i }); }
    G.poly(ctx, [[-60, y0], [1140, y0], [1140, 1600], [-60, 1600]], { fill: '#3FA7D6', lw: 6, seed: 70 });
    for (let i = 0; i < 10; i++) { const x = ((i * 137 + t * 60) % 1200) - 60, y = y0 + 40 + (i * 47) % 260;
      G.line(ctx, [[x, y], [x + 40, y - 8], [x + 80, y]], { color: 'rgba(255,255,255,0.7)', lw: 5, seed: 80 + i }); }
  }
  // el pito en tirabuzón, colgando hacia abajo desde (x,y): largo L, gira con t. o: espinas, cepillo, giro (1 o -1)
  function tirabuzon(ctx, x, y, L, t, o = {}) {
    if (L <= 4) return;
    const pts = [], n = Math.max(8, Math.round(L / 6)), giro = o.giro || 1;
    for (let i = 0; i <= n; i++) { const k = i / n, yy = y + k * L; pts.push([x + Math.sin(giro * (k * L / 26) + t * 6 * giro) * (o.ancho || 26), yy]); }
    G.line(ctx, pts, { color: o.col2 || PINK2, lw: (o.lw || 22) + 8, seed: 90 });
    G.line(ctx, pts, { color: o.col || PINK, lw: o.lw || 22, seed: 91 });
    if (o.espinas) for (let i = 0; i < 5; i++) { const [px, py] = pts[Math.min(pts.length - 1, i)]; G.poly(ctx, [[px - 14, py], [px - 34, py - 10], [px - 14, py + 10]], { fill: '#FFF6E8', lw: 3, seed: 92 + i }); }
    if (o.cepillo) { const [px, py] = pts[pts.length - 1]; for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * 0.28 + Math.sin(t * 20) * 0.15; G.line(ctx, [[px, py], [px + Math.cos(a + Math.PI) * -40, py + Math.sin(a + Math.PI) * -40 + 10]], { color: '#FFE070', lw: 5, seed: 100 + i }); } }
  }
  // el pato (de costado, mirando a la derecha): cuerpo castaño, cabeza negra, pico celeste y cola parada. o: hembra, mood, flip, sinPito
  function pato(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 3 + (o.seed || 0)) * 6); ctx.scale(o.flip ? -s : s, s);
    const body = o.hembra ? '#9C7A5A' : '#9A3F1E', head = o.hembra ? '#6E5440' : '#151515', bill = o.hembra ? '#556070' : '#2E9BFF';
    G.poly(ctx, [[-130, -10], [-200, -120], [-170, -130], [-110, -40]], { fill: body, lw: 6, seed: 110 }); // cola parada (pato rígido)
    G.ellipse(ctx, 0, 0, 150, 80, { fill: body, lw: 7, seed: 111 });
    G.ellipse(ctx, -10, -10, 90, 40, { fill: 'rgba(255,255,255,0.12)', lw: 0, seed: 112 });
    G.ellipse(ctx, 120, -90, 62, 58, { fill: head, lw: 7, seed: 113 });
    G.poly(ctx, [[160, -90], [250, -78], [255, -62], [165, -66]], { fill: bill, lw: 6, seed: 114 });
    G.ellipse(ctx, 135, -105, 15, 17, { fill: '#fff', lw: 4, seed: 115 }); G.ellipse(ctx, 139, -103, 7, 8, { fill: '#111', lw: 0, seed: 116 });
    if (o.mood === 'smug') G.line(ctx, [[115, -128], [158, -118]], { lw: 6, seed: 117 });
    if (o.mood === 'sad') G.line(ctx, [[118, -116], [156, -128]], { lw: 6, seed: 118 });
    if (o.mood === 'no') { G.line(ctx, [[115, -124], [158, -124]], { lw: 6, seed: 119 }); }
    if (o.pestanas) for (let i = 0; i < 3; i++) G.line(ctx, [[130 + i * 8, -122], [126 + i * 10, -136]], { lw: 4, seed: 120 + i });
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      laguna(ctx, t);
      const L = lerp(0, 330, out(t, ev.cuerpo - 0.3, 1.0));
      ctx.save(); ctx.beginPath(); ctx.rect(0, 1080, 1080, 600); ctx.clip();
      tirabuzon(ctx, CX - 10, 1080, L, t, {}); ctx.restore();
      if (t > ev.pato - 0.2) for (let i = 0; i < 6; i++) { const p = clamp((t - ev.pato) / 0.6); if (p > 0 && p < 1) G.ellipse(ctx, CX + Math.cos(i) * 160 * p, 1060 - Math.sin(i * 1.3 + 1) * 120 * p, 14, 14, { fill: '#BFE6FF', lw: 3, seed: 130 + i, alpha: 1 - p }); }
      pato(ctx, CX, 1020 - (1 - out(t, a, 0.5)) * 300, 1.25, t, { mood: 'smug' });
      if (t > ev.argentino) C.cartel(ctx, t, ev.argentino, 'HECHO EN ARGENTINA', CX, 640, { col: '#3FA7D6', size: 50 });
      return ['El bicho más hdp #6', 'Este hijo de p#ta *la tiene larga*'];
    },
    function cordoba(ctx, t, a) {
      C.bg(ctx, '#FFF2D8', '#F7D9A8');
      // el pato arriba y el tirabuzón estirado al lado de una cinta métrica que se despliega
      pato(ctx, 330, 660, 0.6, t, { mood: 'smug' });
      const r = out(t, ev.midieron - 0.2, 1.4), L = 600 * r;
      tirabuzon(ctx, 340, 700, L, t, { ancho: 18, lw: 18 });
      G.rrect(ctx, 520, 690, 70, Math.max(10, L), 10, { fill: '#FFD22E', lw: 5, seed: 140 });
      for (let i = 0; i <= 10; i++) if (i / 10 <= r) G.line(ctx, [[520, 690 + i * 60], [i % 5 ? 548 : 562, 690 + i * 60]], { lw: 4, seed: 141 + i });
      if (t > ev.cuarenta) BIG(ctx, t, ev.cuarenta, '42,5 CM', 800, 1000, '#E8324A', 110);
      if (t > ev.cordoba) C.cartel(ctx, t, ev.cordoba, 'CÓRDOBA', 790, 760, { col: '#19B8B2', size: 56 });
      return ['Récord mundial', 'medido *en Córdoba*'];
    },
    function cuerpo(ctx, t, a) {
      laguna(ctx, t, 1250);
      // al revés: el tirabuzón gigante parado y el pato chiquito colgando de la punta
      const k = out(t, ev.mide - 0.2, 0.6);
      tirabuzon(ctx, CX, 640, 520, t, { ancho: 40, lw: 30 });
      const sw = Math.sin(t * 4) * 0.25 * k;
      ctx.save(); ctx.translate(CX, 1160); ctx.rotate(sw); pato(ctx, 0, 60, 0.55 * pop(t, a + 0.2, 0.4), t, { mood: t > ev.colgando ? 'sad' : 'smug' }); ctx.restore();
      if (t > ev.colgando) C.pill(ctx, t, ev.colgando, 'un pito con un pato colgando', CX, 600, '#E8324A');
      return ['Pato: 40 cm', 'el otro: *42,5*'];
    },
    function tirabuzon_(ctx, t, a) {
      C.bg(ctx, '#FDE7F0', '#F4C2D6');
      // primer plano del tirabuzón girando, con las espinitas en la base
      const z = pop(t, a, 0.5);
      tirabuzon(ctx, CX, 600, 640 * z, t * 1.6, { ancho: 70, lw: 36, espinas: t > ev.espinitas });
      if (t > ev.tirabuzon) { const [ax, ay] = [CX + 260, 820]; G.line(ctx, [[ax, ay - 100], [ax, ay + 100]], { color: INK, lw: 8, seed: 150 }); G.line(ctx, [[ax - 30, ay + 60], [ax, ay + 100], [ax + 30, ay + 60]], { color: INK, lw: 8, seed: 151 }); }
      if (t > ev.espinitas) C.pill(ctx, t, ev.espinitas, 'con espinitas', 260, 680, '#E8324A');
      return ['Viene en', '*tirabuzón*'];
    },
    function cepillo(ctx, t, a) {
      C.bg(ctx, '#E8F6FF', '#BFE6FF');
      // la punta-cepillo barre los puntitos que dejó el pato anterior
      const sweep = out(t, ev.barrer - 0.2, 1.6);
      for (let i = 0; i < 14; i++) { const x0 = 200 + (i * 61) % 700, gone = sweep * 900 + 150 > x0; const dx = gone ? (sweep * 900 + 150 - x0) * 0.8 : 0;
        if (x0 + dx < 1140) G.ellipse(ctx, x0 + dx, 1060 + (i * 37) % 120, 12, 12, { fill: '#FFFFFF', lw: 4, seed: 160 + i }); }
      const bx = lerp(150, 900, sweep);
      tirabuzon(ctx, bx, 640, 380, t * 2, { ancho: 24, lw: 20, cepillo: true });
      for (let i = 0; i < 6; i++) { const p = ((t * 1.3) + i / 6) % 1; G.ellipse(ctx, bx + Math.sin(i * 2 + t * 3) * 60, 1040 - p * 220, 10 + 8 * p, 10 + 8 * p, { fill: 'rgba(255,255,255,0.6)', lw: 3, seed: 170 + i }); }
      if (t > ev.cepillo) C.cartel(ctx, t, ev.cepillo, 'TRAE CEPILLITO', CX, 660, { col: '#FFB020', size: 52 });
      if (t > ev.anterior) C.pill(ctx, t, ev.anterior, 'lo del pato anterior', CX, 1280, '#19B8B2');
      return ['La punta', 'es un *cepillo*'];
    },
    function pata(ctx, t, a) {
      laguna(ctx, t, 1150);
      pato(ctx, 300, 1100, 0.9 * pop(t, a, 0.4), t, { mood: 'smug' });
      pato(ctx, 780, 1100, 0.9 * pop(t, ev.pata - 0.2, 0.4), t, { hembra: true, flip: true, pestanas: true, mood: 'no' });
      // dos espirales que giran al revés
      if (t > ev.espiral - 0.2) { const k = pop(t, ev.espiral - 0.2, 0.4);
        tirabuzon(ctx, 300, 620, 300 * k, t, { ancho: 30, lw: 18, giro: 1 });
        tirabuzon(ctx, 780, 620, 300 * k, t, { ancho: 30, lw: 18, giro: -1, col: '#B9A0FF', col2: '#7A5AD9' }); }
      if (t > ev.otro) BIG(ctx, t, ev.otro, '↻  ≠  ↺', CX, 780, '#FFD22E', 90);
      return ['La pata la tiene', '*al revés*'];
    },
    function candado(ctx, t, a) {
      C.bg(ctx, '#FFE3E3', '#F7B9B9');
      pato(ctx, 780, 1100, 1.0, t, { hembra: true, flip: true, pestanas: true, mood: 'no' });
      // candado enorme que se cierra en "palos"
      const cerr = out(t, ev.palos - 0.1, 0.25);
      ctx.save(); ctx.translate(560, 1010); const sh = t > ev.palos ? Math.sin(t * 50) * 6 * clamp(1 - (t - ev.palos) / 0.4) : 0; ctx.translate(sh, 0);
      G.ellipse(ctx, 0, -60 + 40 * cerr, 50, 60, { lw: 16, seed: 180 });
      G.rrect(ctx, -80, -30, 160, 140, 18, { fill: '#FFD22E', lw: 7, seed: 181 }); G.ellipse(ctx, 0, 40, 14, 18, { fill: INK, lw: 0, seed: 182 }); ctx.restore();
      // el pato macho empujando, rebota
      const push = t > ev.palos ? -out(t, ev.palos, 0.3) * 140 : Math.sin(t * 8) * 20;
      pato(ctx, 230 + push, 1100, 0.85, t, { mood: t > ev.palos ? 'sad' : 'smug' });
      if (t > ev.palos) C.pill(ctx, t, ev.palos, 'no entra ni a palos', CX, 640, '#E8324A');
      if (t > ev.cerrajera) BIG(ctx, t, ev.cerrajera, 'CERRAJERA', CX, 790, '#FFD22E', 96);
      return ['Si no le gusta,', '*candado*'];
    },
    function cierre(ctx, t, a) {
      // el pibe en el boliche, la pata le da vuelta la cara
      C.bg(ctx, '#1A0F2E', '#3A1A5A');
      for (let i = 0; i < 4; i++) { const an = t * 1.4 + i * 1.6; C.glow(ctx, CX + Math.cos(an) * 380, 850 + Math.sin(an) * 200, 220, ['255,80,120', '80,200,255', '255,210,60', '120,255,140'][i], 0.3); }
      C.person(ctx, 330, 1320, 0.9 * pop(t, a, 0.4), { eyes: t > ev.pelotudo ? 'closed' : 'normal', mouth: t > ev.pata2 ? 'wavy' : 'smile', brows: t > ev.pata2 ? 'worried' : 'normal', style: { shirt: '#19B8B2' } });
      const turn = t > ev.pata2;
      pato(ctx, 760, 1140, 0.95 * pop(t, a + 0.2, 0.4), t, { hembra: true, pestanas: true, flip: !turn, mood: turn ? 'no' : undefined });
      if (t > ev.metro && t < ev.pelotudo) C.pill(ctx, t, ev.metro, '1,70 m', 330, 860, '#19B8B2');
      if (turn) C.globo(ctx, t, ev.pata2 + 0.1, 'NI EN PEDO', 760, 820, { size: 46 });
      if (t > ev.pelotudo) BIG(ctx, t, ev.pelotudo, 'CERO PATAS', CX, 640, '#E8324A', 88);
      return ['Y vos', 'ni a *una pata*'];
    },
  ], { titular: 'gsap' });
})();
