import supervisor
import adafruit_usb_host_descriptors
import usb
import board
import usb_host

class Upstream:
    def __init__(self):
        self._kbd_interface_index = None
        self._kbd_endpoint_address = None
        self._ukbd = None

    def is_ready(self):
        if not self._ukbd is None:
            return True

        if supervisor.runtime.usb_connected:
            device, endpoint, index = self.find_upstream_keyboard()
            return not device is None
        else:
            print('-')
        return False

    def find_upstream_keyboard(self):
        print('*')
        device = None
        kbd_interface_index = None
        kbd_endpoint_address = None

        try:
            usb_host.Port(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)
        except Exception as ignored:
            print('$')
            pass

        processed = 0
        # scan for connected USB devices
        for device in usb.core.find(find_all=True):
            processed += 1
            # check for boot keyboard endpoints on this device
            kbd_interface_index, kbd_endpoint_address = (
                adafruit_usb_host_descriptors.find_boot_keyboard_endpoint(device)
            )
            # if a boot keyboard interface index and endpoint address were found
            if kbd_interface_index is not None and kbd_interface_index is not None:
                # detach device from kernel if needed
                if device.is_kernel_driver_active(0):
                    device.detach_kernel_driver(0)
                # set the configuration so it can be used
                device.set_configuration()

                self._ukbd = device
                self._kbd_endpoint_address = kbd_endpoint_address
                self._kbd_interface_index = kbd_interface_index

        if processed == 0:
            print('~')
        elif device is None:
            print('-')


        return device, kbd_endpoint_address, kbd_interface_index

    def read(self, buf, timeout):
        if self._kbd_endpoint_address is None:
            return 0

        count = self._ukbd.read(self._kbd_endpoint_address, buf, timeout)
        return count