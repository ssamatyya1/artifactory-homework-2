#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# У теста собственный HOME, пользовательский .netrc не меняется.
export HOME=$(mktemp -d)
trap 'rm -f "$HOME/.netrc"; rmdir "$HOME"' EXIT
umask 077
printf 'machine localhost\nlogin admin\npassword %s\n' "${ART_PASSWORD:?}" > "$HOME/.netrc"
chmod 600 "$HOME/.netrc"
stat -c '%a %n' ~/.netrc
curl -fnSs http://localhost:8081/artifactory/api/repositories | jq -r '.[] | [.key,.type,.packageType] | @tsv'

