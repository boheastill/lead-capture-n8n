#!/usr/bin/env bash
# Fires the n8n TEST webhook (works after you click "Execute workflow").
cd "$(dirname "$0")"; set -a; source .env; set +a
U=http://localhost:5678/webhook-test/lead
case "$1" in
  1) echo "-> New lead: Jo Chen / Acme Robotics"
     curl -s -o /dev/null -w "   HTTP %{http_code}\n" --max-time 30 -XPOST $U -H 'Content-Type: application/json' \
       -d '{"name":"Jo Chen","email":"jo@acmerobotics.com","company":"Acme Robotics"}' ;;
  2) echo "-> Same person submits again (should hit the Duplicate branch)"
     curl -s -o /dev/null -w "   HTTP %{http_code}\n" --max-time 30 -XPOST $U -H 'Content-Type: application/json' \
       -d '{"name":"Jo Chen","email":"jo@acmerobotics.com","company":"Acme Robotics"}' ;;
  3) echo "-> Enrichment provider is down, submit anyway (lead must survive)"
     curl -s http://localhost:8899/_fault/on >/dev/null
     curl -s -o /dev/null -w "   HTTP %{http_code}\n" --max-time 40 -XPOST $U -H 'Content-Type: application/json' \
       -d '{"name":"Sam Reed","email":"sam@brightdental.co.uk","company":"Bright Dental"}'
     curl -s http://localhost:8899/_fault/off >/dev/null ;;
esac
