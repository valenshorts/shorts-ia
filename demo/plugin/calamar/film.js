// El calamar (pedido de Jesko), versión re puteada. Zona útil: y 560-1340.
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, out, cue } = C;
  const ev = {
    calamar: cue(0, 'calamar'), raro: cue(0, 'raro'),
    tres: cue(1, 'tres'), azul: cue(1, 'azul'), visto: cue(1, 'visto'),
    dona: cue(2, 'dona'), medio: cue(2, 'medio'), grande: cue(2, 'grande'), chori: cue(2, 'choripán'),
    gigante: cue(3, 'gigante'), ojos: cue(3, 'ojos'), plato: cue(3, 'plato'), cagando: cue(3, 'cagando'),
    persiguen: cue(4, 'persiguen'), tinta: cue(4, 'tinta'), chorro: cue(4, 'chorro'), cuenta: cue(4, 'cuenta'),
    jesko2: cue(5, 'jesko'), platense: cue(5, 'platense'), momo: cue(5, 'momo'), anios: cue(5, 'ciento'), campeones: cue(5, 'campeones'), corazones5: cue(5, 'corazones'), jaderr: cue(5, 'jaderr'), salamin: cue(5, 'salamín'),
  };
  const SQ = '#E8735E', SQD = '#B04A3A', SQL = '#F6A08A';
  const BIG = (ctx, t, t0, s, x, y, color = '#FFD22E', size = 100) => { if (t > t0) C.text(ctx, s, x, y, { size: size * pop(t, t0, 0.35), color, stroke: '#0b1030', strokeW: 14 }); };
  function sea(ctx, t, top = '#0E4A6E', bot = '#03142A') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 5; i++) { ctx.save(); ctx.globalAlpha = 0.07; ctx.fillStyle = '#BFF0FF'; ctx.beginPath(); const x = 120 + i * 220 + Math.sin(t * 0.6 + i) * 30; ctx.moveTo(x, 520); ctx.lineTo(x + 60, 520); ctx.lineTo(x + 200, 1360); ctx.lineTo(x + 80, 1360); ctx.fill(); ctx.restore(); }
    for (let i = 0; i < 14; i++) { const p = (t * 0.25 + i * 0.137) % 1; const x = (i * 83.7) % 1080 + Math.sin(t * 2 + i) * 10, y = 1340 - p * 780; ctx.save(); ctx.globalAlpha = 0.5 * (1 - p); ctx.strokeStyle = '#CFF6FF'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, 6 + (i % 3) * 4, 0, 7); ctx.stroke(); ctx.restore(); }
  }
  // calamar vertical: (x,y) = centro del manto; tentáculos hacia abajo
  function squid(ctx, x, y, s, t, o = {}) {
    if (s <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(s, s);
    const sw = o.swim ? 1.6 : 1;
    // brazos
    for (let i = 0; i < 8; i++) { const bx = -70 + i * 20, ph = t * 3 * sw + i * 0.7;
      G.limb(ctx, [[bx, 150], [bx + Math.sin(ph) * 22, 230], [bx * 1.2 + Math.sin(ph + 1) * 34, 310]], { color: SQ, lw: 16, ink: '#5A2018', outline: 3, seed: 900 + i }); }
    for (const sgn of [-1, 1]) { const ph = t * 2.4 * sw + sgn;
      G.limb(ctx, [[sgn * 30, 150], [sgn * 50 + Math.sin(ph) * 30, 260], [sgn * 70 + Math.sin(ph + 1) * 40, 380], [sgn * 90 + Math.sin(ph + 2) * 30, 430]], { color: SQ, lw: 10, ink: '#5A2018', outline: 3, seed: 910 + sgn });
      G.ellipse(ctx, sgn * 90 + Math.sin(ph + 2) * 30, 440, 18, 26, { fill: SQ, lw: 4, seed: 912 + sgn }); }
    // manto y aletas
    G.poly(ctx, [[0, -240], [80, -120], [-80, -120]], { fill: SQ, lw: 6, seed: 920 });
    G.poly(ctx, [[-70, -200], [-150, -110], [-80, -90]], { fill: SQL, lw: 5, seed: 921 }); G.poly(ctx, [[70, -200], [150, -110], [80, -90]], { fill: SQL, lw: 5, seed: 922 });
    G.rrect(ctx, -90, -140, 180, 300, 70, { fill: SQ, lw: 7, seed: 923 });
    for (let i = 0; i < 9; i++) G.ellipse(ctx, -50 + (i * 37) % 100, -90 + (i * 53) % 200, 7, 7, { fill: SQD, lw: 0, seed: 930 + i });
    // ojos
    const eye = o.eye || 1;
    for (const sgn of [-1, 1]) { G.ellipse(ctx, sgn * 48, 110, 30 * eye, 34 * eye, { fill: '#fff', lw: 5, seed: 940 + sgn }); G.ellipse(ctx, sgn * 48 + 4, 114, 14 * eye, 16 * eye, { fill: '#111', lw: 0, seed: 942 + sgn }); }
    if (o.angry) for (const sgn of [-1, 1]) G.line(ctx, [[sgn * 78, 66], [sgn * 22, 82]], { lw: 6, seed: 944 + sgn });
    ctx.restore();
  }
  function heart(ctx, x, y, s, t, i) { if (s <= 0.01) return; const b = 1 + 0.08 * Math.sin(t * 9 + i); ctx.save(); ctx.translate(x, y); ctx.scale(s * b, s * b); G.heart(ctx, 0, 0, 4, { fill: '#FF5A7A', seed: 950 + i }); ctx.restore(); }
  C.film([
    function hook(ctx, t, a) {
      sea(ctx, t);
      squid(ctx, CX, 990 + Math.sin(t * 2) * 15, 0.88 * pop(t, ev.calamar - 0.3, 0.5), t, { angry: t > ev.raro });
      BIG(ctx, t, ev.raro, 'MÁS RARO QUE VOS', CX, 710, '#fff', 84);
      return ['Escuchame, forro:', 'el *calamar*'];
    },
    function corazones(ctx, t, a) {
      sea(ctx, t);
      squid(ctx, 300, 960, 0.85, t, {});
      for (let i = 0; i < 3; i++) heart(ctx, 640 + i * 150, 820, pop(t, ev.tres - 0.2 + i * 0.25, 0.4), t, i);
      C.count(ctx, t, ev.tres - 0.2, 3, 790, 680, { suf: ' CORAZONES', size: 70 });
      if (t > ev.azul - 0.2) { const s = pop(t, ev.azul - 0.2, 0.4); ctx.save(); ctx.translate(790, 1060); ctx.scale(s, s); G.poly(ctx, [[0, -90], [55, 10], [40, 60], [0, 80], [-40, 60], [-55, 10]], { fill: '#3A8CFF', lw: 6, seed: 960 }); G.ellipse(ctx, -18, 10, 10, 18, { fill: '#BFDFFF', lw: 0, seed: 961 }); ctx.restore(); C.pill(ctx, t, ev.azul, 'sangre azul', 790, 1190, '#7FD4FF'); }
      if (t > ev.visto - 0.2) { const s = pop(t, ev.visto - 0.2, 0.4); ctx.save(); ctx.translate(300, 620); ctx.scale(s, s); G.rrect(ctx, -110, -40, 220, 80, 20, { fill: '#fff', lw: 5, seed: 962 }); G.line(ctx, [[40, 0], [55, 14], [80, -14]], { color: '#3A8CFF', lw: 6, seed: 963 }); G.line(ctx, [[60, 0], [75, 14], [100, -14]], { color: '#3A8CFF', lw: 6, seed: 964 }); C.text(ctx, 'visto', -30, 10, { size: 34, color: '#555', shadow: false }); ctx.restore(); }
      return ['Tiene', '*tres corazones*'];
    },
    function cerebro(ctx, t, a) {
      sea(ctx, t, '#2A3A6A', '#0A1030');
      // dona-cerebro gigante con la comida pasando por el medio
      const k = pop(t, ev.dona - 0.3, 0.5), squeeze = t > ev.grande ? Math.max(0, 1 - (t - ev.grande) / 1.2) : 0;
      ctx.save(); ctx.translate(CX, 1000); ctx.scale(k * (1 + 0.12 * squeeze), k * (1 - 0.1 * squeeze));
      G.ellipse(ctx, 0, 0, 300, 200, { fill: '#FF9AB4', lw: 8, seed: 970 });
      for (let i = 0; i < 9; i++) { const ang = i * 0.7; G.line(ctx, [[Math.cos(ang) * 150, Math.sin(ang) * 100], [Math.cos(ang) * 270, Math.sin(ang) * 175]], { color: '#C8607A', lw: 5, seed: 971 + i }); }
      G.ellipse(ctx, 0, 0, 110, 70, { fill: '#2A3A6A', lw: 7, seed: 980 });
      ctx.restore();
      // bocado que baja por el agujero
      if (t > ev.medio - 0.3) { const p = ((t - ev.medio + 0.3) / 1.6) % 1, big = t > ev.grande - 0.2 && t < ev.chori; const r = big ? 120 : 45; const yy = lerp(760, 1240, p);
        G.ellipse(ctx, CX, yy, r, r * 0.8, { fill: '#E8C070', lw: 6, seed: 985 }); }
      C.pill(ctx, t, ev.dona, 'cerebro en forma de dona', CX, 660, '#FF9AB4');
      if (t < ev.chori - 0.2) BIG(ctx, t, ev.grande, 'AUCH', CX, 1290, '#FF8A8A', 110);
      if (t > ev.chori - 0.2) { const s = pop(t, ev.chori - 0.2, 0.4); ctx.save(); ctx.translate(CX, 1270); ctx.scale(s, s); G.rrect(ctx, -170, -40, 340, 80, 40, { fill: '#E8B060', lw: 5, seed: 990 }); G.rrect(ctx, -150, -22, 300, 44, 22, { fill: '#9A3A2A', lw: 4, seed: 991 }); ctx.restore(); }
      return ['Su cerebro', 'tiene forma de *dona*'];
    },
    function ojos(ctx, t, a) {
      sea(ctx, t, '#06264A', '#010818');
      const k = pop(t, ev.ojos - 0.3, 0.6);
      // ojo enorme
      ctx.save(); ctx.translate(380, 1060); ctx.scale(k, k);
      G.ellipse(ctx, 0, 0, 230, 230, { fill: SQ, lw: 8, seed: 1000 });
      G.ellipse(ctx, 0, 0, 180, 180, { fill: '#F6F6F0', lw: 6, seed: 1001 });
      const lx = Math.sin(t * 1.3) * 30; G.ellipse(ctx, lx, 0, 100, 100, { fill: '#1A2A4A', lw: 4, seed: 1002 }); G.ellipse(ctx, lx, 0, 55, 55, { fill: '#000', lw: 0, seed: 1003 }); G.ellipse(ctx, lx - 30, -35, 22, 22, { fill: '#fff', lw: 0, seed: 1004 });
      ctx.restore();
      // plato al lado
      if (t > ev.plato - 0.2) { const s = pop(t, ev.plato - 0.2, 0.4); ctx.save(); ctx.translate(820, 1090); ctx.scale(s, s); G.ellipse(ctx, 0, 0, 170, 170, { fill: '#F4F4F8', lw: 6, seed: 1010 }); G.ellipse(ctx, 0, 0, 120, 120, { fill: '#FFFFFF', lw: 3, seed: 1011 }); ctx.restore(); C.text(ctx, '=', 640, 1110, { size: 110 * s, color: '#fff', stroke: '#0b1030', strokeW: 10 }); }
      C.pill(ctx, t, ev.plato, 'del tamaño de un plato', CX, 740, '#FFD22E');
      return ['Calamar gigante', 'los *ojos* más grandes'];
    },
    function tinta(ctx, t, a) {
      sea(ctx, t);
      const go = t > ev.chorro - 0.2 ? out(t, ev.chorro - 0.2, 0.9) : 0;
      const sx = lerp(300, 1300, go);
      // nube de tinta
      if (t > ev.tinta - 0.2) { const k = out(t, ev.tinta - 0.2, 0.8); for (let i = 0; i < 7; i++) { ctx.save(); ctx.globalAlpha = 0.85 * k; G.ellipse(ctx, 260 + Math.cos(i * 1.7) * 110 * k, 960 + Math.sin(i * 2.3) * 120 * k, 90 * k + i * 6, 80 * k, { fill: '#0A0A14', lw: 0, seed: 1020 + i }); ctx.restore(); } }
      squid(ctx, sx, 960, 0.8, t, { rot: -Math.PI / 2, swim: true, angry: true });
      if (t < ev.tinta) { const p = (t * 0.6) % 1; G.ellipse(ctx, 900, 980, 70, 40, { fill: '#7A8A9A', lw: 5, seed: 1030 }); G.poly(ctx, [[960, 980], [1020, 940], [1020, 1020]], { fill: '#7A8A9A', lw: 5, seed: 1031 }); }
      C.pill(ctx, t, ev.persiguen, 'lo persiguen', CX, 660, '#FF8A8A');
      BIG(ctx, t, ev.chorro, 'A CHORRO', CX, 780, '#FFD22E', 100);
      if (t > ev.cuenta - 0.2) { const s = pop(t, ev.cuenta - 0.2, 0.4); ctx.save(); ctx.translate(CX, 1200); ctx.scale(s, s); ctx.rotate(-0.06); G.rrect(ctx, -130, -90, 260, 180, 10, { fill: '#FFFDF2', lw: 5, seed: 1040 }); for (let i = 0; i < 4; i++) G.line(ctx, [[-100, -50 + i * 30], [100, -50 + i * 30]], { color: '#AAA', lw: 3, seed: 1041 + i }); C.text(ctx, '$$$', 0, 80, { size: 40, color: '#2A2A2A', shadow: false }); ctx.restore(); }
      return ['Tira tinta', 'y sale *disparado*'];
    },
    function cierre(ctx, t, a) {
      sea(ctx, t);
      const jad = t > ev.jaderr - 0.1;
      if (t > ev.campeones - 0.1) G.rays(ctx, CX, 1000, { n: 18, r0: 300, r1: 1300, color: jad ? '#FFD22E' : '#C8A070', lw: 10, alpha: 0.2, spin: t * 0.4 });
      const sy = 990 + Math.sin(t * 2.5) * 20, ss = 0.88 * pop(t, a, 0.5);
      squid(ctx, jad ? CX : 330, sy, ss, t, { angry: t > ev.salamin });
      // camiseta de Platense: blanca con banda marrón sobre el manto
      if (t > ev.platense - 0.2 && !jad) { const k = pop(t, ev.platense - 0.2, 0.4); ctx.save(); ctx.translate(330, sy); ctx.scale(ss * k, ss * k);
        G.rrect(ctx, -100, -90, 200, 160, 30, { fill: '#FFFFFF', lw: 6, seed: 1100 }); G.rrect(ctx, -100, -20, 200, 44, 6, { fill: '#6A3A1E', lw: 4, seed: 1101 }); ctx.restore(); }
      if (!jad) {
        C.pill(ctx, t, ev.jesko2, 'pedido de jesko', CX, 620, '#FFD22E');
        if (t > ev.platense) C.pill(ctx, t, ev.platense, t > ev.momo ? 'como el momo' : 'platense: el calamar', 760, 760, '#C8A070');
        if (t > ev.anios - 0.3) C.count(ctx, t, ev.anios - 0.3, 120, 760, 900, { suf: ' AÑOS', size: 84 });
        if (t > ev.campeones - 0.2) { const s = pop(t, ev.campeones - 0.2, 0.4); ctx.save(); ctx.translate(760, 1090); ctx.scale(s, s);
          G.poly(ctx, [[-70, -90], [70, -90], [50, 10], [-50, 10]], { fill: '#FFD22E', lw: 6, seed: 1110 }); G.rrect(ctx, -14, 10, 28, 50, 4, { fill: '#E8B820', lw: 5, seed: 1111 }); G.rrect(ctx, -60, 60, 120, 30, 6, { fill: '#8A5A2A', lw: 5, seed: 1112 }); ctx.restore(); }
        for (let i = 0; i < 3; i++) if (t > ev.corazones5 - 0.2 + i * 0.2) heart(ctx, 640 + i * 120, 1260, pop(t, ev.corazones5 - 0.2 + i * 0.2, 0.4) * 0.6, t, i);
      } else {
        if (t < ev.salamin) C.pill(ctx, t, ev.jaderr, 'saludo a jaderr', CX, 620, '#FFD22E');
        BIG(ctx, t, ev.salamin, 'SALAMÍN VOS', CX, 710, '#fff', 90);
      }
      return [jad ? 'Un saludo' : 'Pedido de Jesko', jad ? 'para *Jaderr*' : 'el *Calamar* de Platense'];
    },
  ]);
})();
