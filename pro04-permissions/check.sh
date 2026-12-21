#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
url="${ART_URL:?}/myapp-local/developer-test"
auth=(-u "developer:${DEV_PASSWORD:?}")
put=$(printf 'test\n' | curl -sS "${auth[@]}" -T - "$url/test.txt" -o /dev/null -w '%{http_code}')
echo "developer PUT: HTTP $put"
[[ $put == 201 ]]
del=$(curl -sS "${auth[@]}" -X DELETE "$url/test.txt" -o /dev/null -w '%{http_code}')
echo "developer DELETE: HTTP $del"
[[ $del == 403 ]]
curl -fsS -u "admin:${ART_PASSWORD:?}" -X DELETE "$url/" -o /dev/null -w 'admin DELETE: HTTP %{http_code}\n'

