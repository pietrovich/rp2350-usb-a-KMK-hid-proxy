import board
from kmk.bootcfg import bootcfg

bootcfg(
    sense=board.GP9,  # column
    source=board.GP10, # row
    autoreload=False,
    midi=False,
    mouse=False,
    storage=True,
    usb_id={'manufacturer': 'KMK Keyboards', 'product': 'ansi 104-key adapter'},
)