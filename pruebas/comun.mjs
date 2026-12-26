import pw from 'playwright'; import fs from 'fs';
export const CASO = JSON.parse(process.env.CASO), SAL = process.env.SALIDA, URL0 = process.env.URL0 || 'http://localhost:8080/';
fs.mkdirSync(SAL, { recursive: true });
export const inf = { caso: CASO, errores: [], avisos: {}, notas: [] };
export async function abrir(extra = {}) {
  const b = await pw[CASO.motor].launch(CASO.motor === 'chromium' ? { args: ['--autoplay-policy=no-user-gesture-required'] } : {});
  const c = await b.newContext({ viewport: { width: CASO.w, height: CASO.h }, deviceScaleFactor: CASO.dpr || 1, hasTouch: CASO.w < 700, isMobile: CASO.w < 700, locale: 'es-AR', timezoneId: 'America/Argentina/Buenos_Aires', ...extra });
  const p = await c.newPage();
  p.on('pageerror', e => inf.errores.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') inf.errores.push('console: ' + m.text().slice(0, 300)); });
  p.on('requestfailed', r => inf.errores.push('red: ' + r.url() + ' ' + r.failure()?.errorText));
  p.on('response', r => { if (r.status() >= 400) inf.errores.push(r.status() + ' ' + r.url()); });
  return { b, c, p };
}
let n = 0; const vistas = {};
export async function foto(p, nombre, max = 2, entera = false) {
  vistas[nombre] = (vistas[nombre] || 0) + 1; if (vistas[nombre] > max) return;
  await p.screenshot({ path: `${SAL}/${String(++n).padStart(3, '0')}_${nombre}.jpg`, type: 'jpeg', quality: 72, fullPage: entera });
}
export const aviso = (k, x) => { const a = inf.avisos[k] ||= { veces: 0, ej: [] }; a.veces++; if (a.ej.length < 4 && !a.ej.includes(x)) a.ej.push(x); };
// controles de diseño: fuera de pantalla, textos cortados, botones chicos o pisados
export async function controlar(p, donde) {
  const r = await p.evaluate(() => {
    const out = [], W = innerWidth, H = innerHeight, mesa = document.body.classList.contains('en-mesa');
    const vis = e => { const s = getComputedStyle(e), b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && +s.opacity > .05; };
    if (document.documentElement.scrollWidth > W + 1) out.push(['scroll horizontal', document.documentElement.scrollWidth + ' > ' + W]);
    const nom = e => (e.id ? '#' + e.id : '') + '.' + [...e.classList].join('.') + ' "' + (e.textContent || e.alt || '').trim().slice(0, 40) + '"';
    document.querySelectorAll('button, a, .carta, .pts, .estado, .elipsis, h1, h2, input').forEach(e => {
      if (!vis(e)) return; const b = e.getBoundingClientRect();
      if (b.left < -2 || b.right > W + 2) if (!e.closest('.tabs-scroll')) out.push(['sale por el costado', nom(e)]);
      if (mesa && e.closest('.mesa-pag') && (b.bottom > H + 2 || b.top < -2)) out.push(['sale por abajo o arriba', nom(e) + ' ' + Math.round(b.top) + '-' + Math.round(b.bottom) + '/' + H]);
      if (/BUTTON|^A$/.test(e.tagName) && b.height < 36 && !e.closest('.pie, p, .ia-fin-pie, .charla')) out.push(['boton bajito', nom(e) + ' ' + Math.round(b.width) + 'x' + Math.round(b.height)]);
      if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflow !== 'visible' && !/IMG|INPUT/.test(e.tagName)) out.push(['texto cortado', nom(e)]);
    });
    if (mesa) {
      const caja = e => e.getBoundingClientRect(), pisa = (a, b) => { const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); return x > 4 && y > 4 ? x * y / Math.min(a.width * a.height, b.width * b.height) : 0; };
      const mias = [...document.querySelectorAll('#manoMia .carta, #manoMia4 .carta')].filter(vis);
      [...document.querySelectorAll('#acc button, #acc4 button, #estado, #estado4, #jug0 .info, #jug0 .marca, .tm-chapa, .dicho')].filter(vis).forEach(e => mias.forEach(c => { const v = pisa(caja(e), caja(c)); if (v > .08) out.push(['pisa mis cartas', nom(e) + ' ' + Math.round(v * 100) + '%']); }));
      const cen = [...document.querySelectorAll('#centro .carta')].filter(vis);
      [...document.querySelectorAll('.globo span, .dicho, .tm-chapa, #jug1 .info, #jug0 .info')].filter(vis).forEach(e => cen.forEach(c => { const v = pisa(caja(e), caja(c)); if (v > .15) out.push(['pisa cartas de la mesa', nom(e) + ' ' + Math.round(v * 100) + '%']); }));
    }
    return out;
  });
  r.forEach(([k, x]) => aviso(k, donde + ': ' + x));
}
export const cerrar = async b => { fs.writeFileSync(SAL + '/informe.json', JSON.stringify(inf, null, 1)); console.log(JSON.stringify(inf, null, 1)); await b.close(); };
