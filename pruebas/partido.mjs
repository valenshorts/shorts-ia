// Juega un partido entero tocando los botones y las cartas de verdad, y controla el tanteador contra una cuenta aparte.
import { CASO, inf, abrir, foto, aviso, controlar, cerrar } from './comun.mjs';
const { b, p } = await abrir();
await p.goto('http://localhost:8080/', { waitUntil: 'load' }); await p.waitForTimeout(700);
if (CASO.meta === 30) await p.click('#pts [data-v="30"]'); if (CASO.flor) await p.click('#flor [data-v="si"]');
await p.click(`[data-rival="${CASO.rival}"]`);
await p.waitForSelector('#manoMia .carta');
await p.evaluate(() => { window.__ev = []; window.__chi = []; const _c = IA.chicana; IA.chicana = (...a) => { const n = document.querySelectorAll('.chicana').length; _c(...a); const d = document.querySelector('.chicana'); if (d && !n) __chi.push(a[0] + ': ' + d.textContent); }; P.on(e => __ev.push(JSON.parse(JSON.stringify(e)))); });
await p.waitForTimeout(500); await foto(p, 'arranca', 1);
const t0 = Date.now(); let ult = '', quieto = Date.now(), jug = 0;
while (Date.now() - t0 < (CASO.seg || 780) * 1000) {
  const s = await p.evaluate(() => { if (!P) return { fin: true }; const q = P.quienActua(), op = P.opciones(0);
    return { fin: !!P.fin, mt: P.manoTerminada, op, q, k: P.log.length + '|' + P.pts, est: $('#estado')?.textContent, pts: [$('#p0')?.textContent, $('#p1')?.textContent], ptsP: P.pts.map(String), env: !!P.env.pend, truco: P.truco.pend?.nivel, tanto: !!document.querySelector('.tanto-mesa'), d: op.length ? Truco.bot(P, 0, 1, { bluff: 1.3, envido: 2 }) : null, bot: [...document.querySelectorAll('#acc [data-o]')].map(x => x.dataset.o) }; });
  if (s.fin) break;
  if (s.k !== ult) { ult = s.k; quieto = Date.now(); } else if (Date.now() - quieto > 20000) { inf.errores.push('trabado 20 s: ' + JSON.stringify(s)); await foto(p, 'trabado', 3); break; }
  if (s.mt && jug % 2) { await p.waitForTimeout(600); await p.click('#centro', { force: true, position: { x: 5, y: 5 } }).catch(() => {}); }
  if (await p.evaluate(() => !!document.querySelector('.chicana'))) { await foto(p, 'chicana', 3); await controlar(p, 'chicana'); }
  if (s.tanto) { await p.waitForTimeout(700); await foto(p, 'tanto', 3); await controlar(p, 'tanto'); }
  if (s.op.length && !(s.op.length === 1 && s.op[0] === 'buenas')) {
    await p.waitForTimeout(550);
    const nom = s.env ? 'me cantan envido' : s.truco ? 'me cantan truco ' + s.truco : s.op.includes('tanto') ? 'digo tantos' : s.op.includes('mejores') ? 'mejores' : s.op.includes('flor') ? 'flor' : 'juego';
    await foto(p, nom.replace(/ /g, '_'), nom === 'juego' ? 5 : 2); await controlar(p, nom);
    const falta = s.op.filter(o => !['jugar', 'buenas'].includes(o) && !s.bot.includes(o)); if (falta.length) aviso('opcion sin boton', falta.join() + ' en ' + nom);
    if (s.pts.join() !== s.ptsP.join()) aviso('tanteador distinto', s.pts + ' vs ' + s.ptsP);
    const d = s.d; try {
      if (d.tipo === 'jugar') await p.locator('#manoMia .carta').nth(d.arg).click({ timeout: 4000 }); else await p.locator(`#acc [data-o="${d.tipo}"]`).click({ timeout: 4000 });
      jug++; if (jug % 6 === 1) { await p.waitForTimeout(260); await foto(p, 'despues_' + d.tipo, 2); }
    } catch (e) { inf.errores.push('no pude tocar ' + d.tipo + ': ' + e.message.split('\n')[0]); await foto(p, 'no_toca', 3); }
  }
  await p.waitForTimeout(180);
}
await p.waitForSelector('.fin-ia', { timeout: 9000 }).catch(() => inf.errores.push('no salió el cartel final'));
await p.waitForTimeout(1500); await foto(p, 'final', 1); await controlar(p, 'final');
const ev = await p.evaluate(() => __ev);
inf.notas.push({ jugadas: jug, seg: Math.round((Date.now() - t0) / 1000), manos: ev.filter(e => e.tipo === 'mano').length + 1, chicanas: await p.evaluate(() => window.__chi), final: await p.evaluate(() => document.querySelector('.modal')?.innerText), ia: await p.evaluate(() => E.ia), guardado: await p.evaluate(() => localStorage.getItem('truco_partida')) });
// compartir, revancha y volver
await p.evaluate(() => { window.__abre = []; window.open = u => { __abre.push(u); return null; }; });
await p.click('.fin-ia [data-comp="wa"]'); await p.click('.fin-ia [data-comp="copiar"]'); await p.waitForTimeout(300);
inf.notas.push({ wa: await p.evaluate(() => decodeURIComponent(__abre[0] || '')), toast: await p.evaluate(() => document.querySelector('.toast')?.textContent) });
await p.click('#otra'); await p.waitForTimeout(1500);
const rev = await p.evaluate(() => P && { pts: P.pts, cartas: document.querySelectorAll('#manoMia .carta').length, hist: ctx.hist.length }); if (!rev || rev.pts.join() !== '0,0' || rev.cartas !== 3 || rev.hist) inf.errores.push('revancha mal: ' + JSON.stringify(rev));
await p.click('.mesa-top a.icono'); await p.waitForTimeout(700); await foto(p, 'portada_despues', 1, true); await controlar(p, 'portada_despues');
await cerrar(b);
