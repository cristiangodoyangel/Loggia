# Pendientes antes del Deploy

Cosas que **no** haremos ahora y dejamos para ejecutar **justo antes de subir a
producción**. Mientras tanto, todo se prueba en local sin tocar estas configuraciones.

---

## 1. Datos legales de la empresa

✅ **Ya cargados** en `src/config/site.ts`:

| Dato | Valor actual |
| --- | --- |
| Teléfono / WhatsApp | `+56 9 3665 0633` |
| Email | `contacto@loggia.cl` |
| Dirección | `Avenida Cuatro Esquinas 1201, La Serena` |
| Coordenadas | `-29.938739` / `-71.25034` |
| Dominio | `https://loggia.cl` |
| Redes | Instagram/Facebook reales |
| Nombre legal | `Sociedad Cervecera Loggia Ltda.` |
| RUT | `76.904.388-8` |

---

## 2. Seguridad del backend (solo producción)

Crea `app/backend/.env` a partir de `app/backend/.env.example`:

- **`DJANGO_DEBUG=False`** — en local se deja `True` (muestra errores y sirve estáticos).
- **`SECRET_KEY`** — en local funciona con el default (solo avisa un warning de longitud).
  Genera una clave larga antes del deploy:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(50))"
  ```
- **PostgreSQL** — en local ya corre con `db.sqlite3`. En producción, crear la base y
  definir `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.
- **`ALLOWED_HOSTS` / `CORS_ALLOWED_ORIGINS`** — los defaults ya cubren `localhost` y
  `4321`/`4322`. En producción, definir `api.loggia.cl`, `loggia.cl`, `app.loggia.cl`.

---

## 3. Notificaciones de reservas (opcional)

El código está listo en `core/notifications.py` (email SMTP + WhatsApp vía Twilio) y
`app/backend/.env.example` ya viene con:

- `ENABLE_RESERVATION_NOTIFICATIONS=True`
- `RESERVATION_NOTIFY_EMAIL=contacto@loggia.cl`
- `RESERVATION_NOTIFY_WHATSAPP=+56936650633` (número del bar)

Falta solo, en el `.env` de producción:

- WhatsApp: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_FROM`.
- Email: `EMAIL_HOST_PASSWORD` (contraseña SMTP de Zoho).

> Los números WhatsApp se normalizan a `whatsapp:+...` automáticamente.

---

## 4. Correo transaccional (Zoho Mail) y DNS en Vultr

**Pendiente.** Primero hay que activar los nameservers de Vultr en NIC Chile, y recién
después configurar Zoho (que necesita verificar el dominio vía DNS).

### 4.1 DNS en Vultr

1. Crear la zona DNS de `loggia.cl` en Vultr.
2. En NIC Chile, cambiar los nameservers a `ns1.vultr.com` y `ns2.vultr.com` (quitar los
   de Cloudflare y el `zoho-verification` mal puesto como nameserver).
3. Registros de la zona DNS de Vultr:

| Tipo | Nombre | Valor |
| --- | --- | --- |
| A | `@` | `<IP_VPS>` |
| A | `www` | `<IP_VPS>` |
| A | `app` | `<IP_VPS>` |
| A | `api` | `<IP_VPS>` |
| MX | `@` | `10 mx.zoho.com` |
| MX | `@` | `20 mx2.zoho.com` |
| MX | `@` | `50 mx3.zoho.com` |
| TXT | `@` | `v=spf1 include:zoho.com ~all` |
| TXT | `@` | `zoho-verification=zb91737438.zmverify.zoho.com` |
| TXT | `zmail._domainkey` | `<valor DKIM que entrega Zoho>` |

> ⚠️ El `zoho-verification` va como registro **TXT**, NO como "Nombre de Servidor" en
> NIC Chile.

### 4.2 Zoho Mail

1. Contratar **Zoho Mail Lite** (~US$1.25/usuario/mes) y añadir el dominio `loggia.cl`.
2. Crear la cuenta `contacto@loggia.cl` (alias `reservas@loggia.cl` sin costo extra).
3. Verificar el dominio (TXT/MX de la tabla 4.1).
4. Generar **contraseña de aplicación** SMTP → `EMAIL_HOST_PASSWORD`.

---

## 5. Marketing (Brevo)

Falta configurar el canal de marketing con **Brevo** (config en `app/backend/.env`):

1. Crear cuenta en Brevo y verificar el remitente `contacto@loggia.cl`.
2. Copiar la `BREVO_API_KEY` (v3) en el `.env`.
3. `PUBLIC_API_URL=https://api.loggia.cl/api` para los enlaces de baja (unsubscribe).

> Sin `BREVO_API_KEY`, los envíos de marketing se marcan como fallidos y solo se loguean.
> El consentimiento de marketing se guarda en `CustomUser.marketing_consent`. El cron
> de cumpleaños (`send_birthday_discounts`) se programa en el servidor (ver `deploy.md` §3.8).

---

## 6. Refresco automático del token JWT (frontend)

✅ **Implementado.** Helper `authFetch` en `app/frontend/src/lib/authFetch.ts` (y
`src/lib/authFetch.ts` en la web raíz):

- Añade `Authorization: Bearer <access>`.
- Ante 401, llama a `POST /api/auth/refresh/` con el `refresh` guardado.
- Guarda el nuevo `access`, reintenta la petición una vez.
- Si el refresh falla, limpia la sesión y dispara `loggia:auth-change`.

Migrados los `fetch` autenticados de: `Header.astro`, `dashboard.astro`, `perfil.astro`
y `admin.astro` (app). La web raíz no tiene fetch autenticado (menú y reservas son
públicos), así que su helper queda disponible por si se añaden llamadas con sesión.

---

## 7. (Opcional) Imágenes en el menú

✅ **Implementado.** El campo `image_url` de `MenuItem` ya se muestra:

- Menú público (`src/pages/menu.astro` y `app/frontend/src/pages/menu.astro`): miniatura
  a la izquierda de cada producto si tiene `image_url`.
- Admin (`app/frontend/src/pages/admin.astro`): campo "URL de la imagen" en el modal de
  producto + miniatura en la tabla.

Solo falta cargar URLs de imágenes reales por producto si se quieren fotos.

---

## 8. Ver detalle completo

El paso a paso completo de despliegue está en [`deploy.md`](deploy.md) (§1.6 y Parte 2).
