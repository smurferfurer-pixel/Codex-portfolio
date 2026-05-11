#!/usr/bin/env bash
set -euo pipefail
uvicorn app.main:app --port 8001 >/tmp/tracker.log 2>&1 &
PID=$!
trap 'kill $PID' EXIT
sleep 2

curl -s -X POST http://127.0.0.1:8001/track/token -H 'content-type: application/json' -d '{"mint":"So11111111111111111111111111111111111111112"}'

for i in {1..10}; do
  curl -s -X POST http://127.0.0.1:8001/ingest/event -H 'content-type: application/json' -d "{\"signature\":\"sig$i\",\"slot\":100,\"token_mint\":\"So11111111111111111111111111111111111111112\",\"wallet_address\":\"wallet$i\",\"event_type\":\"SWAP_BUY\",\"amount_ui\":1.0,\"priority_fee_lamports\":1000}"
done

curl -s -X POST 'http://127.0.0.1:8001/detect/bundle/So11111111111111111111111111111111111111112?lookback_events=50'
curl -s http://127.0.0.1:8001/alerts
