import board
import time
import array
import neopixel


from supervisor import ticks_ms
from kmk.kmk_keyboard import KMKKeyboard
from kmk.kmktime import ticks_diff
from kmk.scheduler import _task_queue, get_due_task

from .auto_scanner import AutoScanner
from .display import Display
from .lag_stats import LagStats
from .keymap import ansi104keys_stub, ansi104coord
from .lock_status import PrintLockStatus
from .scroll_jiggler import ScrollJiggler
from .typing_stats import TypingStats

from kmk.utils import Debug

debug = Debug('usb.ansi.keyboard')
debug.enabled = False

class UsbAnsiKeyboard(KMKKeyboard):
    def __init__(self):
        super().__init__()
        '''
        '''
        self._display: Display|None = None
        self._lock_status_observer = None
        self._scanner = None
        self._jiggler = None
        self._typing_stats = None
        self._lag_stats = None

        self.init()

    def init(self):
        self.keymap = ansi104keys_stub
        self._scanner = AutoScanner()
        self.matrix = self._scanner
        self.matrix.on_change(self.on_matrix_change)
        print('UsbAnsiKeyboard: auto mode (UART link or direct USB keyboard)')

        self._typing_stats = TypingStats()
        self.modules.append(self._typing_stats)

        self._lag_stats = LagStats()
        self.modules.append(self._lag_stats)

        display = Display()
        if display.is_ready():
            self._display = display
            self.extensions.append(display)
            display.set_link_source(lambda: self._scanner.link_str)
            display.set_stats_source(self._typing_stats.snapshot)
            display.set_lag_source(self._lag_stats.snapshot)

        self._lock_status_observer = PrintLockStatus(self._display)
        self.extensions.append(self._lock_status_observer)
        self._lock_status_observer.on_status_changed(self.on_status_leds_changed)

        self._jiggler = ScrollJiggler()
        self.modules.append(self._jiggler)
        self._jiggler.on_status_changed(self.on_jiggler_status_changed)
        self._jiggler.enable()

    def _process_timeouts(self):
        # KMK's version creates the get_due_task() generator on every loop pass (~240 bytes of garbage, ~200 passes a
        # second); look at the queue first and only start the generator when a task is actually due
        t = _task_queue.peek()
        if not t or ticks_diff(t.ph_key, ticks_ms()) > 0:
            return
        for task in get_due_task():
            task()

    def on_status_leds_changed(self, status):
        self._scanner.set_leds(self._lock_status_observer.report)
        if not self._display is None:
            self._display.set_lock_status(status)
            self._display.set_lock_leds(self._lock_status_observer.report)

    def on_jiggler_status_changed(self, status, count):
        if not self._display is None:
            self._display.set_jiggler_status(status, count)

    def on_matrix_change(self):
        if self._display is None:
            return
        self._display.set_counters(self._scanner.pressed_keys_count, self._scanner.released_keys_count)
        self._display.set_mods(self._scanner.mods, self._scanner.mod_str)

    @property
    def typing_stats(self):
        """WPM / word counters; typing_stats.reset() zeroes them."""
        return self._typing_stats

    @property
    def lag_stats(self):
        """Brain-side key lag (average and worst spikes); lag_stats.reset() clears them."""
        return self._lag_stats

    @property
    def jiggler(self):
        return self._jiggler