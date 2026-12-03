#!/bin/sh
# Pede o certificado de soproseguro.com.br e sobe a tela em HTTPS.
# Rode na EC2, com a sessão do lab aberta e a porta 80 liberada:
#   sudo sh deploy/https.sh
# O certificado vale 90 dias. Antes de vencer, com o lab aberto:
#   sudo sh deploy/https.sh renovar
# O arquivo deploy/letsencrypt fica só na VM. Não entra no git.
set -eu
cd "$(dirname "$0")/.."

dominio=soproseguro.com.br
certs="deploy/letsencrypt/live/${dominio}/fullchain.pem"
mkdir -p deploy/letsencrypt

emitir() {
  docker compose -f docker-compose.prod.yml stop frontend
  if ! docker run --rm -p 80:80 \
    -v "$PWD/deploy/letsencrypt:/etc/letsencrypt" \
    certbot/certbot certonly --standalone --preferred-challenges http \
    -d "$dominio" -d "www.${dominio}" \
    --agree-tos --non-interactive --register-unsafely-without-email
  then
    docker compose -f docker-compose.prod.yml start frontend
    echo "O certificado não saiu. A tela voltou no HTTP." >&2
    exit 1
  fi
}

if [ "${1:-}" = "renovar" ]; then
  docker compose -f docker-compose.prod.yml stop frontend
  if ! docker run --rm -p 80:80 \
    -v "$PWD/deploy/letsencrypt:/etc/letsencrypt" \
    certbot/certbot renew --standalone
  then
    docker compose -f docker-compose.prod.yml start frontend
    echo "A renovação falhou. A tela voltou com o certificado anterior." >&2
    exit 1
  fi
  docker compose -f docker-compose.prod.yml up -d frontend
  exit 0
fi

if [ ! -f "$certs" ]; then
  emitir
fi

docker compose -f docker-compose.prod.yml up -d frontend
