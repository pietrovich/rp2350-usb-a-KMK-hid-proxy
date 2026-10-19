import array
import sys
import time
import usb
import traceback

from keypad import Event as KeypadEvent
from kmk.scanners import Scanner
from usb.core import Device
from kmk.utils import Debug
from .ansi104 import qwerty
from .upstream import Upstream

debug = Debug('usb.scanner')
debug.enabled = False

_left_ctrl = 1
_left_shift = 1 << 1
_left_alt = 1 << 2
_left_gui = 1 << 3
_right_ctrl = 1 << 4
_right_shift = 1 << 5
_right_alt = 1 << 6
_right_gui = 1 << 7

SCAN_LAP_COUNT = 10000
# max wait for a keyboard report per scan; an idle scan blocks this long (a report ends the wait at once)
UPSTREAM_TIMEOUT = 10
MIN_DELAY_BETWEEN_SCANS = 4 * 1000000 # (2ms)
#
class UKbdScanner(Scanner):
    def __init__(self, timeout = UPSTREAM_TIMEOUT):
        self._upstream = Upstream()
        self._max_wait_time = timeout
        self.last_modifiers = 0
        # reused for every read and the last processed report: allocating a buffer per scan made ~90 KB of garbage
        # every few seconds, and the resulting garbage collections were the ~28 ms lag spikes
        self._buf = array.array("b", [0] * 8)
        self._prev_message = array.array("b", [0] * 8)
        # 104-key ansi layout translated into virtual matrix of 6 rows x 21 column
        self._key_count = 6 * 21
        self.offset = 0  # Will be set by KMK if needed
        self.pressed_keys_known = []
        self.pressed_mods_known = []
        self.queue = []
        self.phantom = False
        self._last_scan_freq_report = 0
        self._last_scan_freq_report_ns = 0
        self._scan_freq_counter = 0
        self.scan_counter = 0
        self._pressed_keys_count = 0
        self._released_keys_count = 0
        self._on_change_handlers = []
        self._mods = 0
        self._mods_str = ' '
        self._last_scan_ns = 0

        # # Track previous state for change detection
        # self._prev_state = [True] * self._key_count  # True = not pressed (active low)


    def scan_for_changes(self):
        changes = False
        e = None
        try:
            self.scan_counter += 1
            if self.scan_counter % 1000 == 0:
                # debug('.' * 100)
                pass

            if len(self.queue) > 0:
                e = self.queue.pop()
            if not e is None:
                if debug.enabled:
                    debug('sending', e)
                    debug('queue after sent key:', len(self.queue), self.queue)
                return e

            if not self._upstream.is_ready():
                return None

            self._scan_freq_counter += 1
            now = 0
            # now = time.monotonic_ns()
            #
            # if self._last_scan_ns > now:
            #     self._last_scan_ns = 0

            # skip scans unless at MIN_DELAY_BETWEEN_SCANS ns passed since last one
            # to be sure we don't hammer upstream too often
            # if now - self._last_scan_ns < MIN_DELAY_BETWEEN_SCANS:
            #     return None

            self._last_scan_ns = now
            count = 0
            buf = self._buf
            # try to read data from the keyboard
            try:
                count = self._upstream.read(buf, self._max_wait_time)
            except usb.core.USBTimeoutError:
                # if there is no data it will raise USBTimeoutError
                # Nothing to do if there is no data for this keyboard
                count = -1
                #return None

            if count >= 0 and buf != self._prev_message:
                # the keyboard repeats an unchanged report (SET_IDLE), which cannot produce events
                prev = self._prev_message
                for i in range(8):
                    prev[i] = buf[i]
                phantom, mods, keys = self.get_keys_pressed(buf)
                # if debug.enabled:
                #     debug('buffer:', buf)
                #     debug('queue before:', self.queue)
                #     debug('reported phantom:', phantom)
                #     debug('reported mods:', mods)
                #     debug('reported keys:', keys)
                #     debug('known pressed mods:', self.pressed_mods_known)
                #     debug('known pressed keys:', self.pressed_keys_known)
                #     debug('')


                released_keys = []
                released_mods = []
                for pix in self.pressed_mods_known:
                    if not pix in mods:
                        released_mods.append(pix)

                if not phantom:
                    for pix in self.pressed_keys_known:
                        if not pix in keys:
                            released_keys.append(pix)

                for rix in released_keys:
                    changes = True
                    self._released_keys_count += 1
                    self.pressed_keys_known.remove(rix)
                    self.queue.append(KeypadEvent(rix, False))
                    if debug.enabled:
                        debug('released key ', rix)

                for rix in released_mods:
                    changes = True
                    self._released_keys_count += 1
                    self.pressed_mods_known.remove(rix)
                    self.queue.append(KeypadEvent(rix, False))
                    if debug.enabled:
                        debug('released mod ', rix)

                for mix in mods:
                    if not mix in self.pressed_mods_known:
                        changes = True
                        self._pressed_keys_count += 1
                        self.pressed_mods_known.append(mix)
                        self.queue.append(KeypadEvent(mix, True))

                for kix in keys:
                    if not kix in self.pressed_keys_known:
                        changes = True
                        self._pressed_keys_count += 1
                        self.pressed_keys_known.append(kix)
                        self.queue.append(KeypadEvent(kix, True))

                self.phantom = phantom
                # if debug.enabled:
                #     debug('report processed')
                #     debug('queue after:', self.queue)
                #     debug('known pressed mods:', self.pressed_mods_known)
                #     debug('known pressed keys:', self.pressed_keys_known)
                #     debug('')
                #     debug('')

            # if self._scan_freq_counter > SCAN_LAP_COUNT:
            #     self._scan_freq_counter = 0
            #     now = time.monotonic()
            #     now_ns = time.monotonic_ns()
            #     diff = now - self._last_scan_freq_report
            #     diff_ms = (now_ns - self._last_scan_freq_report_ns) / 1000000
            #     self._last_scan_freq_report = now
            #     self._last_scan_freq_report_ns = now_ns
            #     print(f'{now} : {SCAN_LAP_COUNT} scans in {diff} sec = {diff / SCAN_LAP_COUNT} sec/scan')
            #     print(f'{now} : {SCAN_LAP_COUNT} scans in {diff_ms} msec = {diff_ms / SCAN_LAP_COUNT} msec/scan')

        except BaseException as error:
            if isinstance(error, KeyboardInterrupt):
                print('Interrupted. Aborting')
                sys.exit()

            print('Unexpected error in scanner')
            print(error)
            traceback.print_exception(error)

        if changes:
            self.notify_changes()

        if len(self.queue) > 0:
            e = self.queue.pop()
        if debug.enabled and not e is None:
            debug('sending', e)
            debug('queue after sent key:', len(self.queue), self.queue)

        return e

    def on_change(self, handler):
        self._on_change_handlers.append(handler)

    def set_leds(self, mask):
        self._upstream.set_leds(mask)

    def notify_changes(self):
        for handler in self._on_change_handlers:
            try:
                handler()
            except BaseException as e:
                traceback.print_exception(e)
                pass

    @property
    def key_count(self):
        return self._key_count

    @property
    def pressed_keys_count(self):
        return self._pressed_keys_count

    @property
    def released_keys_count(self):
        return self._released_keys_count

    @property
    def mod_str(self):
        return self._mods_str

    @property
    def mods(self):
        return self._mods

    @staticmethod
    def index_of(list_like, elem):
        try:
            return list_like.index(elem)
        except ValueError:
            return -1

    def get_keys_pressed(self, report: array[int]):
        phantom = False
        mods = []
        keys = []

        modifiers = report[0]
        self._mods = modifiers
        if modifiers != 0:
            self._mods_str = ''
            # debug(f'modifiers 0b{modifiers:08b}')
            if modifiers & _left_ctrl == _left_ctrl:
                mods.append(self.index_of(qwerty, 0xE0))
                self._mods_str += 'C'
            if modifiers & _left_shift == _left_shift:
                self._mods_str += 'S'
                mods.append(self.index_of(qwerty, 0xE1))
            if modifiers & _left_alt == _left_alt:
                self._mods_str += 'A'
                mods.append(self.index_of(qwerty, 0xE2))
            if modifiers & _left_gui == _left_gui:
                self._mods_str += 'G'
                mods.append(self.index_of(qwerty, 0xE3))
            if modifiers & _right_ctrl == _right_ctrl:
                self._mods_str += 'c'
                mods.append(self.index_of(qwerty, 0xE4))
            if modifiers & _right_shift == _right_shift:
                self._mods_str += 's'
                mods.append(self.index_of(qwerty, 0xE5))
            if modifiers & _right_alt == _right_alt:
                self._mods_str += 'a'
                mods.append(self.index_of(qwerty, 0xE6))
            if modifiers & _right_gui == _right_gui:
                self._mods_str += 'g'
                mods.append(self.index_of(qwerty, 0xE7))
        else:
            self._mods_str = ' '

        for i in range(2, 8):
            key = report[i]

            # Skip if no key or error rollover
            if key == 0:
                continue

            if key == 1:
                phantom = True
                continue

            key_index = self.index_of(qwerty, key)
            if key_index > -1:
                keys.append(key_index)
            else:
                debug(f'\n\n\nunknown key pressed: 0x{key:02X}\n\n\n')

        return phantom, mods, keys
