# Brain-side latency for the OLED: milliseconds from the moment the scanner hands KMK a key event to the moment the
# HID report for it has been handed to USB. Only what the brain itself does is visible (KMK processing, modules, the
# HID send); the keyboard/reader side and the PC's USB polling are not. Events whose report is not sent in the same
# loop pass (combos, tap-dance, held-back keys) are skipped: their delay is intentional, not lag.
#   average = mean over the last WINDOW_MS, kept in BUCKETS ring buckets (no allocation in the hot path)
#   spikes  = the three largest lags of the last SPIKE_HOLD_MS
# Resolution is supervisor.ticks_ms(), i.e. 1 ms.
from supervisor import ticks_ms

from kmk.kmktime import ticks_diff
from kmk.modules import Module

BUCKETS = 10
BUCKET_MS = 200  # 10 x 200 ms = 2 s average window
SPIKE_HOLD_MS = 30000
_TICKS_MASK = 0x1FFFFFFF  # ticks_ms wraps at 2**29


class LagStats(Module):
    def __init__(self):
        self._sum = [0] * BUCKETS
        self._cnt = [0] * BUCKETS
        self._idx = 0
        self._bstart = ticks_ms()
        self._spk = [0, 0, 0]
        self._spk_t = [0, 0, 0]
        self._t0 = -1
        self._armed = False

    def reset(self):
        """Forget the average and the spikes (to be bound to a hotkey)."""
        for i in range(BUCKETS):
            self._sum[i] = 0
            self._cnt[i] = 0
        self._bstart = ticks_ms()
        for i in range(3):
            self._spk[i] = 0

    def _advance(self, now):
        gap = ticks_diff(now, self._bstart) // BUCKET_MS
        if gap <= 0:
            return
        sums = self._sum
        cnts = self._cnt
        if gap >= BUCKETS:
            for i in range(BUCKETS):
                sums[i] = 0
                cnts[i] = 0
        else:
            idx = self._idx
            for _ in range(gap):
                idx = (idx + 1) % BUCKETS
                sums[idx] = 0
                cnts[idx] = 0
            self._idx = idx
        self._bstart = (self._bstart + gap * BUCKET_MS) & _TICKS_MASK

    def _add(self, lag, now):
        self._advance(now)
        self._sum[self._idx] += lag
        self._cnt[self._idx] += 1
        spk = self._spk
        spk_t = self._spk_t
        low = 0
        for i in range(3):
            if spk[i] and ticks_diff(now, spk_t[i]) > SPIKE_HOLD_MS:
                spk[i] = 0
            if spk[i] < spk[low]:
                low = i
        if lag > spk[low] or not spk[low]:
            spk[low] = lag
            spk_t[low] = now

    def snapshot(self):
        """(average in tenths of ms or -1 when no key was handled in the window, biggest, second, third spike)."""
        now = ticks_ms()
        self._advance(now)
        total = sum(self._sum)
        count = sum(self._cnt)
        spk = self._spk
        spk_t = self._spk_t
        for i in range(3):
            if spk[i] and ticks_diff(now, spk_t[i]) > SPIKE_HOLD_MS:
                spk[i] = 0
        a, b, c = spk
        if a < b:
            a, b = b, a
        if b < c:
            b, c = c, b
        if a < b:
            a, b = b, a
        return (total * 10 // count if count else -1, a, b, c)

    def after_matrix_scan(self, keyboard):
        self._t0 = ticks_ms() if keyboard.matrix_update else -1

    def before_hid_send(self, keyboard):
        self._armed = self._t0 >= 0 and keyboard.hid_pending

    def after_hid_send(self, keyboard):
        if self._armed:
            self._armed = False
            now = ticks_ms()
            self._add(ticks_diff(now, self._t0), now)

    def during_bootup(self, keyboard):
        return

    def before_matrix_scan(self, keyboard):
        return

    def on_powersave_enable(self, keyboard):
        return

    def on_powersave_disable(self, keyboard):
        return
