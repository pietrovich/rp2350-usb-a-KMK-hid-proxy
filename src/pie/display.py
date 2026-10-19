import board
import busio
import traceback
import gc
import time
import displayio
from . import splash
from . import drive
from . import icons
from .tiletext import TileText, CELL_W, CELL_H
from kmk.extensions.display.ssd1306 import SSD1306
from kmk.extensions.display import Display as KmkDisplay
from kmk.utils import Debug
from supervisor import ticks_ms
from kmk.kmktime import ticks_add, ticks_diff

debug = Debug('pie.display')
debug.enabled = False

I2C_FREQUENCY = splash.I2C_FREQUENCY
# SSD1306 contrast, 0.0 .. 1.0 (the panel is 1-bit, so there is no per-field gray; this dims everything at once)
BRIGHTNESS = 0.2
# The screen is built once from fixed-position TileText fields (see tiletext.py); a redraw only rewrites the
# characters that changed, so it costs ~0.5 ms and displayio sends a few dozen bytes. Measured on the previous
# Label based version: 3-4 ms per redraw (spikes to 30 ms), I2C refresh of the dirty area only ~0.25 ms, raw
# I2C 10.5 us/byte at 1 MHz. Still draw only when something changed and no key was handled for IDLE_BEFORE_RENDER
# seconds.
IDLE_BEFORE_RENDER = 0.05
MIN_RENDER_INTERVAL = 0.1
# Indicators (layer, Num/Scroll/Caps, modifiers, jiggler, link icons) are not held back by the idle rules below: they
# are checked every INDICATOR_INTERVAL seconds and drawn when they changed. Only the numbers wait for the idle time.
INDICATOR_INTERVAL = 0.05
# Buffered mode: the number fields are not even touched while typing (they are only updated once the keyboard has been
# idle, i.e. no matrix event and no HID report sent to the PC, for BUFFERED_IDLE seconds), so the I2C write can never
# collide with input. Price: the screen freezes during active typing and catches up BUFFERED_IDLE s after the last key.
# Set BUFFERED = False for the old behaviour (draw whenever the keys were idle for IDLE_BEFORE_RENDER).
BUFFERED = True
BUFFERED_IDLE = 3
# Collect garbage once per idle period (right before the first buffered draw), so the heap is fresh when typing starts
# and a collection is less likely to land inside a key event. Only in buffered mode.
GC_ON_IDLE = True


class Display(KmkDisplay):
    def __init__(self):
        self._ready = False
        self._root = None
        # integer ms ticks, not time.monotonic(): floats are heap objects and every loop pass made some garbage
        self._lastRender = ticks_add(ticks_ms(), -60000)
        self._last_activity = self._lastRender
        self._idle_ms = int((BUFFERED_IDLE if BUFFERED else IDLE_BEFORE_RENDER) * 1000)
        self._min_render_ms = int(MIN_RENDER_INTERVAL * 1000)
        self._ind_ms = int(INDICATOR_INTERVAL * 1000)
        self._last_ind_check = self._lastRender
        self._last_ind_state = None
        self._gc_done = False
        self._last_state = None
        self._lock_status = '...'
        self._lock_leds = 0  # HID LED bits from the PC: 1 Num, 2 Caps, 4 Scroll
        self._jiggler_enabled = False
        self._jiggler_taps_count = 0
        self._keys_pressed = 0
        self._keys_released = 0
        self._mods = 0
        self._mod_str = ' '
        self._link_fn = None
        self._stats_fn = None
        self._lag_fn = None
        try:
            splash.hide()  # frees the I2C pins used by the early boot message
            i2c = busio.I2C(splash.I2C_SCL, splash.I2C_SDA, frequency=I2C_FREQUENCY)
            driver = SSD1306(i2c=i2c)
            super().__init__(
                display=driver,
                width=128,
                height=64,
                dim_time=5,
                dim_target=0.1,
                off_time=120,
                brightness=BRIGHTNESS,
                entries=[],  # we draw our own TileGrids, KMK's Label based entries are not used
            )
            self._ready = True
            debug('display is ready')
        except Exception as e:
            print('OLED initialization error ', e, type(e))

    def is_ready(self):
        return self._ready

    def during_bootup(self, keyboard):
        super().during_bootup(keyboard)
        # displayio's default is a background refresh up to 60 times a second; its blocking I2C write could land in
        # the middle of a key event. Refresh by hand from render(), only when something changed and the keys are idle.
        try:
            self.display.display.auto_refresh = False
        except Exception as e:
            print('OLED auto_refresh error ', e, type(e))

    def _build(self):
        # 21 columns x 5 rows of 6x12 cells. Top row: layer tile at the left (inverted above layer 0), status icons
        # (12x12, 1 px apart) at the right: Num, Scroll, Caps | USB drive | keyboard | mode (USB plug / reader link)
        root = displayio.Group()
        w = CELL_W
        h = CELL_H
        self._i_layer = icons.Icon(root, 0, 0, icons.DIGIT)
        x = 128 - (6 * (icons.ICON_W + 1) - 1)
        step = icons.ICON_W + 1
        self._i_num = icons.Icon(root, x, 0)
        self._i_scroll = icons.Icon(root, x + step, 0)
        self._i_caps = icons.Icon(root, x + 2 * step, 0)
        self._i_drive = icons.Icon(root, x + 3 * step, 0, icons.FLOPPY if drive.is_visible() else icons.BLANK)
        self._i_kbd = icons.Icon(root, x + 4 * step, 0)
        self._i_mode = icons.Icon(root, x + 5 * step, 0)
        self._f_mods = TileText(root, 0, h, 8)
        self._f_jiggler = TileText(root, 13 * w, h + 2, 8, right=True)
        # WPM/words without labels: a fixed 3-char WPM field, a slash, then the word count; keys pressed at the right
        self._f_wpm = TileText(root, 0, 3 * h + 4, 3, right=True)
        TileText(root, 3 * w, 3 * h + 4, 1, '/')
        self._f_words = TileText(root, 4 * w, 3 * h + 4, 7)
        self._f_pressed = TileText(root, 13 * w, 3 * h + 4, 8, right=True)
        # lag row: four numbers (see lag_stats.py for what they are), 4 columns each, 1 apart, no labels
        self._f_lag = [TileText(root, 5 * i * w, 2 * h + 2, 4, right=True) for i in range(4)]
        # bottom row: uptime, keys released
        self._f_uptime = TileText(root, 0, 4 * h + 4, 10)
        self._f_released = TileText(root, 13 * w, 4 * h + 4, 8, right=True)
        self._root = root
        self.display.root_group = root

    def render(self, layer):
        now = ticks_ms()
        dirty = False
        try:
            if self._root is None:
                self._build()

            # indicators (layer, lock LEDs, modifiers, jiggler, link icons): no idle requirement, looked at every
            # INDICATOR_INTERVAL; only the tiles that changed are rewritten, so the refresh is tiny
            if ticks_diff(now, self._last_ind_check) > self._ind_ms:
                self._last_ind_check = now
                link = self._link_fn() if self._link_fn is not None else ' '
                ind = (layer, self._lock_leds, self._mod_str, link, self._jiggler_enabled, self._jiggler_taps_count)
                if ind != self._last_ind_state:
                    self._last_ind_state = ind
                    self._i_layer.set(icons.DIGIT + (layer if layer < 10 else 9))
                    self._i_layer.set_inverted(layer > 0)
                    leds = self._lock_leds
                    self._i_num.set(icons.NUM if leds & 1 else icons.BLANK)
                    self._i_scroll.set(icons.SCROLL if leds & 4 else icons.BLANK)
                    self._i_caps.set(icons.CAPS if leds & 2 else icons.BLANK)
                    self._set_link_icons(link)
                    self._f_mods.set(self._mod_str)
                    self._f_jiggler.set(('* ' if self._jiggler_enabled else ' ') + str(self._jiggler_taps_count))
                    dirty = True

            # numbers (counters, WPM, lag, uptime): wait for the keyboard to be idle (see BUFFERED)
            if ticks_diff(now, self._lastRender) > self._min_render_ms and ticks_diff(now, self._last_activity) > self._idle_ms:
                if GC_ON_IDLE and BUFFERED and not self._gc_done:
                    self._gc_done = True
                    gc.collect()
                else:
                    tenths = int(time.monotonic() * 10)
                    stats = self._stats_fn() if self._stats_fn is not None else (0, 0)
                    lag = self._lag_fn() if self._lag_fn is not None else ('-', '', '', '')
                    state = (tenths, self._keys_pressed, self._keys_released, stats, lag)
                    if state != self._last_state:
                        self._last_state = state
                        self._lastRender = now
                        self._f_wpm.set(str(stats[0]))
                        self._f_words.set(str(stats[1]))
                        for i in range(4):
                            self._f_lag[i].set(lag[i])
                        self._f_pressed.set(str(self._keys_pressed))
                        self._f_released.set(str(self._keys_released))
                        self._f_uptime.set('%d.%d' % (tenths // 10, tenths % 10))
                        dirty = True

            if dirty:
                self.timer_start = ticks_ms()
                self.display.display.refresh()
        except BaseException as e:
            traceback.print_exception(e)

    def _set_link_icons(self, link):
        # link_str: WAIT (reader not seen yet), UART / UART K / UART - (reader link, keyboard unknown / present /
        # absent), HID K / HID - (keyboard on the brain's own USB-A, present / absent)
        if link.startswith('HID'):
            self._i_mode.set(icons.USB)
        elif link == 'WAIT':
            self._i_mode.set(icons.BLANK)
        else:
            self._i_mode.set(icons.LINK)
        if link == 'WAIT':
            self._i_kbd.set(icons.BLANK)
        else:
            self._i_kbd.set(icons.KBD if link.endswith(' K') else icons.KBD_OFF)

    def before_matrix_scan(self, sandbox):
        rendered = sandbox.active_layers[0] != self.prev_layer
        super().before_matrix_scan(sandbox)

        if not rendered:
            self.render(self.prev_layer)

    def before_hid_send(self, sandbox):
        # runs every loop pass; hid_pending is set when a report is about to go out (misses reports queued later in
        # the same pass by timeouts, those are covered by the matrix activity that started them)
        if BUFFERED and sandbox.hid_pending:
            self._last_activity = ticks_ms()
            self._gc_done = False

    def set_link_source(self, fn):
        self._link_fn = fn

    def set_lag_source(self, fn):
        self._lag_fn = fn

    def set_stats_source(self, fn):
        self._stats_fn = fn  # () -> (wpm, words)

    def set_lock_status(self, status):
        self._lock_status = status

    def set_lock_leds(self, mask):
        self._lock_leds = mask

    def set_jiggler_status(self, status, count):
        self._jiggler_enabled = status
        self._jiggler_taps_count = count

    def set_counters(self, pressed, released):
        self._last_activity = ticks_ms()
        self._gc_done = False
        self._keys_pressed = pressed
        self._keys_released = released

    def set_mods(self, mods, mod_str):
        self._mods = mods
        self._mod_str = mod_str
