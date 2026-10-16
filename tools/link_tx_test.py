# TEMP brain -> reader TX test (copy to the drive as code.py). Waits for a console byte first.
# RX: PIO UART on D+ (GPIO12), TX: PIO UART on D- (GPIO13). Only the reader may be on the cable.
# 1. wait for a heartbeat (FF 'H' x), 2. send 'P??' right after it, 3. time the STATUS reply
#    (heartbeats are 1 s apart, so a reply within ~100 ms must be the ping answer).
# 4. send 'L05' (Num+Scroll LEDs on the keyboard), then 'L00'.
import board, supervisor, time
from adafruit_pio_uart import UART

while not supervisor.runtime.serial_bytes_available:
    time.sleep(0.1)
print('go')

rx = UART(rx=board.USB_HOST_DATA_PLUS, baudrate=115200, timeout=0)
tx = UART(tx=board.USB_HOST_DATA_MINUS, baudrate=115200, timeout=0)
print('rx on D+, tx on D- ready')
buf = bytearray(3)


def read_status(timeout):
    """Return (elapsed_ms, keyboard_char) of the next STATUS packet or None."""
    t0 = time.monotonic()
    pkt = bytearray()
    while time.monotonic() - t0 < timeout:
        d = rx.read(8)
        if d:
            pkt += d
            while len(pkt) >= 3:
                if pkt[0] == 0xFF and pkt[1] == ord('H'):
                    return (time.monotonic() - t0) * 1000, chr(pkt[2])
                pkt = pkt[1:]
    return None


for i in range(5):
    s = read_status(2.5)
    if s is None:
        print('no heartbeat, is the reader connected?')
        break
    tx.write(b'P??')
    r = read_status(0.5)
    print('ping', i + 1, '->', 'NO REPLY' if r is None else 'STATUS kbd=%s after %.1f ms' % (r[1], r[0]))

print('LEDs: L05 (Num+Scroll) for 4 s')
tx.write(b'L05')
time.sleep(4)
tx.write(b'L00')
print('LEDs off')
print('--- done ---')
