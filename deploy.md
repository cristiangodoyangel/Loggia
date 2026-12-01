# Guía de Mejoras y Despliegue — Bar Loggia

Guía paso a paso en dos partes:
1. **Mejoras y correcciones** previas al despliegue (web + app).
2. **Despliegue en Vultr** de la web Astro y de la app (frontend Astro + backend Django).

> **Supuestos usados** (ajústalos si tu entorno difiere):
> - Dominio web: `loggia.cl`
> - App frontend: `app.loggia.cl`
> - API backend: `api.loggia.cl`
> - VPS Vultr con Ubuntu 22.04 LTS y Nginx ya instalado
> - Backend con Gunicorn + systemd, base de datos PostgreSQL
>
> Cambia los dominios, puertos y rutas según tu caso real.

---

# Parte 1 — Mejoras y correcciones

## 1.1 Datos reales de la empresa

Archivo central: `src/config/site.ts` (web) y `app/frontend/src/config/site.ts` (app).

✅ Dominio corregido a `https://loggia.cl` en `siteConfig.url`, `robots.txt` y textos
hardcodeados (`menu.astro`, `admin.astro`). Redes sociales a `@loggia`.

**Pendiente de datos reales** (reemplazar placeholders):

| Dato | Actual | Dónde |
| --- | --- | --- |
| Teléfono | `+5699999999` | `phoneRaw` |
| WhatsApp | `+5699999999` | `whatsappRaw` |
| Email | `correo@correo.cl` | `emailRaw` |
| Dirección | `Avda Argentina 3256` | `siteConfig.address` |
| Coordenadas | `-29.9028, -71.252` | `latitude`/`longitude` |

## 1.2 Unificar la URL de la API

✅ **Implementado.**

- Fallback de ambos frontends unificado a `http://localhost:8000/api`.
- Separado por entorno (Astro/Vite lee el archivo según el modo):
  - Web raíz: `.env.development` (`http://localhost:8000/api`) y
    `.env.production` (`https://api.loggia.cl/api`).
  - App frontend: `app/frontend/.env.development` y `app/frontend/.env.production`.

> Astro inyecta `import.meta.env.PUBLIC_API_URL` **en tiempo de build**. `npm run dev` usa
> `.env.development`; `npm run build` usa `.env.production`. Si cambias el valor, recompila.

## 1.3 Conectar el formulario de reserva

✅ **Implementado (Opción B + honeypot + rate-limit).**

- Modelo `Reservation` en `core/models.py` + migración `0004_reservation.py`.
- Endpoint `POST /api/reservations/` (`ReservationCreateView`, público) con validación
  (nombre, email, teléfono, fecha no pasada).
- `siteConfig.forms.endpoint` ya apunta a `${API_BASE_URL}/reservations/`.
- Honeypot anti-bots: campo oculto `website` en el formulario (cliente) y descarte en el
  servidor (si viene lleno, responde 200 sin guardar).
- Rate-limit: `ReservationRateThrottle` (`5/min` por IP) en `core/throttles.py`.

**Notificaciones email/WhatsApp (código listo, apagado por defecto):**
- `core/notifications.py` con `notify_new_reservation`, `send_email_notification` y
  `send_whatsapp_message` (Twilio). El envío corre en un hilo en segundo plano (no bloquea
  la respuesta HTTP).
- Se activan con `ENABLE_RESERVATION_NOTIFICATIONS=True` en `.env` + configuración de
  email (SMTP, recuerda cambiar `EMAIL_BACKEND` a SMTP) y/o Twilio (`TWILIO_*`).
- WhatsApp: los números se normalizan a formato `whatsapp:+...` automáticamente. Define
  `TWILIO_WHATSAPP_FROM` con el número emisor de Twilio en E.164 (ej. `+14155238886`) y
  `RESERVATION_NOTIFY_WHATSAPP` con el número del bar (destinatario de la alerta).
  Ver `.env.example`.

## 1.4 Limpiar duplicados de la raíz

✅ **Implementado.** Eliminados los 8 duplicados de la raíz:
- `burguer.jpg`, `cerveza.jpg`, `coctel.jpg`, `destilados.jpg`, `plato.jpg`,
  `tabla.jpg`, `vino.jpg`, `logo.png`

> Verificado: los 7 jpg eran idénticos (hash SHA256) a `src/assets/` y `logo.png` era
> idéntico a `public/logo.png`. Sin referencias en el código a las copias de la raíz.

## 1.5 Reescribir `README.md`

✅ **Implementado.** `README.md` reescrito en UTF-8 (sin BOM) con descripción del proyecto,
estructura, comandos de web/backend/frontend, tests y variables de entorno.

## 1.6 Seguridad del backend

Crea `app/backend/.env` a partir de `app/backend/.env.example` y define:
```
DJANGO_SECRET_KEY=<clave-larga-y-aleatoria>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=api.loggia.cl,localhost,127.0.0.1
DB_NAME=loggia
DB_USER=loggia
DB_PASSWORD=<password-fuerte>
DB_HOST=localhost
DB_PORT=5432
CORS_ALLOWED_ORIGINS=https://loggia.cl,https://app.loggia.cl
```

Genera una clave con:
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

> `DEBUG=False` en producción es obligatorio. El default de `settings.py`
> (`django-insecure-change-me`) no debe usarse nunca en servidor.

## 1.7 CRUD de categorías en admin

✅ **Implementado.**

- Backend: `AdminCategoryDetailView` con `GET`/`PATCH`/`DELETE` en
  `/api/admin/menu/categories/<pk>/`.
- Panel Astro (`/admin` → pestaña "Gestión Menú QR"): sección "Categorías de la Carta"
  con crear, editar (nombre, icono, orden, activa) y eliminar.
- `DELETE` elimina también sus productos (`MenuItem.category` = `CASCADE`); el panel
  confirma antes de borrar.

## 1.8 Página 404 personalizada

✅ **Implementado.**

- Web raíz: `src/pages/404.astro` (con enlace a la home).
- App frontend: `app/frontend/src/pages/404.astro`.

## 1.9 Refresco del token JWT

✅ **Backend listo.** Endpoint `POST /api/auth/refresh/` usando `TokenRefreshView` de
SimpleJWT (devuelve un nuevo `access` a cambio del `refresh`).

**Pendiente (frontend):** las páginas aún no llaman a este endpoint automáticamente al
expirar el `access` (60 min); hoy redirigen a login. Ver `pendiente.md`.

## 1.10 Tests unitarios

✅ **Implementado.** `app/backend/core/tests.py` con 59 tests (modelos, serializers,
endpoints de auth/recompensas/admin/menú/reservas, y notificaciones con mock).

```bash
cd app/backend
python manage.py test core
```

> En producción, verifica que `python manage.py test` siga en verde tras cada cambio
> (ideal en CI).

---

# Parte 2 — Despliegue en Vultr

## 2.0 Preparación del VPS (una sola vez)

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y nginx git curl
sudo systemctl enable --now nginx
```

Firewall básico (opcional):
```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
```

---

## 2.1 Desplegar la WEB Astro (raíz)

### 2.1.1 Compilar

En tu máquina (o en el VPS si tienes Node):

```bash
npm install
npm run build
```

Genera la carpeta `dist/`. Súbela al VPS:

```bash
sudo mkdir -p /var/www/loggia-web
# desde tu máquina:
scp -r dist/* usuario@IP_VPS:/var/www/loggia-web/
```

### 2.1.2 Configurar Nginx

Crea `/etc/nginx/sites-available/loggia-web`:

```nginx
server {
    listen 80;
    server_name loggia.cl www.loggia.cl;

    root /var/www/loggia-web;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /menu/ {
        try_files $uri $uri/ /menu/index.html;
    }

    location ~* \.(js|css|png|jpg|jpeg|gif|svg|ico|woff2?)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

Actívalo y recarga:

```bash
sudo ln -s /etc/nginx/sites-available/loggia-web /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 2.1.3 SSL

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d loggia.cl -d www.loggia.cl
```

### 2.1.4 Redesplegar tras cambios

Repite build + subida y recarga Nginx (o automatiza con un script, ver §2.5).

---

## 2.2 Desplegar la APP FRONTEND Astro

### 2.2.1 Compilar

En `app/frontend`:

```bash
npm install
npm run build
```

Genera `app/frontend/dist/`. Súbela:

```bash
sudo mkdir -p /var/www/loggia-app
scp -r dist/* usuario@IP_VPS:/var/www/loggia-app/
```

### 2.2.2 Configurar Nginx

Crea `/etc/nginx/sites-available/loggia-app`:

```nginx
server {
    listen 80;
    server_name app.loggia.cl;

    root /var/www/loggia-app;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

Actívalo, recarga y certificado:

```bash
sudo ln -s /etc/nginx/sites-available/loggia-app /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d app.loggia.cl
```

---

## 2.3 Desplegar el BACKEND Django

### 2.3.1 Subir el código

```bash
sudo mkdir -p /var/www/loggia-backend
# desde tu máquina (excluye venv, __pycache__, db.sqlite3):
scp -r app/backend/* usuario@IP_VPS:/var/www/loggia-backend/
```

### 2.3.2 Entorno Python

```bash
cd /var/www/loggia-backend
sudo apt install -y python3-venv python3-pip
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

### 2.3.3 Configurar `.env`

Crea `/var/www/loggia-backend/.env` con los valores de §1.6.

### 2.3.4 Base de datos PostgreSQL

```bash
sudo apt install -y postgresql postgresql-contrib
sudo -u postgres psql -c "CREATE DATABASE loggia;"
sudo -u postgres psql -c "CREATE USER loggia WITH PASSWORD 'tu_password_fuerte';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE loggia TO loggia;"
sudo -u postgres psql -d loggia -c "GRANT ALL ON SCHEMA public TO loggia;"
```

> Ajusta `DB_NAME`, `DB_USER`, `DB_PASSWORD` en `.env` con estos valores.

### 2.3.5 Migraciones y datos iniciales

```bash
cd /var/www/loggia-backend
source venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed_menu        # opcional: carga el menú de ejemplo
python manage.py createsuperuser  # crea tu cuenta admin
```

### 2.3.6 Servicio systemd (Gunicorn)

Crea `/etc/systemd/system/loggia.service`:

```ini
[Unit]
Description=Bar Loggia Django backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/loggia-backend
Environment="PATH=/var/www/loggia-backend/venv/bin"
ExecStart=/var/www/loggia-backend/venv/bin/gunicorn config.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 3 \
    --threads 2 \
    --timeout 60
Restart=always

[Install]
WantedBy=multi-user.target
```

Actívalo:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now loggia
sudo systemctl status loggia
```

### 2.3.7 Nginx proxy para la API

Crea `/etc/nginx/sites-available/loggia-api`:

```nginx
server {
    listen 80;
    server_name api.loggia.cl;

    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /var/www/loggia-backend/static/;
    }
}
```

Actívalo y certificado:

```bash
sudo ln -s /etc/nginx/sites-available/loggia-api /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d api.loggia.cl
```

---

## 2.4 Orden recomendado de despliegue

1. Backend Django (migraciones + superuser + servicio).
2. Verifica la API: `curl https://api.loggia.cl/api/menu/` debe devolver JSON.
3. Compila y despliega la web Astro **con `PUBLIC_API_URL` apuntando a producción**.
4. Compila y despliega la app frontend igual.
5. Verifica los tres dominios con SSL y en móvil.

---

## 2.5 Script de redeploy opcional

Crea `deploy.sh` (ajusta rutas y usuario):

```bash
#!/usr/bin/env bash
set -euo pipefail

VPS="usuario@IP_VPS"

# 1. Web Astro
echo "==> Build web"
npm run build
echo "==> Upload web"
scp -r dist/* "$VPS:/var/www/loggia-web/"

# 2. App frontend
echo "==> Build app"
(cd app/frontend && npm run build)
echo "==> Upload app"
scp -r app/frontend/dist/* "$VPS:/var/www/loggia-app/"

# 3. Backend
echo "==> Upload backend"
rsync -av --exclude venv --exclude __pycache__ --exclude db.sqlite3 \
  app/backend/ "$VPS:/var/www/loggia-backend/"

echo "==> Migrate + reload"
ssh "$VPS" "cd /var/www/loggia-backend && source venv/bin/activate && \
  python manage.py migrate && python manage.py collectstatic --noinput && \
  sudo systemctl restart loggia && sudo systemctl reload nginx"

echo "Done."
```

---

## 2.6 Verificación final

| Check | Comando / acción |
| --- | --- |
| Web carga | `https://loggia.cl` |
| Menú QR carga datos | `https://loggia.cl/menu` (debe listar productos) |
| App carga | `https://app.loggia.cl` |
| API responde | `curl https://api.loggia.cl/api/menu/` |
| Admin login | `https://app.loggia.cl/admin` |
| SSL activo | los 3 dominios muestran candado |
| Recompensas | registrar/crear cuenta y reclamar una visita en `/dashboard` |
