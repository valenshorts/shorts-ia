// POST /api/suscripcion  {jugador, email}  →  {init_point}
// VIP mensual con Mercado Pago Suscripciones (preapproval sin plan): $4.900 por mes, se cobra sola y el usuario
// la cancela desde su cuenta de Mercado Pago o desde el sitio. Variables: MP_ACCESS_TOKEN y SITIO_URL.
// El webhook (api/webhook.js) recibe los avisos de tipo "subscription_preapproval" y "subscription_authorized_payment":
// con eso, cuando haya cuentas de usuario, se acreditan las 100 monedas de cada mes.
const CATALOGO = require('../catalogo');

module.exports = async (req, res) => {
  res.setHeader('Access-Control-Allow-Origin', process.env.SITIO_URL || '*');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'POST') return res.status(405).json({ error: 'usar POST' });

  const { jugador = 'anonimo', email } = req.body || {};
  const vip = CATALOGO.vip;
  const sitio = (process.env.SITIO_URL || '').replace(/\/$/, '');
  const cuerpo = {
    reason: 'Proyecto Truco · VIP mensual',
    external_reference: `${String(jugador).slice(0, 40)}|vip|${Date.now()}`,
    auto_recurring: { frequency: 1, frequency_type: 'months', transaction_amount: vip.precio, currency_id: 'ARS' },
    back_url: `${sitio}/?mp=ok&item=vip`,
    status: 'pending',
  };
  if (email) cuerpo.payer_email = email; // Mercado Pago lo pide; si no viene, lo completa el usuario al pagar
  const r = await fetch('https://api.mercadopago.com/preapproval', {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.MP_ACCESS_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(cuerpo),
  });
  const d = await r.json();
  if (!r.ok) return res.status(502).json({ error: 'mercadopago', detalle: d });
  res.json({ init_point: d.init_point, id: d.id });
};
