# Sourced by the other scripts: runs from the repo root, loads .env, checks that the right board is mounted.
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
set -a
. ./.env
[ -f ./.env.local ] && . ./.env.local  # private values (BOARD_UID), not tracked, see .env.local.example
set +a

check_board() {
  local marker="$BOARD_MOUNT/boot_out.txt"
  if [ ! -f "$marker" ]; then
    echo "Doesn't look like rp2350-usb-a is connected ($marker not found)"
    echo "(the USB drive may be hidden: double tap Break on layer 1, or run 'make drive-show')"
    exit 1
  fi
  # boot_out.txt has CRLF line endings, strip the CR before comparing
  local uid
  uid="$(grep UID "$marker" | cut -d ':' -f 2 | tr -d '\r')"
  if [ -z "$BOARD_UID" ]; then
    echo "BOARD_UID is not set (.env.local): not checking which board is mounted"
    return 0
  fi
  local known
  for known in $BOARD_UID; do
    [ "$uid" = "$known" ] && return 0
  done
  echo "Wrong board!"
  echo "uid: $uid doesn't match expectations ($BOARD_UID)"
  exit 1
}

# Default ("narrow") deploys only our own files: boot.py, code.py, settings.toml, pie/, sd/. The vendored kmk/ and lib/
# are skipped (and, being excluded, protected from --delete) unless FULL=1, e.g. after adding or updating a library.
# rsync --delete makes the board mirror what we deploy (drops stale .py/.mpy, removed files). Keep what the board
# itself owns. DRY=1 previews without touching the board.
RSYNC_BOARD=(--delete -i ${DRY:+-n}
  --exclude=/boot_out.txt --exclude='/System Volume Information' --exclude='/.Trash*'
  --exclude=/.fseventsd --exclude=/.metadata_never_index --exclude=/.Spotlight-V100)
for f in $BOARD_KEEP; do
  RSYNC_BOARD+=("--exclude=/$f")
done
COMPILE_DIRS=(pie)
if [ -n "$FULL" ]; then
  COMPILE_DIRS=(kmk pie lib)
else
  RSYNC_BOARD+=(--exclude=/kmk --exclude=/lib)
fi
