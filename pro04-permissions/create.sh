#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
access=http://localhost:8082/access/api/v2
# Для API управления пользователями нужен Bearer, Basic используется только для выдачи токена.
token=$(curl --fail-with-body -sS -u "admin:${ART_PASSWORD:?}" \
  -d 'username=admin&scope=applied-permissions/user&expires_in=600' \
  http://localhost:8082/access/api/v1/tokens | jq -er .access_token)
echo "::add-mask::$token"
auth=(-H "Authorization: Bearer $token")
dev="$(openssl rand -hex 18)Aa1!"
echo "::add-mask::$dev"
echo "DEV_PASSWORD=$dev" >> "$GITHUB_ENV"
jq -n --arg p "$dev" '{username:"developer",email:"dev@example.com",password:$p,admin:false,groups:[]}' |
  curl --fail-with-body -sS "${auth[@]}" -H 'Content-Type: application/json' --data-binary @- "$access/users" -o "$RUNNER_TEMP/user.json" -w 'Создание developer: HTTP %{http_code}\n' || {
  jq '.errors // .error_description' "$RUNNER_TEMP/user.json"
  exit 1
}
curl --fail-with-body -sS "${auth[@]}" -H 'Content-Type: application/json' \
  --data-binary @myapp-dev.json "$access/permissions" -w '\nРазрешения: HTTP %{http_code}\n'

