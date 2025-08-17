import sys
import board
import time

# from kmk.kmk_keyboard import KMKKeyboard
# from kmk.scanners import DiodeOrientation
# from kmk.keys import KC
#
# pKbd = KMKKeyboard()
# pKbd.col_pins = (board.GP7, board.GP8)
# pKbd.row_pins = (board.GP9, board.GP10)
# pKbd.diode_orientation = DiodeOrientation.COL2ROW
#
# pKbd.keymap = [
#     [KC.A, KC.A, KC.NUMLOCK, KC.NUMLOCK],
# ]
#
# if __name__ == '__main__':
#     pKbd.go()

from kmk.utils import Debug
Debug.enabled = False

import usb_host
usb_host.Port(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)
sys.path.insert(0, f'./kmk')

from pie.keyboard import UsbAnsiKeyboard

while not UsbAnsiKeyboard.is_ready():
    time.sleep(0.1)

pKbd = UsbAnsiKeyboard(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)
if __name__ == '__main__':
    pKbd.go()




# while True:
#     # try to read data from the keyboard
#     try:
#         count = ukbd.read(kbd_endpoint_address, buf, timeout=10)
#
#     # if there is no data it will raise USBTimeoutError
#     except usb.core.USBTimeoutError:
#         # Nothing to do if there is no data for this keyboard
#         continue
#
#     print_keyboard_report(buf)