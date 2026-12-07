# Pendientes antes del Deploy

Cosas que **no** haremos ahora y dejamos para ejecutar **justo antes de subir a
producción**. Mientras tanto, todo se prueba en local sin tocar estas configuraciones.

---

## 1. Datos reales de la empresa

✅ **Ya cargados** en `src/config/site.ts`:

| Dato | Valor actual |
| --- | --- |
| Teléfono / WhatsApp | `+56 9 3665 0633` |
| Email | `contacto@loggia.cl` |
| Dirección | `Avenida Cuatro Esquinas 1201, La Serena` |
| Coordenadas | `-29.938739` / `-71.25034` |
| Dominio | `https://loggia.cl` |
| Redes | Instagram/Facebook reales |

Solo falta **nombre legal + RUT** (ver §6).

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

## 3. Activar notificaciones de reservas (opcional)

El código ya está listo en `core/notifications.py` (email SMTP + WhatsApp vía Twilio),
pero **apagado** por defecto. Para activarlo en producción:

- `ENABLE_RESERVATION_NOTIFICATIONS=True`
- Email: `RESERVATION_NOTIFY_EMAIL`, `EMAIL_BACKEND` (SMTP), `EMAIL_HOST`, etc.
- WhatsApp: `RESERVATION_NOTIFY_WHATSAPP` (número del bar) + `TWILIO_ACCOUNT_SID`,
  `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_FROM`.

> Los números WhatsApp se normalizan a `whatsapp:+...` automáticamente.

---

## 4. Correo transaccional y marketing (Zoho + Brevo)

El backend usa **dos canales** de correo (config en `app/backend/.env`):

- **Transaccional (Zoho Mail SMTP)** — reservas y notificaciones al bar, con dominio
  `@loggia.cl`. Requiere:
  1. Verificar el dominio `loggia.cl` en Zoho Mail.
  2. Crear la cuenta `reservas@loggia.cl` (u otra) y habilitar SMTP.
  3. Generar una **contraseña de aplicación** de Zoho y ponerla en `EMAIL_HOST_PASSWORD`.
- **Marketing (Brevo)** — promociones, descuentos de cumpleaños y envío masivo.
  Requiere:
  1. Crear cuenta en Brevo y verificar el remitente `reservas@loggia.cl`.
  2. Copiar la `BREVO_API_KEY` (v3) en el `.env`.
  3. `PUBLIC_API_URL=https://api.loggia.cl/api` para los enlaces de baja (unsubscribe).

> Sin `BREVO_API_KEY`, los envíos de marketing se marcan como fallidos y solo se loguean.
> El consentimiento de marketing se guarda en `CustomUser.marketing_consent`. El cron
> de cumpleaños (`send_birthday_discounts`) se programa en el servidor (ver `deploy.md` §3.8).

---

## 5. Refresco automático del token JWT (frontend)

El endpoint `POST /api/auth/refresh/` ya existe (SimpleJWT `TokenRefreshView`).

Pendiente: conectar el frontend para que, al recibir 401 (token `access` expirado a los
60 min), llame a `/auth/refresh/` con el `refresh` guardado y reintente la petición.

Tareas:
- Crear un helper compartido `authFetch` (en `src/` web y `app/frontend/src/`) que:
  1. Envíe `Authorization: Bearer <access>`.
  2. Ante 401, llame a `/auth/refresh/` con el `refresh`.
  3. Guarde el nuevo `access` y reintente la petición una vez.
  4. Si el refresh falla, limpie la sesión y redirija a login.
- Migrar los `fetch` autenticados de: `RewardsSection.astro` (web) y
  `index.astro`, `dashboard.astro`, `admin.astro` (app).

---

## 6. Datos legales de la política de privacidad

Completar en las páginas `/terminos` (web raíz y app):
- Nombre legal (`[NOMBRE LEGAL]`)
- RUT (`[RUT]`)

Revisar el texto de la política con un abogado antes de producción (es un borrador
estándar basado en la Ley 19.628 y Ley 21.719, no asesoría legal).

---

## 7. (Opcional) Imágenes en el menú

El modelo `MenuItem` tiene `image_url`, pero ni el menú público ni el admin lo muestran
(la carta es texto + emoji). Si se quieren fotos por producto, conectar ese campo en
`menu.astro` y `admin.astro`.

---

## 8. Ver detalle completo

El paso a paso completo de despliegue está en [`deploy.md`](deploy.md) (§1.6 y Parte 2).
