// canal.js — estilo de El Porqué de Todo para los videos con el plugin animation-studio:
// letra Montserrat, kicker turquesa, titular blanco con palabra amarilla, etiquetas, subtítulos en caja azul,
// cámara que nunca queda quieta, golpe de luz en cada corte. Cada video solo escribe sus escenas en film.js:
//   C.film([escena0, escena1, ...])  con  escena(ctx, t, a, b, d) -> [kicker, 'titular con *palabra* amarilla', aparece]
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio;
  const { clamp, lerp, ease } = U;
  const W = G.W, H = G.H, CX = W / 2, sc = S.sc;
  const YEL = '#FFD22E', TEAL = '#19B8B2', NAVY = 'rgba(8,13,43,0.82)';
  const C = {
    W, H, CX, YEL, TEAL, clamp, lerp, ease, cue: S.cue, sc,
    pop: (t, a, d = 0.35) => ease.outBack(clamp((t - a) / d), 2.2),
    fade: (t, a, d = 0.3) => clamp((t - a) / d),
    out: (t, a, d = 0.4) => ease.outCubic(clamp((t - a) / d)),
    wob: (t, f = 1, a = 1, ph = 0) => Math.sin(t * f + ph) * a,
  };
  function font(ctx, size, w) { ctx.font = `${w} ${size}px M, sans-serif`; }
  C.font = font;
  C.bg = (ctx, top, bot) => {
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, top); g.addColorStop(1, bot);
    ctx.fillStyle = g; ctx.fillRect(-300, -300, W + 600, H + 600);
  };
  C.glow = (ctx, x, y, r, rgb = '255,210,110', a = 0.4) => {
    const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`);
    ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
  };
  // texto con la letra del canal (para números o carteles dibujados dentro de la escena)
  // margen de seguridad: nada de texto pegado al borde (la cámara hace zoom ~6% y TikTok tapa los costados)
  const SAFE = 80;
  C.SAFE = SAFE;
  // pasa una caja (centro x, ancho) a coordenadas de pantalla y la mete adentro del cuadro
  const fitX = (ctx, x, y, w) => {
    const m = C._base ? C._base.inverse().multiply(ctx.getTransform()) : ctx.getTransform();
    const k = Math.abs(m.a) || 1, sx = m.a * x + m.c * y + m.e, sw = w * k, maxW = W - 2 * SAFE;
    const shrink = sw > maxW ? maxW / sw : 1, half = sw * shrink / 2;
    const cx = clamp(sx, SAFE + half, W - SAFE - half);
    return { x: (cx - m.c * y - m.e) / m.a, shrink };
  };
  // ---------- acomodador automático (09/12, Valentín: "que nunca pase que se pisen los textos")
  // Cada texto/pill que se dibuja en el cuadro anota su caja (en pantalla). Si uno nuevo va a pisar a otro ya dibujado,
  // se corre solo arriba o abajo al primer lugar libre dentro de la zona útil (entre el titular y los subtítulos) y se
  // queda ahí (memoria por escena + texto, para que no salte de un cuadro a otro). Los adornos chicos (1 letra o
  // letra < 40 px: zetas, signos $) no se acomodan. Para excluir uno a propósito: o.libre = false.
  const GAP = 16, ZT = 520, ZB = 1370;
  C._boxes = []; C._mem = {}; C._scene = 0;
  C.lugar = (ctx, key, x, cy, w, h) => {
    const m = C._base ? C._base.inverse().multiply(ctx.getTransform()) : ctx.getTransform();
    const kx = Math.hypot(m.a, m.b) || 1, ky = Math.hypot(m.c, m.d) || 1;
    const sx = m.a * x + m.c * cy + m.e, sy = m.b * x + m.d * cy + m.f, sw = w * kx, sh = h * ky;
    const choca = (yy) => C._boxes.some((b) => Math.abs(b.x - sx) < (b.w + sw) / 2 + GAP && Math.abs(b.y - yy) < (b.h + sh) / 2 + GAP);
    const enZona = (yy) => (sy - sh / 2 < ZT || sy + sh / 2 > ZB) || (yy - sh / 2 >= ZT && yy + sh / 2 <= ZB);
    const k = C._scene + '|' + key;
    let d = C._mem[k] || 0;
    if (choca(sy + d)) {
      let ok = null; const paso = (sh + GAP) / 2;
      for (let n = 1; n <= 16 && ok === null; n++) for (const sg of [1, -1]) { const dd = sg * n * paso; if (!choca(sy + dd) && enZona(sy + dd)) { ok = dd; break; } }
      if (ok !== null) { d = ok; C._mem[k] = d; }
    }
    C._boxes.push({ x: sx, y: sy + d, w: sw, h: sh });
    return d / (m.d || 1);
  };
  C.text = (ctx, str, x, y, o = {}) => {
    ctx.save(); let size = o.size || 60; font(ctx, size, o.w || 900); ctx.fillStyle = o.color || '#fff';
    const align = o.align || 'center'; ctx.textAlign = align;
    ctx.textBaseline = o.base || 'alphabetic'; ctx.globalAlpha = o.alpha === undefined ? 1 : o.alpha;
    if (o.ls) ctx.letterSpacing = o.ls + 'px';
    // si no entra en el cuadro, achica la letra y la corre para adentro (en coordenadas de pantalla)
    const pad = o.stroke ? (o.strokeW || 10) : 0;
    let w = ctx.measureText(str).width + pad;
    const off = align === 'center' ? 0 : align === 'left' ? w / 2 : -w / 2;
    let f = fitX(ctx, x + off, y, w);
    if (f.shrink < 1) { size *= f.shrink; font(ctx, size, o.w || 900); w = ctx.measureText(str).width + pad; }
    x = f.x - (align === 'center' ? 0 : align === 'left' ? w / 2 : -w / 2);
    if (o.libre !== false && String(str).length > 1 && size >= 40) {
      const base = o.base || 'alphabetic', cy = base === 'middle' ? y : base === 'top' ? y + size * 0.5 : y - size * 0.32;
      y += C.lugar(ctx, 't|' + str, x + (align === 'center' ? 0 : align === 'left' ? w / 2 : -w / 2), cy, w, size * 1.05);
    }
    if (o.shadow !== false) { ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 4; }
    if (o.stroke) { ctx.lineWidth = o.strokeW || 10; ctx.strokeStyle = o.stroke; ctx.lineJoin = 'round'; ctx.strokeText(str, x, y); }
    ctx.fillText(str, x, y); ctx.restore();
  };
  // etiqueta tipo píldora (como las del motor propio)
  C.pill = (ctx, t, t0, text, x, y, border) => {
    const p = clamp((t - t0) / 0.3); if (p <= 0) return;
    ctx.save(); ctx.globalAlpha = p; font(ctx, 32, 800); ctx.letterSpacing = '2px';
    const s = text.toUpperCase(); let w = ctx.measureText(s).width + 44; const h = 54;
    const f = fitX(ctx, x, y, w); if (f.shrink < 1) { font(ctx, 32 * f.shrink, 800); w = ctx.measureText(s).width + 44 * f.shrink; }
    x = f.x;
    y += C.lugar(ctx, 'p|' + s, x, y, w, h);
    ctx.translate(x, y); ctx.scale(0.8 + 0.2 * ease.outBack(p, 2), 0.8 + 0.2 * ease.outBack(p, 2));
    ctx.fillStyle = 'rgba(8,13,43,0.85)'; ctx.strokeStyle = border || TEAL; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 27); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s, 0, 2); ctx.restore();
  };
  // número grande que cuenta (ej: 100.000)
  C.count = (ctx, t, t0, to, x, y, o = {}) => {
    const p = ease.outCubic(clamp((t - t0) / (o.dur || 0.9))); if (t < t0) return;
    const v = Math.round(to * p).toLocaleString('es-AR');
    C.text(ctx, (o.pre || '') + v + (o.suf || ''), x, y, { size: o.size || 120, color: o.color || YEL, stroke: '#0b1030', strokeW: 12 });
  };
  // ---------- piezas que se repiten entre videos
  C.person = (ctx, x, y, s, o = {}) => globalThis.Ch.person(ctx, Object.assign({ x, y, pose: 'stand', s }, o, { style: Object.assign({ hairStyle: 'short', outfit: 'tee', shirt: '#3E6FB0' }, o.style || {}) }));
  C.space = (ctx, t, top = '#05081f', bot = '#141a52') => {
    C.bg(ctx, top, bot);
    for (let i = 0; i < 90; i++) { const x = (i * 137.5) % W, y = (i * 263.7) % H, r = 1 + (i % 4) * 0.7;
      ctx.globalAlpha = 0.35 + 0.35 * Math.sin(t * 2 + i); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); }
    ctx.globalAlpha = 1;
  };
  C.earth = (ctx, x, y, r, t) => {
    C.glow(ctx, x, y, r * 1.35, '120,190,255', 0.35);
    G.ellipse(ctx, x, y, r, r, { fill: '#2F7BD8', lw: 6, seed: 900 });
    ctx.save(); ctx.beginPath(); ctx.arc(x, y, r - 3, 0, 7); ctx.clip();
    const o = ((t * 18) % (r * 4));
    for (let k = -1; k < 2; k++) { const bx = x - r * 2 + o + k * r * 4;
      G.poly(ctx, [[bx, y - r * .5], [bx + r * .6, y - r * .7], [bx + r * .9, y - r * .2], [bx + r * .5, y + r * .3], [bx + r * .1, y + r * .1]], { fill: '#4FB06A', lw: 4, seed: 901 });
      G.poly(ctx, [[bx + r * 1.4, y + r * .1], [bx + r * 2, y - r * .1], [bx + r * 2.2, y + r * .6], [bx + r * 1.6, y + r * .8]], { fill: '#4FB06A', lw: 4, seed: 902 }); }
    ctx.restore();
  };
  C.astronaut = (ctx, x, y, s, t, o = {}) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(o.rot || 0);
    G.limb(ctx, [[-45, -10], [-90, 40 + Math.sin(t * 2) * 10]], { color: '#EEF2F8', lw: 42, outline: '#3a4a68' });
    G.limb(ctx, [[45, -10], [90, 40 - Math.sin(t * 2) * 10]], { color: '#EEF2F8', lw: 42, outline: '#3a4a68' });
    G.limb(ctx, [[-28, 90], [-40, 190]], { color: '#EEF2F8', lw: 46, outline: '#3a4a68' });
    G.limb(ctx, [[28, 90], [40, 190]], { color: '#EEF2F8', lw: 46, outline: '#3a4a68' });
    G.rrect(ctx, -70, -60, 140, 170, 50, { fill: '#F4F7FB', lw: 6, seed: 910 });
    G.rrect(ctx, -40, 0, 80, 50, 12, { fill: '#19B8B2', lw: 4, seed: 911 });
    if (o.helmet !== false) { G.ellipse(ctx, 0, -120, 80, 80, { fill: '#F4F7FB', lw: 6, seed: 912 }); G.ellipse(ctx, 0, -118, 58, 50, { fill: '#1B2A55', lw: 5, seed: 913 });
      G.ellipse(ctx, -18, -132, 14, 9, { fill: 'rgba(255,255,255,0.6)', lw: 0, seed: 914 }); }
    else { G.ellipse(ctx, 0, -120, 62, 66, { fill: '#E9B48A', lw: 5, seed: 915 }); G.ellipse(ctx, 0, -168, 60, 26, { fill: '#3a2a20', lw: 4, seed: 916 });
      G.ellipse(ctx, -20, -125, 6, 8, { fill: '#222', lw: 0, seed: 917 }); G.ellipse(ctx, 20, -125, 6, 8, { fill: '#222', lw: 0, seed: 918 });
      if (o.face) o.face(ctx); }
    ctx.restore();
  };
  // curvas de GSAP (15/12): back.out y elastic.out, para los titulares que entran por letra o por palabra
  const backOut = (p, k = 1.70158) => { const q = p - 1; return 1 + (k + 1) * q * q * q + k * q * q; };
  const elasticOut = (p, per = 0.32) => (p <= 0 ? 0 : p >= 1 ? 1 : Math.pow(2, -10 * p) * Math.sin((p - per / 4) * 2 * Math.PI / per) + 1);
  // modo: null (como siempre) | 'letras' (cada letra cae con back.out y stagger, la amarilla rebota con elastic.out)
  //       | 'palabras' (cada palabra sube con back.out, 70 ms entre una y otra). Lo prende C.film(..., { titular: 'gsap' }).
  function head(ctx, t, kick, h1, a, modo) {
    const p = clamp((t - a) / 0.3), e = ease.outCubic(p), dy = modo ? 0 : (1 - e) * 24;
    if (p <= 0) return;
    ctx.save(); ctx.globalAlpha = p; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    font(ctx, 40, 800); ctx.fillStyle = TEAL; ctx.letterSpacing = '3px';
    { const K = kick.toUpperCase(); const n = modo ? Math.min(K.length, Math.floor((t - a) / 0.022) + 1) : K.length; ctx.fillText(K.slice(0, n), CX, 214 + dy); }
    ctx.letterSpacing = '0px'; ctx.globalAlpha = 1;
    let hs = 96; font(ctx, hs, 900);
    { const longest = Math.max(...h1.toUpperCase().replace(/\*/g, '').split(' ').map((w) => ctx.measureText(w).width)); if (longest > 900) { hs = 96 * 900 / longest; font(ctx, hs, 900); } }
    const words = h1.toUpperCase().split(' ').map((w) => ({ w: w.replace(/\*/g, '').replace(/#/g, '*'), y: /\*/.test(w) }));  // # = censura ("P#TA" se ve "P*TA")
    const lines = [[]]; let lw = 0; const sp = ctx.measureText(' ').width;
    for (const w of words) { const ww = ctx.measureText(w.w).width; if (lines[lines.length - 1].length && lw + sp + ww > 900) { lines.push([]); lw = 0; } lines[lines.length - 1].push({ ...w, ww }); lw += (lw ? sp : 0) + ww; }
    let n = 0, wi = 0;  // contador de letras y de palabras (para el stagger)
    lines.forEach((ln, li) => {
      const tw = ln.reduce((s, w) => s + w.ww, 0) + sp * (ln.length - 1); let x = CX - tw / 2; const y = 308 + li * 94 + dy;
      ctx.textAlign = 'left'; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 6;
      for (const w of ln) {
        ctx.fillStyle = w.y ? YEL : '#FFFFFF';
        if (!modo) ctx.fillText(w.w, x, y);
        else if (modo === 'palabras') {
          const q = clamp((t - a - wi * 0.07) / 0.42); if (q > 0) {
            const k = w.y ? elasticOut(q) : backOut(q, 2.2);
            ctx.save(); ctx.globalAlpha = clamp(q * 3); ctx.translate(x + w.ww / 2, y - hs * 0.35 + (1 - k) * 60); ctx.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k);
            ctx.textAlign = 'center'; ctx.fillText(w.w, 0, hs * 0.35); ctx.restore(); }
        } else {  // letras
          let cx = x;
          for (const ch of w.w) {
            const cw = ctx.measureText(ch).width, q = clamp((t - a - n * 0.028) / (w.y ? 0.6 : 0.38));
            if (q > 0) {
              const k = w.y ? elasticOut(q) : backOut(q, 2.6), r = (1 - k) * (n % 2 ? 0.5 : -0.5);
              ctx.save(); ctx.globalAlpha = clamp(q * 4); ctx.translate(cx + cw / 2, y - hs * 0.35 - (1 - k) * 140); ctx.rotate(r); ctx.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k);
              ctx.textAlign = 'center'; ctx.fillText(ch, 0, hs * 0.35); ctx.restore();
            }
            cx += cw; n++;
          }
        }
        x += w.ww + sp; wi++; n++;
      }
    });
    ctx.restore();
  }
  function captions(ctx, t) {
    const c = S.subtitles.find((x) => t >= x.t && t < x.end); if (!c) return;
    const p = ease.outCubic(clamp((t - c.t) / 0.14));
    ctx.save(); font(ctx, 58, 800); const sp = ctx.measureText(' ').width;
    const ws = c.words.map((w, i) => { const x = w.w.toUpperCase().replace(/[,;:]$/, '').replace(/\.$/, ''); return { x, t: w.t, k: c.k[i], ww: ctx.measureText(x).width }; });
    const lines = [[]]; let lw = 0;
    for (const w of ws) { if (lines[lines.length - 1].length && lw + sp + w.ww > 872) { lines.push([]); lw = 0; } lines[lines.length - 1].push(w); lw += (lw ? sp : 0) + w.ww; }
    const widths = lines.map((ln) => ln.reduce((s, w) => s + w.ww, 0) + sp * (ln.length - 1));
    const bw = Math.max(...widths) + 68, lh = 65, bh = lines.length * lh + 42, top = 1390 + (1 - p) * 14;
    ctx.globalAlpha = p; ctx.fillStyle = NAVY; ctx.beginPath(); ctx.roundRect(CX - bw / 2, top, bw, bh, 26); ctx.fill();
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    lines.forEach((ln, li) => { let x = CX - widths[li] / 2; const y = top + 70 + li * lh;
      for (const w of ln) { ctx.globalAlpha = p * (t >= w.t - 0.04 ? 1 : 0.42); ctx.fillStyle = w.k ? YEL : '#FFFFFF'; ctx.fillText(w.x, x, y); x += w.ww + sp; } });
    ctx.restore();
  }
  C.film = (scenes, opts = {}) => {
    Studio.film({
      draw(ctx, t) {
        C._base = ctx.getTransform();
        let i = 0; for (let k = 0; k < sc.length; k++) if (t >= sc[k].a) i = k;
        C._boxes = []; C._scene = i;
        const s = sc[i], d = clamp((t - s.a) / (s.b - s.a));
        // loop (C.film([...], { loop: true })): la cámara es periódica y la última escena vuelve al zoom 1,
        // así el último cuadro es igual al primero y el video empalma solo.
        const T = sc[sc.length - 1].b, LP = !!opts.loop;
        const z = 1 + (opts.zoom ?? 0.06) * (LP && i === sc.length - 1 ? Math.sin(Math.PI * d) : ease.inOutQuad(d));
        const w1 = LP ? 2 * Math.PI * Math.max(1, Math.round(T * 1.1 / (2 * Math.PI))) / T : 1.1;
        const w2 = LP ? 2 * Math.PI * Math.max(1, Math.round(T * 0.8 / (2 * Math.PI))) / T : 0.8;
        ctx.save();
        ctx.translate(CX + Math.sin(t * w1) * 9, H * 0.5 + (LP ? Math.sin(t * w2) : Math.cos(t * w2)) * 7); ctx.scale(z, z); ctx.translate(-CX, -H * 0.5);
        const hd = scenes[i](ctx, t, s.a, s.b, d) || null;
        ctx.restore();
        const fl = i > 0 ? 0.7 * Math.exp(-(t - s.a) * 10) : 0;
        if (fl > 0.01) { ctx.fillStyle = `rgba(255,248,230,${fl})`; ctx.fillRect(0, 0, W, H); }
        if (hd) { // franja oscura arriba para que el titular se lea sobre cualquier fondo
          const g = ctx.createLinearGradient(0, 0, 0, 560); g.addColorStop(0, 'rgba(8,13,43,0.88)'); g.addColorStop(0.7, 'rgba(8,13,43,0.5)'); g.addColorStop(1, 'rgba(8,13,43,0)');
          ctx.fillStyle = g; ctx.fillRect(0, 0, W, 560);
          head(ctx, t, hd[0], hd[1], hd[2] === undefined ? s.a + 0.05 : hd[2], opts.titular === 'gsap' ? (i === 0 ? 'letras' : 'palabras') : null);
        }
        captions(ctx, t);
        G.decor(() => { ctx.save(); font(ctx, 28, 700); ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.textAlign = 'center'; ctx.letterSpacing = '3.4px'; ctx.fillText('BOLUDATOS', CX, 124); ctx.restore(); });
      },
      post: { paper: 0.35, vignette: 0.4, grain: 0.05 },
      fadeOut: 0,
      async init() { await Studio.loadFont('M', 'assets/Montserrat.ttf', '100 900'); },
    });
  };

  // Caja con texto que SIEMPRE lo contiene: mide el texto y agranda la caja; si no entra en pantalla, achica la letra.
  // Usar SIEMPRE estas dos para globos de diálogo y carteles (nunca una caja de ancho fijo hecha a mano).
  function cajaTexto(ctx, txt, size, padX, maxW) {
    ctx.save(); font(ctx, size, 900); let tw = ctx.measureText(txt).width; ctx.restore();
    if (tw + 2 * padX > maxW) { size *= (maxW - 2 * padX) / tw; tw = maxW - 2 * padX; }
    return { size, w: tw + 2 * padX };
  }
  // globo de diálogo con colita. o: { col, size, min, cola: -1|1 (lado de la colita), alpha }
  C.globo = (ctx, t, t0, txt, x, y, o = {}) => {
    if (t < t0) return; const k = C.pop(t, t0, 0.35);
    const { size, w } = cajaTexto(ctx, txt, o.size || 48, 44, W - 2 * SAFE);
    const bw = Math.max(o.min || 0, w), h = size * 1.9 + 20, col = o.col || '#fff', cola = o.cola || -1;
    x = clamp(x, SAFE + bw / 2, W - SAFE - bw / 2);
    y += C.lugar(ctx, 'g|' + txt, x, y, bw * k, (h + 46) * k);
    ctx.save(); ctx.translate(x, y + Math.sin(t * 3) * 6); ctx.scale(k, k);
    G.rrect(ctx, -bw / 2, -h / 2, bw, h, Math.min(40, h / 2), { fill: col, lw: 6, seed: 470 });
    G.poly(ctx, [[cola * 30, h / 2 - 4], [cola * 60, h / 2 + 46], [cola * -10, h / 2 - 4]], { fill: col, lw: 6, seed: 471 });
    C.text(ctx, txt, 0, size * 0.36, { size, color: o.color || '#0b1030', shadow: false, libre: false }); ctx.restore();
  };
  // cartel inclinado que aparece de golpe. o: { col, size, min }
  C.cartel = (ctx, t, t0, txt, x, y, o = {}) => {
    if (t < t0) return; const k = C.pop(t, t0, 0.35);
    const { size, w } = cajaTexto(ctx, txt, o.size || 56, 40, W - 2 * SAFE - 40);
    const bw = Math.max(o.min || 0, w), h = size * 1.7 + 30;
    x = clamp(x, SAFE + bw / 2 + 20, W - SAFE - bw / 2 - 20);
    y += C.lugar(ctx, 'c|' + txt, x, y, bw * k, h * k);
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.06 + Math.sin(t * 4) * 0.03); ctx.scale(k, k);
    G.rrect(ctx, -bw / 2, -h / 2, bw, h, 20, { fill: o.col || '#D8303A', lw: 7, seed: 890 });
    C.text(ctx, txt, 0, size * 0.36, { size, color: o.color || '#fff', shadow: false, libre: false }); ctx.restore();
  };
  globalThis.C = C;
})();
