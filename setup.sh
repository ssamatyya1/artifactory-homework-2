#!/usr/bin/env bash
# Только для нового изолированного проекта Compose на раннере.
set -euo pipefail
export DB_PASSWORD=$(openssl rand -hex 24)
echo "DB_PASSWORD=$DB_PASSWORD" > .env
mkdir -p jcr-keys
openssl rand -hex 32 > jcr-keys/master.key
docker compose create
conf=/var/opt/jfrog/artifactory/etc/artifactory
docker compose run --rm -T --no-deps --entrypoint sh artifactory -c 'mkdir -p "$1"; cat > "$1/artifactory.config.import.yml"' sh "$conf" <<'YAML'
OnboardingConfiguration:
  repoTypes:
    - maven
    - generic
YAML
docker compose up -d --wait --wait-timeout 420
base=http://localhost:8081/artifactory
api() { curl --fail-with-body -sS -u "admin:$ART_PASSWORD" "$@"; }
api "$base/api/system/version" | jq .version
api "$base/api/repositories" | jq -r '.[]|[.key,.type,.packageType]|@tsv'
docker compose exec -T artifactory cat "$conf/artifactory.repository.config.latest.json" > "$RUNNER_TEMP/repos.json"
jq 'to_entries[] | .value | if type=="object" then .[] else .[] end | {key,packageType,repoType,type,packageTypeConfig,fields:(.repoTypeConfig|keys)}' "$RUNNER_TEMP/repos.json"
api -w '%{http_code}' -X PUT -H 'Content-Type: application/json' -d '{"email":"dev@example.com","password":"'"$(openssl rand -hex 16)"'Aa1!","admin":false}' "$base/api/security/users/developer"

