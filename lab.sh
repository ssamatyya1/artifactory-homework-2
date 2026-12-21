#!/usr/bin/env bash
# Одноразовый стенд Actions, используется только после setup.sh.
set -euo pipefail
export ART_URL=http://localhost:8081/artifactory
[[ ${GITHUB_ACTIONS:-} == true && ${ART_USER:-admin} == admin ]]
prepare() {
  printf '%s\n' "$1" > pro02-publish/myapp/VERSION
  printf "print('hello from myapp v%s')\n" "$1" > pro02-publish/myapp/main.py
}
publish() {
  prepare "$1"
  pro02-publish/publish.sh "$1"
}
reject() {
  local result=0
  "$@" || result=$?
  echo "Код выхода: $result"
  [[ $result == 1 ]]
}
case "${1:?}" in
  01)
    for v in 1.0.{0..4}; do publish "$v"; done
    pro01-cleanup/cleanup.sh
    test "$(curl -fsS -u "admin:$ART_PASSWORD" "$ART_URL/api/storage/myapp-local/myapp/" |
      jq -r '.children[].uri' | sort -V)" = $'/1.0.3\n/1.0.4'
    ;;
  02)
    publish 1.1.0
    reject env ART_PASSWORD="$(openssl rand -hex 12)" pro02-publish/publish.sh 1.1.0
    ;;
  03)
    pro03-deploy/deploy.sh
    test "$(cat pro03-deploy/deploy/VERSION)" = 1.1.0
    publish 1.1.1
    pro03-deploy/deploy.sh
    test "$(cat pro03-deploy/deploy/VERSION)" = 1.1.1
    ;;
  04) pro04-permissions/check.sh ;;
  05)
    publish 1.2.0
    reject env -u ART_PASSWORD pro02-publish/publish.sh 1.2.0
    pro05-secrets/netrc.sh
    ;;
  06) pro06-remote/cache.sh ;;
  07) pro07-virtual/check.sh ;;
  08) prepare 1.2.0; pro08-promotion/promote.sh ;;
  09)
    prepare 1.3.0
    pro09-pipeline/pipeline.sh 1.3.0
    reject pro09-pipeline/pipeline.sh 9.9.9
    test "$(cat pro03-deploy/deploy/VERSION)" = 1.3.0
    ;;
  *) exit 2 ;;
esac
