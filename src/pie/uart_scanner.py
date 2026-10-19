import traceback

from supervisor import ticks_ms
from keypad import Event as KeypadEvent
from kmk.scanners import Scanner
from adafruit_pio_uart import UART
from .ansi104 import qwerty

# Link protocol: see CLAUDE.md. 3-byte packets on UART 8N1 115200, received on USB-A D+ (GPIO12).
#   b0: bit7 = down, bits6..0 = matrix index (6x21), 0x7F = control, 0xFF = STATUS
#   b1, b2: printable ASCII (debug), always 0x20..0x7E
_MATRIX_SIZE = 6 * 21
_CONTROL = 0x7F
_STATUS = 0xFF
_ASCII_MIN = 0x20
_ASCII_MAX = 0x7E
_BAUD = 115200
# the 3 bytes of a packet arrive within ~0.3 ms; a longer pause inside a packet means a lost byte
_PACKET_GAP_MS = 5
_RX_BUF_SIZE = 32
# reader sends a STATUS heartbeat every 1 s
_LINK_TIMEOUT_MS = 3500

# link states shown on the OLED
LINK_WAIT = 'WAIT'  # no valid packet seen yet, or none for a while
LINK_UART = 'UART'  # packets arrive

_MOD_USAGES = (0xE0, 0xE1, 0xE2, 0xE3, 0xE4, 0xE5, 0xE6, 0xE7)
_MOD_LETTERS = 'CSAGcsag'


class UartScanner(Scanner):
    def __init__(self, rx_pin=None, tx_pin=None):
        if rx_pin is None:
            import board
            rx_pin = getattr(board, 'USB_HOST_DATA_PLUS', board.GP12)  # stock Pico 2 / RP2350-Zero builds only have GP12 / GP13
            tx_pin = getattr(board, 'USB_HOST_DATA_MINUS', board.GP13)
        self._uart = UART(rx=rx_pin, baudrate=_BAUD, timeout=0)
        # brain -> reader: PIO TX on D- (the reader's UART1 RX), idle high. Created only after the first valid
        # packet, so the brain never drives the pins before it knows a reader is on the cable.
        self._tx_pin = tx_pin
        self._tx = None
        self._seen_packet = False
        self._led_mask = None
        self._buf = bytearray(_RX_BUF_SIZE)
        self._pkt = bytearray(3)
        self._pos = 0
        self._last_rx_ms = 0
        self._held = bytearray(_MATRIX_SIZE)
        self._queue = []
        self._link = LINK_WAIT
        self._last_packet_ms = 0
        self._keyboard_present = None  # None = unknown, else bool (from STATUS)
        self._pressed_keys_count = 0
        self._released_keys_count = 0
        self._bad_bytes = 0
        self._mods = 0
        self._mods_str = ' '
        self._mod_indexes = []
        for usage in _MOD_USAGES:
            try:
                self._mod_indexes.append(qwerty.index(usage))
            except ValueError:
                self._mod_indexes.append(-1)
        self._on_change_handlers = []
        self.offset = 0

    def scan_for_changes(self):
        queue = self._queue
        if not queue:
            try:
                self._poll()
            except Exception as error:
                print('uart scanner error')
                traceback.print_exception(error)
        if queue:
            e = queue.pop(0)
            if e.pressed:
                self._pressed_keys_count += 1
            else:
                self._released_keys_count += 1
            self._update_mods()
            self.notify_changes()
            return e
        return None

    def _poll(self):
        n = self._uart.readinto(self._buf)
        if not n:
            return
        now = ticks_ms()
        buf = self._buf
        pkt = self._pkt
        pos = self._pos
        if pos and (now - self._last_rx_ms) & 0x3FFFFFFF > _PACKET_GAP_MS:
            pos = 0  # stale partial packet
        self._last_rx_ms = now
        for i in range(n):
            b = buf[i]
            if pos == 0:
                pkt[0] = b
                pos = 1
            elif _ASCII_MIN <= b <= _ASCII_MAX:
                pkt[pos] = b
                pos += 1
                if pos == 3:
                    pos = 0
                    self._packet(pkt)
            else:
                # framing lost: drop the partial packet; this byte may start a new one
                self._bad_bytes += 1
                if b >= 0x80:
                    pkt[0] = b
                    pos = 1
                else:
                    pos = 0
        self._pos = pos

    def _packet(self, pkt):
        b0 = pkt[0]
        self._link = LINK_UART
        self._last_packet_ms = ticks_ms()
        if not self._seen_packet:
            self._seen_packet = True
            self._open_tx()
        if b0 == _STATUS:
            present = pkt[2] == 0x31  # '1'
            if present and not self._keyboard_present and self._led_mask is not None:
                self._write_leds()  # keyboard (re)appeared or the reader rebooted: it has no mask
            self._keyboard_present = present
            return
        idx = b0 & 0x7F
        if idx == _CONTROL:
            self._release_all()
        elif idx < _MATRIX_SIZE:
            down = bool(b0 & 0x80)
            if self._held[idx] != down:
                self._held[idx] = down
                self._queue.append(KeypadEvent(idx, down))

    def _open_tx(self):
        if self._tx is None and self._tx_pin is not None:
            self._tx = UART(tx=self._tx_pin, baudrate=_BAUD, timeout=0)

    def ping(self):
        """Ask the reader for a STATUS packet (`P??`). Opens TX, i.e. drives D-, so only call it while probing."""
        self._open_tx()
        if self._tx is not None:
            self._tx.write(b'P??')

    def set_leds(self, mask):
        """Keyboard LED mask (HID bits 01 Num / 02 Caps / 04 Scroll / 08 Compose / 10 Kana), sent on change."""
        mask &= 0x1F
        if mask != self._led_mask:
            self._led_mask = mask
            self._write_leds()

    def _write_leds(self):
        if self._tx is not None:
            self._tx.write(('L%02X' % self._led_mask).encode())

    def _release_all(self):
        held = self._held
        for idx in range(_MATRIX_SIZE):
            if held[idx]:
                held[idx] = 0
                self._queue.append(KeypadEvent(idx, False))

    def _update_mods(self):
        mods = 0
        s = ''
        for bit in range(8):
            ix = self._mod_indexes[bit]
            if ix >= 0 and self._held[ix]:
                mods |= 1 << bit
                s += _MOD_LETTERS[bit]
        self._mods = mods
        self._mods_str = s or ' '

    @property
    def link_seen(self):
        return self._seen_packet

    def deinit(self):
        """Release the PIO state machines and pins (e.g. to hand them to the USB host port)."""
        self._uart.deinit()
        if self._tx is not None:
            self._tx.deinit()
            self._tx = None

    def on_change(self, handler):
        self._on_change_handlers.append(handler)

    def notify_changes(self):
        for handler in self._on_change_handlers:
            try:
                handler()
            except Exception as e:
                traceback.print_exception(e)

    @property
    def key_count(self):
        return _MATRIX_SIZE

    @property
    def link_str(self):
        if self._link == LINK_WAIT:
            return LINK_WAIT
        if (ticks_ms() - self._last_packet_ms) & 0x3FFFFFFF > _LINK_TIMEOUT_MS:
            self._keyboard_present = None
            return LINK_WAIT
        if self._keyboard_present is None:
            return LINK_UART
        return LINK_UART + (' K' if self._keyboard_present else ' -')

    @property
    def pressed_keys_count(self):
        return self._pressed_keys_count

    @property
    def released_keys_count(self):
        return self._released_keys_count

    @property
    def mod_str(self):
        return self._mods_str

    @property
    def mods(self):
        return self._mods
