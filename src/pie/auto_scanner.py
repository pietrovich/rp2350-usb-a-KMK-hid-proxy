import microcontroller
from supervisor import ticks_ms
from kmk.scanners import Scanner

# Single switch for the reader (hid-host) link: False = no probe, no PIO UART, no second boot, the USB host starts
# right away for a keyboard plugged straight into USB-A. True = probe for the reader first (see below).
UART_LINK_ENABLED = False

# The mode is decided once per boot and kept until the next reboot:
#   PROBE: ping the reader (`P??`) every PING_MS and listen for link packets on USB-A D+ for PROBE_MS;
#          any reply or heartbeat (every 1 s) ends the probe
#   UART:  packets arrived -> the reader (hid-host) feeds the matrix
#   HID:   nothing arrived -> act as USB host and read a keyboard plugged directly into USB-A
# The USB host port does not enumerate once a PIO UART has run on GPIO12/13 since boot (tested, even after
# deinit() and a pin reset), so HID mode needs a clean boot: after a silent probe the brain sets a flag in
# nvm and resets itself; the next boot sees the flag, clears it and starts the host without any PIO UART.
PROBE_MS = 800
PING_MS = 100
_NVM_FLAG_INDEX = -1
_NVM_HID_MAGIC = 0xA5

PROBE = 'PROBE'
UART_MODE = 'UART'
HID = 'HID'


class AutoScanner(Scanner):
    def __init__(self):
        self.mode = PROBE
        self._handlers = []
        self._active = None
        self._t0 = ticks_ms()
        self._last_ping = self._t0 - PING_MS
        hid_flag = self._take_hid_flag()  # also clears a stale flag when the link is disabled
        if hid_flag or not UART_LINK_ENABLED:
            self._start_hid()
        else:
            from .uart_scanner import UartScanner  # imported late: not needed when the link is disabled

            self._active = UartScanner()
            self._active.on_change(self._notify)

    def scan_for_changes(self):
        mode = self.mode
        if mode == PROBE:
            e = self._active.scan_for_changes()
            if self._active.link_seen:
                self.mode = UART_MODE
            else:
                now = ticks_ms()
                if (now - self._t0) & 0x3FFFFFFF > PROBE_MS:
                    self._switch_to_hid()
                elif (now - self._last_ping) & 0x3FFFFFFF >= PING_MS:
                    self._last_ping = now
                    self._active.ping()
            return e
        return self._active.scan_for_changes()

    @staticmethod
    def _take_hid_flag():
        try:
            nvm = microcontroller.nvm
            if nvm[_NVM_FLAG_INDEX] == _NVM_HID_MAGIC:
                nvm[_NVM_FLAG_INDEX] = 0
                return True
        except Exception as e:
            print('nvm read failed:', e)
        return False

    def _switch_to_hid(self):
        print('no link from the reader, rebooting into USB host mode')
        try:
            microcontroller.nvm[_NVM_FLAG_INDEX] = _NVM_HID_MAGIC
        except Exception as e:
            print('nvm write failed, staying in UART mode:', e)
            self._t0 = ticks_ms()  # try again later
            return
        microcontroller.reset()

    def _start_hid(self):
        from .scanner import UKbdScanner  # imported late: pulls in the USB host stack

        self._active = UKbdScanner(4)
        self._active.on_change(self._notify)
        self.mode = HID
        print('USB host mode')

    def _notify(self):
        for handler in self._handlers:
            handler()

    def on_change(self, handler):
        self._handlers.append(handler)

    def set_leds(self, mask):
        if self.mode != HID:
            self._active.set_leds(mask)  # HID keyboard LEDs are not supported yet

    @property
    def link_str(self):
        if self.mode == HID:
            return 'HID K' if self._active._upstream.has_keyboard else 'HID -'
        return self._active.link_str

    @property
    def key_count(self):
        return self._active.key_count

    @property
    def pressed_keys_count(self):
        return self._active.pressed_keys_count

    @property
    def released_keys_count(self):
        return self._active.released_keys_count

    @property
    def mod_str(self):
        return self._active.mod_str

    @property
    def mods(self):
        return self._active.mods
