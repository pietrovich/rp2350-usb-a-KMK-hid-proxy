import board
import busio
import traceback
import time
from kmk.extensions.display.ssd1306 import SSD1306
from kmk.extensions.display import Display as KmkDisplay, TextEntry
from kmk.utils import Debug


debug = Debug('pie.display')
debug.enabled = True

class Display(KmkDisplay):
    def __init__(self):
        self._ready = False
        self._sandbox = None
        self._lastRender = 0
        self._lock_status = '...'
        try:
            i2c = busio.I2C(board.GP27, board.GP26)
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
                    TextEntry(text='z', x=0, y=50),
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

        if now - self._lastRender > 0.2:
            self._lastRender = now
            try:
                self.entries[0].text = str(self._lock_status)
                self.entries[1].text = str(now)
                super().render(layer)
            except BaseException as e:
                traceback.print_exception(e)

    def before_matrix_scan(self, sandbox):
        rendered = sandbox.active_layers[0] != self.prev_layer
        self._sandbox = sandbox
        super().before_matrix_scan(sandbox)

        if not rendered:
            self.render(self.prev_layer)
        else:
            self._lastRender = time.monotonic()

    def set_lock_status(self, status):
        self._lock_status = status