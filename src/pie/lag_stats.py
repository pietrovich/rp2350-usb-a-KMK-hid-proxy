# Brain-side latency for the OLED: milliseconds from the moment the scanner hands KMK a key event to the moment the
# HID report for it has been handed to USB. Only what the brain itself does is visible (KMK processing, modules, the
# HID send); the keyboard/reader side and the PC's USB polling are not. Events whose report is not sent in the same
# loop pass (combos, tap-dance, held-back keys) are skipped: their delay is intentional, not lag.
# Counted in events (a press and a release are two), not in time, so a pause in typing changes nothing. Two
# alternative views, LAG_MODE picks the one that runs (the other costs nothing); both give four OLED fields:
#   'percentiles': PERCENTILES (three, ascending) and the maximum over the last PERCENTILE_WINDOW samples. A histogram
#                  with one counter per millisecond (0..99, the last one means 99+) is updated per event, the
#                  percentiles are read off it from snapshot() (the display calls it while the keys are idle).
#   'spikes':      average of the last RING_SIZE samples (running sum) and the three largest of the last
#                  RING_SIZE * SPIKE_AGE_K samples. Three slots (value + position in the sample buffer) are compared
#                  with every new sample; a slot whose sample gets overwritten is dropped and the slots are refilled
#                  by one pass over the buffer, lazily from snapshot(), never inside the key path.
# Resolution is supervisor.ticks_ms(), i.e. 1 ms.
import gc
from array import array
from supervisor import ticks_ms

from kmk.kmktime import ticks_diff
from kmk.modules import Module

LAG_MODE = 'percentiles'  # 'percentiles' or 'spikes'

PERCENTILES = (50, 95, 99)  # exactly three, ascending; the fourth field is always the maximum
PERCENTILE_WINDOW = 1024  # samples in the percentile view

RING_SIZE = 256  # samples in the average ('spikes' view)
SPIKE_AGE_K = 4  # a spike stays for RING_SIZE * SPIKE_AGE_K events

# Diagnostics: a lag above SLOW_PRINT_MS is printed over the serial console with the free heap before and after it (a
# jump up means a garbage collection ran inside the event: that was the source of the ~28 ms spikes), the queue length
# and the uptime (ticks_ms starts at about 536811 s). None = off. The heap is read before the timer starts and after
# it stops, so it is not in the lag numbers, but gc.mem_free() is slow, so keep it off normally.
SLOW_PRINT_MS = None

_SIZE = RING_SIZE * SPIKE_AGE_K
_MAX_LAG = 65535
_BINS = 100  # histogram bins: 0..98 ms, the last one is 99+


def _ms(v):
    return str(v) if v < _BINS - 1 else '99+'


class LagStats(Module):
    def __init__(self):
        self._t0 = -1
        self._free0 = 0
        self._armed = False
        self._head = 0  # where the next sample goes
        self._count = 0  # samples stored
        if LAG_MODE == 'percentiles':
            self._size = PERCENTILE_WINDOW
            self._buf = array('B', [0]) * PERCENTILE_WINDOW
            self._bins = [0] * _BINS
            self._add = self._add_hist
            self.snapshot = self._snapshot_hist
        else:
            self._size = _SIZE
            self._buf = array('H', [0]) * _SIZE
            self._sum = 0  # sum of the newest min(_count, RING_SIZE) samples
            self._sv = [-1, -1, -1]  # spike values, -1 = empty slot
            self._si = [-1, -1, -1]  # their positions in _buf
            self._rescan = False
            self._add = self._add_spikes
            self.snapshot = self._snapshot_spikes

    def reset(self):
        """Forget all samples (to be bound to a hotkey)."""
        self._head = 0
        self._count = 0
        if LAG_MODE == 'percentiles':
            for v in range(_BINS):
                self._bins[v] = 0
        else:
            self._sum = 0
            self._clear_spikes()
            self._rescan = False

    # --- percentiles ---

    def _add_hist(self, lag):
        if lag >= _BINS:
            lag = _BINS - 1
        i = self._head
        bins = self._bins
        if self._count >= PERCENTILE_WINDOW:
            bins[self._buf[i]] -= 1  # the sample about to be overwritten leaves the window
        else:
            self._count += 1
        self._buf[i] = lag
        bins[lag] += 1
        self._head = (i + 1) % PERCENTILE_WINDOW

    def _snapshot_hist(self):
        """Four strings for the OLED: the percentiles and the maximum (nearest rank); '-' before the first sample."""
        n = self._count
        if not n:
            return ('-', '', '', '')
        bins = self._bins
        ranks = [(n * p + 99) // 100 for p in PERCENTILES]
        out = ['', '', '', '']
        k = 0
        cum = 0
        top = 0
        for v in range(_BINS):
            c = bins[v]
            if c:
                cum += c
                top = v
                while k < 3 and cum >= ranks[k]:
                    out[k] = _ms(v)
                    k += 1
        out[3] = _ms(top)
        return tuple(out)

    # --- average and three spikes ---

    def _clear_spikes(self):
        for k in range(3):
            self._sv[k] = -1
            self._si[k] = -1

    def _insert(self, lag, i):
        # replace the smallest slot (the oldest of equal ones, so ties keep the newest sample) if lag is not smaller
        sv = self._sv
        si = self._si
        size = self._size
        m = 0
        for k in (1, 2):
            if sv[k] < sv[m] or (sv[k] == sv[m] and (i - si[k]) % size > (i - si[m]) % size):
                m = k
        if lag >= sv[m]:
            sv[m] = lag
            si[m] = i

    def _add_spikes(self, lag):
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

    def _snapshot_spikes(self):
        """Four strings for the OLED: the average in ms (one decimal) and the three biggest spikes."""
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
        if not n:
            return ('-', '', '', '')
        avg = min(self._sum * 10 // n, 999)
        return ('%d.%d' % (avg // 10, avg % 10), _ms(max(a, 0)), _ms(max(b, 0)), _ms(max(c, 0)))

    def after_matrix_scan(self, keyboard):
        if SLOW_PRINT_MS is not None:
            self._free0 = gc.mem_free() if keyboard.matrix_update else 0
        self._t0 = ticks_ms() if keyboard.matrix_update else -1

    def before_hid_send(self, keyboard):
        self._armed = self._t0 >= 0 and keyboard.hid_pending

    def after_hid_send(self, keyboard):
        if self._armed:
            self._armed = False
            lag = ticks_diff(ticks_ms(), self._t0)
            self._add(lag)
            if SLOW_PRINT_MS is not None and lag > SLOW_PRINT_MS:
                print('SLOW %d ms at %d s: free %d -> %d, queue %d' % (
                    lag, ticks_ms() // 1000, self._free0, gc.mem_free(), len(keyboard.matrix_update_queue)))

    def during_bootup(self, keyboard):
        return

    def before_matrix_scan(self, keyboard):
        return

    def on_powersave_enable(self, keyboard):
        return

    def on_powersave_disable(self, keyboard):
        return
