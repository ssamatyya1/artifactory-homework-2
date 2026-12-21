#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
access=http://localhost:8082/access/api/v2
auth=(-u "admin:${ART_PASSWORD:?}")
dev="$(openssl rand -hex 18)Aa1!"
echo "::add-mask::$dev"
echo "DEV_PASSWORD=$dev" >> "$GITHUB_ENV"
jq -n --arg p "$dev" '{username:"developer",email:"dev@example.com",password:$p,admin:false,groups:[]}' |
  curl -fsS "${auth[@]}" -H 'Content-Type: application/json' --data-binary @- "$access/users" -o /dev/null -w 'Создание developer: HTTP %{http_code}\n'
curl --fail-with-body -sS "${auth[@]}" -H 'Content-Type: application/json' \
  --data-binary @myapp-dev.json "$access/permissions" -w '\nРазрешения: HTTP %{http_code}\n'

