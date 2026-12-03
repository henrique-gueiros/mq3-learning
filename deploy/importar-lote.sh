#!/bin/sh
# Importa no banco as 12 sessões da coleta (applications/dados/lote-2026-11.csv),
# para a aba Análise ter dados. Roda dentro do container do ingestor, sem venv.
#   sh deploy/importar-lote.sh        # Compose local
#   sh deploy/importar-lote.sh prod   # VM (docker-compose.prod.yml)
# É seguro repetir: sessão já importada é só contada.
set -eu
cd "$(dirname "$0")/.."

compose="docker-compose.yml"
[ "${1:-}" = "prod" ] && compose="docker-compose.prod.yml"

docker compose -f "$compose" run --rm --no-deps \
  -v "$PWD:/repo" -w /repo/applications ingestor \
  sh -c "pip install -q --disable-pip-version-check numpy pandas && python -m coleta.lote"
