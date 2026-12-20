// La ballena azul: el animal más grande que se conoce, lengua = un elefante, corazón de casi 200 kg, 16 toneladas de krill por día, caca naranja que es abono y oxígeno.
// Zona útil: y 560-1340. Titular con curvas GSAP.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    grande: cue(0, 'grande'), jamas: cue(0, 'jamás'),
    animal: cue(1, 'animal'), dinosaurio: cue(1, 'dinosaurio'),
    lengua: cue(2, 'lengua'), elefante: cue(2, 'elefante'), jetona: cue(2, 'jetona'),
    corazon: cue(3, 'corazón'), doscientos: cue(3, 'doscientos'), primo: cue(3, 'primo'),
    krill: cue(4, 'krill'), temporada: cue(4, 'temporada'), dieciseis: cue(4, 'dieciséis'), tragona: cue(4, 'tragona'),
    rosado: cue(5, 'rosado'), naranja: cue(5, 'naranja'), nube: cue(5, 'nube'),
    abono: cue(6, 'abono'), plancton: cue(6, 'plancton'), oxigeno: cue(6, 'oxígeno'),
    aire: cue(7, 'aire'), sorete: cue(7, 'sorete'), ballena: cue(7, 'ballena'), gil: cue(7, 'gil'),
  };
  const INK = '#0b1030', AZ = '#4A7AAF', AZ2 = '#C8DCF0', CACA = '#F28C40';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: INK, strokeW: 14 }); };

  function mar(ctx, t, top = '#2A8ACF', bot = '#0A2A5A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 6; i++) { ctx.save(); ctx.globalAlpha = 0.1; ctx.fillStyle = '#fff'; const x = 80 + i * 200 + Math.sin(t * 0.5 + i) * 30; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + 60, 0); ctx.lineTo(x - 90, 1920); ctx.lineTo(x - 160, 1920); ctx.fill(); ctx.restore(); }
    for (let i = 0; i < 12; i++) { const p = ((t * 0.2) + i / 12) % 1; G.ellipse(ctx, (i * 97) % 1080 + Math.sin(t + i) * 20, 1500 - p * 1000, 6 + (i % 3) * 3, 6 + (i % 3) * 3, { fill: 'rgba(255,255,255,0.25)', lw: 2, seed: 10 + i }); }
  }
  // ballena de costado mirando a la derecha. o: boca (0..1 abierta), lengua (muestra la lengua), caca (0..1), corazon (rayos X)
  function ballena(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y + Math.sin(t * 1.2) * 10); ctx.scale(o.flip ? -s : s, s);
    // cola
    const cg = Math.sin(t * 1.8) * 0.15;
    ctx.save(); ctx.translate(-520, 10); ctx.rotate(cg); G.poly(ctx, [[0, 0], [-120, -100], [-80, 0], [-120, 100]], { fill: AZ, lw: 6, seed: 20 }); ctx.restore();
    // cuerpo
    G.poly(ctx, [[-520, 0], [-300, -110], [200, -140], [420, -60], [440, 40], [200, 120], [-300, 90]], { fill: AZ, lw: 7, seed: 21 });
    G.poly(ctx, [[-300, 80], [200, 110], [430, 40], [420, 70], [200, 140], [-300, 100]], { fill: AZ2, lw: 4, seed: 22 });
    for (let k = 0; k < 6; k++) G.line(ctx, [[60 + k * 50, 70], [80 + k * 50, 125]], { color: '#8AA0C0', lw: 4, seed: 23 + k });
    for (let k = 0; k < 10; k++) G.ellipse(ctx, -380 + k * 70, -40 + (k % 3) * 25, 10, 7, { fill: '#8AB0D8', lw: 0, seed: 30 + k });
    // aleta
    G.poly(ctx, [[40, 80], [-40, 190 + Math.sin(t * 2) * 10], [100, 100]], { fill: AZ, lw: 5, seed: 40 });
    // ojo
    G.ellipse(ctx, 300, 0, 12, 12, { fill: INK, lw: 0, seed: 41 });
    // boca abierta con lengua
    if (o.boca) { G.poly(ctx, [[420, 20], [180, 60], [440, 20 + 140 * o.boca]], { fill: '#5A1A2A', lw: 5, seed: 42 }); if (o.lengua) G.ellipse(ctx, 330, 60 + 70 * o.boca, 90, 30 * o.boca, { fill: '#F07A8A', lw: 5, seed: 43 }); }
    // chorro del espiráculo
    if (o.chorro) for (let k = 0; k < 4; k++) { const p = ((t * 1.3) + k / 4) % 1; G.ellipse(ctx, 220 + Math.sin(k) * 20, -150 - p * 160, 18, 26, { fill: `rgba(255,255,255,${1 - p})`, lw: 2, seed: 44 + k }); }
    if (o.corazon) { ctx.save(); ctx.globalAlpha = 0.9; const b = 1 + 0.08 * Math.max(0, Math.sin(t * 8)); G.heart(ctx, 120, 20, 5 * b * o.corazon, { fill: '#E8324A', seed: 48 }); ctx.restore(); }
    ctx.restore();
  }
  function elefante(ctx, x, y, s, t) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    for (const lx of [-70, -20, 40, 90]) G.rrect(ctx, lx - 20, 40, 40, 110, 14, { fill: '#9AA0AA', lw: 5, seed: 60 + lx });
    G.ellipse(ctx, 0, 0, 130, 90, { fill: '#9AA0AA', lw: 6, seed: 61 });
    G.ellipse(ctx, 120, -40, 70, 64, { fill: '#9AA0AA', lw: 6, seed: 62 });
    G.ellipse(ctx, 70, -40, 50, 60, { fill: '#B0B6C0', lw: 5, seed: 63 });
    G.limb(ctx, [[170, -20], [200, 60 + Math.sin(t * 3) * 10], [180, 110]], { color: '#9AA0AA', lw: 30, outline: 5, seed: 64 });
    G.ellipse(ctx, 140, -54, 7, 7, { fill: INK, lw: 0, seed: 65 });
    ctx.restore();
  }
  function krillN(ctx, x, y, s, seed) { G.ellipse(ctx, x, y, 14 * s, 6 * s, { fill: '#F8A0A8', lw: 2, seed }); }

  C.film([
    function hook(ctx, t, a) {
      mar(ctx, t);
      ballena(ctx, CX + 80, 1000, 1.05 * pop(t, a, 0.6), t, { chorro: true });
      // un buzo chiquitito para la escala
      ctx.save(); ctx.translate(880, 760); G.ellipse(ctx, 0, 0, 20, 12, { fill: '#2A2A2A', lw: 3, seed: 70 }); G.ellipse(ctx, 22, -4, 10, 10, { fill: '#F2C8A0', lw: 2, seed: 71 }); ctx.restore();
      if (t > ev.grande) C.cartel(ctx, t, ev.grande, 'LA MÁS GRANDE', 330, 700, { col: '#3A6AFF', size: 58 });
      return ['La más grande de la historia', 'Esta hija de p#ta *es enorme*'];
    },
    function dinos(ctx, t, a) {
      C.bg(ctx, '#E8F4FF', '#C0DCF8');
      // comparación: un dinosaurio cuello largo arriba y la ballena abajo más larga
      ctx.save(); ctx.translate(560, 790); ctx.scale(0.7, 0.7);
      G.ellipse(ctx, 0, 0, 200, 100, { fill: '#7AB050', lw: 6, seed: 80 });
      G.limb(ctx, [[150, -60], [240, -200], [330, -250]], { color: '#7AB050', lw: 50, outline: 6, seed: 81 });
      G.limb(ctx, [[-180, 0], [-360, 30 + Math.sin(t * 2) * 20]], { color: '#7AB050', lw: 40, outline: 6, seed: 82 });
      for (const lx of [-90, 90]) G.limb(ctx, [[lx, 80], [lx, 190]], { color: '#7AB050', lw: 46, outline: 6, seed: 83 + lx });
      G.ellipse(ctx, 350, -260, 60, 40, { fill: '#7AB050', lw: 6, seed: 85 });
      ctx.restore();
      ballena(ctx, 560, 1150, 0.95 * pop(t, a, 0.5), t, {});
      if (t > ev.animal) C.pill(ctx, t, ev.animal, 'el animal más grande', CX, 620, '#3A6AFF');
      if (t > ev.dinosaurio) C.cartel(ctx, t, ev.dinosaurio, 'MÁS QUE UN DINO', 330, 1300, { col: '#5A8A3A', size: 48 });
      return ['Más grande', 'que *cualquier dinosaurio*'];
    },
    function lengua(ctx, t, a) {
      mar(ctx, t, '#3A9ADA', '#123A6A');
      ballena(ctx, 360, 1050, 1.0, t, { boca: 1, lengua: true });
      // balanza: la lengua de un lado, el elefante del otro
      const k = t > ev.elefante ? pop(t, ev.elefante, 0.4) : 0;
      if (k > 0) elefante(ctx, 820, 760, 0.9 * k, t);
      if (t > ev.lengua) C.pill(ctx, t, ev.lengua, 'la lengua', 700, 1200, '#F07A8A');
      if (t > ev.elefante) C.cartel(ctx, t, ev.elefante, 'PESA COMO UN ELEFANTE', CX, 620, { col: '#9AA0AA', size: 46 });
      return ['Solo la lengua', 'pesa *como un elefante*'];
    },
    function corazon(ctx, t, a) {
      C.bg(ctx, '#1A2A5A', '#0A1430');
      ballena(ctx, CX + 60, 1000, 1.0, t, { corazon: 1 });
      // vos y tu primo en una balanza
      if (t > ev.primo) { for (let k = 0; k < 2; k++) { const x = 780 + k * 120; G.ellipse(ctx, x, 700, 36, 36, { fill: '#F2C8A0', lw: 5, seed: 90 + k }); G.rrect(ctx, x - 40, 740, 80, 120, 24, { fill: k ? '#3AB070' : '#3E6FB0', lw: 5, seed: 92 + k }); } C.pill(ctx, t, ev.primo, 'vos + tu primo', 840, 900, '#19B8B2'); }
      if (t > ev.doscientos) BIG(ctx, t, ev.doscientos, '~200 KG', 330, 720, '#E8324A', 100);
      return ['El corazón', 'pesa *casi doscientos kilos*'];
    },
    function krill(ctx, t, a) {
      mar(ctx, t, '#4AAAE0', '#1A4A7A');
      // nube de krill rosado que entra a la boca
      for (let i = 0; i < 40; i++) { const p = ((t * 0.3) + i / 40) % 1; krillN(ctx, lerp(1100, 560, p) + Math.sin(i * 3 + t * 4) * 40, 900 + Math.sin(i * 7) * 180 * (1 - p), 1.4, 100 + i); }
      ballena(ctx, 240, 1040, 1.0, t, { boca: 0.8 + 0.2 * Math.sin(t * 3) });
      if (t > ev.krill) C.pill(ctx, t, ev.krill, 'krill', 860, 700, '#F8A0A8');
      if (t > ev.dieciseis) BIG(ctx, t, ev.dieciseis, '16 TONELADAS', CX, 1290, '#FFD22E', 86);
      return ['Come bichitos chiquititos', '*16 toneladas por día*'];
    },
    function caca(ctx, t, a) {
      mar(ctx, t, '#3A9ADA', '#12407A');
      ballena(ctx, 640, 900, 0.95, t, {});
      // nube naranja que sale atrás y se expande
      const k = t > ev.naranja ? out(t, ev.naranja, 1.5) : 0;
      for (let i = 0; i < 9; i++) { const an = i * 0.7 + t * 0.3, r = 60 + 160 * k + (i % 3) * 30; ctx.save(); ctx.globalAlpha = 0.75; G.ellipse(ctx, 170 + Math.cos(an) * r * 0.8, 1050 + Math.sin(an) * r * 0.6, 70 * k + 10, 60 * k + 10, { fill: CACA, lw: 3, seed: 110 + i }); ctx.restore(); }
      if (t > ev.rosado) C.pill(ctx, t, ev.rosado, 'krill rosado', 760, 650, '#F8A0A8');
      if (t > ev.naranja) C.cartel(ctx, t, ev.naranja, 'CAGA NARANJA', 300, 760, { col: CACA, size: 56 });
      return ['Como el krill es rosado', '*caga naranja*'];
    },
    function abono(ctx, t, a) {
      mar(ctx, t, '#5ABAEA', '#1A5A8A');
      // la caca naranja que se vuelve verdecito (plancton) y burbujitas de O2 que suben
      const k = t > ev.plancton ? out(t, ev.plancton, 1.2) : 0;
      for (let i = 0; i < 18; i++) { const x = 120 + (i * 53) % 860, y = 1000 + (i * 71) % 300; G.ellipse(ctx, x + Math.sin(t * 2 + i) * 10, y, 28, 28, { fill: k > i / 18 ? '#6AC060' : CACA, lw: 3, seed: 120 + i }); }
      if (t > ev.oxigeno) for (let i = 0; i < 10; i++) { const p = ((t - ev.oxigeno) * 0.5 + i / 10) % 1; const x = 150 + i * 85; G.ellipse(ctx, x + Math.sin(t * 3 + i) * 14, 1000 - p * 400, 22, 22, { fill: 'rgba(255,255,255,0.35)', lw: 3, seed: 140 + i }); if (p < 0.7) C.text(ctx, 'O₂', x + Math.sin(t * 3 + i) * 14, 1010 - p * 400, { size: 22, color: '#fff', libre: false, shadow: false }); }
      if (t > ev.abono) C.pill(ctx, t, ev.abono, 'abono del mar', CX, 650, '#6AC060');
      if (t > ev.oxigeno) C.cartel(ctx, t, ev.oxigeno, 'OXÍGENO', CX, 800, { col: '#3A9ADA', size: 60 });
      return ['Esa caca', 'ayuda a *fabricar oxígeno*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#DFF2FF', '#AED8F8');
      // vos respirando hondo, y la ballena guiñando
      ctx.save(); ctx.translate(300, 1060); const resp = 1 + 0.08 * Math.sin(t * 2);
      G.rrect(ctx, -90, 40, 180, 240, 50, { fill: '#3E6FB0', lw: 6, seed: 150 });
      G.ellipse(ctx, 0, -40, 90 * resp, 90 * resp, { fill: '#F2C8A0', lw: 6, seed: 151 });
      G.line(ctx, [[-40, -50], [-14, -46]], { lw: 5, seed: 152 }); G.line(ctx, [[14, -46], [40, -50]], { lw: 5, seed: 153 });
      G.ellipse(ctx, 0, 0, 20, 16 * resp, { fill: '#8A2A2A', lw: 4, seed: 154 });
      ctx.restore();
      for (let k = 0; k < 3; k++) { const p = ((t * 0.8) + k / 3) % 1; G.line(ctx, [[420 - p * 80, 1000 + k * 30], [380 - p * 80, 1000 + k * 30]], { color: '#fff', lw: 6, seed: 155 + k }); }
      ballena(ctx, 820, 900, 0.5, t, { chorro: true, flip: true });
      if (t > ev.aire) C.pill(ctx, t, ev.aire, 'el aire que respirás', 300, 700, '#3A9ADA');
      if (t > ev.sorete) C.cartel(ctx, t, ev.sorete, 'GRACIAS AL SORETE', 760, 1160, { col: CACA, size: 46 });
      BIG(ctx, t, ev.gil, 'GIL', 620, 740, '#E8324A', 120);
      return ['Parte del aire que respirás', 'es *gracias a un sorete de ballena*'];
    },
  ], { titular: 'gsap' });
})();
