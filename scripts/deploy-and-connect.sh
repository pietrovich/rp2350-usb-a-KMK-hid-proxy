#!/usr/bin/env bash
# Precompiled deploy, then the serial console.
. "$(dirname "$0")/common.sh"

killall tio 2>/dev/null
"$(dirname "$0")/deploy-mpy.sh" && tio --baudrate "$TIO_BAUD" "$SERIAL_PORT"
