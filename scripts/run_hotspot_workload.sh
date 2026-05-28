#!/usr/bin/env bash
set -euo pipefail
trap 'nmcli connection down "${SSID:-}" >/dev/null 2>&1 || true' EXIT
sleep "${DURATION:-1}"
