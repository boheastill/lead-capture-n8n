#!/usr/bin/env bash
# Renders a runnable workflow from the sanitized template by injecting
# your real values from .env. Output is gitignored — never committed.
#
#   ./render.sh            -> writes n8n_workflow.runnable.json
#   import that file in the n8n UI, or set the values up as n8n credentials.
set -euo pipefail
cd "$(dirname "$0")"
set -a; source .env; set +a
out=n8n_workflow.runnable.json
sed -e "s#__AIRTABLE_PAT__#${AIRTABLE_PAT}#g" \
    -e "s#__AIRTABLE_BASE_ID__/__AIRTABLE_TABLE_ID__#${AIRTABLE_BASE_ID}/${AIRTABLE_TABLE_ID}#g" \
    -e "s#__SLACK_WEBHOOK_URL__#${SLACK_WEBHOOK_URL}#g" \
    n8n_workflow.json > "$out"
echo "Wrote $out (gitignored). Import it in the n8n UI."
