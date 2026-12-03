#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ -e .env ]; then
  echo 'Existing .env preserved; refusing to overwrite.'
  exit 1
fi
umask 077
{
  printf 'POSTGRES_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 32)"
  printf 'POSTGRES_APP_PASSWORD=%s\n' "$(openssl rand -hex 32)"
  printf 'JWT_SECRET_KEY=%s\n' "$(openssl rand -hex 48)"
  printf 'HTTP_BIND=127.0.0.1\n'
} > .env
chmod 600 .env
echo 'Local secrets created without displaying values.'
