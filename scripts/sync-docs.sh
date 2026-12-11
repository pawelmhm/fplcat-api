#!/bin/sh
# Refresh the API reference from fplcat.com (the site is the source of truth): docs/api.md and docs/openapi.json.
# Run from the repo root before a release: sh scripts/sync-docs.sh && git diff docs/
set -eu
curl -fsS https://fplcat.com/developers/api.md -o docs/api.md
curl -fsS https://fplcat.com/api/v1/partner/openapi.json | python3 -m json.tool > docs/openapi.json
echo "docs/api.md and docs/openapi.json refreshed"
