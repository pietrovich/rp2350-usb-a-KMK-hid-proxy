import array
import time
import usb
from keypad import Event as KeypadEvent

from kmk.scanners import Scanner
from usb.core import Device
from .usb_kbd import print_keyboard_report
from kmk.utils import Debug

# class KeypadEvent(Event):
#     """KeyEvent-compatible object that KMK expects"""
#     def __init__(self, key_number, pressed=True):
#         super().__init__(key_number, pressed)
#         # self.timestamp = time.monotonic_ns()

debug = Debug('usb.scanner')

class UKbdScanner(Scanner):
    def __init__(self, usb_keyboard:Device, kbd_endpoint_address:int):
        self.flag = False
        self.ukbd = usb_keyboard
        self.kbd_endpoint_address = kbd_endpoint_address

        self.buf = array.array("b", [0] * 8)
        self._prev_message = array.array("b", [0] * 8)
        self._key_count = 16
        self.offset = 0  # Will be set by KMK if needed

        # # Track previous state for change detection
        # self._prev_state = [True] * self._key_count  # True = not pressed (active low)


    def scan_for_changes(self):
        if self.ukbd is None:
            return None

        """
        Called by KMK's main loop to get key state changes.
        Returns a KeypadEvent object if there's a change, None otherwise.
        """
        current_state = [True] * self._key_count

        # try to read data from the keyboard
        try:
            count = self.ukbd.read(self.kbd_endpoint_address, self.buf, timeout=10)

        # if there is no data it will raise USBTimeoutError
        except usb.core.USBTimeoutError:
            # Nothing to do if there is no data for this keyboard
            return None

        key_pressed_index = print_keyboard_report(self.buf)
        # pixels.fill((1, 0, 0, 100))
        # pixels.show()
        # time.sleep(10)
        # pixels.fill((0, 0, 0))
        # pixels.show()

        if key_pressed_index:
            self.flag = not self.flag
            debug('sending key pressed ', key_pressed_index)
            e = KeypadEvent(1, self.flag)
            debug('xxxx', e.key_number, e.pressed)
            return e
        else:
            return KeypadEvent(1, False)

        return None  # No changes

    @property
    def key_count(self):
        return self._key_count

    # def deinit(self):
    #     """
    #     Optional cleanup
    #     """
    #     for sel in self.select_lines:
    #         sel.deinit()
    #     self.signal.deinit()