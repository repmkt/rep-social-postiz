#!/usr/bin/env bash
# Atualiza o REP Social para uma versão nova do Postiz e gera a imagem com a marca REP.
# Uso: rep/atualizar.sh <tag-do-postiz> [n]   (ex.: rep/atualizar.sh v2.27.0 1)
# Depois: rep/deploy/subir.sh <tag-do-postiz>-rep<n>
set -euo pipefail
cd "$(dirname "$0")/.."
TAG="${1:?informe a tag do Postiz, ex.: v2.27.0}"
N="${2:-1}"
git diff --quiet || { echo "há alterações não commitadas; commite antes"; exit 1; }
git fetch upstream --tags
git checkout -B "rep-$TAG" "$TAG"
# traz só a pasta rep/ (assets, scripts e deploy) da branch rep atual
git checkout rep -- rep
python3 rep/aplicar-marca.py
git add -A && git commit -m "REP Social: marca da REP sobre o Postiz $TAG"
docker build -f Dockerfile.dev --build-arg NEXT_PUBLIC_VERSION="$TAG-rep$N" -t "rep-social:$TAG-rep$N" .
echo "Imagem rep-social:$TAG-rep$N pronta. Confira e, se estiver ok: git branch -f rep HEAD && git push origin rep"
