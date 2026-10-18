#!/usr/bin/env bash
# Plain deploy: src/ as is (.py everywhere). Slow boot (the board compiles every .py), but readable tracebacks.
# Narrow by default (own files only), FULL=1 adds kmk/ and lib/. DRY=1 previews without writing to the board.
. "$(dirname "$0")/common.sh"
check_board

rsync -rltvH "${RSYNC_BOARD[@]}" --exclude-from ./.rsyncignore ./src/ "$BOARD_MOUNT/" && sync
