import { CASO, inf, abrir, foto, controlar, cerrar } from './comun.mjs';
const { b, p } = await abrir(); await p.goto('http://localhost:8080/', { waitUntil: 'load' });
await p.click(`[data-eq="${CASO.eq}"]`); await p.waitForSelector('#manoMia4 .carta'); await p.waitForTimeout(1500); await foto(p, 'arranca', 1);
const t0 = Date.now(); let ult = '', quieto = Date.now(), jug = 0;
while (Date.now() - t0 < 600000) {
  const s = await p.evaluate(() => { if (!M4) return { fin: true }; const P = M4.P, op = P.opciones(0); return { fin: !!P.fin, pica: !!P.pica, mt: P.manoTerminada, op, k: JSON.stringify([P.pts, P.mesa.map(m => m.length), P.quienActua(), P.env.pend, P.truco, P.env.canto && P.env.canto.i]), d: op.length ? Truco4.bot(P, 0, { pers: { bluff: 1.2 } }) : null, bot: [...document.querySelectorAll('#acc4 [data-o]')].map(x => x.dataset.o) }; });
  if (s.fin) break;
  if (s.k !== ult) { ult = s.k; quieto = Date.now(); } else if (Date.now() - quieto > 20000) { inf.errores.push('trabado: ' + s.k); await foto(p, 'trabado', 2); break; }
  if (s.op.length && s.op.join() !== 'buenas') {
    await p.waitForTimeout(350); const nom = s.op.includes('quiero') ? 'me_cantan' : s.pica ? 'pica' : 'juego'; await foto(p, nom, 3); await controlar(p, nom);
    try { if (s.d.tipo === 'jugar') await p.locator('#manoMia4 .carta').nth(s.d.arg).click({ timeout: 4000 }); else await p.locator(`#acc4 [data-o="${s.d.tipo}"]`).click({ timeout: 4000 }); jug++; } catch (e) { inf.errores.push('no toca ' + s.d.tipo + ' ' + e.message.split('\n')[0]); await foto(p, 'no_toca', 2); }
  }
  await p.waitForTimeout(180);
}
await p.waitForSelector('.fin-ia', { timeout: 9000 }).catch(() => inf.errores.push('sin cartel final')); await p.waitForTimeout(1200); await foto(p, 'final', 1); await controlar(p, 'final');
inf.notas.push({ jug, seg: Math.round((Date.now() - t0) / 1000), final: await p.evaluate(() => document.querySelector('.modal')?.innerText) });
await p.click('#otra4'); await p.waitForTimeout(1200); if (!await p.evaluate(() => M4 && M4.P.pts.join() === '0,0')) inf.errores.push('otra partida no arranca');
await cerrar(b);
