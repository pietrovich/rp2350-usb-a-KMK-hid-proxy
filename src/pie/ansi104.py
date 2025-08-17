# check https://usb.org/sites/default/files/hut1_22.pdf
# 6 x 21





# 0..20
__r0 = [
    0x29,   # 'esc',            0   0
    0x00,   #                   0   1
    0x3A,   # "F1",             0   2
    0x3B,   # "F2",             0   3
    0x3C,   # "F3",             0   4
    0x3D,   # "F4",             0   5
    0x3E,   # "F5",             0   6
    0x3F,   # "F6",             0   7
    0x40,   # "F7",             0   8
    0x41,   # "F8",             0   9
    0x42,   # "F9",             0   10
    0x43,   # "F10",            0   11
    0x44,   # "F11",            0   12
    0x45,   # "F12",            0   13
    0x46,   # "PrintScreen",    0   14
    0x47,   # "ScrollLock",     0   15
    0x48,   # "PAUSE_BREAK",    0   16
    0x00,   # 17
    0x00,   # 18
    0x00,   # 19
    0x00,   # 20
]






# 21..40
__r1 = [
    0x35,   #   `               1   0
    0x1E,   #   1                   1
    0x1F,   #   2                   2
    0x20,   #   3
    0x21,   #   4
    0x22,   #   5
    0x23,   #   6
    0x24,   #   7
    0x25,   #   8
    0x26,   #   9
    0x27,   #   0                   10
    0x2D,   #   -
    0x2E,   #   =
    0x2A,   #   backspace
    0x49,   #   insert
    0x4A,   #   Home
    0x4B,   #   PgUp
    0x53,   #   num lock
    0x54,   #   Keypad /
    0x55,   #   Keypad *
    0x56,   #   Keypad -            20
]






# 41..60
__r2 = [
    0x2B,   #   Tab             2   0
    0x14,   #   Q                   1
    0x1A,   #   W                   2
    0x08,   #   E
    0x15,   #   R
    0x17,   #   T
    0x1C,   #   Y
    0x18,   #   U
    0x0C,   #   I
    0x12,   #   O
    0x13,   #   P                   10
    0x2F,   #   [
    0x30,   #   ]
    0x31,   #   \
    0x4C,   #   Del
    0x4D,   #   En
    0x4E,   #   PgDwn
    0x5F,   #   Keypad 7
    0x60,   #   Keypad 8
    0x61,   #   Keypad 9
    0x57,   #   Keypad +            20
]






# 61..80
__r3 = [
    0x39,   #   Caps Lock       3   0
    0x04,   #   A                   1
    0x16,   #   S                   2
    0x07,   #   D
    0x09,   #   F
    0x0A,   #   G
    0x0B,   #   H
    0x0D,   #   J
    0x0E,   #   K
    0x0F,   #   L
    0x33,   #   ;                   10
    0x34,   #   '
    0x28,   #   ENTER
    0x00,   #
    0x00,   #
    0x00,   #
    0x00,   #
    0x5C,   #   Keypad 4
    0x5D,   #   Keypad 5
    0x5E,   #   Keypad 6
    0x00,   #                       20
]






# 81..100
__r4 = [
    0xE1,   #   Left Shift      4   0
    0xE1,   #   Left Shift      4   1
    0x1D,   #   Z                   2
    0x1B,   #   X                   3
    0x06,   #   C
    0x19,   #   V
    0x05,   #   B
    0x11,   #   N
    0x10,   #   M
    0x36,   #   ,
    0x37,   #   .                   10
    0x38,   #   /                   11
    0xE5,   #   Right shift
    0x00,   #
    0x00,   #
    0x52,   #   Up Arrow
    0x00,   #
    0x59,   #   Keypad 1
    0x5A,   #   Keypad 2
    0x5B,   #   Keypad 3
    0x58,   #   Keypad Enter        20
]






#101..120
__r5 = [
    0xE0,   #   Left Ctrl       5   0
    0xE3,   #   Left Gui (Win)      1
    0xE2,   #   Left Alt            2
    0x2C,   #   Space               3
    0x00,   #
    0x00,   #
    0x00,   #
    0x00,   #
    0x00,   #
    0x00,   #
    0x00,   #                       10
    0xE6,   #   Right Alt
    0xE7,   #   Right Gui
    0x65,   #   Right Menu
    0xE4,   #   Right Ctrl
    0x50,   #   Left Arrow
    0x51,   #   Down Arrow
    0x4F,   #   Right Arrow
    0x62,   #   Keypad 0
    0x00,   #
    0x63,   #   Keypad . / del      20
]

qwerty = __r0 + __r1 + __r2 + __r3 + __r4 + __r5