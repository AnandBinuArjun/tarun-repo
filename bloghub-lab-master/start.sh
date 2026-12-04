#!/usr/bin/env bash
# start.sh - run BlogHub locally (the deliberately-vulnerable lab).
# Run this ON the machine where you want BlogHub, from inside the repo folder.
set -e

# find the compose file (works from repo root or from source/)
if [ -f docker-compose.yml ]; then
  DIR="."
elif [ -f source/docker-compose.yml ]; then
  DIR="source"
else
  echo "ERROR: docker-compose.yml not found. Run this from inside the bloghub-lab folder."
  exit 1
fi

# is docker installed?
if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is not installed. Install it first:"
  echo "  sudo apt update && sudo apt install docker.io docker-compose-plugin -y"
  echo "  sudo systemctl start docker"
  exit 1
fi

# pick the right compose command
if docker compose version >/dev/null 2>&1; then DC="docker compose"; else DC="docker-compose"; fi

echo "==> Starting BlogHub from '$DIR' ..."
( cd "$DIR" && sudo $DC up -d )

echo "==> Waiting a few seconds ..."
sleep 5
( cd "$DIR" && sudo $DC ps )

echo ""
echo "============================================================"
echo " BlogHub is running (if there are no errors above)."
echo " Open this in a browser ON THIS MACHINE (port 8000 is reserved for AIPT-RF API):"
echo "     http://127.0.0.1:5001"
echo ""
echo " Stop it later:  cd $DIR && sudo $DC down"
echo " See logs:       cd $DIR && sudo $DC logs --tail 40"
echo "============================================================"
