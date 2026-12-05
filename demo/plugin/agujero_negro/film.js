// Si caés en un agujero negro te estira como un fideo. Zona útil: y 560-1340 (etiquetas ≤ 1260, subtítulos 1390-1530).
(function () {
  const G = globalThis.G, C = globalThis.C;
  const { CX, clamp, lerp, pop, fade, out, cue } = C;
  const ev = {
    agujero: cue(0, 'agujero'), aplastado: cue(0, 'aplastado'), estira0: cue(0, 'estira'), fideo0: cue(0, 'fideo'),
    gravedad: cue(1, 'gravedad'), pies: cue(1, 'pies'), cabeza: cue(1, 'cabeza'), estira: cue(1, 'estira'), espa: cue(1, 'espaguetización'),
    chiquito: cue(2, 'chiquito'), tallarin: cue(2, 'tallarín'), super: cue(2, 'supermasivo'), borde: cue(2, 'borde'), adentro: cue(2, 'adentro'),
    amigo: cue(3, 'amigo'), lento: cue(3, 'lento'), rojo: cue(3, 'rojo'), borras: cue(3, 'borrás'), entrar: cue(3, 'entrar'),
    foto: cue(4, 'foto'), anio: cue(4, 'diecinueve'), millones: cue(4, 'millones'), soles: cue(4, 'soles'),
    ves: cue(5, 'ves'), fideo: cue(5, 'fideo'), flaco: cue(5, 'flaco'), espag: cue(5, 'espaguetizado'),
  };
  // agujero negro: disco naranja que gira + sombra negra + anillo de luz
  function hole(ctx, x, y, r, t, seed, tilt = 0.32) {
    r = Math.max(1, r);
    C.glow(ctx, x, y, r * 3.2, '255,140,40', 0.35);
    ctx.save(); ctx.translate(x, y);
    // mitad de atrás del disco
    for (let i = 0; i < 3; i++) { ctx.save(); ctx.scale(1, tilt); ctx.rotate(t * (0.8 + i * 0.3));
      ctx.strokeStyle = ['#FF8A2A', '#FFC24A', '#FF5A1A'][i]; ctx.lineWidth = r * (0.32 - i * 0.07); ctx.globalAlpha = 0.9;
      ctx.beginPath(); ctx.arc(0, 0, r * (1.7 + i * 0.35), Math.PI, 2 * Math.PI); ctx.stroke(); ctx.restore(); }
    // anillo de luz que rodea la sombra
    ctx.strokeStyle = '#FFD27A'; ctx.lineWidth = r * 0.12; ctx.globalAlpha = 0.9; ctx.beginPath(); ctx.arc(0, 0, r * 1.08, 0, 7); ctx.stroke();
    ctx.globalAlpha = 1; ctx.fillStyle = '#000'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
    // mitad de adelante del disco
    for (let i = 0; i < 3; i++) { ctx.save(); ctx.scale(1, tilt);
      ctx.strokeStyle = ['#FF8A2A', '#FFC24A', '#FF5A1A'][i]; ctx.lineWidth = r * (0.32 - i * 0.07); ctx.globalAlpha = 0.95;
      ctx.beginPath(); ctx.arc(0, 0, r * (1.7 + i * 0.35), 0, Math.PI); ctx.stroke(); ctx.restore(); }
    // chispas que giran en el disco
    for (let i = 0; i < 14; i++) { const a = t * (1.2 + (i % 3) * 0.4) + i * 0.45, rr = r * (1.6 + (i % 4) * 0.25);
      G.ellipse(ctx, Math.cos(a) * rr, Math.sin(a) * rr * tilt, 5, 5, { fill: '#fff', lw: 0, seed: seed + i, alpha: 0.8 }); }
    ctx.restore();
  }
  // astronauta estirado: k = cuánto se estira (1 = normal)
  function astro(ctx, x, y, s, t, k, rot = 0, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(1 / Math.sqrt(k), k);
    C.astronaut(ctx, 0, 0, s, t, o); ctx.restore();
  }
  // fideo amarillo que se ondula
  function fideo(ctx, x, y, len, t, seed, rot = 0, w = 16) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    const pts = []; for (let i = 0; i <= 16; i++) { const u = i / 16; pts.push([Math.sin(u * 9 + t * 4 + seed) * 22, -len / 2 + u * len]); }
    G.line(ctx, pts, { color: '#E8B83A', lw: w + 8, seed }); G.line(ctx, pts, { color: '#FFE07A', lw: w, seed: seed + 1 });
    ctx.restore();
  }
  function punch(ctx, t, hits, cx = CX, cy = 960) {
    let z = 0, sh = 0;
    for (const h of hits) { const d = t - h; if (d >= 0 && d < 0.6) { const e = Math.exp(-d * 9); z += 0.09 * e; sh += 14 * e; } }
    if (z <= 0.001) return;
    ctx.translate(cx + Math.sin(t * 61) * sh, cy + Math.cos(t * 53) * sh); ctx.scale(1 + z, 1 + z); ctx.translate(-cx, -cy);
  }
  const rays = (ctx, t, color, alpha = 0.12, cy = 960) => G.rays(ctx, CX, cy, { n: 18, r0: 200, r1: 1400, color, lw: 10, alpha, spin: t * 0.3 });
  const flecha = (ctx, x, y, len, k, color, seed, up = false) => { if (k <= 0) return; const d = up ? -1 : 1;
    G.line(ctx, [[x, y], [x, y + d * len * k]], { color, lw: 14, seed }); G.poly(ctx, [[x - 26, y + d * len * k], [x + 26, y + d * len * k], [x, y + d * (len * k + 36)]], { fill: color, lw: 4, seed: seed + 1 }); };
  C.film([
    function hook(ctx, t) {
      punch(ctx, t, [ev.agujero, ev.fideo0]);
      C.space(ctx, t, '#05030F', '#1A0A2A');
      const hk = pop(t, ev.agujero - 0.3, 0.6);
      hole(ctx, CX, 900, 150 * hk + 4 * Math.sin(t * 3), t, 10);
      // el astronauta cae en espiral y se estira en "fideo"
      const p = clamp((t - ev.agujero) / 3.2), a = t * 1.6, r = lerp(420, 210, p);
      const ax = CX + Math.cos(a) * r, ay = 900 + Math.sin(a) * r * 0.55;
      const st = 1 + 2.4 * out(t, ev.estira0 - 0.2, 0.8);
      astro(ctx, ax, ay, 0.55, t, st, Math.atan2(900 - ay, CX - ax) - Math.PI / 2);
      // aplastado tachado
      if (t > ev.aplastado - 0.1 && t < ev.estira0 + 0.4) { const k = pop(t, ev.aplastado - 0.1, 0.35);
        ctx.save(); ctx.translate(800, 640); ctx.rotate(0.12); ctx.scale(k, k);
        G.rrect(ctx, -170, -40, 340, 80, 16, { fill: '#F4F7FB', lw: 6, seed: 40 }); C.text(ctx, 'APLASTADO', 0, 18, { size: 44, color: '#0b1030', shadow: false });
        if (t > ev.estira0 - 0.2) G.line(ctx, [[-160, -30], [160, 30]], { color: '#D8303A', lw: 14, seed: 41 }); ctx.restore(); }
      const fk = pop(t, ev.fideo0 - 0.15, 0.4);
      if (fk > 0) fideo(ctx, 230, 1120, 380 * fk, t, 50, 0.3);
      C.pill(ctx, t, ev.fideo0, 'como un fideo', CX, 1250, '#FFD22E');
      return ['Escuchame, sorete:', 'te hace *fideo*'];
    },
    function dato1(ctx, t) {
      punch(ctx, t, [ev.pies, ev.estira, ev.espa]);
      C.space(ctx, t, '#05030F', '#20102A');
      hole(ctx, CX, 1260, 170, t, 60, 0.25);
      // astronauta de pie, con los pies hacia el agujero
      const st = 1 + 1.6 * out(t, ev.estira - 0.2, 1.0) + 0.06 * Math.sin(t * 4);
      astro(ctx, CX, 860 + 40 * Math.sin(t * 1.5), 0.85, t, st, 0, { helmet: false });
      // flechas: abajo fuerte, arriba débil
      flecha(ctx, 240, 1000, 220, out(t, ev.pies - 0.2, 0.5), '#ff5a3a', 70);
      flecha(ctx, 240, 700, 60, out(t, ev.cabeza - 0.2, 0.5), '#19B8B2', 72);
      C.pill(ctx, t, ev.pies, 'pies: muchísima', 820, 1060, '#ff5a3a');
      C.pill(ctx, t, ev.cabeza, 'cabeza: menos', 820, 650, '#19B8B2');
      // nombre científico que cae de arriba
      if (t > ev.espa - 0.1) { const k = out(t, ev.espa - 0.1, 0.4); ctx.save(); ctx.translate(CX, lerp(400, 740, k)); ctx.rotate(Math.sin(t * 3) * 0.04);
        G.rrect(ctx, -380, -50, 760, 100, 20, { fill: '#FFD22E', lw: 6, seed: 80 }); C.text(ctx, 'ESPAGUETIZACIÓN', 0, 20, { size: 58, color: '#0b1030', shadow: false }); ctx.restore(); }
      return ['La gravedad en los pies', 'te *estira*'];
    },
    function dato2(ctx, t) {
      punch(ctx, t, [ev.tallarin, ev.super, ev.adentro]);
      C.space(ctx, t, '#05030F', '#0A1A3A');
      const sk = out(t, ev.super - 0.2, 0.7);
      // primero uno chiquito con un astronauta hecho tallarín
      if (sk < 1) { ctx.save(); ctx.globalAlpha = 1 - sk;
        hole(ctx, lerp(CX, 260, sk), 960, 70 * pop(t, ev.chiquito - 0.3, 0.4), t, 90);
        const tk = out(t, ev.tallarin - 0.3, 0.6);
        if (tk < 0.5) astro(ctx, lerp(CX + 300, CX + 160, tk * 2), 820, 0.45, t, 1 + 3 * tk, -0.7);
        else fideo(ctx, CX + 120 - 60 * sk, 900, 300, t, 95, -0.7, 12);
        C.pill(ctx, t, ev.chiquito, 'chiquito: tallarín', CX, 700, '#ff5a3a');
        ctx.restore(); }
      // después uno supermasivo, gigante, y el astronauta cruza tranquilo
      if (sk > 0) { hole(ctx, CX, 1040, 270 * sk, t, 110, 0.28);
        const bk = clamp((t - ev.borde + 0.3) / 1.4), ak = out(t, ev.adentro - 0.2, 0.8);
        astro(ctx, CX + 20 * Math.sin(t * 2), lerp(640, 960, bk), 0.5, t, 1 + 2.5 * ak, 0.2 * Math.sin(t * 2), { helmet: false, face: (c) => G.line(c, [[-20, -98], [0, -92], [20, -98]], { lw: 4, seed: 120 }) });
        if (t > ev.borde && t < ev.adentro) C.text(ctx, '¿y?', CX + 170, 640, { size: 70, color: '#fff', stroke: '#0b1030', strokeW: 8 });
        C.pill(ctx, t, ev.super, 'supermasivo: ni lo sentís', CX, 1250, '#19B8B2'); }
      return ['Depende del tamaño', 'del *agujero*'];
    },
    function dato3(ctx, t) {
      punch(ctx, t, [ev.rojo, ev.borras]);
      C.space(ctx, t, '#05030F', '#1A0A2A');
      hole(ctx, 760, 900, 130, t, 130);
      // el amigo mira desde una nave
      const mk = out(t, ev.amigo - 0.3, 0.5);
      ctx.save(); ctx.translate(lerp(-200, 220, mk), 1160 + Math.sin(t * 2) * 10);
      G.ellipse(ctx, 0, 0, 160, 60, { fill: '#C9D6E8', lw: 6, seed: 140 }); G.ellipse(ctx, 0, -40, 70, 50, { fill: '#7AC8F0', lw: 5, seed: 141 }); ctx.restore();
      C.person(ctx, lerp(-200, 220, mk), 1150, 0.4, { pose: 'stand', eyes: t > ev.borras ? 'wide' : 'focus', mouth: t > ev.borras ? 'o' : 'flat' });
      // vos, cada vez más lento y más rojo, hasta borrarte
      const fall = clamp((t - ev.amigo) / 4);
      const slow = 1 - Math.pow(1 - fall, 3);
      const px = lerp(480, 650, slow), py = lerp(640, 850, slow);
      const red = fade(t, ev.rojo - 0.2, 0.8), gone = fade(t, ev.borras - 0.1, 0.8);
      ctx.save(); ctx.globalAlpha = 1 - 0.9 * gone;
      astro(ctx, px, py, 0.35, t * (1 - slow * 0.9), 1, 0.6);
      if (red > 0) { ctx.globalCompositeOperation = 'source-atop'; }
      ctx.restore();
      if (red > 0) C.glow(ctx, px, py, 120, '255,40,30', 0.6 * red * (1 - gone));
      // relojito que se frena
      ctx.save(); ctx.translate(880, 640); const ck = pop(t, ev.lento - 0.2, 0.4); ctx.scale(ck, ck);
      G.ellipse(ctx, 0, 0, 70, 70, { fill: '#F4F7FB', lw: 6, seed: 150 });
      const hand = t * lerp(4, 0.15, slow); G.line(ctx, [[0, 0], [Math.sin(hand) * 50, -Math.cos(hand) * 50]], { lw: 7, seed: 151 }); ctx.restore();
      C.pill(ctx, t, ev.lento, 'cada vez más lento', 300, 700, '#19B8B2');
      C.pill(ctx, t, ev.entrar, 'nunca te ve entrar', CX, 1260, '#ff5a3a');
      return ['Tu amigo te ve', 'cada vez más *rojo*'];
    },
    function dato4(ctx, t) {
      punch(ctx, t, [ev.foto, ev.millones, ev.soles]);
      C.space(ctx, t, '#05030F', '#20100A');
      // flash de cámara
      const fl = Math.max(0, 1 - (t - ev.foto) / 0.4); if (t > ev.foto && fl > 0) { ctx.fillStyle = `rgba(255,255,255,${0.6 * fl})`; ctx.fillRect(-300, -300, 1680, 2520); }
      // polaroid con la "dona" naranja de M87
      const pk = pop(t, ev.foto - 0.2, 0.45);
      ctx.save(); ctx.translate(CX, 800 + Math.sin(t * 1.6) * 10); ctx.rotate(-0.06 + Math.sin(t * 1.2) * 0.03); ctx.scale(0.82 * pk, 0.82 * pk);
      G.rrect(ctx, -230, -250, 460, 520, 14, { fill: '#F4F7FB', lw: 7, seed: 160 });
      G.rrect(ctx, -200, -220, 400, 400, 6, { fill: '#0A0404', lw: 4, seed: 161 });
      for (let i = 0; i < 6; i++) { ctx.strokeStyle = `rgba(255,${120 + i * 18},40,${0.18 + 0.05 * Math.sin(t * 3 + i)})`; ctx.lineWidth = 50 - i * 6; ctx.beginPath(); ctx.arc(0, -20, 105 + (i - 3) * 6, 0, 7); ctx.stroke(); }
      ctx.fillStyle = '#000'; ctx.beginPath(); ctx.arc(0, -20, 70, 0, 7); ctx.fill();
      C.text(ctx, 'M87 · 2019', 0, 235, { size: 36, color: '#0b1030', shadow: false });
      ctx.restore();
      C.pill(ctx, t, ev.anio, 'primera foto: 2019', CX, 1095, '#FFD22E');
      // la cuenta de soles
      if (t > ev.millones - 0.4) { C.count(ctx, t, ev.millones - 0.4, 6500, CX, 1300, { size: 110, dur: 1.0, suf: ' M' }); }
      for (let i = 0; i < 10; i++) { const k = pop(t, ev.soles + i * 0.07, 0.3); if (k > 0) G.star(ctx, 120 + i * 93, 1170 + Math.sin(t * 3 + i) * 14, 26 * k, { fill: '#FFD22E', rot: t + i }); }
      return ['Pesa 6.500 millones', 'de *soles*'];
    },
    function cierre(ctx, t) {
      punch(ctx, t, [ev.fideo, ev.espag]);
      C.space(ctx, t, '#05030F', '#1A0A2A');
      hole(ctx, 820, 760, 110, t, 180);
      // cartel de "no pasar"
      const sk = pop(t, ev.ves - 0.2, 0.4);
      ctx.save(); ctx.translate(820, 1060); ctx.rotate(Math.sin(t * 2.4) * 0.05); ctx.scale(sk, sk);
      G.line(ctx, [[0, 0], [0, 200]], { color: '#7A4A30', lw: 14, seed: 190 });
      G.rrect(ctx, -160, -70, 320, 140, 16, { fill: '#D8303A', lw: 6, seed: 191 }); C.text(ctx, 'NO ENTRES', 0, 18, { size: 50, color: '#fff', shadow: false }); ctx.restore();
      // pibe flaquito tipo fideo
      const fk = out(t, ev.flaco - 0.2, 0.6);
      ctx.save(); ctx.translate(300, 1250); ctx.scale(1 - 0.55 * fk, 1 + 0.25 * fk);
      C.person(ctx, 0, 0, 0.9, { pose: 'stand', eyes: t > ev.espag ? 'closed' : 'wide', mouth: t > ev.espag ? 'grin' : 'o', style: { shirt: '#FFD22E' } }); ctx.restore();
      if (t > ev.fideo - 0.1) for (let i = 0; i < 3; i++) fideo(ctx, 480 + i * 50, 700 + Math.sin(t * 2 + i) * 20, 160 * pop(t, ev.fideo - 0.1 + i * 0.1, 0.4), t, 200 + i * 3, 0.5, 10);
      C.pill(ctx, t, ev.espag, 'ya espaguetizado', 330, 700, '#FFD22E');
      return ['Si ves uno, no te metas', 'fideo con *patas*'];
    },
  ]);
})();
