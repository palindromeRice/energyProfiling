#!/usr/bin/env bash
set -euo pipefail
trap 'pkill -f "ffmpeg" >/dev/null 2>&1 || true' EXIT
sleep "${DURATION:-1}"
