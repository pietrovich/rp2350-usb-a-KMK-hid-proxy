# Garbage collection in a quiet moment (branch gc-log-headless). A collection costs ~20 ms (it follows the ~170 KB of live
# objects) and when it runs by itself it runs inside whichever pass allocates, i.e. often while a key is being handled.
# This module collects at the end of a pass when no key has been seen for IDLE_MS and at least MIN_EVENTS key events
# (about 1 KB of garbage each) have been handled since the last collection, so the pause lands in a typing pause and the
# heap is nearly empty again when typing resumes. The automatic collection stays as the backstop. A key that arrives
# while this runs waits up to ~20 ms (supervisor/USB are not serviced meanwhile); LagStats cannot see that, it times
# from the moment the scanner hands over the event. Keep this module LAST in keyboard.modules: LagStats times a pass in
# its own after_hid_send, a collection here must not be counted in the lag of the key just sent.
#   IDLEGC <events since the last collection> events, <ms> ms   (one line per collection it does)
import gc
from supervisor import ticks_ms

from kmk.kmktime import ticks_diff
from kmk.modules import Module

IDLE_MS = 300  # no key event, none queued, no HID report pending for this long = idle
MIN_EVENTS = 60  # key events (press or release) since the last collection before an idle one is worth it
VERBOSE = False  # True: one IDLEGC line per collection over serial


class IdleGc(Module):
    def __init__(self):
        self._events = 0
        self._last = ticks_ms()  # last moment anything key-related happened
        self.count = 0  # collections done here
        self.total_ms = 0

    def after_matrix_scan(self, keyboard):
        if keyboard.matrix_update:
            self._events += 1
            self._last = ticks_ms()

    def after_hid_send(self, keyboard):
        if self._events < MIN_EVENTS:
            return
        if keyboard.hid_pending or keyboard.matrix_update_queue:
            self._last = ticks_ms()
            return
        t0 = ticks_ms()
        if ticks_diff(t0, self._last) < IDLE_MS:
            return
        gc.collect()
        dt = ticks_diff(ticks_ms(), t0)
        self.count += 1
        self.total_ms += dt
        if VERBOSE:
            print('IDLEGC %d events, %d ms' % (self._events, dt))
        self._events = 0

    def during_bootup(self, keyboard):
        return

    def before_matrix_scan(self, keyboard):
        return

    def before_hid_send(self, keyboard):
        return

    def on_powersave_enable(self, keyboard):
        return

    def on_powersave_disable(self, keyboard):
        return
