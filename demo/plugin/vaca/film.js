// La vaca: estómago de 4 compartimentos, rumia hasta 8 h por día, microbios que fermentan, el gas sale casi todo por eructo, cientos de litros de metano, calienta el planeta, y vos con el asado.
// Zona útil: y 560-1340. Titular con curvas GSAP. Estrella del día (19:00). Guiño local: el asado.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    eructona: cue(0, 'eructona'), planeta: cue(0, 'planeta'), joda: cue(0, 'joda'),
    estomago: cue(1, 'estómago'), cuatro: cue(1, 'cuatro'), traga: cue(1, 'traga'), masticar: cue(1, 'masticar'),
    subir: cue(2, 'subir'), mastica: cue(2, 'mastica'), ocho: cue(2, 'ocho'), chancha: cue(2, 'chancha'),
    microbios: cue(3, 'microbios'), fermentan: cue(3, 'fermentan'), fabrica: cue(3, 'fábrica'), gases: cue(3, 'gases'),
    gas: cue(4, 'gas'), eructando: cue(4, 'eructando'), orto: cue(4, 'orto'), termo: cue(4, 'termo'),
    sola: cue(5, 'sola'), cientos: cue(5, 'cientos'), metano: cue(5, 'metano'),
    pais: cue(6, 'país'), calientan: cue(6, 'calientan'), planeta2: cue(6, 'planeta'),
    asado: cue(7, 'asado'), tranquilo: cue(7, 'tranquilo'), papafrita: cue(7, 'papafrita'),
  };
  const INK = '#0b1030', BL = '#FAFAF4', NEG = '#2A2420', ROSA = '#F4B8B0', GAS = '#B8E070';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };

  function campo(ctx, t, top = '#9AD8FF', bot = '#D8F0FF') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 3; i++) { const x = ((i * 400 + t * 20) % 1400) - 200; G.ellipse(ctx, x, 660 + i * 40, 110, 40, { fill: '#fff', lw: 4, seed: 10 + i }); }
    G.poly(ctx, [[-60, 1060], [300, 980], [700, 1040], [1140, 960], [1140, 2100], [-60, 2100]], { fill: '#7AC050', lw: 6, seed: 15 });
    for (let i = 0; i < 4; i++) { const x = 60 + i * 300; G.line(ctx, [[x, 1100], [x, 1000]], { color: '#8A5A30', lw: 10, seed: 16 + i }); }
    G.line(ctx, [[40, 1030], [1060, 1010]], { color: '#8A5A30', lw: 6, seed: 25 });
    for (let i = 0; i < 12; i++) { const x = (i * 97 + 20) % 1080; G.line(ctx, [[x, 1260], [x - 6 + Math.sin(t * 2 + i) * 6, 1225]], { color: '#4A9030', lw: 5, seed: 26 + i }); }
  }
  // vaca de costado mirando a la derecha. o: mastica, boca (0..1), xray (0..1 muestra el estómago), compart (cuántos compartimentos marcados)
  function vaca(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return { mx: x, my: y, cx: x, cy: y };
    ctx.save(); ctx.translate(x, y); ctx.scale(o.flip ? -s : s, s);
    // patas
    for (const lx of [-150, -90, 100, 160]) { G.limb(ctx, [[lx, 60], [lx + Math.sin(t * 2 + lx) * 4, 220]], { color: BL, lw: 40, outline: 5, seed: 30 + lx }); G.rrect(ctx, lx - 22, 210, 44, 30, 8, { fill: NEG, lw: 4, seed: 31 + lx }); }
    // cola
    G.limb(ctx, [[-220, -40], [-260, 40 + Math.sin(t * 3) * 14], [-250, 130]], { color: BL, lw: 12, outline: 4, seed: 40 });
    G.ellipse(ctx, -250, 140, 16, 26, { fill: NEG, lw: 3, seed: 41 });
    // cuerpo
    G.rrect(ctx, -230, -110, 460, 200, 90, { fill: BL, lw: 7, seed: 42 });
    for (const [mx, my, rx, ry, sd] of [[-120, -50, 70, 50, 43], [60, 10, 60, 44, 44], [150, -60, 40, 30, 45]]) G.ellipse(ctx, mx, my, rx, ry, { fill: NEG, lw: 0, seed: sd });
    G.ellipse(ctx, 0, 80, 60, 30, { fill: ROSA, lw: 4, seed: 46 });
    if (o.xray) { ctx.save(); ctx.globalAlpha = 0.9 * o.xray;
      const cols = ['#F8C080', '#F8A0A0', '#C8A0F0', '#A0D0F8'], pos = [[-90, -10, 80, 60], [10, -40, 60, 44], [70, 20, 50, 38], [140, -10, 50, 40]];
      pos.forEach(([px, py, rx, ry], i) => { if ((o.compart ?? 4) > i) { G.ellipse(ctx, px, py, rx, ry, { fill: cols[i], lw: 5, seed: 47 + i }); C.text(ctx, String(i + 1), px, py + 16, { size: 44, color: INK, libre: false, shadow: false }); } });
      ctx.restore(); }
    // cabeza
    const hx = 290, hy = -90, ch = o.mastica ? Math.sin(t * 9) * 8 : 0;
    G.ellipse(ctx, hx - 60, hy - 60, 26, 16, { fill: '#E8D8B0', lw: 4, seed: 51 }); G.poly(ctx, [[hx - 40, hy - 70], [hx - 30, hy - 120], [hx - 20, hy - 72]], { fill: '#E8D8B0', lw: 4, seed: 52 });
    G.ellipse(ctx, hx - 80, hy - 40, 36, 18, { fill: BL, lw: 4, seed: 53 });
    G.ellipse(ctx, hx, hy, 80, 74, { fill: BL, lw: 6, seed: 54 });
    G.ellipse(ctx, hx + 50, hy + 30 + ch * 0.3, 60, 44 + (o.boca || 0) * 20, { fill: ROSA, lw: 5, seed: 55 });
    G.ellipse(ctx, hx + 40, hy + 22, 8, 6, { fill: '#8A4A4A', lw: 0, seed: 56 }); G.ellipse(ctx, hx + 74, hy + 22, 8, 6, { fill: '#8A4A4A', lw: 0, seed: 57 });
    if (o.boca) G.ellipse(ctx, hx + 58, hy + 56 + ch * 0.3, 26, 14 * o.boca, { fill: '#5A1A2A', lw: 4, seed: 58 });
    G.ellipse(ctx, hx - 10, hy - 24, 12, 14, { fill: INK, lw: 0, seed: 59 });
    G.ellipse(ctx, hx - 6, hy - 30, 4, 4, { fill: '#fff', lw: 0, seed: 60 });
    ctx.restore();
    const k = o.flip ? -1 : 1;
    return { mx: x + k * (hx + 80) * s, my: y + (hy + 56) * s, cx: x - k * 230 * s, cy: y - 20 * s };
  }
  function gasote(ctx, x, y, r, t, seed = 70) {
    for (let i = 0; i < 7; i++) { const an = i * 0.9 + t * 0.6; G.ellipse(ctx, x + Math.cos(an) * r * 0.6, y + Math.sin(an) * r * 0.4, r * 0.5, r * 0.42, { fill: GAS, lw: 4, seed: seed + i }); }
    G.ellipse(ctx, x, y, r * 0.7, r * 0.55, { fill: GAS, lw: 4, seed: seed + 9 });
  }

  C.film([
    function hook(ctx, t, a) {
      campo(ctx, t);
      const [sx, sy] = shake(t, ev.eructona, 22);
      ctx.save(); ctx.translate(sx, sy);
      const v = vaca(ctx, 400, 1050, 1.1 * pop(t, a, 0.5), t, { mastica: t < ev.eructona, boca: t > ev.eructona ? 1 : 0 });
      if (t > ev.eructona) gasote(ctx, lerp(v.mx, 840, out(t, ev.eructona, 0.6)), lerp(v.my, 800, out(t, ev.eructona, 0.6)), 200 * out(t, ev.eructona, 0.4), t, 70);
      if (t > ev.eructona) C.cartel(ctx, t, ev.eructona + 0.2, 'BUAAAP', 820, 1180, { col: '#7A9A30', size: 60 });
      ctx.restore();
      if (t > ev.planeta) C.pill(ctx, t, ev.planeta, 'la más eructona del planeta', CX, 640, '#7AC050');
      return ['Y no es joda', 'Esta hija de p#ta *eructa*'];
    },
    function estomago(ctx, t, a) {
      C.bg(ctx, '#2A1A3A', '#120A1E');
      C.glow(ctx, CX, 1000, 420, '255,200,160', 0.2);
      const n = t > ev.cuatro ? Math.min(4, Math.floor((t - ev.cuatro) * 5) + 1) : 0;
      vaca(ctx, CX - 80, 1000, 1.25, t, { xray: 1, compart: n, mastica: t > ev.traga });
      if (t > ev.cuatro) C.cartel(ctx, t, ev.cuatro, '4 COMPARTIMENTOS', CX, 680, { col: '#C8A0F0', size: 50 });
      if (t > ev.masticar) C.pill(ctx, t, ev.masticar, 'traga sin masticar', CX, 1300, '#F8C080');
      return ['Un estómago', 'con *cuatro compartimentos*'];
    },
    function rumia(ctx, t, a) {
      campo(ctx, t, '#FFE0B0', '#FFF4E0');
      const v = vaca(ctx, 420, 1040, 1.05, t, { mastica: true, xray: 0.6, compart: 1 });
      // la bola de pasto que sube por el cogote a la boca, y vuelve a bajar
      const p = ((t - a) * 0.5) % 1, sub = p < 0.5 ? p * 2 : 2 - p * 2;
      G.ellipse(ctx, lerp(330, v.mx - 30, sub), lerp(1030, v.my, sub), 26, 22, { fill: '#7AB050', lw: 4, seed: 80 });
      // reloj de 8 horas
      if (t > ev.ocho) { BIG(ctx, t, ev.ocho, '8 HORAS', 800, 720, '#FFD22E', 100); C.pill(ctx, t, ev.ocho, 'por día', 800, 810, '#7AB050'); }
      if (t > ev.subir) C.pill(ctx, t, ev.subir, 'vuelve a la boca', 330, 720, '#F8A0A0');
      return ['Lo vuelve a subir', 'y *lo mastica de nuevo*'];
    },
    function microbios(ctx, t, a) {
      C.bg(ctx, '#3A1A2A', '#1A0A14');
      // adentro de la panza: un jacuzzi de pasto con bichitos fermentando y burbujas
      G.ellipse(ctx, CX, 1020, 420, 300, { fill: '#C8705A', lw: 7, seed: 90 });
      G.ellipse(ctx, CX, 1060, 380, 220, { fill: '#8AA040', lw: 5, seed: 91 });
      for (let i = 0; i < 12; i++) { const x = CX - 300 + (i * 57) % 600, y = 1040 + Math.sin(t * 3 + i) * 60; ctx.save(); ctx.translate(x, y); ctx.rotate(t * 2 + i);
        G.ellipse(ctx, 0, 0, 26, 18, { fill: ['#E8A0F0', '#A0E0F0', '#F0E080'][i % 3], lw: 3, seed: 92 + i }); G.ellipse(ctx, 8, -4, 4, 4, { fill: INK, lw: 0, seed: 110 + i }); ctx.restore(); }
      for (let i = 0; i < 10; i++) { const p = ((t * 0.8) + i / 10) % 1; G.ellipse(ctx, CX - 300 + i * 66, 1060 - p * 300, 14 + (i % 3) * 6, 14 + (i % 3) * 6, { fill: `rgba(184,224,112,${1 - p})`, lw: 3, seed: 120 + i }); }
      if (t > ev.microbios) C.pill(ctx, t, ev.microbios, 'billones de microbios', CX, 650, '#A0E0F0');
      if (t > ev.fabrica) C.cartel(ctx, t, ev.fabrica, 'FÁBRICA DE GASES', CX, 1300, { col: '#7A9A30', size: 50 });
      return ['Adentro', 'una *fábrica de gases*'];
    },
    function eructo(ctx, t, a) {
      campo(ctx, t);
      const v = vaca(ctx, 460, 1040, 1.0, t, { boca: 0.8 + 0.2 * Math.sin(t * 6) });
      // nube por la boca (tilde verde) y por el culo tachado
      gasote(ctx, 860, 880, 110 + Math.sin(t * 3) * 10, t, 130);
      G.line(ctx, [[810, 760], [850, 800], [920, 720]], { color: '#2AA040', lw: 14, seed: 140 });
      if (t > ev.orto) { ctx.save(); ctx.globalAlpha = 0.6; gasote(ctx, 130, 1000, 70, t, 150); ctx.restore(); G.line(ctx, [[60, 930], [200, 1070]], { color: '#E8324A', lw: 14, seed: 160 }); G.line(ctx, [[200, 930], [60, 1070]], { color: '#E8324A', lw: 14, seed: 161 }); }
      if (t > ev.eructando) C.pill(ctx, t, ev.eructando, 'casi todo, eructando', 760, 650, '#7AC050');
      if (t > ev.termo) C.pill(ctx, t, ev.termo, 'no por el orto', 220, 1300, '#E8324A');
      return ['Casi todo el gas', 'sale *eructando*'];
    },
    function metano(ctx, t, a) {
      campo(ctx, t, '#C8F0A0', '#EAF8D8');
      vaca(ctx, 340, 1060, 0.85, t, { boca: 0.6 });
      // globos de metano que se van inflando y apilando
      const n = t > ev.cientos ? Math.min(8, Math.floor((t - ev.cientos) * 6) + 1) : 1;
      for (let i = 0; i < n; i++) { const x = 660 + (i % 3) * 140 + Math.sin(t * 2 + i) * 10, y = 1000 - Math.floor(i / 3) * 140; G.ellipse(ctx, x, y, 66, 78, { fill: GAS, lw: 5, seed: 170 + i }); C.text(ctx, 'CH4', x, y + 12, { size: 30, color: '#3A5A10', libre: false, shadow: false }); G.line(ctx, [[x, y + 78], [x + 6, y + 130]], { lw: 3, seed: 180 + i }); }
      if (t > ev.cientos) BIG(ctx, t, ev.cientos, 'CIENTOS DE LITROS', CX, 680, '#FFD22E', 70);
      if (t > ev.metano) C.pill(ctx, t, ev.metano, 'de metano por día', CX, 770, '#7A9A30');
      return ['Una sola vaca', 'larga *cientos de litros*'];
    },
    function pais(ctx, t, a) {
      C.space(ctx, t);
      C.earth(ctx, CX, 1000, 280, t * 0.3);
      // la Tierra con fiebre: termómetro y una banderita de vaca
      const f = t > ev.calientan ? out(t, ev.calientan, 1.2) : 0;
      C.glow(ctx, CX, 1000, 380, '255,90,60', 0.35 * f);
      ctx.save(); ctx.translate(860, 980); G.rrect(ctx, -22, -200, 44, 280, 22, { fill: '#fff', lw: 5, seed: 190 }); G.rrect(ctx, -12, 60 - 240 * (0.3 + 0.6 * f), 24, 240 * (0.3 + 0.6 * f), 12, { fill: '#E8324A', lw: 0, seed: 191 }); G.ellipse(ctx, 0, 90, 40, 40, { fill: '#E8324A', lw: 5, seed: 192 }); ctx.restore();
      ctx.save(); ctx.translate(560, 690); G.line(ctx, [[0, 0], [0, -150]], { color: '#8A5A30', lw: 8, seed: 193 }); G.rrect(ctx, 0, -150, 170, 100, 8, { fill: BL, lw: 5, seed: 194 }); G.ellipse(ctx, 60, -110, 34, 24, { fill: NEG, lw: 0, seed: 195 }); G.ellipse(ctx, 120, -80, 24, 18, { fill: NEG, lw: 0, seed: 196 }); ctx.restore();
      if (t > ev.pais) C.pill(ctx, t, ev.pais, 'si las vacas fueran un país', 400, 1300, '#7AC050');
      if (t > ev.calientan) C.cartel(ctx, t, ev.calientan, 'TOP CONTAMINADOR', CX, 1180, { col: '#E8324A', size: 46 });
      return ['Si las vacas fueran un país', '*estarían en el top*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#FFE0B8', '#F8B878');
      // la parrilla con brasas y humito, y vos comiendo tranquilo
      G.rrect(ctx, 160, 1080, 760, 60, 10, { fill: '#3A3A44', lw: 6, seed: 200 });
      for (let k = 0; k < 9; k++) G.line(ctx, [[200 + k * 80, 1080], [200 + k * 80, 1140]], { color: '#1A1A22', lw: 4, seed: 201 + k });
      for (let k = 0; k < 7; k++) { ctx.save(); ctx.globalAlpha = 0.6 + 0.4 * Math.sin(t * 6 + k); G.ellipse(ctx, 220 + k * 100, 1170, 40, 18, { fill: '#F2702A', lw: 0, seed: 210 + k }); ctx.restore(); }
      for (const [x, w] of [[300, 120], [520, 160], [750, 110]]) G.ellipse(ctx, x, 1060, w, 34, { fill: '#9A4A2A', lw: 5, seed: 220 + x });
      for (let k = 0; k < 4; k++) { const p = ((t * 0.5) + k / 4) % 1; ctx.save(); ctx.globalAlpha = 0.5 * (1 - p); G.ellipse(ctx, 300 + k * 150 + Math.sin(t + k) * 20, 1000 - p * 300, 40 + p * 40, 30 + p * 30, { fill: '#fff', lw: 0, seed: 230 + k }); ctx.restore(); }
      // la vaquita mirando desde atrás con cara de "posta?"
      vaca(ctx, 860, 840, 0.4, t, { flip: true });
      if (t > ev.asado) C.pill(ctx, t, ev.asado, 'el asado', 300, 760, '#9A4A2A');
      BIG(ctx, t, ev.papafrita, 'PAPAFRITA', 400, 900, '#FFD22E', 80);
      return ['Y vos igual', 'te comés *el asado tranquilo*'];
    },
  ], { titular: 'gsap' });
})();
