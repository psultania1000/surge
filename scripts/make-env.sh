#!/bin/sh
# Create .env with random local passwords. Never overwrites an existing file.
set -eu
cd "$(dirname "$0")/.."
if [ -e .env ]; then echo ".env already exists, leaving it alone"; exit 0; fi
secret() { openssl rand -hex 16; }
umask 077
cat > .env <<EOF
POSTGRES_PASSWORD=$(secret)
RABBITMQ_PASSWORD=$(secret)
GRAFANA_PASSWORD=$(secret)
EOF
echo "Created .env"
