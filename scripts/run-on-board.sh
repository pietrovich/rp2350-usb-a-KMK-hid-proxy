#!/usr/bin/env bash
# Runs a standalone script on the board instead of code.py (for hardware experiments): stops the running program,
# copies the script over code.py, soft-reloads and shows the console output for a few seconds.
# `make deploy` puts the real code.py back.
. "$(dirname "$0")/common.sh"
check_board

script="${1:?usage: run-on-board.sh <script.py>}"
SECONDS_TO_SHOW="${SHOW_S:-12}"

printf '\x03' > "$SERIAL_PORT"; sleep 0.3
cp "$script" "$BOARD_MOUNT/code.py" && sync
printf '\x04' > "$SERIAL_PORT"
timeout "$SECONDS_TO_SHOW" cat "$SERIAL_PORT" | tr -d '\r' | sed 's/\x1b\[[0-9;]*[A-Za-z]//g; s/\x1b\][^\\]*\\//g'
echo "(test code.py is on the board; 'make deploy' restores the real one)"
