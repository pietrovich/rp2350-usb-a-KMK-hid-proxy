import board
import time
from supervisor import ticks_ms

from pie.keyboard import UsbAnsiKeyboard
from kmk.keys import KC
from kmk.modules.layers import Layers
from kmk.modules.combos import Combos, Sequence, Chord
from kmk.modules.macros import Macros, UnicodeModeIBus, Press, Release, Tap, Delay
from kmk.modules.tapdance import TapDance
# from kmk.modules.mouse_jiggler import MouseJiggler

# while not UsbAnsiKeyboard.is_ready():
#     print('-')
#     time.sleep(0.1)

pKbd = UsbAnsiKeyboard()
pKbd.modules.append(Layers())

combos = Combos()
pKbd.modules.append(combos)

macros = Macros(UnicodeModeIBus, 2)
pKbd.modules.append(macros)
#
tapdance = TapDance()
tapdance.tap_time = 750
pKbd.modules.append(tapdance)

# jiggler = MouseJiggler(
#     period_ms=60000,
#     move_step=1
# )
# pKbd.modules.append(jiggler)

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
M_LOOP_ARRAY = KC.MACRO(
    Press(KC.LCTL),
    Tap(KC.J),
    Release(KC.LCTL),
    Delay(200),
    Tap(KC.Q),
    Tap(KC.Q),
    Tap(KC.A),
    Delay(200),
    Tap(KC.TAB)
)
M_MOCHA_IT = KC.MACRO(
    Press(KC.LCTL),
    Tap(KC.J),
    Release(KC.LCTL),
    Delay(200),
    Tap(KC.Q),
    Tap(KC.Q),
    Tap(KC.T),
    Delay(200),
    Tap(KC.TAB)
)

def toggle_scroll_jiggler(keyboard:UsbAnsiKeyboard):
    keyboard.jiggler.toggle()

M1_SJT = KC.MACRO(toggle_scroll_jiggler)


def toggle_usb_drive(keyboard):
    # flips the stored wish and resets the board: the drive appears/disappears after the reboot (boot.py)
    from pie import drive

    drive.toggle_and_reset()


# double tap on Break (layer 1) toggles the USB drive; a single tap does nothing, so a stray press is harmless
M1_DRIVE = KC.TD(KC.NO, KC.MACRO(toggle_usb_drive))


_last_del_ms = -10000


def del_action(keyboard):
    # layer 1 Del: Alt+Del reboots the board; a double tap zeroes the WPM, word and lag counters
    global _last_del_ms
    # the scanner's raw modifier byte (bit 2 left Alt, bit 6 right Alt): keys_pressed misses an Alt that was
    # pressed after the layer-tap key, which holds it back
    if keyboard._scanner.mods & 0x44:
        import microcontroller

        microcontroller.reset()
    now = ticks_ms()
    if (now - _last_del_ms) & 0x3FFFFFFF < 400:
        keyboard.typing_stats.reset()
        keyboard.lag_stats.reset()
        _last_del_ms = -10000
    else:
        _last_del_ms = now


M1_STATS = KC.MACRO(del_action)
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
    Sequence((KC.LEADER, KC.Q, KC.Q, KC.D), M_DESCRIBE, per_key_timeout=True, fast_reset=True, timeout=500),
    Sequence((KC.LEADER, KC.Q, KC.Q, KC.A), M_LOOP_ARRAY, per_key_timeout=True, fast_reset=True, timeout=500),
    Sequence((KC.LEADER, KC.Q, KC.Q, KC.T), M_MOCHA_IT, per_key_timeout=True, fast_reset=True, timeout=500),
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
        _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,    KC.MJ_START, KC.MJ_STOP, _______,    _______,    _______,    _______,    _______,    M1_SJT,     M1_DRIVE,      _______,   _______,    _______,    _______ ,
        _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     _______,   _______,    _______,    _______ ,
        _______,    _______,    _______,    M1E,        M1R,        _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    M1_STATS,    _______,    _______,     M1KP7,     M1KP8,      M1KP9,      _______ ,
        _______,    M1A,        _______,    _______,    M1F,        _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     M1KP4,     M1KP5,      M1KP6,      _______ ,
        _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    _______,    M1UP,       _______,     M1KP1,     M1KP2,      M1KP3,      _______ ,
        _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,    _______,     _______,    _______,    _______,    _______,    _______,    M1LEFT,     M1DOWN,     M1RIGHT,     M1KP0,     _______,    _______,    _______ ,
    ],
]

print("\n\n\nGO!\n\n\n")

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