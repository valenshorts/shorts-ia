// Mercado Pago avisa acá cada pago. Se consulta el pago a la API (nunca se confía en lo que llega)
// y, si está aprobado, se acreditan las monedas al jugador de external_reference.
// Hoy solo lo deja en el log: acreditar de verdad necesita la base de cuentas (próximo paso del sitio).
module.exports = async (req, res) => {
  const id = (req.body && req.body.data && req.body.data.id) || req.query['data.id'] || req.query.id;
  const tipo = (req.body && req.body.type) || req.query.type || req.query.topic;
  if (!id || (tipo && tipo !== 'payment')) return res.status(200).end();
  const r = await fetch(`https://api.mercadopago.com/v1/payments/${id}`, { headers: { Authorization: `Bearer ${process.env.MP_ACCESS_TOKEN}` } });
  const p = await r.json();
  if (p.status === 'approved') {
    const [jugador, item] = String(p.external_reference || '').split('|');
    console.log('PAGO APROBADO', { pago: id, jugador, item, monto: p.transaction_amount });
    // TODO con cuentas: acreditar(jugador, item) una sola vez por id de pago.
  }
  res.status(200).end();
};
