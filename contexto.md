# Contexto del Repositorio — Bar Loggia

Documento de contexto actualizado (post-mejoras). Describe estructura, arquitectura y
funcionamiento de las dos partes del proyecto.

---

## 1. Resumen

El repositorio contiene **dos proyectos independientes** para **Bar Loggia**, un bar de
cerveza artesanal y pizza en La Serena, Chile:

1. **Web (raíz)** — sitio de marketing (landing + carta QR), construido con **Astro**.
2. **App (`app/`)** — aplicación de fidelidad "Club Loggia" + gestión de menú QR,
   construida con **Astro (frontend)** y **Django REST Framework (backend)**.

Ambos comparten identidad visual (paleta dorado/negro, tipografía Montserrat) y el
concepto de un **club de recompensas** por visitas: cada 5 visitas se desbloquea un premio
progresivo (cerveza → cervezas → tabla → pizza familiar → tabla + cerveza).

Dominio de producción: **`loggia.cl`** (subdominios `app.loggia.cl` y `api.loggia.cl`).

---

## 2. Estructura de carpetas

```
Loggia/
├── astro.config.mjs            # Config Astro (web raíz)
├── package.json                # Dependencias web raíz
├── tsconfig.json
├── .env.development            # PUBLIC_API_URL (dev: localhost:8000)
├── .env.production             # PUBLIC_API_URL (prod: api.loggia.cl)
├── README.md                   # Documentación (UTF-8)
├── contexto.md                 # Este documento
├── deploy.md                   # Guía de despliegue en Vultr
├── pendiente.md                # Pendientes antes del deploy
├── seo.md                      # Guía SEO
├── public/
│   ├── favicon.svg
│   ├── logo.png
│   └── robots.txt
├── src/                        # Fuentes de la web
│   ├── assets/                 # Imágenes (jpg)
│   ├── components/             # Hero, Bar, Gallery, RewardsSection, Location, Contact…
│   ├── config/site.ts          # Config central (datos empresa, API, recompensas)
│   ├── data/                   # productos.ts, gallery.ts
│   ├── layouts/Layout.astro
│   ├── pages/                  # index.astro, menu.astro, 404.astro
│   └── styles/global.css
└── app/
    ├── frontend/               # App Astro (fidelidad + admin + menú)
    │   ├── .env.development / .env.production
    │   ├── src/pages/          # index, dashboard, admin, menu, 404
    │   ├── src/components/     # Header, Footer, RewardGlass
    │   ├── src/config/site.ts  # Config app (textos, API, recompensas)
    │   └── src/data/rewards.ts
    └── backend/                # Django REST Framework
        ├── config/             # settings, urls, wsgi, asgi
        ├── core/               # models, views, serializers, urls, utils, admin
        ├── core/notifications.py   # email/WhatsApp (opcional)
        ├── core/throttles.py       # rate-limit de reservas
        ├── core/tests.py           # 59 tests unitarios
        ├── core/management/commands/seed_menu.py
        ├── core/migrations/    # 0001..0004
        ├── db.sqlite3
        ├── requirements.txt
        └── .env.example
```

---

## 3. Web (raíz)

**Stack:** Astro 7 (SSG / estático), Tailwind CSS v4 (`@tailwindcss/vite`),
`@astrojs/sitemap`, fuente Montserrat self-hosted (`@fontsource-variable/montserrat`),
`sharp` para imágenes.

**Scripts:** `dev`, `build`, `preview`, `check`.

**Config:** `astro.config.mjs` → `site: siteConfig.url`, integración sitemap.

### Rutas de la web

| Ruta | Descripción |
| --- | --- |
| `/` | Landing con secciones/anclas |
| `/menu` | Carta digital QR (consume la API del backend) |
| `/404` | Página no encontrada |

Anclas de la landing: `#inicio`, `#bar`, `#galeria`, `#club-loggia`, `#ubicacion`,
`#contacto`, `#reservas`.

### Secciones de la landing (`index.astro`)

1. **Hero** — headline, CTA "Reservar mesa" + WhatsApp.
2. **Bar** — 7 categorías de productos (`src/data/productos.ts`).
3. **Galería** — `src/data/gallery.ts`.
4. **Club Recompensas** (`RewardsSection.astro`) — ruta de 5 ciclos, login/registro
   inline y vaso animado (`RewardGlass.astro`) que se llena con las visitas.
5. **Ubicación** (`Location.astro`) — dirección, horarios, Google Maps + Waze.
6. **Contacto** (`Contact.astro`) — formulario de reserva (postea a la API).

### Config central (`src/config/site.ts`)

Centraliza nombre, contacto, dirección, coordenadas, horarios, redes, SEO, endpoints de
API y recompensas. Helpers: `mapsEmbedUrl`, `mapsDirectionsUrl`, `wazeDirectionsUrl`,
`whatsAppMessageUrl`.

---

## 4. App (`app/`)

### 4.1 Backend (Django REST Framework)

**Stack:** Django 5, DRF, SimpleJWT (JWT), django-cors-headers, psycopg (Postgres
opcional), python-dotenv. SQLite por defecto.

**Modelos** (`core/models.py`):
- `CustomUser` — email único, nombre, teléfono, nacimiento, `accepted_terms_at`.
- `DailyReward` — visita diaria (`unique_together user+date`).
- `MenuCategory` — nombre, icono, orden, `is_active`.
- `MenuItem` — nombre, descripción, precio CLP, `image_url`, badge, `is_available`, orden.
- `Reservation` — nombre, email, teléfono, fecha, hora, comentarios.

**Lógica de recompensas** (`core/utils.py`): 5 ciclos de 5 visitas. `calculate_cycle_data`
calcula ciclo actual, puntos y estado de cada ciclo (`completed`/`unlocked`/`in_progress`/`locked`).

**Endpoints API** (prefijo `/api/`):

| Método | Ruta | Permiso | Función |
| --- | --- | --- | --- |
| POST | `/auth/register/` | público | Registrar usuario |
| POST | `/auth/login/` | público | Login (JWT) |
| POST | `/auth/refresh/` | público | Renovar access token (SimpleJWT) |
| GET | `/auth/me/` | autenticado | Datos del usuario actual |
| GET | `/rewards/status/` | autenticado | Estado de recompensas |
| POST | `/rewards/claim/` | autenticado | Registrar visita del día |
| GET | `/admin/users/` | admin | Listar clientes con progreso |
| POST | `/admin/users/<pk>/claim/` | admin | Registrar visita de un cliente |
| GET | `/menu/` | público | Menú (categorías + items disponibles) |
| GET/POST | `/admin/menu/items/` | admin | Listar/crear items |
| GET/PATCH/PUT/DELETE | `/admin/menu/items/<pk>/` | admin | Detalle/editar/borrar item |
| GET/POST | `/admin/menu/categories/` | admin | Listar/crear categorías |
| GET/PATCH/DELETE | `/admin/menu/categories/<pk>/` | admin | Detalle/editar/borrar categoría |
| POST | `/reservations/` | público | Crear reserva (honeypot + rate-limit) |

**Reservas:** `ReservationCreateView` valida (nombre, email, teléfono, fecha no pasada),
descarta honeypot (`website`) y aplica rate-limit `5/min` por IP
(`core/throttles.py`). Notificaciones email/WhatsApp listas en
`core/notifications.py` (apagadas por defecto, envío en hilo no bloqueante).

**Seed del menú** (`core/management/commands/seed_menu.py`): 5 categorías (~27 productos)
de ejemplo. `python manage.py seed_menu` (flag `--reset`). El endpoint público
auto-siembra si no hay categorías.

### 4.2 Frontend (Astro)

**Rutas:**

| Ruta | Descripción |
| --- | --- |
| `/` | Landing del club: cómo funciona + login/registro |
| `/dashboard` | Progreso del usuario (vaso animado + claim) |
| `/admin` | Panel admin (clientes + menú + categorías + QR) |
| `/menu` | Carta QR pública |
| `/404` | Página no encontrada |

El panel `/admin` (para el cliente) incluye 3 pestañas:
- *Clientes & Recompensas*: KPIs, búsqueda, filtros, tabla paginada, registrar visita.
- *Gestión Menú QR*: CRUD de productos, cambiar disponibilidad, y **CRUD de categorías**
  (crear, editar nombre/icono/orden/activa, eliminar).
- *Código QR para Mesas*: genera QR (api.qrserver.com), descarga PNG, imprimir.

---

## 5. Cómo funciona la app

1. **Registro/Login** — email + contraseña + nombre + teléfono + nacimiento (mayor de 18)
   + términos. Devuelve `access` + `refresh` (JWT) + `user`.
2. **Sesión** — tokens en `localStorage` (`loggia_access`, `loggia_refresh`,
   `loggia_is_staff`). Peticiones con `Authorization: Bearer <access>`.
3. **Visitas (claim)** — el usuario reclama en `/dashboard` o en el club de la web; el
   admin puede registrar desde `/admin`. Máximo 1 visita/día/usuario.
4. **Recompensas** — cada 5 visitas completa un ciclo. El vaso SVG se rellena con
   `points/max_points`.
5. **Menú QR** — `/menu` consulta `/api/menu/` y renderiza categorías/items con búsqueda,
   filtros y modal de QR.
6. **Reservas** — formulario web postea a `/api/reservations/`.
7. **Admin** — exige `is_staff`/`is_superuser`.

---

## 6. Mejoras implementadas

- ✅ Dominio unificado a `loggia.cl` (web, robots.txt, textos, redes `@loggia`).
- ✅ API unificada: fallback `8000` + `.env.development` / `.env.production`.
- ✅ Formulario de reserva conectado (`Reservation` + endpoint + honeypot + rate-limit).
- ✅ Notificaciones email/WhatsApp listas (apagadas, no bloqueantes).
- ✅ Duplicados de la raíz eliminados (8 archivos).
- ✅ `README.md` reescrito en UTF-8.
- ✅ CRUD de categorías (backend + panel Astro).
- ✅ Página 404 en web y app.
- ✅ Endpoint de refresh JWT (`/auth/refresh/`).
- ✅ Refresco JWT automático en el frontend (`authFetch` en web y app).
- ✅ Flyer de evento (modelo + endpoints + pestaña admin + modal en el home).
- ✅ Imágenes de producto (`MenuItem.image_url`) en menú público y admin.
- ✅ Tests unitarios: `app/backend/core/tests.py` con 66 tests.

---

## 7. Pendientes (antes del deploy)

Ver [`pendiente.md`](pendiente.md). Resumen:
- Seguridad backend en producción (`DEBUG=False`, `SECRET_KEY`, Postgres, dominios).
- Correo: DNS en Vultr + Zoho Mail (transaccional) + Brevo (marketing).
- Notificaciones de reservas: credenciales Twilio + SMTP de Zoho (opcional).

---

## 8. SEO (resumen)

Guía completa en `seo.md`. Implementado:
- `SEO.astro`: title, meta description, canonical, Open Graph, Twitter, `robots index,follow`,
  JSON-LD `BarOrPub` (NAP + geo + horarios + `sameAs`).
- `@astrojs/sitemap` → `/sitemap-index.xml`. `robots.txt` referencia el sitemap.
- HTML estático, imágenes WebP con `width`/`height`, `loading="lazy"` (hero `eager`),
  fuente self-hosted.

---

## 9. Comandos útiles

**Web (raíz):**
```bash
npm install
npm run dev        # http://localhost:4321
npm run build
npm run check
```

**App frontend (`app/frontend`):**
```bash
npm install
npm run dev        # http://localhost:4322
npm run build
```

**Backend (`app/backend`):**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_menu   # opcional
python manage.py createsuperuser
python manage.py runserver   # http://localhost:8000
python manage.py test core   # 59 tests
```

---

## 10. Variables de entorno

- **Web raíz y `app/frontend/`**: `.env.development` (`http://localhost:8000/api`) y
  `.env.production` (`https://api.loggia.cl/api`).
- **Backend**: `app/backend/.env` (ver `.env.example`): base de datos, CORS, `SECRET_KEY`,
  email SMTP, Twilio, notificaciones de reservas.
