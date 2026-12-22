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
KEEP=2
total=$(printf '%s\n' "$versions" | awk 'NF{n++} END{print n+0}')
echo "Найдено версий: $total. Оставляем $KEEP."
if (( total > KEEP )); then
  while read -r v; do
    curl -fsS "${auth[@]}" -X DELETE -o /dev/null "$ART_URL/$REPO/myapp/$v/"
    echo "Удалено: $v"
  done < <(head -n "$((total - KEEP))" <<< "$versions")
fi
curl -fsS "${auth[@]}" "$ART_URL/api/storage/$REPO/myapp/" | jq -br '.children[].uri' | sort -V
