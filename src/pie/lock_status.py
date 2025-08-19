import array
import usb_hid
import traceback
from usb.core import Device
from micropython import const
from kmk.utils import Debug
from kmk.extensions import Extension

debug = Debug('pie.led.status')
debug.enabled = False

_NUMLOCK = const(0x01)
_CAPSLOCK = const(0x02)
_SCROLLLOCK = const(0x04)
_COMPOSE = const(0x08)
_KANA = const(0x10)

class PrintLockStatus(Extension):
    def __init__(self, usb_keyboard:Device, kbd_endpoint_address:int):
        self.report = 0
        self.raw = []
        self.hid = None
        self._report_updated = False
        self.ukbd = usb_keyboard
        self.kbd_endpoint_address = kbd_endpoint_address

    def __repr__(self):
        return f'ProxyLockStatus(report={self.report}, raw=${self.raw})'

    def during_bootup(self, sandbox):
        for device in usb_hid.devices:
            if device.usage == usb_hid.Device.KEYBOARD.usage:
                self.hid = device
        if self.hid is None:
            raise RuntimeError

    def before_matrix_scan(self, sandbox):
        return

    def after_matrix_scan(self, sandbox):
        return

    def before_hid_send(self, sandbox):
        return

    def set_lock_leds(self):
        status = ''
        if self.get_num_lock():
            status += 'N '

        if self.get_caps_lock():
            status += 'C '
        # else:
        #     status += '  '

        if self.get_scroll_lock():
            status += 'S '
        # else:
        #     status += '  '

        debug('lock status: ', status)

    def after_hid_send(self, sandbox):
        self.raw = self.hid.get_last_received_report()
        if self.raw is None:
            self._report_updated = False
        else:
            self.report = self.raw[0]
            self._report_updated = True

        if self.report_updated:
            self.set_lock_leds()
            self.notify_upstream()

    def notify_upstream(self):
        pass
        # try:
        #     tmp = array.array("b", [0x1F])
        #     debug('last received report ', self.raw, tmp)
        #     debug('self.kbd_endpoint_address ', self.kbd_endpoint_address)
        #     debug('self.ukbd ', self.ukbd)
        #     debug('self.ukbd ', str(self.ukbd))
        #     # print(self.ukbd.)
        #     count = self.ukbd.write(self.kbd_endpoint_address, array.array("b", [0x1F]), 10000)
        #      # count = self.ukbd.ctrl_transfer(self.kbd_endpoint_address, array.array("b", [0x05, 0x08, ]), 10000)
        # except Exception as x:
        #     print('lock status update error: ')
        #     traceback.print_exception(x)

    def on_powersave_enable(self, sandbox):
        return

    def on_powersave_disable(self, sandbox):
        return

    @property
    def report_updated(self):
        return self._report_updated

    def get_num_lock(self):
        return bool(self.report & _NUMLOCK)

    def get_caps_lock(self):
        return bool(self.report & _CAPSLOCK)

    def get_scroll_lock(self):
        return bool(self.report & _SCROLLLOCK)

    def get_compose(self):
        return bool(self.report & _COMPOSE)

    def get_kana(self):
        return bool(self.report & _KANA)