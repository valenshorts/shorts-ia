// El perro verde existe (video exclusivo para subs de TikTok)
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, ease, pop, out, cue } = C;
  const ev = {
    forro: cue(0, 'forro'), subs: cue(0, 'subs'), ratones: cue(0, 'ratones'), lora: cue(0, 'lora'),
    secreto: cue(1, 'secreto'), verde: cue(1, 'verde'), existe: cue(1, 'existe'),
    veinte: cue(2, 'veinte'), cerdena: cue(2, 'cerdeña'), blanca: cue(2, 'blanca'), cinco: cue(2, 'cinco'), salio: cue(2, 'salió'),
    pistacho: cue(3, 'pistacho'), suerte: cue(3, 'suerte'), pajero: cue(3, 'pajero'),
    bili: cue(4, 'biliverdina'), panza: cue(4, 'panza'), moreton: cue(4, 'moretón'),
    crece: cue(5, 'crece'), borrando: cue(5, 'borrando'), sueldo: cue(5, 'sueldo'),
    club: cue(6, 'club'), chat: cue(6, 'chat'), puta: cue(6, 'puta'),
  };
  const VERDE = '#3FE07A', VERDE2 = '#2a8a4a', AMA = '#FFD22E', BLANCO = '#F4F1EA', GRIS = '#B9B2A6';
  const shake = (t, t0, amp = 22, d = 0.45) => { const k = clamp(1 - (t - t0) / d); return t >= t0 && k > 0 ? [Math.sin(t * 70) * amp * k, Math.cos(t * 61) * amp * k] : [0, 0]; };
  const mix = (a, b, k) => { const h = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)); const A = h(a), B = h(b);
    return '#' + A.map((x, i) => Math.round(lerp(x, B[i], clamp(k))).toString(16).padStart(2, '0')).join(''); };

  // el perro verde del video de la jirafa (mismas formas), con color y extras
  function dog(ctx, x, y, s, t, o = {}) {
    if (s <= 0) return;
    const col = o.color || VERDE, leg = o.leg || VERDE2, bob = Math.sin(t * 5 + (o.ph || 0)) * 4;
    ctx.save(); ctx.translate(x, y + bob); ctx.scale(s * (o.flip ? -1 : 1), s);
    for (const lx of [-50, 40]) G.line(ctx, [[lx, 30], [lx, 80]], { lw: 12, color: leg, seed: 882 });
    G.line(ctx, [[-78, -8], [-104, -30 + Math.sin(t * 9) * 8]], { lw: 9, color: leg, seed: 879 });
    G.ellipse(ctx, 0, 0, 80, 46, { fill: col, lw: 5, seed: 880 });
    G.ellipse(ctx, 70, -40, 40, 34, { fill: col, lw: 5, seed: 881 });
    G.ellipse(ctx, 82, -46, 6, 6, { fill: '#111', lw: 0, seed: 883 });
    if (o.cap) { G.poly(ctx, [[25, -82], [75, -104], [125, -82], [75, -62]], { fill: '#1b1b1b', lw: 4, seed: 886 }); G.rrect(ctx, 52, -80, 46, 20, 4, { fill: '#1b1b1b', lw: 4, seed: 887 });
      G.line(ctx, [[75, -84], [118, -72], [120, -48]], { lw: 4, color: AMA, seed: 888 }); G.ellipse(ctx, 120, -44, 7, 7, { fill: AMA, lw: 2, seed: 889 }); }
    ctx.restore();
  }
  function farm(ctx, t, top = '#8FD3F5', bot = '#FBE7B0') {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 3; i++) { const cx = ((t * 18 + i * 380) % 1400) - 200; G.ellipse(ctx, cx, 560 + i * 70, 90, 32, { fill: '#fff', lw: 3, seed: 700 + i }); }
    G.rrect(ctx, -40, 1240, 1160, 700, 0, { fill: '#7FC66B', lw: 5, seed: 710 });
    G.line(ctx, [[-20, 1240], [1100, 1236]], { lw: 6, seed: 711 });
  }
  function lock(ctx, x, y, s, closed) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const up = closed ? 0 : -40;
    G.line(ctx, [[-60, -10 + up], [-60, -80 + up], [-30, -120 + up], [30, -120 + up], [60, -80 + up], [60, -10 + (closed ? 0 : -10)]], { lw: 22, color: '#7A7A86', seed: 720 });
    G.rrect(ctx, -110, -20, 220, 180, 26, { fill: AMA, lw: 7, seed: 721 });
    G.ellipse(ctx, 0, 50, 22, 22, { fill: '#2A2320', lw: 0, seed: 722 }); G.rrect(ctx, -9, 55, 18, 50, 6, { fill: '#2A2320', lw: 0, seed: 723 });
    ctx.restore();
  }

  C.film([
    function hook(ctx, t, a) {
      C.bg(ctx, '#1A0B33', '#4A1F7A');
      G.rays(ctx, CX, 960, { n: 20, r0: 260, r1: 1400, color: AMA, lw: 8, alpha: 0.16, spin: t * 0.4 });
      const [sx, sy] = shake(t, ev.forro, 24);
      ctx.save(); ctx.translate(sx, sy);
      lock(ctx, CX, 980, 1.6 * pop(t, a, 0.5), t > ev.lora - 0.1);
      ctx.restore();
      C.pill(ctx, t, ev.subs, 'SOLO PARA SUBS', CX, 640, AMA);
      if (t > ev.ratones - 0.1) { const p = pop(t, ev.ratones - 0.1, 0.4);
        for (let i = 0; i < 3; i++) { const x = 200 + i * 340, y = 1310; ctx.save(); ctx.translate(x, y); ctx.scale(p, p);
          G.ellipse(ctx, 0, 0, 50, 30, { fill: GRIS, lw: 4, seed: 730 + i }); G.ellipse(ctx, 42, -14, 18, 18, { fill: GRIS, lw: 4, seed: 733 + i });
          G.ellipse(ctx, 48, -18, 4, 4, { fill: '#111', lw: 0, seed: 736 + i }); G.line(ctx, [[-50, 4], [-90, -10 + Math.sin(t * 8 + i) * 8]], { lw: 4, seed: 739 + i }); ctx.restore(); }
        C.text(ctx, 'AFUERA, RATONES', CX, 1220, { size: 62 * p, color: '#fff', stroke: '#0b1030', strokeW: 10 }); }
      return ['Video exclusivo', 'solo para *subs*'];
    },
    function secreto(ctx, t, a) {
      farm(ctx, t);
      const p = pop(t, ev.verde - 0.15, 0.5);
      if (p > 0) { C.glow(ctx, CX, 1050, 380, '120,255,160', 0.45 * p); dog(ctx, CX - 60, 1080, 3.0 * p, t); }
      if (t < ev.verde) C.text(ctx, '?', CX, 1060, { size: 300 * pop(t, a, 0.4), color: AMA, stroke: '#0b1030', strokeW: 16 });
      if (t > ev.existe - 0.05) C.text(ctx, '¡EXISTE!', CX, 760, { size: 130 * pop(t, ev.existe, 0.35), color: VERDE, stroke: '#0b1030', strokeW: 16 });
      return ['El perro verde', 'existe *de verdad*'];
    },
    function camada(ctx, t, a) {
      farm(ctx, t);
      C.pill(ctx, t, ev.veinte, '2020', 300, 640, AMA);
      C.pill(ctx, t, ev.cerdena, 'Cerdeña, Italia', 720, 640, '#5FB8FF');
      dog(ctx, 300, 1060, 1.9 * pop(t, ev.blanca - 0.2, 0.5), t, { color: BLANCO, leg: GRIS });
      for (let i = 0; i < 5; i++) {
        const t0 = ev.cinco + i * 0.12, verde = i === 2;
        const show = verde ? ev.salio - 0.1 : t0;
        dog(ctx, 560 + i * 110, 1250 - (i % 2) * 30, 0.62 * pop(t, show, 0.4) * (verde ? 1 + 0.15 * out(t, ev.salio, 0.6) : 1), t,
          { color: verde ? VERDE : BLANCO, leg: verde ? VERDE2 : GRIS, ph: i });
      }
      if (t > ev.salio) C.glow(ctx, 780, 1220, 140, '120,255,160', 0.5);
      C.count(ctx, t, ev.cinco - 0.2, 5, 760, 880, { suf: ' CACHORROS', size: 90 });
      return ['Cinco cachorros', 'y uno salió *verde*'];
    },
    function pistacho(ctx, t, a) {
      C.bg(ctx, '#0E3B26', '#2E8A55');
      for (let i = 0; i < 9; i++) { const ang = t * 0.6 + i * 0.7, r = 360 + 40 * Math.sin(t * 2 + i);
        if (t > ev.suerte) { const p = pop(t, ev.suerte + i * 0.05, 0.4); C.text(ctx, '★', CX + Math.cos(ang) * r, 1000 + Math.sin(ang) * r * 0.8, { size: 70 * p, color: AMA, stroke: '#0b1030', strokeW: 6 }); } }
      dog(ctx, CX - 70, 1060, 2.6 * pop(t, a, 0.5), t);
      const pt = pop(t, ev.pistacho - 0.1, 0.4);
      if (pt > 0) { ctx.save(); ctx.translate(CX, 780); ctx.rotate(-0.06); ctx.scale(pt, pt); G.rrect(ctx, -250, -70, 500, 140, 30, { fill: '#fff', lw: 7, seed: 740 });
        C.text(ctx, 'PISTACHO', 0, 26, { size: 96, color: VERDE2, stroke: '#fff', strokeW: 2 }); ctx.restore(); }
      C.pill(ctx, t, ev.suerte, 'el verde trae suerte', CX, 1330, AMA);
      return ['Le pusieron', '*Pistacho*'];
    },
    function porque(ctx, t, a) {
      C.bg(ctx, '#3A0F24', '#8A2E55');
      const pb = pop(t, a, 0.5);
      C.glow(ctx, CX, 1000, 380, '255,140,170', 0.4);
      G.ellipse(ctx, CX, 1000, 330 * pb, 280 * pb, { fill: '#F7A9B8', lw: 7, seed: 750 });
      const k = clamp((t - ev.bili) / 1.2);
      dog(ctx, CX - 40, 1010, 1.7 * pb, t, { color: mix(BLANCO, VERDE, k), leg: mix(GRIS, VERDE2, k) });
      if (t > ev.bili) for (let i = 0; i < 10; i++) { const p = ((t - ev.bili) * 0.5 + i / 10) % 1, ang = i * 0.63;
        G.ellipse(ctx, CX + Math.cos(ang) * lerp(300, 120, p), 1000 + Math.sin(ang) * lerp(250, 100, p), 12, 12, { fill: VERDE, lw: 2, alpha: 1 - p, seed: 751 + i }); }
      C.pill(ctx, t, ev.bili, 'BILIVERDINA', CX, 650, VERDE);
      if (t > ev.moreton - 0.1) { const p = pop(t, ev.moreton - 0.1, 0.4); ctx.save(); ctx.translate(CX, 1380); ctx.scale(p, p);
        G.rrect(ctx, -300, -55, 600, 110, 55, { fill: '#E9B48A', lw: 6, seed: 760 }); G.ellipse(ctx, 40, 0, 70, 38, { fill: '#7FB069', lw: 3, seed: 761 }); G.ellipse(ctx, 50, 4, 40, 20, { fill: '#8E5FA8', lw: 0, alpha: 0.6, seed: 762 }); ctx.restore();
        C.text(ctx, '= MORETÓN', CX, 1290, { size: 64 * p, color: '#fff', stroke: '#0b1030', strokeW: 10 }); }
      return ['Lo tiñe un pigmento', 'de la *panza*'];
    },
    function seva(ctx, t, a) {
      farm(ctx, t, '#FFB37A', '#FFE7B5');
      const k = clamp((t - ev.crece) / Math.max(0.8, ev.sueldo - ev.crece));
      const s = lerp(1.2, 2.4, k);
      dog(ctx, CX - 60, 1150 - 40 * k, s * pop(t, a, 0.4), t, { color: mix(VERDE, BLANCO, k), leg: mix(VERDE2, GRIS, k) });
      C.pill(ctx, t, ev.borrando, 'chau verde', 760, 700, '#ffffff');
      if (t > ev.sueldo - 0.1) { const p = pop(t, ev.sueldo - 0.1, 0.4), f = clamp((t - ev.sueldo) / 1.2);
        ctx.save(); ctx.translate(250, 760); ctx.scale(p, p); G.rrect(ctx, -130, -70, 260, 140, 14, { fill: '#9BD38A', lw: 6, alpha: 1 - 0.85 * f, seed: 770 });
        C.text(ctx, '$', 0, 30, { size: 110, color: '#2a6a3a', alpha: 1 - 0.85 * f }); ctx.restore(); }
      return ['Con el tiempo', 'se le *va*'];
    },
    function cierre(ctx, t, a) {
      C.bg(ctx, '#1A0B33', '#4A1F7A');
      G.rays(ctx, CX, 1000, { n: 22, r0: 260, r1: 1400, color: VERDE, lw: 9, alpha: 0.2, spin: t * 0.4 });
      const [sx, sy] = shake(t, ev.club, 22);
      ctx.save(); ctx.translate(sx, sy);
      dog(ctx, CX - 60, 1060, 2.7 * pop(t, a, 0.5), t, { cap: true });
      ctx.restore();
      if (t > ev.club - 0.05) { const p = pop(t, ev.club, 0.35);
        C.text(ctx, 'CLUB DEL', CX, 680, { size: 90 * p, color: '#fff', stroke: '#0b1030', strokeW: 12 });
        C.text(ctx, 'PERRO VERDE', CX, 790, { size: 110 * p, color: VERDE, stroke: '#0b1030', strokeW: 14 }); }
      C.pill(ctx, t, ev.chat, 'pedí tu video en el chat de subs', CX, 1310, AMA);
      return ['Bienvenido al', '*club*'];
    },
  ]);
})();
