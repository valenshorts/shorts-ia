# Cobrar las monedas con Mercado Pago

La tienda del sitio ya está armada para Checkout Pro. Falta solamente esto (unos 15 minutos):

1. **Credenciales.** Entrá a https://www.mercadopago.com.ar/developers/panel/app → *Crear aplicación*
   (tipo "Pagos online", producto "Checkout Pro"). En *Credenciales de producción* copiá el **Access Token**
   (empieza con `APP_USR-`). Para probar sin plata real, usá primero las *Credenciales de prueba*.
2. **Subir este servidor** a Vercel (gratis): https://vercel.com/new → importar el repo → *Root Directory* =
   `sitio_truco/servidor_pagos`. En *Environment Variables* cargar:
   - `MP_ACCESS_TOKEN` = el Access Token del paso 1 (nunca va en el código ni en el repo).
   - `SITIO_URL` = la dirección donde está el sitio (ej. `https://proyectotruco.ar`).
3. **Conectar la página:** en `sitio_truco/pagos.js` poner `servidor: 'https://<tu-proyecto>.vercel.app'`.
   Desde ese momento el botón "Comprar" lleva a Mercado Pago (tarjeta, dinero en cuenta, Rapipago/Pago Fácil).
4. **Webhook:** se configura solo (va en cada preferencia). En el panel de MP podés ver las notificaciones.

## Qué falta para que sea 100% seguro
- Hoy, al volver de Mercado Pago, la página acredita las monedas en el navegador. Sirve para probar,
  pero se puede trampear. Con **cuentas de usuario** (próximo paso) las acredita el webhook en el servidor,
  una sola vez por pago, y la página solo muestra el saldo.
- Los precios están en `catalogo.js`. Si los cambiás, cambialos también en `app.js` (lo que se muestra).
- Monedas que no se cambian por plata = no es apuesta. Si algún día los premios pasan a ser plata, consultar
  con un abogado (juego online está regulado por provincia).

## VIP mensual (suscripción)
- `api/suscripcion.js` crea una suscripción de Mercado Pago (`/preapproval`, $4.900 por mes, se cobra sola).
- Mercado Pago pide el email del que paga (`payer_email`): cuando el sitio tenga cuentas, mandarlo desde ahí
  (`PAGOS.suscribir(apodo, email)`). Sin cuentas, la suscripción no se puede crear.
- En el panel de Mercado Pago, en Webhooks, tildar además los eventos "Planes y suscripciones". El webhook
  recibe cada cobro mensual y ahí se acreditan las 100 monedas del mes.
- El usuario la cancela desde el sitio (botón "Cancelar suscripción") o desde su cuenta de Mercado Pago.
  Para que el botón del sitio la corte de verdad hace falta una llamada `PUT /preapproval/{id}` con `status: cancelled`.
