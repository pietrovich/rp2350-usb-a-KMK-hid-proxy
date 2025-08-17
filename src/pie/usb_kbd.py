import board
import usb
import usb_host
import supervisor
import adafruit_usb_host_descriptors

from .ansi104 import qwerty

_kbd_connected = False
_usb_host_active = False
#interface index, and endpoint addresses for USB Device instance
_kbd_interface_index = None
_kbd_endpoint_address = None
ukbd = None

for device in usb.core.find(find_all=True):
    # check for boot keyboard endpoints on this device
    kbd_interface_index, kbd_endpoint_address = (
        adafruit_usb_host_descriptors.find_boot_keyboard_endpoint(device)
    )
    # if a boot keyboard interface index and endpoint address were found
    if kbd_interface_index is not None and kbd_interface_index is not None:
        ukbd = device
        print(device.speed)
        print(device.speed == usb.util.SPEED_LOW)
        # detach device from kernel if needed
        if ukbd.is_kernel_driver_active(0):
            ukbd.detach_kernel_driver(0)
        # set the configuration so it can be used
        ukbd.set_configuration()

usb_host.Port(board.USB_HOST_DATA_PLUS, board.USB_HOST_DATA_MINUS)

if supervisor.runtime.usb_connected:
    _usb_host_active = True

def index_of(array, elem):
    try:
        return array.index(elem)
    except ValueError:
        return -1

def print_keyboard_report(report_data):
    # Dictionary for modifier keys (first byte)
    modifier_dict = {
        0x01: "LEFT_CTRL",
        0x02: "LEFT_SHIFT",
        0x04: "LEFT_ALT",
        0x08: "LEFT_GUI",
        0x10: "RIGHT_CTRL",
        0x20: "RIGHT_SHIFT",
        0x40: "RIGHT_ALT",
        0x80: "RIGHT_GUI",
    }

    # Dictionary for key codes (main keys)
    key_dict = {
        0x04: "A",
        0x05: "B",
        0x06: "C",
        0x07: "D",
        0x08: "E",
        0x09: "F",
        0x0A: "G",
        0x0B: "H",
        0x0C: "I",
        0x0D: "J",
        0x0E: "K",
        0x0F: "L",
        0x10: "M",
        0x11: "N",
        0x12: "O",
        0x13: "P",
        0x14: "Q",
        0x15: "R",
        0x16: "S",
        0x17: "T",
        0x18: "U",
        0x19: "V",
        0x1A: "W",
        0x1B: "X",
        0x1C: "Y",
        0x1D: "Z",
        0x1E: "1",
        0x1F: "2",
        0x20: "3",
        0x21: "4",
        0x22: "5",
        0x23: "6",
        0x24: "7",
        0x25: "8",
        0x26: "9",
        0x27: "0",
        0x28: "ENTER",
        0x29: "ESC",
        0x2A: "BACKSPACE",
        0x2B: "TAB",
        0x2C: "SPACE",
        0x2D: "MINUS",
        0x2E: "EQUAL",
        0x2F: "LBRACKET",
        0x30: "RBRACKET",
        0x31: "BACKSLASH",
        0x32: "NON-US #",
        0x33: "SEMICOLON",
        0x34: "QUOTE",
        0x35: "GRAVE",
        0x36: "COMMA",
        0x37: "PERIOD",
        0x38: "SLASH",
        0x39: "CAPS_LOCK",
        0x3A: "F1",
        0x3B: "F2",
        0x3C: "F3",
        0x3D: "F4",
        0x3E: "F5",
        0x3F: "F6",
        0x40: "F7",
        0x41: "F8",
        0x42: "F9",
        0x43: "F10",
        0x44: "F11",
        0x45: "F12",
        0x46: "PrintScreen",
        0x47: "ScrollLock",
        0x48: "PAUSE_BREAK",
        0x49: "Insert",
        0x4A: "Home",
        0x4B: "Page Up",
        0x4C: "Delete (forward)",
        0x4D: "End",
        0x4E: "Page Down",
        0x4F: "RIGHT_ARROW",
        0x50: "LEFT_ARROW",
        0x51: "DOWN_ARROW",
        0x52: "UP_ARROW",
        0x53: "Num Lock",
        0x54: "Keypad /",
        0x55: "Keypad *",
        0x56: "Keypad -",
        0x57: "Keypad +",
        0x58: "Keypad Enter",
    }

    keys_pressed_index = 0
    # First byte contains modifier keys
    modifiers = report_data[0]

    # Print modifier keys if pressed
    if modifiers > 0:
        keys_pressed_index += modifiers
        print("Modifiers:", end=" ")

        # Check each bit for modifiers and print if pressed
        for bit, name in modifier_dict.items():
            if modifiers & bit:
                print(name, end=" ")

        print()

    # Bytes 2-7 contain up to 6 key codes (byte 1 is reserved)
    keys_pressed = False
    key_index = -1


    for i in range(2, 8):
        key = report_data[i]

        # Skip if no key or error rollover
        if key in {0, 1}:
            continue

        if not keys_pressed:
            print("Keys:", end=" ")
            keys_pressed = True
            key_index = index_of(qwerty, key)

        # Print key name based on dictionary lookup
        if key in key_dict:
            print(key_dict[key], end=" ")
            keys_pressed_index += key
        else:
            # For keys not in the dictionary, print the HID code
            print(f"0x{key:02X}", end=" ")

    if keys_pressed:
        print()
    elif modifiers == 0:
        print("No keys pressed")

    return key_index

# static bool send_led_report(uint8_t * leds) {
#   if (kbd_addr != 0) {
#      return tuh_hid_set_report(kbd_addr, kbd_instance, 0, HID_REPORT_TYPE_OUTPUT, leds, sizeof(*leds));
#   }
#   return false;
# }
