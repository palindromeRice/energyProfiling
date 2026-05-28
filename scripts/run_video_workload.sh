#!/usr/bin/env bash
set -euo pipefail

DURATION=300
INPUT=""
BITRATE="4M"
FPS=30
TARGET="127.0.0.1"
PORT=5000

while [[ $# -gt 0 ]]; do
  case "$1" in
    --duration) DURATION="$2"; shift 2 ;;
    --input) INPUT="$2"; shift 2 ;;
    --bitrate) BITRATE="$2"; shift 2 ;;
    --fps) FPS="$2"; shift 2 ;;
    --target) TARGET="$2"; shift 2 ;;
    --port) PORT="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

cleanup() {
  if [[ -n "${FFMPEG_PID:-}" ]]; then
    kill "${FFMPEG_PID}" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT INT TERM

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg missing" >&2
  sleep "$DURATION"
  exit 0
fi

if [[ -z "$INPUT" || ! -f "$INPUT" ]]; then
  ffmpeg -re -f lavfi -i testsrc=size=1280x720:rate="$FPS" \
    -t "$DURATION" -c:v libx264 -b:v "$BITRATE" -pix_fmt yuv420p \
    -f mpegts "udp://$TARGET:$PORT" >/dev/null 2>&1 &
else
  ffmpeg -re -stream_loop -1 -i "$INPUT" -t "$DURATION" -c:v libx264 \
    -b:v "$BITRATE" -r "$FPS" -f mpegts "udp://$TARGET:$PORT" >/dev/null 2>&1 &
fi
FFMPEG_PID=$!

sleep "$DURATION"
