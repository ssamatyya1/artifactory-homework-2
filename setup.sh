#!/usr/bin/env bash
# Только для нового изолированного проекта Compose на раннере.
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true ]]
[[ -n ${RUNNER_TEMP:-} && -n ${GITHUB_ENV:-} && ! -e .env ]]
umask 077
export ART_PASSWORD="$(openssl rand -hex 24)Aa2!"
echo "::add-mask::$ART_PASSWORD"
echo "ART_PASSWORD=$ART_PASSWORD" >> "$GITHUB_ENV"
export DB_PASSWORD=$(openssl rand -hex 24)
echo "DB_PASSWORD=$DB_PASSWORD" > .env
mkdir -p jcr-keys
openssl rand -hex 32 > jcr-keys/master.key
chmod 644 jcr-keys/master.key
docker compose create
printf 'admin@*=%s\n' "$ART_PASSWORD" | docker compose run --rm -T --no-deps --user 1030:1030 --entrypoint sh artifactory -c '
  set -e
  umask 077
  cd /var/opt/jfrog/artifactory/etc
  mkdir -p access
  cat > access/bootstrap.creds
  chmod 600 access/bootstrap.creds'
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

