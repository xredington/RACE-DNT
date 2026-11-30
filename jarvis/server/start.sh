#!/usr/bin/env bash
# Start OpenJarvis (private, inside the container) and the RACE voice console (public).
set -euo pipefail
: "${PORT:=10000}"
: "${MODEL:=claude-sonnet-5-5}"
: "${OPENJARVIS_PORT:=8001}"

if [ -z "${ANTHROPIC_API_KEY:-}" ]; then
  echo "ANTHROPIC_API_KEY is not set; the agents cannot answer." >&2
fi

jarvis serve --host 127.0.0.1 --port "$OPENJARVIS_PORT" --engine cloud --model "$MODEL" &
OJ_PID=$!

for _ in $(seq 1 60); do
  if curl -fsS "http://127.0.0.1:$OPENJARVIS_PORT/health" >/dev/null 2>&1; then break; fi
  if ! kill -0 "$OJ_PID" 2>/dev/null; then echo "OpenJarvis failed to start" >&2; exit 1; fi
  sleep 1
done

export OPENJARVIS_URL="http://127.0.0.1:$OPENJARVIS_PORT"
exec uvicorn gateway:app --app-dir /app/server --host 0.0.0.0 --port "$PORT" --proxy-headers
