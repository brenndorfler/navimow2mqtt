#!/bin/bash
set -e

cd /opt/navimow2mqtt

echo ">>> Git aktualisieren"
git pull --ff-only

echo ">>> Image bauen und Container ersetzen"
docker compose up -d --build

echo ">>> Alte Images entfernen"
docker image prune -f

echo ">>> Status"
docker compose ps
