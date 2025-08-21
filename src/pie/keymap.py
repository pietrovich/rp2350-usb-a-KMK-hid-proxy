from kmk.keys import KC

XXXXXXX = KC.NO
_______ = KC.TRANS

ansi104coord = [
      0,   1,   2,   3,   4,   5,   6,   7,   8,   9,  10,  11,  12,  13,  14,  15,  16,  17,  18,  19,  20,
     21,  22,  23,  24,  25,  26,  27,  28,  29,  30,  31,  32,  33,  34,  35,  36,  37,  38,  39,  40,  41,
     42,  43,  44,  45,  46,  47,  48,  49,  50,  51,  52,  53,  54,  55,  56,  57,  58,  59,  60,  61,  62,
     63,  64,  65,  66,  67,  68,  69,  70,  71,  72,  73,  74,  75,  76,  77,  78,  79,  80,  81,  82,  83,
     84,  85,  86,  87,  88,  89,  90,  91,  92,  93,  94,  95,  96,  97,  98,  99, 100, 101, 102, 103, 104,
    105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125
]

ansi104keys_default = [
    KC.ESC,     _______,    KC.F1,      KC.F2,      KC.F3,      KC.F4,      KC.F5,      KC.F6,      KC.F7,      KC.F8,      KC.F9,      KC.F10,     KC.F11,     KC.F12,     KC.PSCR,    KC.SLCK,    KC.BRK,     _______,    _______,        _______,        _______,
    KC.GRV,     KC.N1,      KC.N2,      KC.N3,      KC.N4,      KC.N5,      KC.N6,      KC.N7,      KC.N8,      KC.N9,      KC.N0,      KC.MINS,    KC.EQL,     KC.BSPC,    KC.INS,     KC.HOME,    KC.PGUP,    KC.NLCK,    KC.KP_SLASH,    KC.KP_ASTERISK, KC.KP_MINUS,
    KC.TAB,     KC.Q,       KC.W,       KC.E,       KC.R,       KC.T,       KC.Y,       KC.U,       KC.I,       KC.O,       KC.P,       KC.LBRC,    KC.RBRC,    KC.BSLS,    KC.DEL,     KC.END,     KC.PGDN,    KC.KP_7,    KC.KP_8,        KC.KP_9,        KC.KP_PLUS,
    KC.CAPS,    KC.A,       KC.S,       KC.D,       KC.F,       KC.G,       KC.H,       KC.J,       KC.K,       KC.L,       KC.SCLN,    KC.QUOT,    KC.ENTER,   _______,    _______,    _______,    _______,    KC.KP_4,    KC.KP_5,        KC.KP_6,        _______,
    KC.LSFT,    _______,    KC.Z,       KC.X,       KC.C,       KC.V,       KC.B,       KC.N,       KC.M,       KC.COMMA,   KC.DOT,     KC.SLSH,    KC.RSFT,    _______,    _______,    KC.UP,      _______,    KC.KP_1,    KC.KP_2,        KC.KP_3,        KC.KP_ENTER,
    KC.LCTL,    KC.LGUI,    KC.LALT,    KC.SPACE,   _______,    _______,    _______,    _______,    _______,    _______,    _______,    KC.RALT,    KC.RGUI,    KC.RGUI,    KC.RCTL,    KC.LEFT,    KC.DOWN,    KC.RIGHT,   KC.KP_0,    _______,        KC.KP_DOT,      _______
]

ansi104keys_stub_layer = [
    XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX ,
    XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX ,
    XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX ,
    XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX ,
    XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX ,
    XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX ,
]

ansi104keys_trans_layer = [
    _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______ ,
    _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______ ,
    _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______ ,
    _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______ ,
    _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______ ,
    _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______, _______ ,
]

ansi104keys = [
    KC.ESC,     _______,    KC.F1,      KC.F2,      KC.F3,      KC.F4,      KC.F5,      KC.F6,      KC.F7,      KC.F8,      KC.F9,      KC.F10,     KC.F11,     KC.F12,     KC.PSCR,    KC.SLCK,    KC.BRK,     _______,    _______,        _______,        _______,
    KC.GRV,     KC.N1,      KC.N2,      KC.N3,      KC.N4,      KC.N5,      KC.N6,      KC.N7,      KC.N8,      KC.N9,      KC.N0,      KC.MINS,    KC.EQL,     KC.BSPC,    KC.INS,     KC.HOME,    KC.PGUP,    KC.NLCK,    KC.KP_SLASH,    KC.KP_ASTERISK, KC.KP_MINUS,
    KC.TAB,     KC.Q,       KC.W,       KC.E,       KC.R,       KC.T,       KC.Y,       KC.U,       KC.I,       KC.O,       KC.P,       KC.LBRC,    KC.RBRC,    KC.BSLS,    KC.DEL,     KC.END,     KC.PGDN,    KC.KP_7,    KC.KP_8,        KC.KP_9,        KC.KP_PLUS,
    KC.CAPS,    KC.A,       KC.S,       KC.D,       KC.F,       KC.G,       KC.H,       KC.J,       KC.K,       KC.L,       KC.SCLN,    KC.QUOT,    KC.ENTER,   _______,    _______,    _______,    _______,    KC.KP_4,    KC.KP_5,        KC.KP_6,        _______,
    KC.LSFT,    _______,    KC.Z,       KC.X,       KC.C,       KC.V,       KC.B,       KC.N,       KC.M,       KC.COMMA,   KC.DOT,     KC.SLSH,    KC.RSFT,    _______,    _______,    KC.UP,      _______,    KC.KP_1,    KC.KP_2,        KC.KP_3,        KC.KP_ENTER,
    KC.LCTL,    KC.LGUI,    KC.LALT,    KC.SPACE,   _______,    _______,    _______,    _______,    _______,    _______,    _______,    KC.RALT,    KC.RGUI,    KC.RGUI,    KC.RCTL,    KC.LEFT,    KC.DOWN,    KC.RIGHT,   KC.KP_0,        _______,        KC.KP_DOT,      _______
]

ansi104keys_stub = [
    ansi104keys,
    ansi104keys_stub_layer,
]
