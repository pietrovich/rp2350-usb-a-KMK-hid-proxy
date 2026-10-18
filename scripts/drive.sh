#!/usr/bin/env bash
# Shows or hides the CIRCUITPY USB drive over the serial console: stops the running program, sets the wish in nvm
# (pie/drive.py) and resets the board, boot.py applies it. Works while the drive is hidden (that is the point).
. "$(dirname "$0")/common.sh"

case "$1" in
  show) want=1 ;;
  hide) want=0 ;;
  *) echo "usage: drive.sh show|hide"; exit 1 ;;
esac

if [ "$want" = 1 ] && [ -f "$BOARD_MOUNT/boot_out.txt" ]; then
  echo "The drive is already visible at $BOARD_MOUNT."
  exit 0
fi
if [ ! -e "$SERIAL_PORT" ]; then
  echo "No serial port $SERIAL_PORT: is the board connected to this machine?"
  exit 1
fi

python3 -I - "$SERIAL_PORT" "$want" <<'PY' || exit 1
import os, sys, termios, time

port, want = sys.argv[1], sys.argv[2] == '1'
fd = os.open(port, os.O_RDWR | os.O_NOCTTY)
a = termios.tcgetattr(fd)
a[0] = a[1] = a[3] = 0
a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
a[4] = a[5] = termios.B115200
termios.tcsetattr(fd, termios.TCSANOW, a)


def read_for(seconds, until=None):
    end = time.time() + seconds
    out = b''
    while time.time() < end:
        os.set_blocking(fd, False)
        try:
            chunk = os.read(fd, 4096)
        except BlockingIOError:
            chunk = b''
        out += chunk
        if until and until in out:
            break
        time.sleep(0.05)
    return out


# get to the REPL: Ctrl-C stops the program (KMK cleans up and prints a traceback), then the board waits for any
# key ("Press any key to enter the REPL"); keep reacting to what it says instead of sleeping blindly
out = b''
deadline = time.time() + 20
last_send = 0
os.write(fd, b'\x03')
while time.time() < deadline:
    out += read_for(0.3)
    tail = out[-400:]
    if tail.rstrip().endswith(b'>>>'):
        break
    if b'Press any key' in tail and time.time() - last_send > 1:
        os.write(fd, b'\r\n')  # enter the REPL
        last_send = time.time()
        out = b''
    elif time.time() - last_send > 3:
        os.write(fd, b'\x03')  # still running or busy: interrupt again
        last_send = time.time()
if not out[-400:].rstrip().endswith(b'>>>'):
    sys.exit('No REPL prompt from the board (output: %r)' % out[-300:])
for line in ('import pie.drive as d', 'd.set_visible(%s)' % want, "print('DRIVE_VISIBLE', d.is_visible())"):
    os.write(fd, line.encode() + b'\r\n')
    time.sleep(0.2)
out = read_for(3, b'DRIVE_VISIBLE %s' % (b'True' if want else b'False'))
if b'DRIVE_VISIBLE %s' % (b'True' if want else b'False') not in out:
    sys.exit('The board did not confirm the change (output: %r)' % out[-300:])
print('nvm updated, resetting the board...')
os.write(fd, b'import microcontroller\r\nmicrocontroller.reset()\r\n')
time.sleep(0.5)
PY

if [ "$want" = 1 ]; then
  for _ in $(seq 1 40); do
    [ -f "$BOARD_MOUNT/boot_out.txt" ] && { echo "The drive is visible at $BOARD_MOUNT."; exit 0; }
    sleep 1
  done
  echo "The board was reset, but $BOARD_MOUNT did not show up within 40 s (re-attach the board to this VM?)."
  exit 1
else
  echo "Done: the drive is hidden after the reboot."
fi
