# Bare USB host hot-plug test: no KMK, no scanner. Prints the number of devices on the bus whenever it changes.
# Plug and unplug the keyboard while it runs. `make run-test` style: scripts/run-on-board.sh tools/hotplug_test.py
import time
import board
import usb.core
import usb_host

port = usb_host.Port(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)
print('hotplug test: port opened, plug/unplug the keyboard')
last = -1
t0 = time.monotonic()
while True:
    n = 0
    ids = []
    for d in usb.core.find(find_all=True):
        n += 1
        ids.append('%04x:%04x' % (d.idVendor, d.idProduct))
    if n != last:
        last = n
        print('%6.1fs devices: %d %s' % (time.monotonic() - t0, n, ids))
    time.sleep(0.2)
