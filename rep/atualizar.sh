#!/usr/bin/env bash
# Atualiza o REP Social para uma versão nova do Postiz e gera a imagem com a marca REP.
# Uso: rep/atualizar.sh <tag-do-postiz> [n]   (ex.: rep/atualizar.sh v2.27.0 1)
# Resultado: branch rep-<tag> com a marca aplicada e imagem rep-social:<tag>-rep<n>.
# Depois de conferir: rep/deploy/subir.sh <tag>-rep<n>, e publique o código
# (AGPL): git push origin rep-<tag> e torne-a a branch "rep" (git branch -f rep; git push --force-with-lease origin rep).
set -euo pipefail
cd "$(dirname "$0")/.."
TAG="${1:?informe a tag do Postiz, ex.: v2.27.0}"
N="${2:-1}"
[ -z "$(git status --porcelain)" ] || { echo "há alterações ou arquivos novos não commitados; resolva antes"; exit 1; }
git rev-parse --verify --quiet "refs/heads/rep-$TAG" >/dev/null && { echo "a branch rep-$TAG já existe"; exit 1; }
git fetch upstream --tags
git checkout -b "rep-$TAG" "$TAG"
# traz só a pasta rep/ (assets, scripts e deploy) da branch rep atual
git checkout rep -- rep
python3 rep/aplicar-marca.py
git add rep apps libraries
git commit -m "REP Social: marca da REP sobre o Postiz $TAG"
docker build -f Dockerfile.dev --build-arg NEXT_PUBLIC_VERSION="$TAG-rep$N" -t "rep-social:$TAG-rep$N" .
echo "Imagem rep-social:$TAG-rep$N pronta."
