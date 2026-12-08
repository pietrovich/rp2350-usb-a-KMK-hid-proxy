import adafruit_usb_host_descriptors
import usb
import board
import usb_host
from supervisor import ticks_ms

# HID class requests (host -> interface), sent on the control endpoint
_REQ_CLASS_INTERFACE_OUT = 0x21
_HID_SET_REPORT = 0x09
_HID_SET_IDLE = 0x0A
_REPORT_TYPE_OUTPUT = 0x02
# SET_IDLE: the keyboard repeats its current report every IDLE_4MS * 4 ms even when nothing changed, so a lost
# release report corrects itself within that time (0 = only on change; keyboards may ignore or STALL it)
IDLE_4MS = 10
_CTRL_TIMEOUT_MS = 200

# searching the bus is slow: when no keyboard is attached look again only every so often
_RESCAN_MS = 500


class Upstream:
    def __init__(self):
        self._kbd_interface_index = None
        self._kbd_endpoint_address = None
        self._ukbd = None
        self._led_mask = None
        self._last_search_ms = ticks_ms() - _RESCAN_MS
        self._port = None
        try:
            # claims GPIO12/13 as USB host until the next reset (no Port.deinit() in CircuitPython 9.2)
            # the Waveshare board definitions name the pins, a stock Pico 2 / RP2350-Zero build only has GP12 / GP13
            self._port = usb_host.Port(getattr(board, 'USB_HOST_DATA_PLUS', board.GP12), getattr(board, 'USB_HOST_DATA_MINUS', board.GP13))
        except Exception as e:
            print('usb_host.Port failed:', e)

    @property
    def has_keyboard(self):
        return self._ukbd is not None

    def is_ready(self):
        if self._ukbd is not None:
            return True

        now = ticks_ms()
        if (now - self._last_search_ms) & 0x3FFFFFFF < _RESCAN_MS:
            return False
        self._last_search_ms = now

        # no supervisor.runtime.usb_connected check: that is tud_ready(), i.e. the PC has enumerated the brain, which
        # has nothing to do with the host port (a pending VMware 'connect this device' prompt kept the keyboard unseen)
        device, endpoint, index = self.find_upstream_keyboard()
        return device is not None

    def find_upstream_keyboard(self):
        device = None
        kbd_interface_index = None
        kbd_endpoint_address = None

        # scan for connected USB devices
        for device in usb.core.find(find_all=True):
            # check for boot keyboard endpoints on this device
            kbd_interface_index, kbd_endpoint_address = (
                adafruit_usb_host_descriptors.find_boot_keyboard_endpoint(device)
            )
            # if a boot keyboard interface index and endpoint address were found
            if kbd_interface_index is not None and kbd_endpoint_address is not None:
                # detach device from kernel if needed
                if device.is_kernel_driver_active(0):
                    device.detach_kernel_driver(0)
                # set the configuration so it can be used
                device.set_configuration()

                self._ukbd = device
                self._kbd_endpoint_address = kbd_endpoint_address
                self._kbd_interface_index = kbd_interface_index
                self._setup_keyboard()

        return self._ukbd, kbd_endpoint_address, kbd_interface_index

    def _ctrl_out(self, request, value, data=None):
        try:
            self._ukbd.ctrl_transfer(_REQ_CLASS_INTERFACE_OUT, request, value, self._kbd_interface_index, data,
                                     _CTRL_TIMEOUT_MS)
            return True
        except Exception as e:  # usually a STALL: the keyboard does not support the request
            print('HID request 0x%02x failed: %s' % (request, e))
            return False

    def _setup_keyboard(self):
        self._ctrl_out(_HID_SET_IDLE, IDLE_4MS << 8)
        if self._led_mask is not None:
            self._write_leds()  # keyboard (re)appeared: it has no LED state

    def set_leds(self, mask):
        """Keyboard LEDs (HID bits 01 Num / 02 Caps / 04 Scroll / 08 Compose / 10 Kana), re-applied on replug."""
        self._led_mask = mask & 0x1F
        if self._ukbd is not None:
            self._write_leds()

    def _write_leds(self):
        self._ctrl_out(_HID_SET_REPORT, _REPORT_TYPE_OUTPUT << 8, bytes([self._led_mask]))

    def read(self, buf, timeout):
        if self._kbd_endpoint_address is None:
            return 0

        try:
            return self._ukbd.read(self._kbd_endpoint_address, buf, timeout)
        except usb.core.USBTimeoutError:
            return -1  # no report within the timeout; returning instead of re-raising saves traceback garbage
        except usb.core.USBError:
            # keyboard unplugged: forget it, is_ready() will look for it again
            self._ukbd = None
            self._kbd_endpoint_address = None
            return 0
