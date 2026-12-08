#!/usr/bin/env bash
# Precompiled deploy: pie/ (and with FULL=1 also kmk/ and lib/) is compiled to .mpy (much faster boot);
# boot.py and code.py stay source. Narrow by default (own files only). DRY=1 previews without writing to the board.
. "$(dirname "$0")/common.sh"
check_board

if [ ! -x "$MPY_CROSS" ]; then
  echo "mpy-cross not found at $MPY_CROSS (see .env)"
  exit 1
fi

stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT

rsync -a --exclude-from ./.rsyncignore ./src/ "$stage/"

(
  cd "$stage" || exit 1
  while read -r f; do
    "$MPY_CROSS" -s "$f" -o "${f%.py}.mpy" "$f" && rm "$f" || { echo "mpy-cross failed: $f"; exit 1; }
  done < <(find "${COMPILE_DIRS[@]}" -name '*.py')
) || exit 1

# -c: compare content, not timestamps: mpy-cross output is stamped with the compile time, so by time every .mpy would
# look changed and all of them would be written to the board on every deploy; each write stalls the board (flash) for
# a while (~23 s for the whole set, seen as a frozen keyboard), with -c only the files that really changed are written;
# no -t either: copying a timestamp onto an otherwise identical file would be a write too
rsync -rlvcH "${RSYNC_BOARD[@]}" "$stage/" "$BOARD_MOUNT/" && sync
