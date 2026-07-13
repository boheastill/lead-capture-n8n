#!/usr/bin/env bash
# One command per demo beat — clean output for screen recording.
# Apollo is mocked (no credentials needed); Airtable and Slack are real.
cd "$(dirname "$0")"
set -a; [ -f .env ] && source .env; set +a
A=http://localhost:8899

up() {  # start mock Apollo if it isn't already listening
  ss -lptn 'sport = :8899' 2>/dev/null | grep -q 8899 || {
    setsid nohup python3 mock_apollo_server.py >/tmp/apollo.log 2>&1 </dev/null & sleep 1; }
}

case "$1" in
  check) up
    echo "Apollo (mock) :8899  $(curl -so /dev/null -w %{http_code} -XPOST "$A/v1/organizations/enrich?domain=acmerobotics.com")"
    echo "Airtable (real)      $(curl -so /dev/null -w %{http_code} -H "Authorization: Bearer $AIRTABLE_PAT" "https://api.airtable.com/v0/$AIRTABLE_BASE_ID/$AIRTABLE_TABLE_ID?maxRecords=1")"
    echo "Slack                $(curl -so /dev/null -w %{http_code} -XPOST -H 'Content-type: application/json' --data '{"text":":arrows_counterclockwise: demo check"}' "$SLACK_WEBHOOK_URL")"
    echo "-> all 200 means ready to record" ;;
  fresh) up; python3 wipe_airtable.py; echo "Table cleared, ready to start" ;;
  1)     up; echo "-> A good lead submits your form...";  python3 demo_step.py good ;;
  2)     up; echo "-> The SAME lead submits again...";    python3 demo_step.py dup ;;
  3)     up; echo "-> Apollo goes down...";               python3 demo_step.py fault ;;
  table) up; echo "-> Final table:";                      python3 demo_step.py table ;;
  *)     echo "usage: bash run_demo.sh {check|fresh|1|2|3|table}" ;;
esac
