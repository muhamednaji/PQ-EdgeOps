#!/usr/bin/env bash
# Build the inference image, run it, test it, stop it.   Run from the repository root:
#   bash devops/docker_smoke_test.sh
# Works on a laptop (x86) and on the Raspberry Pi (arm64). Needs Docker and python3.
set -euo pipefail
IMAGE=pq-edgeops-ai
NAME=pq-edgeops-ai-test

echo "== build"
docker build -t "$IMAGE" ai
docker rm -f "$NAME" >/dev/null 2>&1 || true

echo "== run"
docker run -d --name "$NAME" -p 8000:8000 "$IMAGE" >/dev/null
trap 'docker rm -f "$NAME" >/dev/null 2>&1 || true' EXIT

echo "== wait for /health"
for i in $(seq 1 30); do
  if python3 -c "import urllib.request,sys; urllib.request.urlopen('http://localhost:8000/health', timeout=2)" 2>/dev/null; then
    break
  fi
  sleep 1
done

echo "== test"
python3 devops/service_smoke_test.py http://localhost:8000
echo "== image size"
docker images "$IMAGE" --format "{{.Repository}}:{{.Tag}}  {{.Size}}"
echo "PASS"
