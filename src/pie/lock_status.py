from kmk.extensions.lock_status import LockStatus
from kmk.utils import Debug

debug = Debug('pie.led.status')

class PrintLockStatus(LockStatus):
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
        super().after_hid_send(sandbox)  # Critically important. Do not forget
        if self.report_updated:
            self.set_lock_leds()