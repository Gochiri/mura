# Código de la tienda

Qué se pega y dónde. **En este orden**, siempre.

| Archivo | Va en |
|---|---|
| `tracking-code-head.html` | Sitio "Mura" → Settings → **Tracking Code → Head** |
| `tracking-code-body.html` | Sitio "Mura" → Settings → **Tracking Code → Body** |
| `css-paginas-tienda.css` | **Custom CSS** de `/checkout` (las otras de tienda no se usan, ver abajo) |
| `carrito.html` | página `carrito` → elemento de código `custom-code-DN8OVgnA5P` |
| `gracias-compra.html` | página **`/gracias`** |
| `producto.html` | página `producto` → elemento `custom-code-oM1HT_mKKm` |
| `suscripcion-confirmada.html` | página `/suscripcion-confirmada` |
| `newsletter-home.html` | sección al final de `/home` |
| `experiencia.html` | página `/experiencia` (nueva) |

### Los dos que necesitan una URL antes de pegarse

`experiencia.html` es el que sigue pendiente de URL. El del newsletter ya
está puesto (22/8): `https://n8n.letsbebanana.com/webhook/alta-newsletter`,
la de producción del flujo de Sonia. El JSON importable declara ese mismo
path, para que no diverjan. Hay que importar antes su workflow en n8n
(`n8n-newsletter-workflow.json` y `n8n-experiencia-workflow.json`),
activarlo y copiar la URL de **producción** — la `/webhook/…`. La de
pruebas, `/webhook-test/…`, solo escucha con el editor de n8n abierto:
en producción no llega nunca. Ese fue el bug del 06b.

## El Worker de productos: Error 1101 y versión 2 (21/10)

El 21/10 la web se quedó sin productos en todas las páginas: el Worker
`mura-productos` devolvía **Error 1101, «Worker threw exception»**. Causa: `/products`
hacía una llamada a GHL por producto para los precios, y el plan gratuito corta en
50 subpeticiones por petición. Con 36 piezas eran 37; con 47, 48; al añadir alguna
más, se pasó del límite y Cloudflare lo convierte en una excepción.

`tienda/worker-productos.js` v2:
- el catálogo sale de **2 llamadas** (listado + inventario con todo el stock); los
  precios se guardan 24 h en **una sola entrada** de la caché de borde y se piden
  solo los que falten, con presupuesto de 38 por petición. Ojo: las operaciones de
  la Cache API también cuentan como subpeticiones (el primer despliegue de la v2,
  con una entrada por producto, volvió a pasarse del límite);
- `try/catch` global: cualquier fallo devuelve JSON con `error` y queda en Logs,
  nunca un 1101;
- mismo formato de salida: `producto.html` y la rejilla no cambian.

**Desplegar:** Cloudflare → Workers → `mura-productos` → Edit code → pegar el
archivo entero → Deploy. Las variables (`GHL_TOKEN`, `GHL_LOCATION`,
`ALLOWED_ORIGIN`) se quedan. Después abrir `/products` en el navegador: tiene que
salir JSON con `piezas` y, al final, `_subpeticiones` (en caliente, 5) y
`_sinPrecio` (0). La primera carga tras desplegar puede dejar unas piezas sin
precio (`_sinPrecio` > 0); recargando a los 60 s se completan. Si sale `error: ghl_products` con `status: 401`, el token del
Worker ya no vale: generar un PIT nuevo en GHL y ponerlo en `GHL_TOKEN`.

Prueba local sin red: `node tienda/worker-test.mjs`.

**Límite que sigue existiendo:** `/collections` hace 1 llamada por colección.
Con más de ~45 colecciones habría que paginar igual.

## Banner de cookies (16/10)

*Pegado en GHL y comprobado en producción por German el 16/10.*

Va **dentro del mismo global** (sección 10 de `codigo-global-tienda.js`), así
que no hay nada nuevo que pegar: basta regenerar y volver a pegar los dos
`tracking-code-*.html` y el `css-paginas-tienda.css` en `/checkout`.

- Sale en todas las páginas, abajo, sin bloquear. «Rechazar todas» y «Aceptar
  todas» son idénticos; «Configurar» abre análisis y publicidad, apagados de
  entrada. Caduca a los 12 meses.
- Añade solo «Configurar cookies» junto a «Política de cookies» en cada pie.
- **No instala Clarity ni el píxel.** Solo guarda la decisión. Quien los cargue
  tiene que preguntar antes con `window.muraConsent.permite('analitica')` o
  `.permite('marketing')`, o suscribirse con `.alCambiar(fn)`.
- Probado el 16/10 en Chromium: 22 comprobaciones (primera visita, rechazo,
  selección, reapertura desde el pie, borrado de `_fbp` al retirar el permiso,
  caducidad, móvil de 390 px, sin errores de JS).
- **Sin probar en producción:** el aviso a Clarity (`consentv2`) y a Meta
  (`fbq('consent')`) está escrito pero no hay nada cargado que lo reciba;
  comprobarlo al instalar cada uno.
- **Antes de dar el banner por bueno:** publicar `/politica-cookies` tras la
  auditoría real (ver `legal/README.md`). El texto del banner promete lo que
  esa política tiene que confirmar.

## Clarity (16/10)

Sección 11 del global. **ID `yyrkyipd10` puesto el 16/10** (proyecto creado por German); falta pegarlo en GHL.

**Cuenta del proyecto en Clarity:** la de **GHL Team Latam** (confirmado por German el 10/11). Se entra en
clarity.microsoft.com con esa cuenta; el proyecto es el de `stylebymura.com`. Pendiente: añadir a Sara como
miembro (Settings → Team) para que los datos no dependan de una sola cuenta.

Para cambiar de proyecto: editar `var CLARITY_ID` en `tienda/codigo-global-tienda.js`,
ejecutar `./build.sh` y volver a pegar `tracking-code-head.html` y
`tracking-code-body.html` en GHL. Vacío = no hace nada.

Se carga **solo si la clienta acepta Análisis** en el banner: antes no hay
descarga ni cookies de Clarity. No se carga en `/checkout`, `/gracias`,
`/thank-you` ni `/devoluciones` (datos personales en pantalla); quitar una de
esas rutas exige revisar antes el enmascarado en el panel de Clarity.

Probado en Chromium con un ID de prueba y la petición interceptada (14
comprobaciones): sin decidir, rechazo y «solo Publicidad» no cargan; «Aceptar
todas» y «solo Análisis» sí; la decisión guardada carga al recargar; las rutas
excluidas no cargan; sin ID nunca carga. **En producción (16/10, German, móvil):** tras aceptar se descarga `scripts.clarity.ms/…/clarity.js` desde stylebymura.com con un 200. Antes de aceptar no hay ninguna petición ni cookies `_clck`/`_clsk` (confirmado por German el 16/10). **Falta confirmar** que la sesión llega al panel. **Sin probar del todo contra clarity.ms real**:
al instalarlo, comprobar que llegan sesiones y que las cookies `_clck` y `_clsk`
solo aparecen tras aceptar.

## Píxel de Meta, paso 1 de 2 (16/10)

Sección 12 del global + dos llamadas en `producto.html`. **Pixel ID
`1799475611078369`.** Solo carga si la clienta acepta **Publicidad** en el banner.

**Qué hay que volver a pegar en GHL** (los tres cambian):
1. `tracking-code-head.html` → Tracking Code → Head
2. `tracking-code-body.html` → Tracking Code → Body
3. `producto.html` → página `producto` → elemento `custom-code-oM1HT_mKKm`
   (el archivo del repo estaba **desfasado** respecto a lo publicado; el 16/10 se
   rehízo a partir del código que había en GHL, con buscador, colores, «Completa tu
   look» y caché del catálogo, más las dos llamadas a Meta)

Qué hace:
- `PageView` en todas las páginas, tras aceptar.
- `ViewContent` al cargar la ficha (valor = precio más bajo de las tallas).
- `AddToCart` al pulsar «Añadir» (valor = precio de la talla elegida).
- La ficha llama a `window.muraMeta.track(nombre, datos)`; sin permiso no se envía
  ni se guarda nada. Única excepción: si la clienta acepta estando en la ficha,
  se envía el `ViewContent` de esa visita (en memoria, no en el navegador).
- Cada evento lleva `eventID`, también en `muraMeta.ultimo[nombre]`, para que el
  paso 2 (API de Conversiones) lo repita y Meta cuente uno solo.
- `autoConfig` desactivado: sin eventos automáticos de Meta (clics, microdatos).
- `content_ids` = id del producto en GHL. **Si algún día se contrata el catálogo
  de Meta, esos ids tienen que coincidir con los del catálogo.**
- `InitiateCheckout` y `Purchase` **no están**: pasan por el checkout nativo.
  GHL puede mandar eventos de la API de Conversiones por su cuenta; antes de
  añadir nada hay que ver qué manda, para no contar dos veces.

Probado en Chromium con `fbevents.js` simulado (23 comprobaciones, con la ficha real: colores, look y título siguen funcionando): sin decidir y
tras rechazar no se descarga nada; «solo Análisis» no activa Meta; con permiso
llegan PageView, ViewContent y AddToCart con valor, moneda e id; el AddToCart
hecho antes de aceptar no se envía; retirar el permiso corta los eventos y avisa
a Meta; funciona tanto si la página corre antes como después del global.
**Comprobado en producción el 16/10 (German, pestaña Network, sin bloqueador):**
`PageView` desde la portada, `ViewContent` desde una ficha (99 €, EUR, `content_ids`,
`eid` propio) y `AddToCart` (99 €, `contents` con cantidad 1, `eid` propio), todos al
píxel `1799475611078369`, sin ningún parámetro `ud[...]` (sin datos personales) y con
`_fbp` solo tras aceptar. Con un bloqueador de rastreo (Edge «Prevención de
seguimiento» o extensiones) `fbevents.js` sale con `ERR_BLOCKED_BY_CLIENT` y no se
envía nada: es lo esperado y justifica el paso 2 (servidor).
**Vistos en Events Manager → Probar eventos el 16/10:** `PageView`, `Ver contenido` y `Agregar al carrito`, Procesados, origen Navegador. Pendiente de aclarar: `PageView` sale marcado «Evento personalizado» y hay un triángulo de aviso en la cabecera. Para repetir la prueba desde → Probar eventos →
«Probar eventos del navegador» con la URL de la web, aceptando Publicidad. Ojo:
los eventos de esa herramienta cuentan como reales en el píxel aunque salgan en
la pestaña de pruebas; antes de campañas es inocuo, pero no conviene hacer
compras de prueba en live (ver `CLAUDE.md`).

## Por qué además hay un CSS suelto (22/8)

**GHL no sirve el Tracking Code del Head dentro del `<head>`.** Lo deja en
el body y lo sube arriba por JavaScript cuando la app ya arrancó. Medido en
`/checkout` con `fetch(location.href)`: en el HTML servido `MURA_PARTE`
aparece dos veces y **ninguna** antes de `</head>`. De ahí que el estilo
tardara ~10 s en aparecer.

Lo que sí viaja en el HTML es el **Custom CSS de la página**, que sale como
primera hoja del head. Ahí va `css-paginas-tienda.css`, y así el navegador
tiene el estilo antes de pintar sin depender de ningún script.

Es **por página**, pero de las cuatro de tienda **solo se usa `/checkout`**
(22/8, German). `/products-list`, `/product-details` y `/thank-you` existen
porque la tienda de GHL las necesita, pero la clienta nunca las ve: la
rejilla es `/prendas`, la ficha es `/producto` y el post-compra es
`/gracias`. Tenerlo pegado también ahí no molesta y evita que se vean en
crudo si algún enlace interno lleva a una de ellas.

⚠️ **`gracias-compra.html` va en `/gracias`, no en `/thank-you`.** Este
README dijo lo contrario hasta el 22/8. Comprobado por API: `/gracias`
lleva el código MÛRA en su elemento y `/thank-you` no tiene ninguno. Si el
checkout no redirige a `/gracias` tras el pago, la clienta acaba en una
página vacía — conviene confirmarlo en los ajustes de la tienda.

El CSS sigue yendo también dentro del Head, que no estorba —son las mismas
reglas— y cubre cualquier página donde no se haya pegado.

## Por qué el global son dos archivos, y no uno

**El del Head lleva todo el CSS; el del Body, todo lo que toca el DOM.**

En `/checkout` el estilo tardaba unos segundos en aparecer. El CSS no
llegaba tarde por sí mismo —se inyecta síncrono— sino que llegaba tarde
**el script**: el Tracking Code del Body lo mete GHL dentro de un `div`
del propio body, y el checkout lo pinta el bundle de la tienda antes de
que nosotros lleguemos. Con el CSS en el Head, el navegador lo tiene
antes de pintar nada.

**Hay que pegar los dos.** Solo el Head: se ve el diseño pero no hay
cabecera inyectada, ni contador de carrito, ni buscador. Solo el Body:
funciona todo y no hay estilo ninguno.

## El orden importa

El Head lleva el sistema de diseño `.mura-*` que antes estaba copiado en
cada página. `carrito.html` y las demás ya **no** traen CSS: cuentan con
que el global esté puesto. Al revés, la página se queda en crudo.

## Regenerar los archivos pegables

Los dos `tracking-code-*.html` están **generados**: son el mismo
`codigo-global-tienda.js` envuelto en una etiqueta de script, con la
constante `MURA_PARTE` fijada a `head` o a `body` — cada bloque del
código mira esa constante para saber si le toca correr. Se edita el
`.js` (nunca los `.html`) y se regeneran:

    cd tienda && ./build.sh

Eso regenera los dos pegables **y** `css-paginas-tienda.css`, que no se
extrae buscando texto sino **ejecutando** el global con un DOM de mentira y
quedándose con lo que le pasa a `estilo()`. Si cambian los bloques o las
guardias de ruta, sigue sacando lo correcto.

Los dos llevan el código entero y solo se diferencian en esa línea. Es a
propósito: partir el fuente por marcadores de texto ahorra unos kilobytes
y a cambio deja un build que se rompe en silencio en cuanto alguien mueve
una línea.

## Vaciar el resto de páginas

Estas todavía llevan su propia copia del CSS. De cada una se borra solo
el bloque `<style>…</style>` de su elemento de código; el HTML se queda:

`/prendas` · `/producto` · `/colecciones` · `/novedades` · `/home` ·
`/mura` · `/contacto` · `/devoluciones` · `/gracias`

Se puede ir una a una. Mientras conserven la copia, las reglas están
duplicadas pero son idénticas y no rompen nada.

## Ficha de producto, 11/11 (datos de Clarity)

`producto.html` se rehízo el 11/11 desde lo que había publicado en GHL (la versión del repo llevaba cabecera y pie
propios; la publicada ya no: van como elementos universales, copiados en `web/global/cabecera.html` y `pie.html`).

Cambios: huecos reservados mientras llegan los datos y migas en una línea; aviso «Elige tu talla» si se pulsa
«Añadir a mi selección» sin talla (antes no hacía nada) y talla única elegida sola; botón «Ver carrito y finalizar
compra» tras añadir; la nota «… de lo habitual» de la descripción sale bajo las tallas y en «Talla y ajuste»;
deslizar la foto principal y tocarla para verla a pantalla completa.

Probado con Playwright en un iPhone 13 emulado, con cabecera y pie reales y el Worker simulado: sin errores,
carrito y `AddToCart` correctos, visor y deslizar funcionan. Desplazamiento de diseño de la ficha aislada: 0,005 antes
y 0,000 después, así que el 0,36 de Clarity no viene de esta ficha sola (falta mirarlo por página en Clarity).

**Pegar:** `producto.html` entero → página `producto` → elemento `custom-code-oM1HT_mKKm`.

## Origen de cada suscripción y venta (13/11)

Para saber qué anuncio trae cada venta: las compradoras del 12/11 se suscribieron a la newsletter justo antes de comprar, y
el checkout de GHL apunta el origen como «Direct traffic».

- `web/global/cabecera.html`: recuerda de dónde llegó la última visita externa (UTM, `fbclid`, web de referencia) en
  `localStorage` `mura_origen`, **solo si la clienta acepta Análisis o Publicidad** (decisión del 13/11). Si lo retira, se borra.
- `tienda/newsletter-home.html`: manda ese origen con el alta (`origen_fuente`, `_medio`, `_campana`, `_anuncio`,
  `_entrada`, `_fecha`, `_fbclid`). Si la página del formulario trae UTM, usa esa (leer la URL no guarda nada).
- `tienda/n8n-newsletter-workflow.json`: «Upsert contacto» escribe los campos «Origen web · …» (ids en
  `datos/ghl_campos_origen.json`, creados el 13/11) y «Poner tag nl» añade `origen-meta` si la fuente es Meta.

Probado con Playwright (6 casos: sin decidir, aceptar, navegar, suscribirse, retirar, rechazar y suscribirse en la página del anuncio).

**Publicado el 13/11:** cabecera (todas las páginas) y fragmento del formulario de la home, comprobados en vivo sin errores (el envío a n8n se interceptó en la prueba; no se creó ningún contacto). **Pendiente:** los dos nodos de n8n (Sonia). Ojo: el bloque de la home publicado no es igual que `tienda/newsletter-home.html` (la home entera va en un solo bloque); el fragmento se insertó a mano tras `origen:'newsletter-home' };`.

## Saltos al cargar en /prendas y /colecciones (13/11)

Medido en vivo (iPhone 13 emulado): CLS 0,465 en `/prendas` y 0,24 en `/colecciones`; la home y la ficha, casi 0.
Causa: la rejilla empieza vacía, el pie universal se ve en pantalla y salta cuando llegan las prendas (y en /prendas,
también la fila de filtros). Arreglo sin tocar el JavaScript publicado (`web/arreglos/`): tarjetas de relleno dentro
de `#mp-grid` (las borra `render()`), alto reservado a `#mp-filtros` vacío, y `#mc-grid:empty{min-height:150vh}`.
Probado sobre la página real con la respuesta modificada: /prendas 0,465 → 0,001; /colecciones 0,24 → 0,03; con
búsqueda sin resultados, 0. Las agotadas ya no salen en la rejilla (el código publicado las filtra).

**Publicado y medido en vivo el 13/11** (móvil / escritorio): /prendas 0,001 / 0,012 · /colecciones 0 / 0,013 · home 0,007 · ficha 0,001 / 0,043. Queda un caso raro: búsqueda sin resultados en escritorio (`/prendas?q=…` que no casa), 0,24, porque al quitar los rellenos el pie sube.

### Prendas vistas y añadidas en Clarity (16/11)

`producto.html` marca cada sesión en Clarity con las etiquetas `prenda_vista` y `prenda_carrito` (nombre de la
pieza) y el evento `anadir_carrito`, que además pide guardar la grabación. Meta solo cuenta los AddToCart; esto dice
qué prendas son. Solo con permiso de Análisis (sin él `window.clarity` no existe y no se envía nada). Se lee en
Clarity → Panel → Filtros → Etiquetas personalizadas → `prenda_carrito`, eligiendo cada valor.

### Barra «Tu selección» en móvil (18/11)

En la cabecera universal (`web/global/cabecera.html`, «Cabecera MURA» en GHL). En móvil, cuando el carrito tiene algo,
sale abajo fija «Tu selección · N piezas · total» con «Finalizar compra →» a `/carrito`. No sale en `/carrito`, el
checkout ni las de gracias. Lee el carrito de GHL cada segundo (la ficha añade sin recargar) y, de paso, pone al día el
contador de la cabecera. Al pulsarla manda a Clarity el evento `barra_carrito`. Motivo: en Clarity (16–17/11) las
clientas añadían, volvían a Prendas a seguir mirando y se iban con el carrito lleno.

### Carrito: envío a la vista (18/11)

`web/carrito.html` es la fuente del elemento de código de `/carrito` desde el 18/11 (el de `tienda/carrito.html` es el
antiguo, con cabecera y pie copiados dentro). Bajo el subtotal: envío a domicilio 3 € o «Gratis» desde 99 € (hasta el 20/11, 99,99 €; lo bajó Sara),
recogida en punto Nacex gratis, y «Te faltan X € para el envío gratis» con una barra de progreso. Las tarifas son las de
la zona «España» de la tienda de GHL; si cambian allí, se cambian `ENVIO` y `GRATIS_DESDE` en el script.

### Cambio de Sonia: Worker nuevo y vídeos en la ficha (26/11)

Sonia cambió en GHL el Worker del catálogo en `/producto`, `/prendas`, `/colecciones` y la home: ahora es
**`https://mura-productos.moncho-azpeitia.workers.dev`** (otra cuenta de Cloudflare), en lugar de `germanborrello-d78`.
En la ficha añadió además **vídeos en la galería** (miniatura con triángulo, vídeo en el visor; `medios()` mezcla fotos y
vídeos en el orden de GHL). El 28/11 se pasaron al repo las versiones publicadas de `tienda/producto.html`,
`web/prendas.html` y `web/colecciones.html` (la ficha publicada no trae el comentario de cabecera ni el bloque
`mura:css`). **El código de ese Worker no está en el repo**: `tienda/worker-productos.js` es el antiguo. Pedírselo a
Sonia antes de tocar nada del catálogo. El entorno de Claude no llega a ese dominio (403 del proxy).

### Código global: cambios publicados el 27/11 que no estaban en el repo (recuperados el 30/11)

El Tracking Code publicado llevaba cambios del 27/11 hechos fuera de esta rama (no están en ningún commit):
- **Bizum desactivado**: desde las 13:30 del 27/11 los Bizum caducaban sin llegar al banco (incidencia entre
  Stripe/Openbank y Bizum) y se deshabilitó Bizum en Stripe. `BIZUM_ACTIVO = false` quita el aviso de Bizum del pago;
  al volver a activarlo en Stripe, ponerlo a `true`, regenerar y volver a pegar.
- **Prenda agotada en el checkout**: traduce la caja en inglés «is currently out of stock» y explica que un Bizum en
  curso reserva la prenda unos diez minutos.
- **Casilla del cupón**: visible también en móviles de 400 px o menos (GHL la escondía) y texto «Aplica tu código»
  (petición de Sonia, 27/11).

El 30/11 se pasó al repo la fuente publicada y se regeneraron los pegables (`build.sh`): coinciden con lo publicado.
El panel de Black Friday que se preparó el 27/11 nunca llegó a pegarse y queda fuera.
