import { CASO, inf, abrir, foto, controlar, cerrar } from './comun.mjs';
const { b, p } = await abrir();
const t0 = Date.now(); let bytes = 0, n = 0; p.on('response', async r => { n++; try { bytes += (await r.body()).length; } catch {} });
await p.goto('http://localhost:8080/', { waitUntil: 'load' }); inf.notas.push('carga ' + (Date.now() - t0) + ' ms'); await p.waitForTimeout(1200);
inf.notas.push(`portada: ${n} pedidos, ${Math.round(bytes / 1024)} KB`);
for (const r of CASO.rutas || ['', 'aprender', 'aprender/cartas', 'aprender/envido', 'aprender/senas', 'aprender/anotador', 'aprender/preguntas', 'avisame', 'practica']) {
  await p.goto('http://localhost:8080/#/' + r); await p.waitForTimeout(700); await foto(p, 'ruta_' + (r || 'portada').replace('/', '_'), 1, true); await controlar(p, r || 'portada');
}
await p.goto('http://localhost:8080/#/'); await p.waitForTimeout(300); await p.click('#cfgBtn'); await p.waitForTimeout(400); await foto(p, 'config', 1); await controlar(p, 'config');
await cerrar(b);
