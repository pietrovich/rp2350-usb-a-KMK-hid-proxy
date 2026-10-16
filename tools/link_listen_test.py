# TEMP PASSIVE link test (real app: code-kmk.py). Needs firmware without usb_host in board_init
# (branch ws_rp2350_usb_a_UART_VIA_USB). Listens on USB-A D+ (GPIO12) with a PIO UART RX only.
# GPIO13 (D-) is NOT touched, nothing is transmitted. Waits for a console byte before starting.
import board, supervisor, time
from adafruit_pio_uart import UART

while not supervisor.runtime.serial_bytes_available:
    time.sleep(0.1)
print('go')

uart = UART(rx=board.USB_HOST_DATA_PLUS, baudrate=115200, timeout=0)
print('listening on D+ for 15 s')
t0 = time.monotonic()
t_end = t0 + 15
buf = bytearray()
total = 0
while time.monotonic() < t_end:
    d = uart.read(32)
    if d:
        total += len(d)
        buf += d
    while len(buf) >= 3:
        pkt, buf = buf[:3], buf[3:]
        txt = ''.join(chr(b) if 0x20 <= b < 0x7F else '.' for b in pkt)
        print('%5.1f' % (time.monotonic() - t0), ' '.join('%02X' % b for b in pkt), txt)
if buf:
    print('leftover', ' '.join('%02X' % b for b in buf))
print('total bytes', total)
print('--- done ---')
