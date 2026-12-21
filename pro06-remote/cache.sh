#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PASSWORD="${ART_PASSWORD:?Задайте переменную ART_PASSWORD}"
ART_URL=${ART_URL:-http://localhost:8081/artifactory}
ART_USER=${ART_USER:-admin}
REPO=${REPO:-myapp-local}
[[ $REPO =~ ^[a-zA-Z0-9._-]+$ && $REPO != .* ]]
auth=(-u "$ART_USER:$PASSWORD")
jar=junit/junit/4.13.2/junit-4.13.2.jar
for n in 1 2; do
  curl -fsS "${auth[@]}" "$ART_URL/maven-central/$jar" -o /dev/null \
    -w "Загрузка $n: HTTP %{http_code}, %{size_download} байт, %{time_total} с\n"
done
curl -fsS "${auth[@]}" "$ART_URL/api/storage/maven-central-cache/$jar" | jq '{repo,path,size}'

