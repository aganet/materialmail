#!/bin/bash
# Visual regression test (tests/visual.py). With --update it rewrites the references.
set -euo pipefail
cd "$(dirname "$0")/.."
docker build -q -t materialmail-shots tests >/dev/null
docker exec materialmail-snappymail sh -c 'rm -rf /var/lib/snappymail/_data_/_default_/cache/*'
# the admin pages are tested when the generated admin password is still there
admin_password=$(docker exec materialmail-snappymail cat /var/lib/snappymail/_data_/_default_/admin_password.txt 2>/dev/null || true)
docker run --rm --network host -e ADMIN_PASSWORD="$admin_password" -v "$PWD":/w -w /w materialmail-shots python3 tests/visual.py "$@"
