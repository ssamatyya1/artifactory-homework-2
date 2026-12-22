#!/usr/bin/env bash
set -euo pipefail
# Отдельный HOME. На Windows права 600 проверяем внутри локального
# Linux-контейнера Artifactory, в котором работает сервер.
if [[ ${OSTYPE:-} == msys* ]]; then
  printf '%s\n' "${ART_PASSWORD:?}" | MSYS2_ARG_CONV_EXCL='*' docker exec -i artifactory bash -euc '
    umask 077
    export HOME=$(mktemp -d)
    trap "rm -f \"$HOME/.netrc\"; rmdir \"$HOME\"" EXIT
    IFS= read -r pw
    printf "machine localhost\\nlogin admin\\npassword %s\\n" "$pw" > "$HOME/.netrc"
    unset pw
    chmod 600 "$HOME/.netrc"
    stat -c "%a %n" "$HOME/.netrc" >&2
    curl -fnSs http://localhost:8081/artifactory/api/repositories
  ' | jq -br '.[] | [.key,.type,.packageType] | @tsv'
else
  export HOME=$(mktemp -d)
  trap 'rm -f "$HOME/.netrc"; rmdir "$HOME"' EXIT
  umask 077
  printf 'machine localhost\nlogin admin\npassword %s\n' "${ART_PASSWORD:?}" > "$HOME/.netrc"
  chmod 600 "$HOME/.netrc"
  stat -c '%a %n' ~/.netrc
  curl -fnSs http://localhost:8081/artifactory/api/repositories | jq -r '.[] | [.key,.type,.packageType] | @tsv'
fi
# Конец проверки
