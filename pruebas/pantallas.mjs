import { CASO, inf, abrir, foto, controlar, cerrar } from './comun.mjs';
import fs from 'fs';
const { b, p } = await abrir(), U = 'http://localhost:8080/';
const t0 = Date.now(); let bytes = 0, n = 0; p.on('response', async r => { n++; try { bytes += (await r.body()).length; } catch {} });
await p.goto(U, { waitUntil: 'load' }); inf.notas.push('carga ' + (Date.now() - t0) + ' ms'); await p.waitForTimeout(1200);
await foto(p, 'primera_vista', 1); inf.notas.push(`portada: ${n} pedidos, ${Math.round(bytes / 1024)} KB`);
// que carguen las fotos perezosas antes de la captura entera
await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 90)); } scrollTo(0, 0); });
for (const r of ['', 'diario', 'manos', 'aprender', 'aprender/cartas', 'aprender/envido', 'aprender/senas', 'aprender/anotador', 'aprender/preguntas', 'avisame', 'tienda']) {
  await p.goto(U + '#/' + r); await p.waitForTimeout(500); await foto(p, 'ruta_' + (r || 'portada').replace('/', '_'), 1, true); await controlar(p, r || 'portada');
}
await p.goto(U + '#/'); await p.waitForTimeout(300); await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true)); await foto(p, 'portada_abierta', 1, true);
await p.click('#cfgBtn'); await p.waitForTimeout(400); await foto(p, 'config', 1); await controlar(p, 'config'); await p.click('.modal [data-cerrar]');
// las trece manos de los videos
await p.goto(U + '#/manos'); await p.waitForTimeout(400); const tot = await p.evaluate(() => MANOS_VIDEO.length);
for (let i = 0; i < tot; i++) {
  await controlar(p, 'mano ' + i); await foto(p, 'mano', 3, true); await p.locator('[data-op]').nth(i % 3).click(); await p.waitForTimeout(350); await controlar(p, 'mano resp ' + i); await foto(p, 'mano_resp', tot, true);
  await p.click('.mv-bot .amarillo'); await p.waitForTimeout(300);
}
await foto(p, 'manos_resumen', 1, true); await controlar(p, 'manos resumen'); inf.notas.push(await p.evaluate(() => document.querySelector('.diario-pag')?.innerText.slice(0, 200) || 'SIN RESUMEN'));
const ds = await p.evaluate(async () => { const L = [{ tit: 'Le gané a la IA', rival: 'chamuyero', pts: [15, 9] }, { tit: 'Desafío del día #7', rival: 'calladita', pts: [9, 4], cuad: [[2, 0], [2, 2], [5, 2], [5, 4], [9, 4]] }, { tit: '¿Vos qué hacías?', rival: 'nuevo', pts: [8, 13], sep: 'de', sub: 'veces pensé igual que la IA' }]; const o = []; for (const x of L) { const bl = await IA.dibujar(x); o.push(await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(bl); })); } return o; });
ds.forEach((d, i) => fs.writeFileSync(`${process.env.SALIDA}/compartir_${i}.png`, Buffer.from(d.split(',')[1], 'base64')));
await cerrar(b);
