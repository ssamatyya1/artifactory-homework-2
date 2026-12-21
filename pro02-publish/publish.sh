#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
version=${1:?Укажите версию}
PASSWORD="${ART_PASSWORD:?Задайте переменную ART_PASSWORD}"
ART_URL=${ART_URL:-http://localhost:8081/artifactory}
ART_USER=${ART_USER:-admin}
REPO=${REPO:-myapp-local}
[[ $REPO =~ ^[a-zA-Z0-9._-]+$ && $REPO != .* ]]
auth=(-u "$ART_USER:$PASSWORD")
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 1
if [[ ! -s myapp/main.py || ! -s myapp/VERSION || $(cat myapp/VERSION) != "$version" ]]; then
  echo "Ошибка публикации: исходники версии $version не подготовлены" >&2
  exit 1
fi
file="myapp-$version.tar.gz"
tar -czf "$file" -C myapp .
digest=$(sha256sum "$file" | cut -d' ' -f1)
url="$ART_URL/$REPO/myapp/$version/$file"
code=$(curl -sS "${auth[@]}" -T "$file" -H "X-Checksum-Sha256: $digest" \
  -o /dev/null -w '%{http_code}' "$url")
if [[ $code != 201 ]]; then
  echo "Ошибка публикации: HTTP $code" >&2
  exit 1
fi
received=$(curl -fsS "${auth[@]}" "$url" | sha256sum | cut -d' ' -f1)
[[ $received == "$digest" ]] || { echo "Ошибка SHA-256" >&2; exit 1; }
echo "Опубликовано: $REPO/myapp/$version/$file (HTTP $code)"
echo "SHA-256 совпадает: $digest"

