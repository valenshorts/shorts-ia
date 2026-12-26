// La primera mano guiada, con respuestas equivocadas y buenas, recargando en el medio.
import { inf, abrir, foto, controlar, cerrar } from './comun.mjs';
const { b, p } = await abrir(), U = 'http://localhost:8080/', S = '#lecSig', c = x => `[data-c="${x}"]`, o = x => `[data-op="${x}"]`;
await p.goto(U, { waitUntil: 'load' }); await p.waitForTimeout(400); await p.click('.ia-nota a'); await p.waitForTimeout(400);
const g = [[S], [S], [c('6c'), c('1b'), S], [o(0), o(2), S], ['#lecCanto', S], [c('1b'), c('3c'), S], [c('6c'), S], ['#lecCanto', S], [c('1b'), S], [o(0), o(1), S]];
for (let i = 0; i < g.length; i++) {
  if (i === 5) { await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(500); if (await p.evaluate(() => E.leccionPaso) !== 5) inf.errores.push('no guardó el paso'); }
  await foto(p, 'paso_' + (i + 1), 1); await controlar(p, 'paso ' + (i + 1));
  for (const s of g[i]) { const v = await p.evaluate(q => { const e = document.querySelector(q); if (!e) return 'falta'; const r = e.getBoundingClientRect(), t = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return t && (t === e || e.contains(t)) ? '' : 'tapado o afuera'; }, s); if (v) inf.errores.push(`paso ${i + 1} ${s} ${v}`); await p.locator(s).click({ timeout: 6000, force: s.includes('data-c') }).catch(e => inf.errores.push(`paso ${i + 1} ${s} ${e.message.slice(0, 200)}`)); await p.waitForTimeout(450); if (s !== S) { await foto(p, `paso_${i + 1}_${s.replace(/\W+/g, '')}`, 1); await controlar(p, 'resp ' + (i + 1)); } }
}
await foto(p, 'fin', 1, true); await controlar(p, 'fin');
await p.goto(U + '#/aprender'); await p.waitForTimeout(400); await foto(p, 'aprender', 1); await controlar(p, 'aprender');
await p.goto(U + '#/leccion'); await p.waitForTimeout(400); await p.click('#lecJugar'); await p.waitForSelector('#manoMia .carta', { timeout: 6000 }).catch(() => inf.errores.push('no arrancó el partido'));
await p.waitForTimeout(500); inf.notas.push(await p.evaluate(() => [location.hash, ctx?.rivalKey])); await cerrar(b);
