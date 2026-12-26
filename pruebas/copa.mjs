// La copa entera tocando la pantalla. Los partidos arrancan avanzados (CASO.pts) para que la prueba no dure una hora.
import { CASO, inf, abrir, foto, controlar, cerrar } from './comun.mjs';
import fs from 'fs';
const { b, p } = await abrir(), U = 'http://localhost:8080/';
async function jugar(corta, seg = 300) {
  const t0 = Date.now();
  while (Date.now() - t0 < seg * 1000) {
    const s = await p.evaluate(() => P ? { fin: !!P.fin, n: P.nMano, mt: P.manoTerminada, op: P.opciones(0), d: P.opciones(0).length ? Truco.bot(P, 0, 1, {}) : null } : null);
    if (!s || corta(s)) return s;
    if (s.mt) { await p.waitForTimeout(600); await p.click('#centro', { force: true, position: { x: 5, y: 5 } }).catch(() => {}); }
    else if (s.op.length && s.op.join() !== 'buenas') { await p.waitForTimeout(350);
      try { if (s.d.tipo === 'jugar') await p.locator('#manoMia .carta').nth(s.d.arg).click({ timeout: 6000 }); else await p.locator(`#acc [data-o="${s.d.tipo}"]`).click({ timeout: 6000 }); } catch (e) { inf.errores.push('no toca ' + s.d.tipo + ' ' + e.message.slice(0, 300)); } }
    await p.waitForTimeout(200);
  }
  inf.errores.push('se pasó de tiempo');
}
const texto = () => p.evaluate(() => document.querySelector('.copa-pag')?.innerText.replace(/\s+/g, ' '));
await p.goto(U, { waitUntil: 'load' }); await p.waitForTimeout(500); await foto(p, 'portada', 1, true); await controlar(p, 'portada');
await p.click('.tile.copa'); await p.waitForTimeout(400); await foto(p, 'copa_antes', 1, true); await controlar(p, 'antes');
await p.click('#copaSorteo'); await p.waitForTimeout(500); await foto(p, 'cuadro', 1, true); await controlar(p, 'cuadro'); inf.notas.push(await texto());
for (let r = 0; r < 3; r++) {
  await p.waitForSelector('.copa-pag a.btn.amarillo', { timeout: 20000 }); await foto(p, 'antes_ronda_' + r, 1, true); await controlar(p, 'ronda ' + r);
  await p.click('.copa-pag a.btn.amarillo'); await p.waitForSelector('#manoMia .carta'); await p.waitForTimeout(400); await foto(p, 'mesa_ronda_' + r, 1); await controlar(p, 'mesa ' + r);
  await p.evaluate(x => { P.pts = x; $('#p0').textContent = x[0]; $('#p1').textContent = x[1]; IA.guardarPartido(); }, (CASO.pts || [])[r] || [13, 2]);
  if (r === 0) { // cerrar la página en el medio
    await jugar(s => s.fin || (s.n >= 2 && !s.mt && s.op.includes('jugar'))); const a = await p.evaluate(() => P && !P.fin ? JSON.stringify([P.pts, P.nMano]) : null);
    if (a) { await p.goto('about:blank'); await p.goto(U + '#/copa', { waitUntil: 'load' }); await p.waitForTimeout(600); await foto(p, 'seguir', 1, true); inf.notas.push('al volver: ' + await texto());
      await p.click('.copa-pag a.btn.amarillo'); await p.waitForTimeout(700); const c = await p.evaluate(() => JSON.stringify([P.pts, P.nMano])); if (c !== a) inf.errores.push('no siguió igual ' + a + ' ' + c); }
  }
  await jugar(s => s.fin); await p.waitForSelector('.copa-pag', { timeout: 9000 }).catch(() => inf.errores.push('no volvió al cuadro'));
  await p.waitForTimeout(250); await foto(p, 'jugandose', 1, true); await p.waitForTimeout(3600); await foto(p, 'tras_ronda_' + r, 1, true); await controlar(p, 'tras ' + r); inf.notas.push(await texto());
  if (await p.evaluate(() => !IA.miCruce(E.copaIA))) break;
}
await p.evaluate(() => { window.__abre = []; window.open = u => { __abre.push(u); return null; }; });
await p.click('[data-comp="wa"]'); inf.notas.push(await p.evaluate(() => decodeURIComponent(__abre[0] || 'NADA')));
const im = await p.evaluate(async () => { const x = await IA.dibujar({ tit: 'Gané la copa', rival: 'memoriosa', pts: [15, 9], copa: true }); return x instanceof Blob ? await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(x); }) : x.toDataURL ? x.toDataURL() : String(x); });
if (/^data:/.test(im)) fs.writeFileSync(process.env.SALIDA + '/compartir.png', Buffer.from(im.split(',')[1], 'base64')); else inf.notas.push('imagen: ' + im);
await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(500); await foto(p, 'final_recargada', 1, true);
await p.click('#copaOtra'); await p.waitForTimeout(300); await p.click('#copaSorteo'); await p.waitForTimeout(300); await p.click('#copaCero'); await p.waitForTimeout(400); await foto(p, 'otra', 1); await p.click('.modal [data-cerrar]');
await p.goto(U + '#/'); await p.waitForTimeout(500); await foto(p, 'portada_con_copa', 1, true); await controlar(p, 'portada fin');
await cerrar(b);
