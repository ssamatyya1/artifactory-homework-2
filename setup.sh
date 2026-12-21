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
if [[ ${LAB_PERMISSIONS:-no} == yes ]]; then
  docker compose exec -T artifactory sh -ec '
    cd /var/opt/jfrog/artifactory
    mkdir -p bootstrap/etc/access/keys
    echo "{}" > bootstrap/etc/access/keys/generate.token.json
    echo "{}" > etc/access/keys/generate.token.json'
fi
docker compose restart artifactory
if [[ ${LAB_PERMISSIONS:-no} == yes ]]; then
  # Файл выдается Access на минуту. Его содержимое не попадает в журнал.
  docker compose exec -T artifactory sh -ec '
    for i in $(seq 1 155); do
      f=/var/opt/jfrog/artifactory/etc/access/keys/token.json
      if test -s "$f"; then cat "$f"; exit 0; fi
      sleep 1
    done
    exit 1' > "$RUNNER_TEMP/access.json"
  echo 'Получен временный токен настройки Access'
fi
docker compose up -d --wait --wait-timeout 420
api "$base/api/repositories" | jq -r '.[]|[.key,.type,.packageType]|@tsv'

