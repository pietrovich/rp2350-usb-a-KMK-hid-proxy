# Brain-side latency for the OLED: milliseconds from the moment the scanner hands KMK a key event to the moment the
# HID report for it has been handed to USB. Only what the brain itself does is visible (KMK processing, modules, the
# HID send); the keyboard/reader side and the PC's USB polling are not. Events whose report is not sent in the same
# loop pass (combos, tap-dance, held-back keys) are skipped: their delay is intentional, not lag.
# Counted in events (a press and a release are two), not in time, so a pause in typing changes nothing:
#   average = mean of the last RING_SIZE samples (running sum, O(1) per event)
#   spikes  = the three largest of the last RING_SIZE * SPIKE_AGE_K samples. Three slots (value + position in the
#             sample buffer) are compared with every new sample; a slot whose sample gets overwritten is dropped and
#             the slots are refilled by one pass over the buffer, done lazily from snapshot() (the display calls it
#             while the keys are idle), never inside the key path.
# Resolution is supervisor.ticks_ms(), i.e. 1 ms.
from array import array
from supervisor import ticks_ms

from kmk.kmktime import ticks_diff
from kmk.modules import Module

RING_SIZE = 256  # samples in the average
SPIKE_AGE_K = 4  # a spike stays for RING_SIZE * SPIKE_AGE_K events
_SIZE = RING_SIZE * SPIKE_AGE_K
_MAX_LAG = 65535


class LagStats(Module):
    def __init__(self):
        self._buf = array('H', [0]) * _SIZE
        self._head = 0  # where the next sample goes
        self._count = 0  # samples stored, up to _SIZE
        self._sum = 0  # sum of the newest min(_count, RING_SIZE) samples
        self._sv = [-1, -1, -1]  # spike values, -1 = empty slot
        self._si = [-1, -1, -1]  # their positions in _buf
        self._rescan = False
        self._t0 = -1
        self._armed = False

    def reset(self):
        """Forget the average and the spikes (to be bound to a hotkey)."""
        self._head = 0
        self._count = 0
        self._sum = 0
        self._clear_spikes()
        self._rescan = False

    def _clear_spikes(self):
        for k in range(3):
            self._sv[k] = -1
            self._si[k] = -1

    def _insert(self, lag, i):
        # replace the smallest slot (the oldest of equal ones, so ties keep the newest sample) if lag is not smaller
        sv = self._sv
        si = self._si
        m = 0
        for k in (1, 2):
            if sv[k] < sv[m] or (sv[k] == sv[m] and (i - si[k]) % _SIZE > (i - si[m]) % _SIZE):
                m = k
        if lag >= sv[m]:
            sv[m] = lag
            si[m] = i

    def _add(self, lag):
        if lag > _MAX_LAG:
            lag = _MAX_LAG
        i = self._head
        if self._count >= RING_SIZE:
            self._sum -= self._buf[(i - RING_SIZE) % _SIZE]
        self._sum += lag
        si = self._si
        for k in range(3):
            if si[k] == i:  # this slot's sample is about to be overwritten
                si[k] = -1
                self._sv[k] = -1
                self._rescan = True
        self._buf[i] = lag
        self._head = (i + 1) % _SIZE
        if self._count < _SIZE:
            self._count += 1
        self._insert(lag, i)

    def snapshot(self):
        """(average in tenths of ms or -1 when nothing was measured yet, biggest, second, third spike)."""
        if self._rescan:
            self._rescan = False
            self._clear_spikes()
            buf = self._buf
            count = self._count
            start = self._head if count >= _SIZE else 0
            for n in range(count):
                i = (start + n) % _SIZE
                self._insert(buf[i], i)
        a, b, c = self._sv
        if a < b:
            a, b = b, a
        if b < c:
            b, c = c, b
        if a < b:
            a, b = b, a
        n = self._count if self._count < RING_SIZE else RING_SIZE
        return (self._sum * 10 // n if n else -1, a if a > 0 else 0, b if b > 0 else 0, c if c > 0 else 0)

    def after_matrix_scan(self, keyboard):
        self._t0 = ticks_ms() if keyboard.matrix_update else -1

    def before_hid_send(self, keyboard):
        self._armed = self._t0 >= 0 and keyboard.hid_pending

    def after_hid_send(self, keyboard):
        if self._armed:
            self._armed = False
            self._add(ticks_diff(ticks_ms(), self._t0))

    def during_bootup(self, keyboard):
        return

    def before_matrix_scan(self, keyboard):
        return

    def on_powersave_enable(self, keyboard):
        return

    def on_powersave_disable(self, keyboard):
        return
