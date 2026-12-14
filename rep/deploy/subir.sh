#!/usr/bin/env bash
# Sobe ou atualiza o REP Social na VPS.
# Uso: rep/deploy/subir.sh <tag-da-imagem>   (ex.: v2.26.4-rep1)
set -euo pipefail
cd "$(dirname "$0")"
TAG="${1:?informe a tag da imagem, ex.: v2.26.4-rep1}"
SEGREDOS="$HOME/.rep-server/rep-social.env"
PUBLICO="$(pwd)/publico.env"
[ -f "$SEGREDOS" ] || { echo "faltam os segredos em $SEGREDOS"; exit 1; }
docker image inspect "rep-social:$TAG" >/dev/null
REP_SOCIAL_TAG="$TAG" docker compose --env-file "$PUBLICO" --env-file "$SEGREDOS" up -d
docker compose --env-file "$PUBLICO" --env-file "$SEGREDOS" ps --format 'table {{.Name}}\t{{.Status}}'
