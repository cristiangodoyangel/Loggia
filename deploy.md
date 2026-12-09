# Guía de Despliegue en Vultr — Club Loggia

Paso a paso para desplegar el proyecto completo en un VPS de Vultr.

El proyecto tiene **3 piezas**:

1. **Web marketing (raíz)** — Astro estático. Dominio `loggia.cl`.
2. **App frontend** — Astro estático (club, dashboard, admin, menú QR). Dominio `app.loggia.cl`.
3. **Backend** — Django REST Framework + Gunicorn + PostgreSQL. Dominio `api.loggia.cl`.

> **Supuestos** (ajústalos a tu entorno real):
> - VPS Vultr con Ubuntu 22.04 LTS.
> - Dominios: `loggia.cl`, `app.loggia.cl`, `api.loggia.cl` (subdominios).
> - Nginx como servidor/proxy, Gunicorn para Django, PostgreSQL como base de datos.
> - Todo se sube a `/var/www/`.

---

## 1. Checklist pre-deploy

Antes de desplegar, completa los pendientes. Detalle en [`pendiente.md`](pendiente.md).

- [ ] **Datos legales**: nombre legal y RUT en `/terminos` (web y app). Revisar el texto de la política con un abogado.
- [ ] **Datos reales** en `src/config/site.ts`: teléfono, WhatsApp, email, dirección, coordenadas, redes (ya están con datos reales, confirmar).
- [ ] **Backend `.env`** de producción (ver §3.3).
- [ ] **Correo**: Zoho Mail (SMTP transaccional) + Brevo (`BREVO_API_KEY`) para marketing.
- [ ] **Cron de cumpleaños**: programar `send_birthday_discounts` diario (ver §3.8).
- [ ] **Notificaciones de reservas** (opcional): activar email/WhatsApp si se quiere.
- [x] **Refresco JWT automático**: implementado (`authFetch` en web y app).

---

## 2. Variables de entorno (se inyectan en build)

Los frontends Astro leen `.env.production` al hacer `npm run build`.

- **Web raíz** — `.env.production`:
  ```
  PUBLIC_API_URL=https://api.loggia.cl/api
  PUBLIC_APP_URL=https://app.loggia.cl
  ```
- **App frontend** — `app/frontend/.env.production`:
  ```
  PUBLIC_API_URL=https://api.loggia.cl/api
  ```

> `PUBLIC_APP_URL` es el enlace "Club Recompensas" del menú de la web hacia la app.
> Recuerda: si cambias estas variables, debes **recompilar** (`npm run build`).

---

## 3. Backend Django

### 3.1 Subir el código

```bash
sudo mkdir -p /var/www/loggia-backend
# desde tu máquina (excluye venv, __pycache__, db.sqlite3):
rsync -av --exclude venv --exclude __pycache__ --exclude db.sqlite3 \
  app/backend/ usuario@IP_VPS:/var/www/loggia-backend/
```

### 3.2 Entorno Python

```bash
cd /var/www/loggia-backend
sudo apt install -y python3-venv python3-pip
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

> `gunicorn` se instala aparte (no está en `requirements.txt`).
> Si activas notificaciones WhatsApp, descomenta `twilio` en `requirements.txt` y reinstala.

### 3.3 Configurar `.env`

Crea `/var/www/loggia-backend/.env` (usa `.env.example` como base):

```
DJANGO_SECRET_KEY=<clave-larga-y-aleatoria>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=api.loggia.cl,localhost,127.0.0.1
DB_NAME=loggia
DB_USER=loggia
DB_PASSWORD=<password-fuerte>
DB_HOST=localhost
DB_PORT=5432
CORS_ALLOWED_ORIGINS=https://loggia.cl,https://www.loggia.cl,https://app.loggia.cl

# Email transaccional (Zoho Mail SMTP) - reservas y notificaciones al bar
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.zoho.com
EMAIL_PORT=465
EMAIL_USE_TLS=False
EMAIL_USE_SSL=True
EMAIL_HOST_USER=contacto@loggia.cl
EMAIL_HOST_PASSWORD=<contraseña-de-app-de-zoho>
DEFAULT_FROM_EMAIL=contacto@loggia.cl

# Marketing (Brevo) - promociones, cumpleaños, envío masivo
BREVO_API_KEY=<api-key-de-brevo>
BREVO_SENDER_EMAIL=contacto@loggia.cl
BREVO_SENDER_NAME=Club Loggia

# URL pública de la API (enlaces absolutos, p. ej. unsubscribe)
PUBLIC_API_URL=https://api.loggia.cl/api
```

Genera la clave con:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

> `DEBUG=False` es obligatorio en producción. Nunca uses el `SECRET_KEY` default.

### 3.3.1 DNS en Vultr

El DNS de `loggia.cl` se gestiona en **Vultr** (`ns1.vultr.com` / `ns2.vultr.com`). En
NIC Chile los nameservers deben ser solo esos dos (no Cloudflare, no registros de
verificación).

Registros en la zona DNS de Vultr:

```
A     @        <IP_VPS>
A     www      <IP_VPS>
A     app      <IP_VPS>
A     api      <IP_VPS>
MX    @        10 mx.zoho.com
MX    @        20 mx2.zoho.com
MX    @        50 mx3.zoho.com
TXT   @        "v=spf1 include:zoho.com ~all"
TXT   @        "zoho-verification=zb91737438.zmverify.zoho.com"
TXT   zmail._domainkey  "<valor DKIM que entrega Zoho>"
```

> ⚠️ `zoho-verification` es un registro **TXT**, no un nameserver. No lo pongas en el campo
> "Nombre de Servidor" de NIC Chile.

### 3.4 Base de datos PostgreSQL

```bash
sudo apt install -y postgresql postgresql-contrib
sudo -u postgres psql -c "CREATE DATABASE loggia;"
sudo -u postgres psql -c "CREATE USER loggia WITH PASSWORD '<password-fuerte>';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE loggia TO loggia;"
sudo -u postgres psql -d loggia -c "GRANT ALL ON SCHEMA public TO loggia;"
```

> Los valores de `DB_*` en `.env` deben coincidir con lo creado aquí.

### 3.5 Migraciones y datos iniciales

```bash
cd /var/www/loggia-backend
source venv/bin/activate
python manage.py migrate
python manage.py seed_menu          # carga la carta real desde menu_real.json
python manage.py collectstatic --noinput
python manage.py createsuperuser    # cuenta admin (staff) para /admin
```

> El menú se auto-siembra si está vacío; `seed_menu --reset` fuerza recargar la carta.
> `migrate` aplica las migraciones hasta `0011` (consentimiento de marketing +
> `Campaign`/`EmailLog`/`Coupon` en `0009`, y `Flyer` en `0010`/`0011`).

### 3.6 Servicio systemd (Gunicorn)

Crea `/etc/systemd/system/loggia.service`:

```ini
[Unit]
Description=Club Loggia Django backend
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

### 3.7 Nginx proxy para la API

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

Actívalo:

```bash
sudo ln -s /etc/nginx/sites-available/loggia-api /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

### 3.8 Cron de cumpleaños (marketing)

Envía automáticamente el descuento de cumpleaños a los usuarios con
`marketing_consent=True` que cumplen ese día. Añade a `crontab`:

```bash
sudo crontab -e
```

```cron
0 12 * * * cd /var/www/loggia-backend && venv/bin/python manage.py send_birthday_discounts >> /var/log/loggia-birthday.log 2>&1
```

> Las promociones puntuales se envían desde el panel `/admin` (pestaña *Marketing*)
> o con `python manage.py send_promotion --subject "..." --body "..."`.

---

## 4. Web marketing (Astro, raíz)

### 4.1 Compilar

En la raíz del repo (o en tu máquina con Node):

```bash
npm install
npm run build
```

Genera la carpeta `dist/`.

### 4.2 Subir `dist/`

```bash
sudo mkdir -p /var/www/loggia-web
scp -r dist/* usuario@IP_VPS:/var/www/loggia-web/
```

### 4.3 Nginx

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

    location ~* \.(js|css|png|jpg|jpeg|gif|svg|ico|webp|woff2?)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

Actívalo:

```bash
sudo ln -s /etc/nginx/sites-available/loggia-web /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

---

## 5. App frontend (Astro)

### 5.1 Compilar

En `app/frontend`:

```bash
npm install
npm run build
```

Genera `app/frontend/dist/`.

### 5.2 Subir `dist/`

```bash
sudo mkdir -p /var/www/loggia-app
scp -r app/frontend/dist/* usuario@IP_VPS:/var/www/loggia-app/
```

### 5.3 Nginx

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

    location ~* \.(js|css|png|jpg|jpeg|gif|svg|ico|webp|woff2?)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

Actívalo:

```bash
sudo ln -s /etc/nginx/sites-available/loggia-app /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

---

## 6. SSL (certbot)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d loggia.cl -d www.loggia.cl
sudo certbot --nginx -d app.loggia.cl
sudo certbot --nginx -d api.loggia.cl
```

> Certbot edita los `server` de Nginx y activa la redirección `http → https`.

---

## 7. Orden recomendado de despliegue

1. Backend Django (código + `.env` + Postgres + migrate + seed + superuser + systemd + Nginx).
2. Verifica la API: `curl https://api.loggia.cl/api/menu/` → debe devolver JSON.
3. Compila y sube la **web** con `.env.production` correcto.
4. Compila y sube la **app** con `.env.production` correcto.
5. SSL en los 3 dominios.
6. Programa el cron de cumpleaños (§3.8).
7. Verifica todo (ver §9).

---

## 8. Despliegue CI/CD (GitHub Actions + `deploy.sh`)

El despliegue es **git-based**: hacés `git push` desde local, y GitHub Actions se conecta
por SSH al VPS para ejecutar `deploy.sh` (que hace `git pull` + build + restart).

Flujo:

```
Local: git push origin main
  → GitHub Actions (.github/workflows/deploy.yml)
    → SSH al VPS
      → /var/www/loggia/deploy.sh  (git pull + build web/app + backend + restart)
```

### 8.1 Layout en el VPS (mono-repo)

Un solo clone del monorepo en `/var/www/loggia`:

| Ruta | Qué es |
| --- | --- |
| `/var/www/loggia/` | Web raíz (Astro) → `dist/` |
| `/var/www/loggia/app/frontend/` | App Astro → `dist/` |
| `/var/www/loggia/app/backend/` | Django + `venv/` + `.env` |

> Nginx apunta a `/var/www/loggia/dist/` (web) y
> `/var/www/loggia/app/frontend/dist/` (app). El `systemd` de gunicorn usa
> `WorkingDirectory=/var/www/loggia/app/backend`.

### 8.2 Setup inicial en el VPS (una sola vez)

```bash
# Dependencias
sudo apt update
sudo apt install -y git python3-venv python3-pip

# Node.js 18+ (necesario para compilar Astro)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Clonar el repo
sudo mkdir -p /var/www
sudo chown $USER /var/www
git clone https://github.com/cristiangodoyangel/Loggia.git /var/www/loggia
```

> Si el repo es **privado**, cloná con un token o configurá una deploy key SSH en GitHub.

Crea el `.env` del backend (secretos, **no versionado**):

```bash
cd /var/www/loggia/app/backend
cp .env.example .env
nano .env   # SECRET_KEY, DB_*, SMTP Zoho, Twilio, Brevo
```

Primera compilación + migraciones:

```bash
cd /var/www/loggia
npm ci && npm run build
cd app/frontend && npm ci && npm run build
cd ../backend && python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt gunicorn
python manage.py migrate
python manage.py seed_menu
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

### 8.3 Usuario de deploy + sudo sin password

Crea un usuario `deploy` con sudo sin password para `systemctl`/`nginx`:

```bash
sudo adduser deploy
sudo usermod -aG sudo deploy
sudo visudo   # añade:
deploy ALL=(ALL) NOPASSWD: /bin/systemctl restart loggia, /bin/systemctl reload nginx
```

Da permisos al repo para el usuario `deploy`:

```bash
sudo chown -R deploy:deploy /var/www/loggia
sudo chmod +x /var/www/loggia/deploy.sh
```

### 8.4 Llave SSH para GitHub Actions

1. Generá una llave dedicada (en tu máquina):

```bash
ssh-keygen -t ed25519 -C "github-deploy" -f ~/.ssh/loggia_deploy
```

2. Añadí la **pública** (`~/.ssh/loggia_deploy.pub`) a `/home/deploy/.ssh/authorized_keys` en el VPS.
3. Copiá la **privada** (`~/.ssh/loggia_deploy`) a un **GitHub Secret**.

### 8.5 GitHub Secrets

En el repo → **Settings → Secrets and variables → Actions → New repository secret**:

| Secret | Valor |
| --- | --- |
| `VPS_HOST` | IP del VPS (ej. `149.28.x.x`) |
| `VPS_USER` | `deploy` |
| `VPS_SSH_KEY` | contenido de la llave privada `loggia_deploy` |

### 8.6 `deploy.sh` (en la raíz del repo)

```bash
#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/var/www/loggia"
cd "$APP_DIR"

echo "==> Pulling latest code"
git pull origin main

echo "==> Building web (root)"
npm ci
npm run build

echo "==> Building app frontend"
cd "$APP_DIR/app/frontend"
npm ci
npm run build

echo "==> Updating backend"
cd "$APP_DIR/app/backend"
if [ ! -d venv ]; then
  python3 -m venv venv
fi
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
python manage.py migrate
python manage.py collectstatic --noinput

echo "==> Restarting services"
sudo systemctl restart loggia
sudo systemctl reload nginx

echo "==> Deploy complete"
```

> Tras cada `git push origin main`, el workflow corre este script en el VPS.
> También podés dispararlo manualmente desde la pestaña *Actions* (`workflow_dispatch`).

---

## 9. Verificación final

| Check | Acción / comando |
| --- | --- |
| Web carga | `https://loggia.cl` |
| Menú QR carga datos | `https://loggia.cl/menu` (lista categorías y productos) |
| Formulario de reserva | Enviar una reserva y verla en Django admin `/admin/` |
| App carga | `https://app.loggia.cl` |
| Admin panel | `https://app.loggia.cl/admin` (loguear con cuenta `is_staff`) |
| API responde | `curl https://api.loggia.cl/api/menu/` |
| SSL | Los 3 dominios muestran candado |
| Recompensas | Registrar cuenta, habilitar registro en `/admin`, reclamar visita en `/dashboard` |
| Marketing | Crear y enviar una campaña desde `/admin` → pestaña *Marketing* |
| Cumpleaños | `python manage.py send_birthday_discounts` (usuario que cumpla hoy + `marketing_consent=True`) |
| Unsubscribe | `https://api.loggia.cl/api/unsubscribe/<token>/` devuelve página de baja |
| Tests | `cd app/backend && python manage.py test core` (66 tests) |
| Términos | `https://loggia.cl/terminos` y `https://app.loggia.cl/terminos` |
