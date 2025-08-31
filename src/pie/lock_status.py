import array
import usb_hid
import traceback
from usb.core import Device
from micropython import const

from .display import Display
from kmk.extensions.display import TextEntry
from kmk.utils import Debug
from kmk.extensions import Extension

debug = Debug('pie.led.status')
debug.enabled = True

_NUMLOCK = const(0x01)
_CAPSLOCK = const(0x02)
_SCROLLLOCK = const(0x04)
_COMPOSE = const(0x08)
_KANA = const(0x10)

class PrintLockStatus(Extension):
    def __init__(self, usb_keyboard:Device, kbd_endpoint_address:int, display: Display|None = None):
        self.report = 0
        self.raw = []
        self.hid = None
        self._report_updated = False
        self.ukbd = usb_keyboard
        self.kbd_endpoint_address = kbd_endpoint_address
        self.keyboard = None
        self._display = display
        self._status = ' '
        self._status_update_handlers = []
        self._status_update_handlers.append(self.notify_upstream)

    def __repr__(self):
        return f'ProxyLockStatus(report={self.report}, raw=${self.raw})'

    def during_bootup(self, keyboard):
        self.keyboard = keyboard
        # for module in self.keyboard.modules:
        #     print(module)

        for device in usb_hid.devices:
            if device.usage == usb_hid.Device.KEYBOARD.usage:
                self.hid = device
        if self.hid is None:
            raise RuntimeError



    def before_matrix_scan(self, sandbox):
        return

    def after_matrix_scan(self, keyboard):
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
        if status == '':
            status = ' '

        if status != self._status:
            self._status = status
            debug('lock status xxx: ', status)
            # debug('self= ', self)
            # debug('keyboard.modules= ', self.keyboard.modules)
            # debug('keyboard.extensions= ', self.keyboard.extensions)
            # self.notify_upstream()

    def find_display(self) -> Display|None:
        if self._display is None:
            for extension in self.keyboard.extensions:
                if isinstance(extension, Display):
                    self._display = extension
                    break

        return self._display

    def after_hid_send(self, sandbox):
        #print(sandbox)
        self.raw = self.hid.get_last_received_report()
        if self.raw is None:
            self._report_updated = False
        else:
            self.report = self.raw[0]
            self._report_updated = True

        if self.report_updated:
            self.set_lock_leds()
            self.notify_all()

    # def update_display(self, status):
    #     if not self._display is None:
    #         try:
    #             self._display.set_lock_status(status)
    #         except BaseException as e:
    #             traceback.print_exception(e)
    def on_status_changed(self, handler):
        self._status_update_handlers.append(handler)

    def notify_all(self):
        debug('notify all', self._status_update_handlers)

        for handler in self._status_update_handlers:
            try:
                handler(self._status)
            except BaseException as e:
                traceback.print_exception(e)
                pass

    def notify_upstream(self, status):
        debug('x: ', status)
        return

        if self.hid is None:
            print('no upstream keyboard detected')
            return
        # pass
        try:
            self.ukbd.ctrl_transfer(0b00100001, 0x09, 0x0200, 0, array.array("b", [0x03]), 50)

            # tmp = array.array("b", [0x1F])
            # debug('self.kbd_endpoint_address ', self.kbd_endpoint_address)
            # debug('self.ukbd ', self.ukbd)
            # debug('self.ukbd ', str(self.ukbd))
            # # print(self.ukbd.)
            # count = self.ukbd.write(self.kbd_endpoint_address, array.array("b", [0x1F]), 10000)
             # count = self.ukbd.ctrl_transfer(self.kbd_endpoint_address, array.array("b", [0x05, 0x08, ]), 10000)
        except Exception as x:
            print('lock status update error: ')
            traceback.print_exception(x)

    def on_powersave_enable(self, sandbox):
        return

    def on_powersave_disable(self, sandbox):
        return

    def deinit(self):
        self._status_update_handlers = []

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