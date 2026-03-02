#!/bin/bash
# One-time script to bootstrap Let's Encrypt certificates.
# Run this on EC2 BEFORE starting docker compose in production.
#
# Usage:
#   chmod +x init-letsencrypt.sh
#   ./init-letsencrypt.sh yourdomain.com you@example.com

set -e

DOMAIN=${1:-$DOMAIN}
EMAIL=${2:-$CERTBOT_EMAIL}

if [[ -z "$DOMAIN" || -z "$EMAIL" ]]; then
    echo "Usage: $0 <domain> <email>"
    exit 1
fi

# Replace DOMAIN placeholder in nginx.conf
sed -i "s/DOMAIN/$DOMAIN/g" "$(dirname "$0")/nginx.conf"

# Paths inside certbot volume
LIVE_PATH="/etc/letsencrypt/live/$DOMAIN"
DATA_PATH="./certbot"

# Create dummy cert so Nginx can start (it requires cert files to exist)
if [ ! -d "$DATA_PATH/conf/live/$DOMAIN" ]; then
    echo "### Creating dummy certificate for $DOMAIN ..."
    mkdir -p "$DATA_PATH/conf/live/$DOMAIN"
    docker compose run --rm --entrypoint "\
        openssl req -x509 -nodes -newkey rsa:2048 -days 1 \
        -keyout '/etc/letsencrypt/live/$DOMAIN/privkey.pem' \
        -out '/etc/letsencrypt/live/$DOMAIN/fullchain.pem' \
        -subj '/CN=localhost'" certbot
fi

# Start Nginx with dummy cert
echo "### Starting Nginx ..."
docker compose up -d nginx

# Wait for Nginx to be ready
sleep 3

# Delete dummy cert and request real one
echo "### Requesting Let's Encrypt certificate for $DOMAIN ..."
docker compose run --rm --entrypoint "\
    certbot certonly --webroot -w /var/www/certbot \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    -d $DOMAIN" certbot

# Reload Nginx with the real cert
echo "### Reloading Nginx ..."
docker compose exec nginx nginx -s reload

echo "### Done! Certificate issued for $DOMAIN"
echo "### Certbot auto-renews every 12h via the certbot service."
