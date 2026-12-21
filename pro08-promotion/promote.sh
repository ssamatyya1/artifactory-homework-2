#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PASSWORD="${ART_PASSWORD:?Задайте переменную ART_PASSWORD}"
ART_URL=${ART_URL:-http://localhost:8081/artifactory}
ART_USER=${ART_USER:-admin}
REPO=${REPO:-myapp-local}
[[ $REPO =~ ^[a-zA-Z0-9._-]+$ && $REPO != .* ]]
auth=(-u "$ART_USER:$PASSWORD")
REPO=myapp-dev-local ../pro02-publish/publish.sh 1.2.0
path=myapp/1.2.0/myapp-1.2.0.tar.gz
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl -fsS "${auth[@]}" "$ART_URL/myapp-dev-local/$path" -o "$tmp/dev"
dev=$(sha256sum "$tmp/dev" | cut -d' ' -f1)
curl -fsS "${auth[@]}" -T "$tmp/dev" -H "X-Checksum-Sha256: $dev" \
  "$ART_URL/myapp-prod-local/$path" -o /dev/null -w 'prod PUT: HTTP %{http_code}\n'
curl -fsS "${auth[@]}" "$ART_URL/myapp-prod-local/$path" -o "$tmp/prod"
prod=$(sha256sum "$tmp/prod" | cut -d' ' -f1)
echo "dev  SHA-256: $dev"
echo "prod SHA-256: $prod"
cmp "$tmp/dev" "$tmp/prod"
echo "Файлы идентичны"

