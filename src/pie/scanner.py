import array
import time
import usb

from keypad import Event as KeypadEvent
from kmk.scanners import Scanner
from usb.core import Device
from .usb_kbd import print_keyboard_report
from kmk.utils import Debug
from .ansi104 import qwerty

debug = Debug('usb.scanner')

_left_ctrl = 1
_left_shift = 1 << 1
_left_alt = 1 << 2
_left_gui = 1 << 3
_right_ctrl = 1 << 4
_right_shift = 1 << 5
_right_alt = 1 << 6
_right_gui = 1 << 7

class UKbdScanner(Scanner):
    def __init__(self, usb_keyboard:Device, kbd_endpoint_address:int):
        self.ukbd = usb_keyboard
        self.kbd_endpoint_address = kbd_endpoint_address
        self.last_modifiers = 0
        self.buf = array.array("b", [0] * 8)
        self._prev_message = array.array("b", [0] * 8)
        # 104-key ansi layout translated into virtual matrix of 6 rows x 21 column
        self._key_count = 6 * 21
        self.offset = 0  # Will be set by KMK if needed
        self.pressed_keys = []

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

        key_pressed_index = self.get_key_index(self.buf)

        if key_pressed_index > -1:
            debug('sending key pressed ', key_pressed_index)
            # e = KeypadEvent(1, self.flag)
            #debug('xxxx', e.key_number, e.pressed)
            #return e
        #else:
        #    return KeypadEvent(1, False)

        return None  # No changes

    @property
    def key_count(self):
        return self._key_count

    @staticmethod
    def index_of(list_like, elem):
        try:
            return list_like.index(elem)
        except ValueError:
            return -1

    def get_key_index(self, report: array[int]):
        modifiers = report[0]
        key_index = -1

        if modifiers != 0:
            debug(f'modifiers 0b{modifiers:08b}')
            if modifiers & _right_shift == _right_shift:
                debug('right shift')
                if self.last_modifiers & _right_shift == 0:
                    self.last_modifiers = self.last_modifiers | _right_shift
                    return -1
            if modifiers & _left_shift == _left_shift:
                debug('left shift')
            if modifiers & _left_ctrl == _left_ctrl:
                debug('left ctrl')
            if modifiers & _right_ctrl == _right_ctrl:
                debug('right ctrl')
            if modifiers & _left_alt == _left_alt:
                debug('left alt')
            if modifiers & _right_alt == _right_alt:
                debug('right alt')
            if modifiers & _left_gui == _left_gui:
                debug('left gui')
            if modifiers & _right_gui == _right_gui:
                debug('right gui')

        for i in range(2, 8):
            key = report[i]

            # Skip if no key or error rollover
            if key in {0, 1}:
                # debug(f'noop: {i} 0x{key:02X}')
                continue

            key_index = self.index_of(qwerty, key)
            if key_index > -1:
                break

            debug(f'unknown key pressed: 0x{key:02X}')

        return key_index
