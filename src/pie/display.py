import board
import busio
import traceback
import time
from . import splash
from kmk.extensions.display.ssd1306 import SSD1306
from kmk.extensions.display import Display as KmkDisplay, TextEntry
from kmk.utils import Debug
# from enum import Enum
from supervisor import ticks_ms

debug = Debug('pie.display')
debug.enabled = False

I2C_FREQUENCY = splash.I2C_FREQUENCY
# A full redraw (new labels + full I2C frame) blocks the KMK loop for tens of ms, so the screen is built once per
# layer and later only the text of the labels that changed is touched: displayio then sends just the dirty
# rectangle (the uptime tenths alone are a ~1 page patch). Still only draw when something changed and no key
# was handled for IDLE_BEFORE_RENDER seconds.
IDLE_BEFORE_RENDER = 0.25
MIN_RENDER_INTERVAL = 0.1


class Positions:
    lock_status = 0
    uptime = 1
    keys_pressed = 2
    keys_released = 3
    modifiers = 4
    jiggler = 5
    link = 6


DYNAMIC_ENTRIES = (Positions.lock_status, Positions.uptime, Positions.keys_pressed, Positions.keys_released,
                   Positions.modifiers, Positions.jiggler, Positions.link)


class Display(KmkDisplay):
    def __init__(self):
        self._ready = False
        self._sandbox = None
        self._lastRender = 0
        self._last_activity = 0
        self._last_state = None
        self._built_layer = None
        self._labels = {}
        self._lock_status = '...'
        self._jiggler_enabled = False
        self._jiggler_taps_count = 0
        self._keys_pressed = 0
        self._keys_released = 0
        self._mods = 0
        self._mod_str = ' '
        self._link_fn = None
        try:
            splash.hide()  # frees the I2C pins used by the early boot message
            i2c = busio.I2C(splash.I2C_SCL, splash.I2C_SDA, frequency=I2C_FREQUENCY)
            driver = SSD1306(i2c=i2c)
            # For all display types
            super().__init__(
                # Mandatory:
                display=driver,
                width=128,
                height=64,
                dim_time=5,
                dim_target=0.1,
                off_time=120,
                brightness=0.5,
                entries=[
                    TextEntry(text='. . . .', x=0, y=10),  # lock status placeholder
                    TextEntry(text='z', x=0, y=54),
                    TextEntry(text='0', x=128, y=43, x_anchor='R'),
                    TextEntry(text='0', x=128, y=54, x_anchor='R'),
                    TextEntry(text=' ', x=128, y=0, x_anchor='R'),
                    TextEntry(text=' ', x=128, y=10, x_anchor='R'),
                    TextEntry(text=' ', x=64, y=0, x_anchor='M'),  # link mode
                    TextEntry(text="Layer:", x=0, y=0),
                    TextEntry(text="0", x=40, y=0, layer=0),
                    TextEntry(text="1", x=40, y=0, layer=1),
                    TextEntry(text="2", x=40, y=0, layer=2),
                    TextEntry(text="3", x=40, y=0, layer=3),
                ]
            )
            self._ready = True
            debug('display is ready')
        except Exception as e:
            print('OLED initialization error ', e, type(e))

    def is_ready(self):
        return self._ready

    def refresh(self, sandbox = None):
        if sandbox is None and not self._sandbox is None:
            sandbox = self._sandbox
            self._sandbox = None

        if not sandbox is None:
            self.render(sandbox.active_layers[0])

    def render(self, layer):
        now = time.monotonic()

        if now - self._lastRender > MIN_RENDER_INTERVAL and now - self._last_activity > IDLE_BEFORE_RENDER:
            link = self._link_fn() if self._link_fn is not None else ' '
            tc = str(self._jiggler_taps_count)
            state = (layer, str(self._lock_status), int(now * 10), self._keys_pressed, self._keys_released,
                     str(self._mod_str), link, self._jiggler_enabled, tc)
            if state == self._last_state:
                return
            self._last_state = state
            self._lastRender = now
            self.timer_start = ticks_ms()
            try:
                self.entries[Positions.lock_status].text = state[1]
                self.entries[Positions.uptime].text = '%d.%d' % (state[2] // 10, state[2] % 10)
                self.entries[Positions.keys_pressed].text = str(self._keys_pressed)
                self.entries[Positions.keys_released].text = str(self._keys_released)
                self.entries[Positions.modifiers].text = state[5]
                self.entries[Positions.link].text = link
                self.entries[Positions.jiggler].text = ('* ' if self._jiggler_enabled else ' ') + tc
                if layer != self._built_layer:
                    super().render(layer)  # builds the whole screen, only needed once per layer
                    self._built_layer = layer
                    self._map_labels(layer)
                else:
                    self._update_labels()
            except BaseException as e:
                traceback.print_exception(e)

    def _map_labels(self, layer):
        # KMK's render() appends one group item per entry shown on this layer, in order
        root = self.display.root_group
        labels = {}
        index = 0
        for entry in self.entries:
            if entry.layer != layer and entry.layer is not None:
                continue
            labels[entry] = root[index]
            index += 1
        self._labels = labels

    def _update_labels(self):
        labels = self._labels
        for position in DYNAMIC_ENTRIES:
            entry = self.entries[position]
            label = labels.get(entry)
            if label is not None and label.text != entry.text:
                label.text = entry.text

    def before_matrix_scan(self, sandbox):
        rendered = sandbox.active_layers[0] != self.prev_layer
        self._sandbox = sandbox
        super().before_matrix_scan(sandbox)

        if not rendered:
            self.render(self.prev_layer)
        else:
            self._lastRender = time.monotonic()

    def set_link_source(self, fn):
        self._link_fn = fn

    def set_lock_status(self, status):
        self._lock_status = status

    def set_jiggler_status(self, status, count):
        self._jiggler_enabled = status
        self._jiggler_taps_count = count

    def set_counters(self, pressed, released):
        self._last_activity = time.monotonic()
        self._keys_pressed = pressed
        self._keys_released = released

    def set_mods(self, mods, mod_str):
        self._mods = mods
        self._mod_str = mod_str