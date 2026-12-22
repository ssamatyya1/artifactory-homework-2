#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PASSWORD="${ART_PASSWORD:?Задайте переменную ART_PASSWORD}"
ART_URL=${ART_URL:-http://localhost:8081/artifactory}
ART_USER=${ART_USER:-admin}
REPO=${REPO:-myapp-local}
[[ $REPO =~ ^[a-zA-Z0-9._-]+$ && $REPO != .* ]]
auth=(-u "$ART_USER:$PASSWORD")
versions=$(curl -fsS "${auth[@]}" "$ART_URL/api/storage/$REPO/myapp/" |
  jq -br '.children[] | select(.folder) | .uri | ltrimstr("/")' |
  awk '/^[0-9]+\.[0-9]+\.[0-9]+$/' | sort -V)
latest=$(tail -n 1 <<< "$versions")
[[ -n $latest ]] || { echo "Версий нет" >&2; exit 1; }
echo "Последняя версия: $latest"
file="myapp-$latest.tar.gz"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl -fsS "${auth[@]}" -o "$tmp/$file" "$ART_URL/$REPO/myapp/$latest/$file"
sha=$(curl -fsS "${auth[@]}" "$ART_URL/api/storage/$REPO/myapp/$latest/$file" | jq -ber .checksums.sha256)
echo "$sha  $tmp/$file" | sha256sum -c --status
tar -xzf "$tmp/$file" -C "$tmp" ./VERSION ./main.py
[[ $(cat "$tmp/VERSION") == "$latest" && -f $tmp/main.py && ! -L $tmp/main.py && ! -L $tmp/VERSION ]]
mkdir -p deploy
install -m 644 "$tmp/main.py" "$tmp/VERSION" deploy/
echo "Развернута версия: $(cat deploy/VERSION)"
