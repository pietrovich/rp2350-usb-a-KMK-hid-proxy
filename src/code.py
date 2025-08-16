# SPDX-FileCopyrightText: 2017 Scott Shawcroft, written for Adafruit Industries
# SPDX-FileCopyrightText: Copyright (c) 2023 Scott Shawcroft for Adafruit Industries
#
# SPDX-License-Identifier: Unlicense

# SPDX-FileCopyrightText: 2017 Scott Shawcroft, written for Adafruit Industries
# SPDX-FileCopyrightText: Copyright (c) 2023 Scott Shawcroft for Adafruit Industries
#
# SPDX-License-Identifier: Unlicense

import sys
sys.path.insert(0, f'./kmk')

import supervisor
import board
import time
import usb
import usb_host
import array
import adafruit_usb_host_descriptors
import neopixel

usb_host.Port(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)

if supervisor.runtime.usb_connected:
  print("USB<host>!")
else:
  print("!USB<host>")

pixels = neopixel.NeoPixel(board.NEOPIXEL, 1, pixel_order=neopixel.RGBW)

# while True:
#     print(usb.core.find())
#     time.sleep(1)

#interface index, and endpoint addresses for USB Device instance
kbd_interface_index = None
kbd_endpoint_address = None
ukbd = None
# scan for connected USB devices
for device in usb.core.find(find_all=True):
    # check for boot keyboard endpoints on this device
    kbd_interface_index, kbd_endpoint_address = (
        adafruit_usb_host_descriptors.find_boot_keyboard_endpoint(device)
    )
    # if a boot keyboard interface index and endpoint address were found
    if kbd_interface_index is not None and kbd_interface_index is not None:
        ukbd = device

        # detach device from kernel if needed
        if ukbd.is_kernel_driver_active(0):
            ukbd.detach_kernel_driver(0)

        # set the configuration so it can be used
        ukbd.set_configuration()
        #ukbd.write(kbd_endpoint_address)

#if keyboard is None:
#    raise RuntimeError("No boot keyboard endpoint found")

#buf = array.array("b", [0] * 8)

import board

from kmk.kmk_keyboard import KMKKeyboard
from kmk.scanners import DiodeOrientation
from kmk.keys import KC
from pie.scanner import UKbdScanner


uKbdScanner = UKbdScanner(ukbd, kbd_endpoint_address)
pKbd = KMKKeyboard()
pKbd.matrix = uKbdScanner

pKbd.col_pins = (board.GP7, board.GP8)
pKbd.row_pins = (board.GP9, board.GP10)
pKbd.diode_orientation = DiodeOrientation.COL2ROW

pKbd.keymap = [
    [KC.A, KC.A, KC.NUMLOCK, KC.NUMLOCK],
]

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