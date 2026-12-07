# Guía SEO — Bar Loggia

Guía práctica para dejar el sitio **Bar Loggia** (`https://loggia.cl`) completamente
optimizado para buscadores, SEO local y Google Maps. Está pensada para que cualquier persona
pueda implementar el SEO del proyecto sin preguntar nada adicional.

> **Importante:** toda la información de la empresa (nombre, teléfono, dirección, horarios,
> redes, SEO, coordenadas, etc.) está centralizada en **`src/config/site.ts`**. Los datos de
> menú están en `src/data/productos.ts` y la galería en `src/data/gallery.ts`. Cambia los
> valores allí y los componentes se actualizan solos. **No edites los valores dentro de los
> componentes.**

---

## 0. Antes de empezar: datos que DEBES reemplazar

| Dato | Valor actual (placeholder) | Dónde cambiarlo |
| --- | --- | --- |
| Dominio | `https://loggia.cl` | `siteConfig.url` y `astro.config.mjs` |
| Teléfono | `+56 9 3665 0633` | `phoneRaw` en `site.ts` |
| WhatsApp | `+56 9 3665 0633` | `whatsappRaw` en `site.ts` |
| Email | `contacto@loggia.cl` | `emailRaw` en `site.ts` |
| Dirección | `Avenida Cuatro Esquinas 1201, La Serena` | `siteConfig.address` |
| Coordenadas | `-29.938739, -71.25034` | `siteConfig.address.latitude/longitude` |
| Redes sociales | Instagram/Facebook reales | `siteConfig.social` |
| `robots.txt` → Sitemap | `https://loggia.cl/sitemap-index.xml` | `public/robots.txt` |

⚠️ La **consistencia NAP** (Name, Address, Phone) es crítica: usa exactamente la misma
dirección y teléfono en el sitio, el JSON-LD, Google Business Profile y los directorios.

---

## 1. SEO On-Page

### 1.1 Títulos y descripciones
- `<title>` y meta description se generan desde `siteConfig.seo` en `src/components/SEO.astro`.
- `<title>` actual: `Bar Loggia | Bar de Cerveza Artesanal y Pizza en La Serena, Chile`
  (≤ 60 caracteres, keyword principal al inicio).
- Meta description actual (~155 caracteres) incluye la keyword local y el NAP:
  *"Bar Loggia, bar de cerveza artesanal y pizza al horno en La Serena, Chile… Avenida Cuatro Esquinas 1201."*
- Escribe una **única meta description por página** con CTA natural. Evita duplicarla con el title.

### 1.2 Jerarquía de encabezados
- **Un solo `<h1>`** en toda la página (está en el Hero). Los `<h2>` marcan las secciones
  (Bar, Galería, Ubicación, Contacto) y los `<h3>` los bloques internos. No saltes niveles
  (H1 → H2 → H3, nunca H1 → H3).

### 1.3 URLs
- Sitio de una sola página con anclas semánticas: `#inicio`, `#bar`, `#galeria`, `#ubicacion`,
  `#contacto` y `#reservas`. Son cortas, descriptivas y en minúscula.
- Si en el futuro añades páginas (menú, privacidad…), usa URLs cortas con guiones:
  `/carta-cervezas/`, `/aviso-privacidad/`.

### 1.4 Contenido
- Redacta contenido **natural y local**, sin relleno ("keyword stuffing"). Menciona
  "La Serena", "cerveza artesanal" y "pizza" de forma natural.
- El Hero, la descripción de la empresa y la sección de ubicación ya contienen señales
  locales. No repitas el nombre de la ciudad en cada párrafo.

### 1.5 Imágenes y `alt`
- Todas las imágenes usan `alt` descriptivo (ver `src/data/productos.ts` y
  `src/data/gallery.ts`). Describe la imagen con contexto local cuando aporte: ej.
  *"Pinta de cerveza artesanal servida en Bar Loggia"*.
- El `alt` no debe repetir el nombre del archivo ni ser "foto", "imagen".

### 1.6 Enlaces internos
- El menú (`#bar`, `#galeria`, `#ubicacion`, `#contacto`) y el footer enlazan internamente.
- Los CTA "Reservar mesa" apuntan a `#reservas`. Mantén un camino claro hacia la conversión.

### 1.7 Estructura semántica
- Se usan `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<address>` y `<footer>`.
- Cada `<section>` tiene un encabezado (`<h2>`) y un `id` que coincide con las anclas de navegación.

---

## 2. SEO Técnico

### 2.1 Sitemap
- Generado automáticamente por `@astrojs/sitemap` (ver `astro.config.mjs`).
- Salida: `/sitemap-index.xml` → `/sitemap-0.xml`. Se regenera en cada `npm run build`.
- Asegúrate de que `siteConfig.url` tenga el **dominio final** antes de publicar (define las
  URLs absolutas del sitemap).

### 2.2 robots.txt
- Archivo en `public/robots.txt`. Permite el rastreo y referencia el sitemap:

```
User-agent: *
Allow: /

Sitemap: https://loggia.cl/sitemap-index.xml
```

### 2.3 Canonical y meta robots
- `<link rel="canonical">` apunta a `siteConfig.url`. `robots` = `index, follow` (permitir
  indexación). Se generan en `src/components/SEO.astro`.

### 2.4 Indexación y rastreo
- El HTML es **estático** (Astro SSG): perfecto para Google. No depende de JavaScript para
  mostrar el contenido.

### 2.5 Core Web Vitals y rendimiento
- LCP: el hero usa una imagen `loading="eager"` + `fetchpriority="high"` y la fuente es
  self-hosted (sin request externo). Objetivo LCP < 2.5 s.
- CLS: todas las imágenes llevan `width`/`height` (sin saltos de layout).
- INP: JavaScript mínimo (menú móvil, lightbox y formulario).
- TTFB: al ser estático puede servirse desde CDN con caché.

### 2.6 HTTPS
- Publica siempre bajo **HTTPS**. Configura redirección 301 de `http://` → `https://` y de
  la versión `www` → sin `www` (o viceversa) para evitar contenido duplicado.

### 2.7 Mobile-first
- La página está diseñada mobile-first (Tailwind, responsive 360px → 1920px). Verifica en
  Chrome DevTools y con PageSpeed Insights en móvil.

### 2.8 Errores 404 y redirecciones
- Al ser una landing, no hay más rutas. Si en el futuro eliminas/renombras una página, crea
  una redirección 301. Configura una página 404 personalizada con enlace a la home.

---

## 3. Google Search Console (paso a paso)

1. Entra en https://search.google.com/search-console.
2. **Agregar propiedad** → elige **Prefijo de URL** (`https://loggia.cl/`) o **Dominio**
   (recomendado: verifica con DNS).
3. **Verificar el dominio**: con el método "Dominio", añade el registro TXT/DNS en tu
   proveedor (Cloudflare, GoDaddy, etc.) y pulsa *Verificar*.
4. **Enviar el sitemap**: menú *Sitemaps* → pega `sitemap-index.xml` → *Enviar*.
5. **Revisar indexación**: en *Páginas*, comprueba que la home aparece como "Indexada".
6. **Revisar cobertura**: en *Páginas* o *Indexación de páginas*, revisa errores y
   "Excluidas" (canonical, redirecciones…).
7. **Core Web Vitals**: menú *Experiencia → Métricas web esenciales*. Corrige si hay URLs
   en rojo/amarillo.
8. **Experiencia**: revisa *Experiencia* y *Usabilidad móvil* para detectar problemas.

---

## 4. Google Business Profile (paso a paso)

1. Entra en https://business.google.com y crea/registra el negocio.
2. **Nombre**: exactamente `Bar Loggia` (sin añadir "La Serena" al nombre; Google lo penaliza).
3. **Categoría principal**: `Bar` o `Bar y pub`. Secundarias: `Pizzería`, `Cervecería`.
4. **Dirección**: `Avenida Cuatro Esquinas 1201, La Serena, Coquimbo, Chile` (idéntica a `site.ts`).
5. **Teléfono**: el mismo `+56 9 3665 0633` de la web (consistencia NAP).
6. **Sitio web**: `https://loggia.cl`.
7. **Horarios**: los mismos de `siteConfig.hours` (Lun–Jue 18–00, Vie–Sáb 18–02:30, Dom 18–00).
8. **Fotografías**: sube fotos reales del local, la carta y los platos (mejoran el CTR).
9. **Descripción**: usa la descripción de `siteConfig.description` y menciona La Serena.
10. **Servicios**: marca los que apliquen (reservas, terraza, wifi, etc.).
11. **Publicaciones**: publica ofertas y novedades semanalmente.
12. **Reseñas**: pide reseñas a los clientes y **responde todas** (positivas y negativas).
13. Completa la **verificación** (por código postal, teléfono o video según Google lo pida).

---

## 5. SEO Local

### 5.1 NAP (Name, Address, Phone)
- Mantén **exactamente** los mismos datos en: sitio web, `siteConfig`, JSON-LD, footer,
  Google Business Profile y directorios.
- Dirección canónica: `Avenida Cuatro Esquinas 1201, La Serena, Coquimbo, Chile`.

### 5.2 Citas locales y directorios
- Registra el negocio en directorios chilenos y de nicho: Google Business Profile,
  Yelp, TripAdvisor, Páginas Amarillas, Foursquare, directorios locales de La Serena y
  Coquimbo. Repite el NAP idéntico en todos.

### 5.3 Reseñas
- Genera reseñas de forma constante (Google es el más importante). Las reseñas con mención
  a "cerveza", "pizza" o "La Serena" refuerzan el SEO local.

### 5.4 Google Maps
- El mapa embebido ya está en la web (`src/components/Location.astro`) con `loading="lazy"`.
- La ficha de Google Maps debe apuntar a la misma dirección y teléfono.

### 5.5 Backlinks locales
- Consigue enlaces de sitios locales: medios de La Serena, blogs gastronómicos, cámaras de
  comercio, influencers y patrocinios de eventos locales.

### 5.6 Contenido geográfico
- El contenido menciona La Serena de forma natural (Hero, ubicación, descripción). Si creas
  blog, escribe guías tipo "los mejores bares de La Serena".

### 5.7 Schema.org (datos estructurados)
- Ya implementado con `@type: BarOrPub` en `src/components/SEO.astro`: name, description,
  url, telephone, email, image, logo, address, geo, openingHoursSpecification y sameAs.
- Verifícalo en https://search.google.com/test/rich-results y https://validator.schema.org.

---

## 6. Google Maps

1. **Verificar ubicación**: en Google Business Profile, confirma el pin en el mapa sobre
   `Avenida Cuatro Esquinas 1201, La Serena`.
2. **Corregir información**: si el pin o la dirección están mal, edítalos en la ficha.
3. **Optimizar ficha**: fotos, categoría, atributos, descripción y enlace a la web.
4. **Conseguir reseñas**: comparte el enlace directo de reseñas de Google.
5. **NAP consistente**: el número y la dirección de Maps deben coincidir con la web.
6. **Embebido en la web**: la sección *Ubicación* carga el mapa con `loading="lazy"` para no
   penalizar el rendimiento. No uses plugins pesados.

---

## 7. Analytics y eventos

### 7.1 Google Analytics 4 (GA4)
1. Crea una propiedad GA4 en https://analytics.google.com.
2. Añade el ID de medición (`G-XXXXXXX`).
3. Inserta el script de GA4 en el `<head>` (puedes añadirlo en `src/layouts/Layout.astro` o
   mediante Google Tag Manager). Usa `defer`/`async` para no bloquear el render.
   > Por rendimiento, considera usar `@astrojs/partytown` para cargar GA sin bloquear el hilo
   > principal.

### 7.2 Google Tag Manager (opcional)
- Útil si gestionas varios píxeles (Meta, TikTok, GA4). Crea el contenedor y pega el snippet.

### 7.3 Eventos y conversiones a medir
- **Clic en WhatsApp**: en los enlaces `https://wa.me/…` (botón del Hero, contacto y footer).
- **Clic en teléfono**: en los enlaces `tel:`.
- **Envío del formulario**: dispara el evento al confirmar reserva. El formulario está en
  `src/components/Contact.astro`; el `submit` exitoso se maneja en su `<script>`.
- **Clic en "Cómo llegar"**: en los botones de Google Maps/Waze.
- Ejemplo de evento GA4 en el formulario (a insertar cuando se conecte GA):

```js
gtag('event', 'generate_lead', { event_category: 'reserva', event_label: 'formulario' });
```

---

## 8. Indexación

### 8.1 Comprobar con `site:`
- Busca en Google: `site:loggia.cl` para ver qué páginas están indexadas.
- También `site:loggia.cl inurl:sitemap` para confirmar.

### 8.2 Solicitar indexación (Search Console)
1. Ve a *Inspección de URL* y pega `https://loggia.cl/`.
2. Pulsa *Solicitar indexación* tras publicar o hacer cambios importantes.
3. Envío del sitemap (sección 3) para que Google descubra las URLs.

---

## 9. Imágenes

- **Formato**: Astro convierte automáticamente a **WebP** (ver build log). Para AVIF, cambia
  `format` en los usos de `getImage`/`<Image>`. WebP ya cubre la gran mayoría.
- **Compresión**: las imágenes de `src/assets/` se optimizan en el build (p. ej. 57 kB → 12 kB).
- **Dimensiones**: todas llevan `width`/`height` explícitos → evita CLS.
- **Alt**: descriptivo en todos los casos.
- **Lazy loading**: todas las imágenes usan `loading="lazy"` excepto el hero
  (`loading="eager"` + `fetchpriority="high"` para LCP).
- **Recomendación**: sube fotos originales de mayor resolución a `src/assets/` para una mejor
  nitidez en retina; Astro se encarga de generar los tamaños responsive.

---

## 10. Velocidad

1. **PageSpeed Insights**: https://pagespeed.web.dev → analiza la URL en móvil y escritorio.
2. **Lighthouse**: en Chrome DevTools → pestaña *Lighthouse* (o en el CLI `npx lighthouse`).
3. **Core Web Vitals**: revisa LCP (< 2.5 s), CLS (< 0.1) e INP (< 200 ms) en la consola de
   Search Console y PageSpeed.
4. Si LCP es alto: comprueba la imagen del hero, el TTFB del hosting/CDN y que la fuente
   Montserrat se sirva self-hosted (ya lo está vía `@fontsource-variable/montserrat`).
5. Evita añadir librerías pesadas o scripts de terceros innecesarios.

---

## 11. Checklist final

### SEO Técnico
- [ ] `siteConfig.url` con el dominio final (http**s**, sin www duplicado)
- [ ] `robots.txt` correcto y apuntando al sitemap
- [ ] Sitemap generado y enviado en Search Console
- [ ] `<link rel="canonical">` presente y correcto
- [ ] Meta robots `index, follow`
- [ ] HTTPS activo + redirección 301 de http/www
- [ ] 404 personalizada (si hay más páginas)

### SEO On-Page
- [ ] Un único `<h1>`
- [ ] `<title>` ≤ 60 caracteres y meta description ≤ 160 con keyword local
- [ ] Jerarquía de encabezados correcta (H1→H2→H3)
- [ ] `alt` en todas las imágenes
- [ ] Enlaces internos funcionando (anclas correctas)
- [ ] Contenido natural sin keyword stuffing

### SEO Local
- [ ] NAP idéntico en web, schema, Google Business Profile y directorios
- [ ] Dirección y teléfono correctos (`Avenida Cuatro Esquinas 1201, La Serena, Coquimbo, Chile`)
- [ ] Schema `BarOrPub` validado (Rich Results Test)
- [ ] Coordenadas `geo` correctas
- [ ] `sameAs` apuntando a las redes reales

### Google Search Console
- [ ] Propiedad verificada
- [ ] Sitemap enviado
- [ ] Indexación revisada
- [ ] Core Web Vitals sin errores

### Google Business Profile
- [ ] Ficha creada y verificada
- [ ] Nombre, categoría, dirección, teléfono y horarios correctos
- [ ] Fotos subidas
- [ ] Reseñas gestionadas

### Google Maps
- [ ] Pin verificado en la dirección correcta
- [ ] Ficha optimizada (fotos, atributos, enlace web)

### Performance
- [ ] LCP < 2.5 s
- [ ] CLS < 0.1
- [ ] INP < 200 ms
- [ ] Imágenes WebP y lazy loading
- [ ] Fuente self-hosted

### Accesibilidad
- [ ] Navegación por teclado y focus visible
- [ ] `aria-label` en botones/iconos
- [ ] Labels asociados a los campos del formulario
- [ ] Contraste adecuado (texto `#F2F0EB` sobre `#1A1A1A`)
- [ ] `alt` descriptivo

### Analytics
- [ ] GA4 configurado
- [ ] Eventos: WhatsApp, teléfono, formulario, "Cómo llegar"

### Contenido
- [ ] Datos de empresa reales en `src/config/site.ts`
- [ ] Menú en `src/data/productos.ts` actualizado
- [ ] Galería en `src/data/gallery.ts` con fotos reales

### Indexación
- [ ] `site:loggia.cl` devuelve la home
- [ ] Indexación solicitada en Search Console
