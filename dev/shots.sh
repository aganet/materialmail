#!/bin/bash
# Clear SnappyMail's cache (it keeps the compiled theme) and take the screenshots.
# Usage: dev/shots.sh <name> [light|dark]
set -euo pipefail
cd "$(dirname "$0")/.."
docker exec materialmail-snappymail sh -c 'rm -rf /var/lib/snappymail/_data_/_default_/cache/*'
docker build -q -t materialmail-shots tests >/dev/null
docker run --rm --network host -v "$PWD":/w -w /w materialmail-shots python3 tests/shots.py "/w/screenshots/$1" "${2:-light}"
