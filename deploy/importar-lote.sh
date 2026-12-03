#!/bin/sh
# Importa no banco as 12 sessões da coleta (applications/dados/lote-2026-11.csv)
# e os sopros sem álcool de 27/11 (ml/data/raw/sessions), para a aba Análise ter dados. Roda dentro do container do ingestor, sem venv.
#   sh deploy/importar-lote.sh        # Compose local
#   sh deploy/importar-lote.sh prod   # VM (docker-compose.prod.yml)
# É seguro repetir: sessão já importada é só contada.
set -eu
cd "$(dirname "$0")/.."

compose="docker-compose.yml"
[ "${1:-}" = "prod" ] && compose="docker-compose.prod.yml"

docker compose -f "$compose" run --rm --no-deps \
  -v "$PWD:/repo" -w /repo/applications ingestor \
  sh -c '
    pip install -q --disable-pip-version-check numpy pandas &&
    python -m coleta.lote &&
    for f in /repo/ml/data/raw/sessions/2026-11-27_p0*_sopro_sem_alcool_*.csv; do
      p=$(basename "$f" | cut -d_ -f2)
      python -m coleta.importador "$f" --caso clean_breath --participante "$p" 2>&1 | sed "s|^|$(basename "$f"): |"
    done
  '
