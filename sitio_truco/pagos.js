// Pagos con Mercado Pago (Checkout Pro).
// Mientras PAGOS.servidor esté vacío, la tienda funciona en modo simulado (no cobra nada).
// Para cobrar de verdad: subir servidor_pagos/ (ver servidor_pagos/LEEME.md) y poner acá su dirección,
// por ejemplo 'https://proyecto-truco-pagos.vercel.app'. El precio lo pone SIEMPRE el servidor, nunca la página.
const PAGOS = {
  servidor: '',

  activo() { return !!this.servidor; },

  // Crea la preferencia en el servidor y manda al usuario a pagar a Mercado Pago.
  async pagar(itemId, jugador) {
    const r = await fetch(this.servidor.replace(/\/$/, '') + '/api/crear-preferencia', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ item: itemId, jugador, volver: location.origin + location.pathname }),
    });
    if (!r.ok) throw new Error('No se pudo iniciar el pago (' + r.status + ')');
    const { init_point } = await r.json();
    location.href = init_point;
  },

  // VIP mensual: suscripción de Mercado Pago (preapproval). Se cobra sola cada mes y el usuario la cancela cuando quiere.
  async suscribir(jugador, email) {
    const r = await fetch(this.servidor.replace(/\/$/, '') + '/api/suscripcion', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jugador, email }),
    });
    if (!r.ok) throw new Error('No se pudo iniciar la suscripción (' + r.status + ')');
    const { init_point } = await r.json();
    location.href = init_point;
  },

  // Al volver de Mercado Pago la dirección trae ?mp=ok&item=…&payment_id=…&status=approved
  // (en el prototipo la página acredita sola; con cuentas de usuario lo hace el webhook del servidor).
  vuelta() {
    const q = new URLSearchParams(location.search);
    if (!q.get('mp')) return null;
    const res = { item: q.get('item'), estado: q.get('status') || q.get('collection_status') || (q.get('preapproval_id') ? 'authorized' : null), pago: q.get('payment_id') || q.get('collection_id') || q.get('preapproval_id') };
    history.replaceState(null, '', location.pathname + (location.hash || '#/tienda'));
    return res;
  },
};
