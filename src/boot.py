import board
from kmk.bootcfg import bootcfg

# USB drive visibility (pie/drive.py, toggled by a double tap on Break on layer 1 or `make drive-show`)
try:
    from pie import drive

    drive_visible = drive.is_visible()
except Exception as e:
    print('pie.drive failed, drive stays visible:', e)
    drive_visible = True

bootcfg(
    sense=board.GP9,  # column
    source=board.GP10, # row
    autoreload=False,
    midi=False,
    mouse=False,
    storage=drive_visible,
    usb_id={'manufacturer': 'KMK Keyboards', 'product': 'Usb-keyboard-adapter (RP2350)'},
)
