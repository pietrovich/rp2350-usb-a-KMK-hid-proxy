# Visibility of the CIRCUITPY USB drive towards the PC. storage.disable_usb_drive() only works in boot.py, so the
# wish is kept in nvm and applied at the next boot: set_visible() + a reset (toggle_and_reset(), or the serial helper
# `make drive-show`). Hidden by default: the drive shows only when the magic value is stored. The serial console
# stays on either way. nvm[-1] is used by auto_scanner (HID mode flag).
import microcontroller

NVM_INDEX = -2
VISIBLE_MAGIC = 0xDA


def is_visible():
    try:
        return microcontroller.nvm[NVM_INDEX] == VISIBLE_MAGIC
    except Exception:
        return True  # nvm unreadable: keep the drive reachable


def set_visible(visible):
    microcontroller.nvm[NVM_INDEX] = VISIBLE_MAGIC if visible else 0


def toggle_and_reset():
    set_visible(not is_visible())
    microcontroller.reset()
