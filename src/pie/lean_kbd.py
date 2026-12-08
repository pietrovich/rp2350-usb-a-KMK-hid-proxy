# SPDX-License-Identifier: GPL-3.0-only
# Derived from KMK (https://github.com/KMKfw/kmk_firmware), not covered by the WTFPL of this repository.
# KMKKeyboard without the per-pass and per-key-event garbage of the stock loop and HID code. Measured on a bare KMK keyboard
# with probes kept on the branch cp10-experiment (pie/gc_probe*.py, 2026-10-19). Each garbage collection costs ~20 ms
# (it follows the ~170 KB of live objects), so less garbage means fewer of them.
# Stock KMK allocates 80.8 bytes on every loop pass,
#   48.9 B  _process_timeouts: the get_due_task() generator is created on every pass,
#   31.9 B  _main_loop: `self.sandbox.active_layers = self.active_layers.copy()` makes a new list on every pass.
# and 208 bytes for every key event (a press or a release),
#   ~50 B  pre_process_key: `self.modules[index:]` copies the module list for every event,
#   ~165 B _send_hid: AbstractHID.create_report / send build a dict view and its iterator each (device_map.keys()),
#          Report.clear() uses enumerate() (an object and a tuple per byte) for the non-keyboard reports and
#          KeyboardReport.pending = False copies the buffer with a slice (`prev_buffer[:] = buffer[:]`).
# The replacements below do the same work without those allocations: _main_loop is KMK's own (kmk/kmk_keyboard.py) with
# the copy made conditional, _process_timeouts looks at the task queue before it starts the generator, the HID helper
# loops over a tuple of the reports (built again only when device_map changes) and the byte loops use while. Result:
# 2.8 B per idle pass and 0 B per key event on the bare keyboard, and the same reports as KMK's own code (checked
# on the board by comparing create_report / send / pending for 19 key combinations). The vendored kmk/ stays untouched
# (it equals the current upstream, nothing newer fixes this); the report classes are patched at import because KMK has no
# hook for this, the HID helper's two methods per instance in _init_hid.
from supervisor import ticks_ms

import kmk.hid as _hid
from kmk.kmk_keyboard import KMKKeyboard, debug_error
from kmk.kmktime import ticks_diff
from kmk.scheduler import _task_queue, get_due_task


def _clear(self):
    # Report.clear without enumerate(): same behaviour (zero what is set, mark the report pending)
    buf = self.buffer
    i = 0
    n = len(buf)
    while i < n:
        if buf[i]:
            buf[i] = 0x00
            self.pending = True
        i += 1


def _kbd_set_pending(self, v):
    # KeyboardReport: pending = False remembers the sent report; copy bytewise instead of prev_buffer[:] = buffer[:]
    if v is False:
        buf = self.buffer
        prev = self.prev_buffer
        i = 0
        n = len(buf)
        while i < n:
            prev[i] = buf[i]
            i += 1


def _kbd_get_pending(self):
    return self.buffer != self.prev_buffer


_hid.Report.clear = _clear
_hid.KeyboardReport.pending = property(_kbd_get_pending, _kbd_set_pending)


def _lean_hid(h):
    # the reports of device_map as a tuple, rebuilt only when device_map has changed (the setup task fills it later)
    cache = [(), 0]

    def reports():
        dm = h.device_map
        if len(dm) != cache[1]:
            cache[0] = tuple(dm.keys())
            cache[1] = len(dm)
        return cache[0]

    def create_report(keys):
        for report in reports():
            report.clear()
        report_map = h.report_map
        for key in keys:
            action = report_map.get(type(key))
            if action:
                action(key)

    def send():
        device_map = h.device_map
        for report in reports():
            if report.pending:
                device_map[report].send_report(report.buffer)
                report.pending = False

    h.create_report = create_report
    h.send = send


class LeanKMKKeyboard(KMKKeyboard):
    def _init_hid(self):
        super()._init_hid()
        _lean_hid(self._hid_helper)

    def pre_process_key(self, key, is_pressed, int_coord=None, index=0):
        # KMK's own, minus the copy of the module list (self.modules[index:]); modules added while a key is being
        # processed are seen by this loop (KMK's copy would not see them), none of ours do that
        modules = self.modules
        n = len(modules)
        i = index
        while i < n:
            module = modules[i]
            try:
                key = module.process_key(self, key, is_pressed, int_coord)
                if key is None:
                    break
            except Exception as err:
                debug_error(module, 'process_key', err)
            i += 1

        if int_coord is not None:
            if is_pressed:
                self._coordkeys_pressed[int_coord] = key

        if key:
            self.process_key(key, is_pressed, int_coord)

    def _process_timeouts(self):
        # look at the queue first and only start the generator when a task is actually due
        t = _task_queue.peek()
        if not t or ticks_diff(t.ph_key, ticks_ms()) > 0:
            return
        for task in get_due_task():
            task()

    def _main_loop(self):
        # a copy only when the layers changed (list equality allocates nothing)
        if self.sandbox.active_layers != self.active_layers:
            self.sandbox.active_layers = self.active_layers.copy()

        self.before_matrix_scan()

        self._process_resume_buffer()

        for matrix in self.matrix:
            update = matrix.scan_for_changes()
            if update:
                self.matrix_update = update
                break
        self.sandbox.matrix_update = self.matrix_update
        self.sandbox.secondary_matrix_update = self.secondary_matrix_update

        self.after_matrix_scan()

        if self.secondary_matrix_update:
            self.matrix_update_queue.append(self.secondary_matrix_update)
            self.secondary_matrix_update = None

        if self.matrix_update:
            self.matrix_update_queue.append(self.matrix_update)
            self.matrix_update = None

        # only handle one key per cycle.
        if self.matrix_update_queue:
            self._handle_matrix_report(self.matrix_update_queue.pop(0))

        self.before_hid_send()

        if self.hid_pending:
            self._send_hid()

        self._process_timeouts()

        if self.hid_pending:
            self._send_hid()

        self.after_hid_send()

        if self._trigger_powersave_enable:
            self.powersave_enable()

        if self._trigger_powersave_disable:
            self.powersave_disable()
