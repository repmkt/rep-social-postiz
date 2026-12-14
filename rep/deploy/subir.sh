#!/usr/bin/env bash
# Sobe ou atualiza o REP Social na VPS (produção, https://social.reptools.com.br).
# Uso: rep/deploy/subir.sh <tag-da-imagem>   (ex.: v2.26.4-rep2)
set -euo pipefail
cd "$(dirname "$0")"
export REP_SOCIAL_TAG="${1:?informe a tag da imagem, ex.: v2.26.4-rep2}"
SEGREDOS="$HOME/.rep-server/rep-social.env"
PUBLICO="$(pwd)/publico.env"
[ -f "$SEGREDOS" ] || { echo "faltam os segredos em $SEGREDOS"; exit 1; }
# foto do login: sem a foto licenciada, usa o fundo preto do repositório
mkdir -p privado
[ -f privado/rep-social-login-fundo.jpg ] || cp ../marca/rep-social-login-fundo.jpg privado/
docker image inspect "rep-social:$REP_SOCIAL_TAG" >/dev/null
docker compose -f docker-compose.yml --env-file "$PUBLICO" --env-file "$SEGREDOS" up -d
echo "aguardando o app responder..."
for _ in $(seq 1 60); do
  if curl -s -m 5 http://127.0.0.1:4007/api/auth/can-register | grep -q '"register"'; then
    docker compose -f docker-compose.yml --env-file "$PUBLICO" --env-file "$SEGREDOS" ps --format 'table {{.Name}}\t{{.Status}}'
    echo "REP Social no ar com rep-social:$REP_SOCIAL_TAG"
    exit 0
  fi
  sleep 5
done
echo "o app não respondeu em 5 minutos; veja: docker logs rep-social"; exit 1
