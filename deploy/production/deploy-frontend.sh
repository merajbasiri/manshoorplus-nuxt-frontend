#!/bin/bash
# Root-operated release promotion. Never runs migrations or replaces live Compose files.
set -Eeuo pipefail
umask 077
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
[[ $EUID -eq 0 ]] || { echo "Run as root"; exit 1; }
[[ $# -eq 2 ]] || { echo "usage: deploy-frontend.sh RELEASE_DIR FULL_SHA"; exit 1; }

TOOLS="$(cd -- "$(dirname -- "$0")" && pwd -P)"
RELEASE="$(realpath -e -- "$1")"
SHA="$2"
[[ "$RELEASE" == /opt/manshoorplus-releases/* ]] || { echo "Unexpected release directory"; exit 1; }
[[ "$SHA" =~ ^[a-f0-9]{40}$ ]] || exit 1

exec 9>/run/lock/manshoorplus-frontend-deploy.lock
flock -n 9 || { echo "Another deployment is running"; exit 1; }
TEMP="$(mktemp -d)"
trap 'rm -rf -- "$TEMP"' EXIT

NEW="$(python3 "$TOOLS/verify-release.py" "$RELEASE" "$SHA")"
LIVE="manshoorplus-frontend:local"

cd /opt/manshoorplus
docker compose config --quiet
docker compose config --format json | python3 -c '
import json,sys
s=json.load(sys.stdin)["services"]
if s["frontend"].get("image") != "manshoorplus-frontend:local" or s["frontend"].get("ports"):
    raise SystemExit("Unexpected live frontend configuration")
'
docker compose exec -T nginx nginx -t
DB="$(docker compose ps -q db)"
BACKEND="$(docker compose ps -q backend)"
FRONTEND="$(docker compose ps -q frontend)"
[[ -n "$DB" && -n "$BACKEND" && -n "$FRONTEND" ]]
for id in "$DB" "$BACKEND" "$FRONTEND"; do
    [[ "$(docker inspect --format '{{.State.Health.Status}}' "$id")" == healthy ]]
done

# Ensure a known healthy baseline before changing the tag.
python3 "$TOOLS/verify-live.py"
OLD="$(docker inspect --format '{{.Image}}' "$FRONTEND")"
[[ "$OLD" == "$(docker image inspect --format '{{.Id}}' "$LIVE")" ]]

docker load -i "$RELEASE/frontend.tar.gz"
docker image save "$NEW" -o "$TEMP/loaded.tar"
python3 "$TOOLS/verify-release.py" "$RELEASE" "$SHA" "$TEMP/loaded.tar"
NEW_ID="$(docker image inspect --format '{{.Id}}' "$NEW")"
if [[ "$NEW_ID" == "$OLD" ]]; then
    echo "ALREADY DEPLOYED: $SHA"
    exit 0
fi
ROLLBACK="manshoorplus-frontend:rollback-$(date -u +%Y%m%dT%H%M%SZ)-$RANDOM"
docker tag "$OLD" "$ROLLBACK"
echo "ROLLBACK IMAGE: $ROLLBACK"

restart_frontend() {
    docker compose up -d --no-deps --no-build --pull never --force-recreate --wait --wait-timeout 150 frontend &&
    docker compose exec -T nginx nginx -t &&
    docker compose exec -T nginx nginx -s reload
}

rollback() {
    trap - ERR INT TERM
    set +e
    echo "ROLLING BACK TO $ROLLBACK"
    if docker tag "$ROLLBACK" "$LIVE" && restart_frontend &&
       [[ "$(docker inspect --format '{{.Image}}' "$(docker compose ps -q frontend)")" == "$OLD" ]] &&
       python3 "$TOOLS/verify-live.py"; then
        echo "ROLLBACK COMPLETED"
    else
        echo "ROLLBACK FAILED - MANUAL INTERVENTION REQUIRED"
    fi
    exit 1
}
trap rollback ERR INT TERM

docker tag "$NEW" "$LIVE"
restart_frontend
[[ "$(docker inspect --format '{{.Image}}' "$(docker compose ps -q frontend)")" == "$NEW_ID" ]]
[[ "$(docker compose ps -q db)" == "$DB" && "$(docker compose ps -q backend)" == "$BACKEND" ]]
python3 "$TOOLS/verify-live.py"
trap - ERR INT TERM

echo "DEPLOYMENT SUCCESSFUL: $SHA"
echo "DATABASE AND BACKEND CONTAINERS UNCHANGED"
echo "ROLLBACK IMAGE: $ROLLBACK"
