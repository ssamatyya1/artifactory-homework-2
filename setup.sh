#!/usr/bin/env bash
# Только для нового изолированного проекта Compose на раннере.
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true ]]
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
python3 configure.py < "$RUNNER_TEMP/repos.json" > "$RUNNER_TEMP/import.json"
docker compose exec -T artifactory sh -c 'cd "$1"; cp artifactory.config.latest.xml artifactory.config.import.xml; cat > artifactory.repository.config.import.json' sh "$conf" < "$RUNNER_TEMP/import.json"
docker compose restart artifactory
docker compose up -d --wait --wait-timeout 420
api "$base/api/repositories" | jq -r '.[]|[.key,.type,.packageType]|@tsv'

