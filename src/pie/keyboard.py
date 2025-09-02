import supervisor
import board
import time
import usb
import usb_host
import array
import adafruit_usb_host_descriptors
import neopixel


from kmk.kmk_keyboard import KMKKeyboard

from .scanner import UKbdScanner
from .display import Display
from .keymap import ansi104keys_stub, ansi104coord
from .lock_status import PrintLockStatus
from .scroll_jiggler import ScrollJiggler

from kmk.utils import Debug

debug = Debug('usb.ansi.keyboard')
debug.enabled = False

class UsbAnsiKeyboard(KMKKeyboard):
    def __init__(self, pin_data_plus, pin_data_minus):
        super().__init__()
        '''
        '''
        self._display: Display|None = None
        self._lock_status_observer = None
        self._scanner = None
        self._jiggler = None

        self.init()

    def init(self):
        if self.is_ready():
            device, address, index = self.find_upstream_keyboard()

            self.keymap = ansi104keys_stub
            self._scanner = UKbdScanner(device, address, 10)
            self.matrix = self._scanner
            self.matrix.on_change(self.on_matrix_change)
            print('upstream keyboard detected, UsbAnsiKeyboard proxy is ready for duty')

            display = Display()
            if display.is_ready():
                self._display = display
                self.extensions.append(display)

            self._lock_status_observer = PrintLockStatus(device, address, self._display)
            self.extensions.append(self._lock_status_observer)
            self._lock_status_observer.on_status_changed(self.on_status_leds_changed)

            self._jiggler = ScrollJiggler()
            self.modules.append(self._jiggler)
            self._jiggler.on_status_changed(self.on_jiggler_status_changed)
            self._jiggler.enable()
        else:
            print('USB Host inactive')

    @staticmethod
    def is_ready():
        if supervisor.runtime.usb_connected:
            device, endpoint, index = UsbAnsiKeyboard.find_upstream_keyboard()
            return not device is None

        return False

    @staticmethod
    def find_upstream_keyboard():
        kbd_interface_index = None
        kbd_endpoint_address = None
        ukbd = None
        # scan for connected USB devices
        for device in usb.core.find(find_all=True):
            # check for boot keyboard endpoints on this device
            kbd_interface_index, kbd_endpoint_address = (
                adafruit_usb_host_descriptors.find_boot_keyboard_endpoint(device)
            )
            # if a boot keyboard interface index and endpoint address were found
            if kbd_interface_index is not None and kbd_interface_index is not None:
                ukbd = device

                # detach device from kernel if needed
                if ukbd.is_kernel_driver_active(0):
                    ukbd.detach_kernel_driver(0)

                # set the configuration so it can be used
                ukbd.set_configuration()

        return ukbd, kbd_endpoint_address, kbd_interface_index

    def on_status_leds_changed(self, status):
        if not self._display is None:
            self._display.set_lock_status(status)

    def on_jiggler_status_changed(self, status):
        if not self._display is None:
            self._display.set_jiggler_status(status)

    def on_matrix_change(self):
        self._display.set_counters(self._scanner.pressed_keys_count, self._scanner.released_keys_count)
        self._display.set_mods(self._scanner.mods, self._scanner.mod_str)

    @property
    def jiggler(self):
        return self._jiggler