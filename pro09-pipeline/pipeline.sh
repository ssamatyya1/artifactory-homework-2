#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
version=${1:?Укажите версию}
echo "1. Публикация $version"
../pro02-publish/publish.sh "$version"
echo "2. Развертывание"
../pro03-deploy/deploy.sh
echo "3. Проверка"
actual=$(cat ../pro03-deploy/deploy/VERSION)
if [[ $actual != "$version" ]]; then
  echo "Ошибка: ожидалась $version, получена $actual" >&2
  exit 1
fi
echo "В продуктиве версия $actual"

