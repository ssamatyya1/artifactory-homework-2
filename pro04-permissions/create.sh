#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
access=http://localhost:8082/access/api/v2
# Одноразовый токен нового стенда, без вывода секретов.
token=$(jq -er '.access_token // .token // .accessToken // (..|strings|select(length>100))' "$RUNNER_TEMP/access.json" | head -1)
echo "::add-mask::$token"
rm -f "$RUNNER_TEMP/access.json"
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
sleep 3

