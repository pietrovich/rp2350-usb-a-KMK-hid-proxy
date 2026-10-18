#!/usr/bin/env bash
. "$(dirname "$0")/common.sh"

killall tio 2>/dev/null
tio --baudrate "$TIO_BAUD" "$SERIAL_PORT"
