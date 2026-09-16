#!/bin/bash
set -e

cd /opt/navimow2mqtt

BACKUP="/tmp/navimow2mqtt-compose.yaml"

restore_compose() {
    if [ -f "$BACKUP" ]; then
        cp "$BACKUP" compose.yaml
    fi
}

trap restore_compose EXIT

echo ">>> Lokale compose.yaml sichern"
cp compose.yaml "$BACKUP"

echo ">>> Repository-Version der compose.yaml wiederherstellen"
git restore compose.yaml

echo ">>> Git aktualisieren"
git pull --ff-only

echo ">>> Lokale compose.yaml wiederherstellen"
cp "$BACKUP" compose.yaml
rm -f "$BACKUP"

trap - EXIT

echo ">>> Image bauen und Container ersetzen"
NAVIMOW_BUILD_DATE="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
NAVIMOW_GIT_COMMIT="$(git rev-parse HEAD)"
docker compose build \
    --build-arg "NAVIMOW_BUILD_DATE=$NAVIMOW_BUILD_DATE" \
    --build-arg "NAVIMOW_GIT_COMMIT=$NAVIMOW_GIT_COMMIT"
docker compose up -d --no-build

echo ">>> Alte Images entfernen"
docker image prune -f

echo ">>> Status"
docker compose ps
