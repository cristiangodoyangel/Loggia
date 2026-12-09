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
