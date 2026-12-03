#!/bin/sh
# Gera as senhas do MQTT e o arquivo deploy/passwd. Rode na raiz do repositório,
# uma vez, antes do compose de produção. Não imprime de novo uma senha que já
# está no .env.
set -eu
cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Criei .env a partir do exemplo. Troque POSTGRES_PASSWORD e LEITOR_PG_SENHA antes de subir."
fi

garantir() {
  chave="$1"
  valor="$2"
  if grep -q "^${chave}=." .env; then
    return
  fi
  grep -v "^${chave}=" .env > .env.tmp || true
  mv .env.tmp .env
  printf '%s=%s\n' "$chave" "$valor" >> .env
}

senha() {
  openssl rand -hex 16
}

garantir MQTT_PLACA_USUARIO placa
garantir MQTT_PLACA_SENHA "$(senha)"
garantir MQTT_SERVICOS_USUARIO servicos
garantir MQTT_SERVICOS_SENHA "$(senha)"
garantir MQTT_TELA_USUARIO tela
garantir MQTT_TELA_SENHA "$(senha)"

# shellcheck disable=SC1091
. ./.env

docker run --user 0 --rm -v "$PWD/deploy:/work" eclipse-mosquitto:2 \
  mosquitto_passwd -b -c /work/passwd "$MQTT_PLACA_USUARIO" "$MQTT_PLACA_SENHA"
docker run --user 0 --rm -v "$PWD/deploy:/work" eclipse-mosquitto:2 \
  mosquitto_passwd -b /work/passwd "$MQTT_SERVICOS_USUARIO" "$MQTT_SERVICOS_SENHA"
docker run --user 0 --rm -v "$PWD/deploy:/work" eclipse-mosquitto:2 \
  mosquitto_passwd -b /work/passwd "$MQTT_TELA_USUARIO" "$MQTT_TELA_SENHA"

# O Mosquitto recusa senha legível por qualquer um, e o processo do container é o uid 1883.
chmod 600 deploy/passwd
if [ "$(id -u)" -eq 0 ]; then
  chown 1883:1883 deploy/passwd
elif command -v sudo >/dev/null 2>&1; then
  sudo chown 1883:1883 deploy/passwd
fi

echo "Senhas no .env. A da placa (MQTT_PLACA_SENHA) vai no segredos.h da ESP32."
echo "Suba com: docker compose -f docker-compose.prod.yml up -d --build"
