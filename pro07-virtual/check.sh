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
curl -fsS "${auth[@]}" "$ART_URL/myapp-all/$jar" -o /dev/null \
  -w 'myapp-all: HTTP %{http_code}, %{size_download} байт\n'

