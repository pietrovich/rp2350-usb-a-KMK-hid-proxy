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
        self._prev_message = array.array("b", [0] * 8)
        # 104-key ansi layout translated into virtual matrix of 6 rows x 21 column
        self._key_count = 6 * 21
        self.offset = 0  # Will be set by KMK if needed
        self.pressed_keys_known = []
        self.queue = []

        # # Track previous state for change detection
        # self._prev_state = [True] * self._key_count  # True = not pressed (active low)


    def scan_for_changes(self):
        if self.ukbd is None:
            return None

        count = 0
        buf = array.array("b", [0] * 8)
        # try to read data from the keyboard
        try:
            count = self.ukbd.read(self.kbd_endpoint_address, buf, 5)
            debug(count)
        except usb.core.USBTimeoutError:
            # if there is no data it will raise USBTimeoutError
            # Nothing to do if there is no data for this keyboard
            count = -1
            #return None

        if count > 0:
            pressed_now = self.get_keys_pressed(buf)
            # none is returned if rollover error occurred
            # lets skip this frame and wait for next report
            if pressed_now is None:
                return None


            debug('buffer:', buf)
            debug('queue before:', self.queue)
            debug('reported pressed:', pressed_now)
            debug('known pressed before:', self.pressed_keys_known)
            for pix in self.pressed_keys_known:
                if not pix in pressed_now:
                    self.pressed_keys_known.remove(pix)
                    self.queue.append(KeypadEvent(pix, False))

            for cix in pressed_now:
                if not cix in self.pressed_keys_known:
                    self.pressed_keys_known.append(cix)
                    self.queue.append(KeypadEvent(cix, True))

            debug('known pressed after:', self.pressed_keys_known)
            debug('queue after:', self.queue)

        e = None
        if len(self.queue) > 0:
            e = self.queue.pop()
            debug('sending', e)
            debug('queue after sent key:', len(self.queue), self.queue)

        return e  # No changes

    @property
    def key_count(self):
        return self._key_count

    @staticmethod
    def index_of(list_like, elem):
        try:
            return list_like.index(elem)
        except ValueError:
            return -1

    def get_keys_pressed(self, report: array[int]):
        pressed = []

        modifiers = report[0]
        if modifiers != 0:
            # debug(f'modifiers 0b{modifiers:08b}')
            if modifiers & _left_ctrl == _left_ctrl:
                pressed.append(self.index_of(qwerty, 0xE0))
            if modifiers & _left_shift == _left_shift:
                pressed.append(self.index_of(qwerty, 0xE1))
            if modifiers & _left_alt == _left_alt:
                pressed.append(self.index_of(qwerty, 0xE2))
            if modifiers & _left_gui == _left_gui:
                pressed.append(self.index_of(qwerty, 0xE3))
            if modifiers & _right_ctrl == _right_ctrl:
                pressed.append(self.index_of(qwerty, 0xE4))
            if modifiers & _right_shift == _right_shift:
                pressed.append(self.index_of(qwerty, 0xE5))
            if modifiers & _right_alt == _right_alt:
                pressed.append(self.index_of(qwerty, 0xE6))
            if modifiers & _right_gui == _right_gui:
                pressed.append(self.index_of(qwerty, 0xE7))

        for i in range(2, 8):
            key = report[i]

            # Skip if no key or error rollover
            if key == 0:
                continue

            if key == 1:
                return None

            key_index = self.index_of(qwerty, key)
            if key_index > -1:
                pressed.append(key_index)
            else:
                debug(f'unknown key pressed: 0x{key:02X}')

        return pressed
