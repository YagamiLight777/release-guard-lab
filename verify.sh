#!/bin/sh
set -eu
export COMPOSE_PROJECT_NAME="guard$$"
trap 'docker compose down --remove-orphans' EXIT
docker compose build
check_release() {
    export FAULT="$1"
    docker compose up -d --wait stable candidate
    status=0
    docker compose run --rm --no-deps -T gate > "$2.json" || status=$?
    cat "$2.json"
    test "$status" = "$3"
    grep -q "\"decision\": \"$2\"" "$2.json"
}
check_release 0 PASS 0
check_release 1 BLOCK 1
