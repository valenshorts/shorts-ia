// Partido guardado al recargar, desafío del día entero y ayuda.
import { CASO, inf, abrir, foto, controlar, cerrar } from './comun.mjs';
const { b, p } = await abrir(), U = 'http://localhost:8080/';
const est = () => p.evaluate(() => P && { pts: P.pts, c: P.cartas.map(x => x.map(y => y.id)), mesa: P.mesa.map(x => x.map(y => y.id)), n: P.nMano, mt: P.manoTerminada, fin: !!P.fin, hist: ctx.hist, op: P.opciones(0) });
async function jugar(corta, seg = 300) { // toca los botones hasta que corta() diga basta
  const t0 = Date.now();
  while (Date.now() - t0 < seg * 1000) {
    const s = await p.evaluate(() => P ? { fin: !!P.fin, n: P.nMano, mt: P.manoTerminada, op: P.opciones(0), d: P.opciones(0).length ? Truco.bot({ ...P, semilla: null, __proto__: P.__proto__ }, 0, 1, {}) : null } : null);
    if (!s || corta(s)) return s;
    if (s.mt) { await p.waitForTimeout(650); await p.click('#centro', { force: true, position: { x: 5, y: 5 } }).catch(() => {}); }
    else if (s.op.length && s.op.join() !== 'buenas') { await p.waitForTimeout(350);
      try { if (s.d.tipo === 'jugar') await p.locator('#manoMia .carta').nth(s.d.arg).click({ timeout: 4000 }); else await p.locator(`#acc [data-o="${s.d.tipo}"]`).click({ timeout: 4000 }); } catch (e) { inf.errores.push('no toca ' + s.d.tipo + ' ' + e.message.slice(0, 900)); } }
    await p.waitForTimeout(200);
  }
  inf.errores.push('se pasó de tiempo');
}
await p.goto(U, { waitUntil: 'load' }); await p.click('#iaYa'); await p.waitForSelector('#manoMia .carta');
await jugar(s => s.n >= 3 && !s.mt && s.op.includes('jugar'));
await p.click('#mesaAyuda'); await p.waitForTimeout(600); await foto(p, 'ayuda', 1); await controlar(p, 'ayuda'); inf.notas.push({ ayuda: await p.evaluate(() => document.querySelector('.ay-txt').innerText) }); await p.click('.ay [data-cerrar]');
const a = await est(); await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(900); const d = await est();
if (JSON.stringify(a) !== JSON.stringify(d)) inf.errores.push('al recargar cambió el partido: ' + JSON.stringify([a, d])); await foto(p, 'recargado', 1);
await p.click('.mesa-top a.icono'); await p.waitForTimeout(500); await foto(p, 'portada_seguir', 1); await controlar(p, 'portada seguir');
await p.click('#seguir .btn'); await p.waitForTimeout(900); const e = await est(); if (JSON.stringify(a.pts) !== JSON.stringify(e.pts) || JSON.stringify(a.c) !== JSON.stringify(e.c)) inf.errores.push('al seguir cambió: ' + JSON.stringify([a, e]));
await jugar(s => s.n > a.n); // y se puede seguir jugando
// recargar justo cuando termina una mano: no se pierden ni se repiten puntos
await jugar(s => s.mt || s.fin); const m1 = await est(); await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(2500); const m2 = await est(); if (m1 && m2 && (m1.pts.join() !== m2.pts.join() || m2.n !== m1.n + 1)) inf.errores.push('al recargar en el fin de mano: ' + JSON.stringify([m1, m2]));
// desafío del día
await p.goto(U + '#/diario'); await p.waitForTimeout(500); await foto(p, 'diario_antes', 1, true); await controlar(p, 'diario');
await p.click('.diario-pag .btn.amarillo'); await p.waitForSelector('#manoMia .carta'); await p.waitForTimeout(400); await foto(p, 'diario_mesa', 1); await controlar(p, 'diario mesa');
const c1 = await p.evaluate(() => P.inicial[0].map(x => x.id).join());
await jugar(s => s.n >= 2 && !s.mt); await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(700); const k = await est(); if (!k || k.n < 2) inf.errores.push('el desafío no siguió al recargar');
await jugar(s => s.fin); await p.waitForTimeout(3500); await foto(p, 'diario_fin', 1, true); await controlar(p, 'diario fin');
const h = await p.evaluate(() => ({ d: E.diario, txt: document.querySelector('.diario-pag')?.innerText, hash: location.hash, t: IA.textoDiario(E.diario) })); inf.notas.push(h); if (!h.d || h.d.hist.length !== 5 || h.d.hist[4].join() !== h.d.pts.join()) inf.errores.push('el desafío quedó mal anotado');
await p.goto(U + '#/mesa/diario'); await p.waitForTimeout(500); if (await p.evaluate(() => !!P)) inf.errores.push('dejó jugar el desafío dos veces');
await p.goto(U + '#/'); await p.waitForTimeout(500); await foto(p, 'portada_fin', 1, true); inf.notas.push({ c1 });
await cerrar(b);
