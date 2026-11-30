# Para Sonia — tareas de diciembre (30/11/2026)

Detalle técnico de la página 2 de «Quién hace qué» (`docs/entregables/2026-11-30-quien-hace-que.html`).
Lo que hace Profit está en la página 3.

## Regla de versiones

El código de la cabecera común (Tracking Code, fuente en `tienda/codigo-global-tienda.js`),
la ficha (`tienda/producto.html`) y el carrito (`web/carrito.html`) se han pisado tres veces
(12/11, 26/11, 27/11). Quien vaya a tocarlos avisa antes por el grupo y, después, pasa el
código publicado para que el repo quede igual que la web.

## 1. Pagos

- 26–27/11: muchos intentos fallidos; Bizum desactivado en Stripe tras la incidencia de Openbank/Bizum.
- ¿Se puede reactivar Bizum? Cuando vuelva, avisar: Profit pone `BIZUM_ACTIVO = true` en el código global.
- PayPal falla de forma recurrente: revisar la conexión en GHL → Pagos.

## 2. Purchase a Meta (API de Conversiones)

Guía completa: `docs/capi-purchase-ghl.md`. Estado: la acción «Meta Conversion API» está en SP01
con la conexión «Administrador de anuncios».

- Pasar a conexión **Integración** (token del píxel pegado directamente en GHL, nunca por chat).
- Conjunto de datos: píxel de MÛRA `1799475611078369`. Evento `Purchase`, moneda EUR.
- Filtro antes de la acción: continuar solo si el contacto **no** tiene la etiqueta `prueba`.
- Probar con el código de prueba de Events Manager y vaciarlo después. Lo comprobamos juntos.

## 3. Origen del pedido

El origen se guarda en campos de contacto «Origen web · …» (fuente, medio, campaña, anuncio, fbclid)
y en `attributionSource` del contacto. ¿Se pueden copiar al pedido o a la oportunidad del
pipeline al pagar (p. ej. en SP01)? Con eso el informe semanal sale sin cruces a mano.

## 4. `/enviar-newsletter`

Es pública: Clarity registró 7 sesiones entre el 16 y el 30/11. Protegerla con contraseña o
sacarla del sitio publicado.

## 5. Código que necesitamos

- El Worker actual `mura-productos` (el que sirve la web desde el 26/11). El repo tiene la versión
  anterior (`tienda/worker-productos.js`).
- El código de la portada (home).

## 6. Envío gratis y cupones (informativo)

Probado en modo test el 25/11: GHL calcula el umbral de 99 € **después** del descuento, y los
cupones no se acumulan (el segundo sustituye al primero). Se lo contamos a Sara para la próxima oferta.

## Lo que no pedimos a Sonia

Clarity sin grabar `/devolucion`: hoy `CLARITY_EXCLUIR` tiene `/devoluciones`, pero la página es
`/devolucion`. Lo corrige Profit en el código global.
