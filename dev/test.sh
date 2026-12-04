#!/bin/bash
# Visual regression test (tests/visual.py). With --update it rewrites the references.
set -euo pipefail
cd "$(dirname "$0")/.."
docker build -q -t materialmail-shots tests >/dev/null
docker exec materialmail-snappymail sh -c 'rm -rf /var/lib/snappymail/_data_/_default_/cache/*'
docker run --rm --network host -v "$PWD":/w -w /w materialmail-shots python3 tests/visual.py "$@"
