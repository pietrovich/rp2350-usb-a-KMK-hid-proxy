import sys
import board
import time

import busio
import adafruit_ssd1306
from kmk.extensions.display.ssd1306 import SSD1306
from kmk.extensions.display import Display, TextEntry, ImageEntry

display = None
try:
    i2c = busio.I2C(board.GP27, board.GP26)
    driver = SSD1306(i2c=i2c)
    # For all display types
    display = Display(
        # Mandatory:
        display=driver,
        width=128,
        height=64,
        dim_time=10,
        dim_target=0.2,
        off_time=1200,
        brightness=1,
        # # Optional:
        # width=128,  # screen size
        # height=32,  # screen size
        # flip=False,  # flips your display content
        # flip_left=False,  # flips your display content on left side split
        # flip_right=False,  # flips your display content on right side split
        # brightness=0.8,  # initial screen brightness level
        # brightness_step=0.1,  # used for brightness increase/decrease keycodes
        # dim_time=20,  # time in seconds to reduce screen brightness
        # dim_target=0.1,  # set level for brightness decrease
        # off_time=60,  # time in seconds to turn off screen
        # powersave_dim_time=10,  # time in seconds to reduce screen brightness
        # powersave_dim_target=0.1,  # set level for brightness decrease
        # powersave_off_time=30,  # time in seconds to turn off screen
        entries = [
            TextEntry(text='. . . .', x=0, y=10), # lock status placeholder
            TextEntry(text="Layer:", x=0, y=0),
            TextEntry(text="0", x=40, y=0, layer=0),
            TextEntry(text="1", x=40, y=0, layer=1),
            TextEntry(text="2", x=40, y=0, layer=2),
            TextEntry(text="3", x=40, y=0, layer=3),
        ]
    )
    #
    # display.pixel(127, 31, 1)
    # display.show()
except Exception as e:
    print('OLED initialization error ', e, type(e))

# from kmk.kmk_keyboard import KMKKeyboard
# from kmk.scanners import DiodeOrientation
# from kmk.keys import KC
#
# pKbd = KMKKeyboard()
# pKbd.col_pins = (board.GP7, board.GP8)
# pKbd.row_pins = (board.GP9, board.GP10)
# pKbd.diode_orientation = DiodeOrientation.COL2ROW
#
# pKbd.keymap = [
#     [KC.A, KC.A, KC.NUMLOCK, KC.NUMLOCK],
# ]
#
# if __name__ == '__main__':
#     pKbd.go()

from kmk.utils import Debug
from pie.keymap import ansi104keys
from pie.keyboard import UsbAnsiKeyboard
from kmk.keys import KC
from kmk.modules.layers import Layers
from kmk.modules.combos import Combos, Sequence, Chord
from kmk.modules.macros import Macros, Press, Release, Tap, Delay
from kmk.modules.tapdance import TapDance
from kmk.modules.mouse_jiggler import MouseJiggler
# Debug.enabled = False

import usb_host
usb_host.Port(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)
sys.path.insert(0, f'./kmk')

while not UsbAnsiKeyboard.is_ready():
    print('-')
    time.sleep(0.1)

pKbd = UsbAnsiKeyboard(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)
pKbd.modules.append(Layers())

if not display is None:
    pKbd.extensions.append(display)

combos = Combos()
pKbd.modules.append(combos)

macros = Macros()
pKbd.modules.append(macros)

tapdance = TapDance()
tapdance.tap_time = 750
pKbd.modules.append(tapdance)

jiggler = MouseJiggler(
    period_ms=60000,
    move_step=1
)
pKbd.modules.append(jiggler)

_______ = KC.NO
MO1 = KC.MO(1)
LT1 = KC.LT(1, KC.LEADER)

M_TYPE_REWIRED_MODULE = KC.MACRO('/**', Tap(KC.ENTER), '@type {RewiredModule<>}', Tap(KC.LEFT), Tap(KC.LEFT))
M_FUNCTION = KC.MACRO("function () {}", Tap(KC.LEFT), Tap(KC.ENTER))
M_EXPORT_ASYNC_FUNCTION = KC.MACRO("export async function ")
M_ECHO = KC.MACRO("console.log();", Tap(KC.LEFT), Tap(KC.LEFT))
M_REWIRE_SET = KC.MACRO("__set__();", Tap(KC.LEFT), Tap(KC.LEFT))
M_RETURN = KC.MACRO("return ;", Tap(KC.LEFT))
M_DESCRIBE = KC.MACRO(
    Press(KC.LCTL),
        Tap(KC.J),
    Release(KC.LCTL),
    Delay(400),
    Tap(KC.Q),
    Tap(KC.Q),
    Tap(KC.D),
    Delay(400),
    Tap(KC.TAB)
)
def _cs(key):
    return KC.MACRO(
        Press(KC.LCTL),
        Press(KC.LSFT),
        Tap(key),
        Release(KC.LSFT),
        Release(KC.LCTL),
    )

def _cas(key):
    return _cs(
        KC.MACRO(
            Press(KC.LALT),
            Tap(key),
            Release(KC.LALT),
        )
    )

# M_NUM4 = _cas(KC.N4)
# M_NUM5 = _cas(KC.N5)
# M_NUM6 = _cas(KC.N6)
# M_NUM7 = _cas(KC.N7)
# M_NUM8 = _cas(KC.N8)
# M_NUM9 = _cas(KC.N9)
M1E = M_ECHO
M1A = M_EXPORT_ASYNC_FUNCTION
M1R = M_RETURN
M1F = M_FUNCTION
M1KP0 = KC.MACRO('false')
M1KP1 = KC.MACRO('true')
M1KP2 = _cas(KC.N2)
M1KP3 = _cas(KC.N3)
M1KP4 = _cas(KC.N4)
M1KP5 = _cas(KC.N5)
M1KP6 = _cas(KC.N6)
M1KP7 = _cas(KC.N7)
M1KP8 = _cas(KC.N8)
M1KP9 = _cas(KC.N9)
M1UP = M1KP2
M1LEFT = _cas(KC.LBRC)
M1DOWN = M1KP3
M1RIGHT = _cas(KC.RBRC)

combos.combos = [
    Sequence((KC.LEADER, KC.A), KC.LCTL(KC.A)),  # select All
    # Chord((KC.K, KC.L), KC.LEFT, per_key_timeout=True, fast_reset=False, timeout=100),

    # Combo((KC.I, KC.O), KC.UP),
    Sequence((KC.LEADER, KC.Q, KC.D), M_DESCRIBE, per_key_timeout=True, fast_reset=True, timeout=500),
    Sequence((KC.LEADER, KC.F), M_FUNCTION, per_key_timeout=True, fast_reset=True, timeout=500),
    Sequence((KC.LEADER, KC.R), M_RETURN, per_key_timeout=True, fast_reset=True, timeout=500),
    Sequence((KC.LEADER, KC.E), M_ECHO, per_key_timeout=True, fast_reset=True, timeout=500),
    Sequence((KC.LEADER, KC.E, KC.A, KC.F), M_EXPORT_ASYNC_FUNCTION, per_key_timeout=True, fast_reset=True, timeout=500),
    Sequence((KC.LEADER, KC.MINS, KC.S), M_REWIRE_SET, per_key_timeout=True, fast_reset=True, timeout=500),
    Sequence((KC.LEADER, KC.T, KC.R, KC.M), M_TYPE_REWIRED_MODULE, per_key_timeout=True, fast_reset=True, timeout=500),

    # Chord((KC.LALT, KC.LSFT, KC.F), M_FUNCTION, per_key_timeout=True, fast_reset=False, timeout=500),
    # Chord((KC.LALT, KC.LSFT, KC.E), M_ECHO, per_key_timeout=True, fast_reset=False, timeout=500),
    # Chord((KC.LALT, KC.R), M_RETURN, per_key_timeout=True, fast_reset=False, timeout=500),
    #
    # Chord((KC.LALT, KC.KP_0), M1KP0, per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_1), M1KP1, per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_4), M1KP4, per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_5), M1KP5, per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_6), M1KP6, per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_7), M1KP7, per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_8), M1KP8, per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_9), M1KP9, per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_SLASH), _cs(KC.KP_SLASH), per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_ASTERISK), _cs(KC.KP_ASTERISK), per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.KP_MINUS), _cs(KC.KP_MINUS), per_key_timeout=True, fast_reset=False, timeout=1000),
    # Chord((KC.LALT, KC.LGUI), KC.MO(1), per_key_timeout=False, fast_reset=True, timeout=80),
]

pKbd.keymap = [
    [
        KC.ESC,     _______,    KC.F1,      KC.F2,      KC.F3,      KC.F4,      KC.F5,      KC.F6,      KC.F7,      KC.F8,      KC.F9,      KC.F10,     KC.F11,     KC.F12,     KC.PSCR,    KC.SLCK,    KC.BRK,     _______,    _______,        _______,        _______,
        KC.GRV,     KC.N1,      KC.N2,      KC.N3,      KC.N4,      KC.N5,      KC.N6,      KC.N7,      KC.N8,      KC.N9,      KC.N0,      KC.MINS,    KC.EQL,     KC.BSPC,    KC.INS,     KC.HOME,    KC.PGUP,    KC.NLCK,    KC.KP_SLASH,    KC.KP_ASTERISK, KC.KP_MINUS,
        KC.TAB,     KC.Q,       KC.W,       KC.E,       KC.R,       KC.T,       KC.Y,       KC.U,       KC.I,       KC.O,       KC.P,       KC.LBRC,    KC.RBRC,    KC.BSLS,    KC.DEL,     KC.END,     KC.PGDN,    KC.KP_7,    KC.KP_8,        KC.KP_9,        KC.KP_PLUS,
        LT1,        KC.A,       KC.S,       KC.D,       KC.F,       KC.G,       KC.H,       KC.J,       KC.K,       KC.L,       KC.SCLN,    KC.QUOT,    KC.ENTER,   _______,    _______,    _______,    _______,    KC.KP_4,    KC.KP_5,        KC.KP_6,        _______,
        KC.LSFT,    _______,    KC.Z,       KC.X,       KC.C,       KC.V,       KC.B,       KC.N,       KC.M,       KC.COMMA,   KC.DOT,     KC.SLSH,    KC.RSFT,    _______,    _______,    KC.UP,      _______,    KC.KP_1,    KC.KP_2,        KC.KP_3,        KC.KP_ENTER,
        KC.LCTL,    KC.LGUI,    KC.LALT,    KC.SPACE,   _______,    _______,    _______,    _______,    _______,    _______,    KC.RALT,    KC.MO(1),   KC.MO(1),   KC.RCTL,    KC.LEFT,    KC.DOWN,    KC.RIGHT,   KC.KP_0,    _______,        KC.KP_DOT,      _______
    ],
    [
        _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,    KC.MJ_START, KC.MJ_STOP, _______,    _______,    _______,    _______,    _______,    _______,    KC.MJ_TOGGLE, _______,   _______,    _______,    _______ ,
        _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     _______,   _______,    _______,    _______ ,
        _______,    _______,    _______,    M1E,        M1R,        _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     M1KP7,     M1KP8,      M1KP9,      _______ ,
        _______,    M1A,        _______,    _______,    M1F,        _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     M1KP4,     M1KP5,      M1KP6,      _______ ,
        _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    _______,    M1UP,       _______,     M1KP1,     M1KP2,      M1KP3,      _______ ,
        _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    M1LEFT,     M1DOWN,     M1RIGHT,     M1KP0,     _______,    _______,    _______ ,
    ],
]

if __name__ == '__main__':
    pKbd.go()

# while True:aaa
#     # try to read data from the keyboard
#     try:
#         count = ukbd.read(kbd_endpoint_address, buf, timeout=10)
#
#     # if there is no data it will raise USBTimeoutError
#     except usb.core.USBTimeoutError:
#         # Nothing to do if there is no data for this keyboard
#         continue
#
#     print_keyboard_report(buf)