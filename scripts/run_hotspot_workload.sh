#!/usr/bin/env bash
set -euo pipefail

DURATION=300
SSID="TEST_AP"
PASSWORD="testpass123"
IFACE="wlan0"
IPERF_PORT=5201

while [[ $# -gt 0 ]]; do
  case "$1" in
    --duration) DURATION="$2"; shift 2 ;;
    --ssid) SSID="$2"; shift 2 ;;
    --password) PASSWORD="$2"; shift 2 ;;
    --iface) IFACE="$2"; shift 2 ;;
    --iperf-port) IPERF_PORT="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

cleanup() {
  if [[ -n "${IPERF_PID:-}" ]]; then
    kill "${IPERF_PID}" >/dev/null 2>&1 || true
  fi
  nmcli connection down "$SSID" >/dev/null 2>&1 || true
}
trap cleanup EXIT INT TERM

if command -v nmcli >/dev/null 2>&1; then
  nmcli device wifi hotspot ifname "$IFACE" ssid "$SSID" password "$PASSWORD" >/dev/null 2>&1 || true
fi

if ! command -v iperf3 >/dev/null 2>&1; then
  echo "iperf3 missing" >&2
  sleep "$DURATION"
  exit 0
fi

iperf3 -s -p "$IPERF_PORT" >/dev/null 2>&1 &
IPERF_PID=$!

sleep "$DURATION"
