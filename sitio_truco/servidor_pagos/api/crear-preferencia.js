// POST /api/crear-preferencia  {item, jugador, volver}  →  {init_point}
// Crea una preferencia de Checkout Pro. Variables de entorno: MP_ACCESS_TOKEN (de tu app de Mercado Pago)
// y SITIO_URL (la dirección del sitio, para no aceptar otras como vuelta).
const CATALOGO = require('../catalogo');

module.exports = async (req, res) => {
  res.setHeader('Access-Control-Allow-Origin', process.env.SITIO_URL || '*');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'POST') return res.status(405).json({ error: 'usar POST' });

  const { item, jugador = 'anonimo' } = req.body || {};
  const it = CATALOGO[item];
  if (!it) return res.status(400).json({ error: 'item desconocido' });
  const sitio = (process.env.SITIO_URL || '').replace(/\/$/, '');
  const vuelta = estado => `${sitio}/?mp=${estado}&item=${encodeURIComponent(item)}`;

  const r = await fetch('https://api.mercadopago.com/checkout/preferences', {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.MP_ACCESS_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      items: [{ id: item, title: it.titulo, quantity: 1, currency_id: 'ARS', unit_price: it.precio }],
      external_reference: `${String(jugador).slice(0, 40)}|${item}|${Date.now()}`,
      back_urls: { success: vuelta('ok'), pending: vuelta('pendiente'), failure: vuelta('error') },
      auto_return: 'approved',
      notification_url: `https://${req.headers.host}/api/webhook`,
      statement_descriptor: 'PROYECTO TRUCO',
    }),
  });
  const d = await r.json();
  if (!r.ok) return res.status(502).json({ error: 'mercadopago', detalle: d });
  res.json({ init_point: d.init_point, id: d.id });
};
