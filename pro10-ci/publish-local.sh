#!/usr/bin/env bash
set -euo pipefail
# Запуск в каталоге с распакованным артефактом GitHub Actions.
version=${1:?Укажите номер сборки}
[[ $version =~ ^[0-9]+$ ]]
file="myapp-$version.tar.gz"
[[ -f "$file" && "$(tar -xOzf "$file" ./VERSION)" == "$version" ]]
base=${ART_URL:-http://localhost:8081/artifactory}
auth=(-u "${ART_USER:-developer}:${ART_PASSWORD:?}")
url="$base/myapp-local/myapp/$version/$file"
sum=$(sha256sum "$file" | cut -d' ' -f1)
echo "Сборка GitHub Actions: $file"
echo "SHA-256 до загрузки: $sum"
code=$(curl -sS -o /dev/null -w '%{http_code}' "${auth[@]}" \
  -H "X-Checksum-Sha256: $sum" -T "$file" "$url")
echo "PUT $url"
echo "HTTP $code"
[[ $code == 201 ]]
received=$(curl -fsS "${auth[@]}" "$url" | sha256sum | cut -d' ' -f1)
echo "SHA-256 после загрузки: $received"
[[ "$sum" == "$received" ]]
