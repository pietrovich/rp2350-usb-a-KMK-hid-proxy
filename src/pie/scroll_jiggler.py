import time
import traceback

from kmk.utils import Debug
from kmk.modules import Module
from kmk.keys import KC

debug = Debug('pie.scroll.jiggler')
debug.enabled = False

class ScrollJiggler(Module):
    def __init__(self):
        self._enabled = False
        self._last_jiggled = 0
        self._tapped = False
        self._interval = 30
        self._tap_duration = 0.1
        self._notification_handlers = []
        self._key = KC.SLCK
        self._tap_counter = 0

    def after_hid_send(self, keyboard):
        now = time.monotonic()
        if self._enabled and now - self._last_jiggled > self._interval:
            debug(keyboard)
            self._last_jiggled = now
            keyboard.tap_key(self._key)
            self._tapped = True
            self._tap_counter += 1
            self.notify_all()
            return

        if self._enabled and self._tapped and now - self._last_jiggled > self._tap_duration:
            keyboard.tap_key(self._key)
            self._tapped = False

    @property
    def count(self):
        return self._tap_counter

    def on_status_changed(self, handler):
        self._notification_handlers.append(handler)

    def notify_all(self):
        for handler in self._notification_handlers:
            try:
                handler(self._enabled, self.count)
            except BaseException as e:
                traceback.print_exception(e)
                pass

    def during_bootup(self, keyboard):
        pass

    def enable(self):
        self._enabled = True
        self.notify_all()

    def disable(self):
        self._enabled = False
        self.notify_all()

    def toggle(self):
        if self._enabled:
            self.disable()
        else:
            self.enable()

    def before_matrix_scan(self, sandbox):
        return

    def after_matrix_scan(self, keyboard):
        return

    def before_hid_send(self, sandbox):
        return

    def on_powersave_enable(self, sandbox):
        return

    def on_powersave_disable(self, sandbox):
        return

    def deinit(self, keyboard):
        self._notification_handlers = []