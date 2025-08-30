#!/usr/bin/env bash

marker="/media/pietrovich/CIRCUITPY/boot_out.txt"

if [ ! -f "$marker" ]; then
  echo "Doesn't look like rp2350-usb-a is connected"
  exit 1;
fi

# it is weird UID extracted from file contains \r\n making bash string interpolation go haywire
#so we have to either encode uid with base64 or trim CRLF to be safe and sound
#board_uid="$(cat "$marker" | grep UID | cut -d ':' -f 2 -n | base64)"
board_uid="$(cat "$marker" | grep UID | cut -d ':' -f 2 -n | sed 's/\r/\n/g')"
#if [ "$board_uid" != "FFAB29BA7874302A" ]; then
if [ "$board_uid" != "BABAE57E0BF0D289" ]; then
  echo "Wrong board!"
  echo "bui: $board_uid doesn't match expectations"
  exit 1;
fi

rsync -avH --exclude-from ./.rsyncignore ./src/ /media/pietrovich/CIRCUITPY && sync