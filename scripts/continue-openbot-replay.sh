#!/usr/bin/env bash
# Pick up the remaining archived cases after the serial synthetic workflow replay.
set -euo pipefail
cd "$(dirname "$0")/.."
bench=runtime/openbot-replay
py=/usr/local/lib/hermes-agent/venv/bin/python
while read -r replay_pid <"$bench/campaign.pid" && kill -0 "$replay_pid" 2>/dev/null &&
  [ "$(ps -p "$replay_pid" -o stat= | cut -c1)" != Z ]; do sleep 20; done
for retry in 1 2 3; do
  if [ -f runs/openbot-replay/minicpm5-15b/kanban-200/summary.json ]; then break; fi
  "$py" -u scripts/run-openbot-replay.py campaign || sleep 20
done
test -f runs/openbot-replay/minicpm5-15b/kanban-200/summary.json
read -r bridge_pid <"$bench/bridge.pid"
kill "$bridge_pid"
nohup "$py" -u scripts/openbot-fixture-service.py >>"$bench/bridge.log" 2>&1 </dev/null &
echo "$!" >"$bench/bridge.pid"
for attempt in $(seq 1 15); do
  if curl -fsS -o /dev/null http://127.0.0.1:18796/health; then break; fi
  sleep 1
done
"$py" -u scripts/run-openbot-replay.py extended
"$py" scripts/openbot-comparison-report.py
bash scripts/push-private.sh
