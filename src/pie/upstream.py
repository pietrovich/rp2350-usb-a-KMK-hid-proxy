import supervisor
import adafruit_usb_host_descriptors
import usb
import board
import usb_host
from supervisor import ticks_ms

# searching the bus is slow: when no keyboard is attached look again only every so often
_RESCAN_MS = 500


class Upstream:
    def __init__(self):
        self._kbd_interface_index = None
        self._kbd_endpoint_address = None
        self._ukbd = None
        self._last_search_ms = ticks_ms() - _RESCAN_MS
        self._port = None
        try:
            # claims GPIO12/13 as USB host until the next reset (no Port.deinit() in CircuitPython 9.2)
            self._port = usb_host.Port(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)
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

        if supervisor.runtime.usb_connected:
            device, endpoint, index = self.find_upstream_keyboard()
            return device is not None
        return False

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

        return self._ukbd, kbd_endpoint_address, kbd_interface_index

    def read(self, buf, timeout):
        if self._kbd_endpoint_address is None:
            return 0

        try:
            return self._ukbd.read(self._kbd_endpoint_address, buf, timeout)
        except usb.core.USBTimeoutError:
            raise
        except usb.core.USBError:
            # keyboard unplugged: forget it, is_ready() will look for it again
            self._ukbd = None
            self._kbd_endpoint_address = None
            return 0
