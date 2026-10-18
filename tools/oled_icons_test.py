# Preview of the OLED icons on the board (needs pie/icons.py deployed). Top row as in the real display: the layer
# tile at the left (cycles 0..9, inverted above 0) and the status strip at the right cycling through its states once
# a second. Below: all icons, the digits, and the digits inverted. Run it in place of code.py:
# `make oled-icons-test` (`make deploy` puts the real code.py back).
import time

import board
import busio
import displayio
import i2cdisplaybus
import adafruit_displayio_ssd1306

displayio.release_displays()
i2c = busio.I2C(board.GP27, board.GP26, frequency=1000000)
display = adafruit_displayio_ssd1306.SSD1306(i2cdisplaybus.I2CDisplayBus(i2c, device_address=0x3C), width=128, height=64)
display.brightness = 0.2

t0 = time.monotonic_ns()
from pie import icons

root = displayio.Group()
layer = icons.Icon(root, 0, 0, icons.DIGIT)
STEP = icons.ICON_W + 1
X = [128 - (6 * STEP - 1) + i * STEP for i in range(6)]  # Num, Scroll, Caps | drive | keyboard | mode
strip = [icons.Icon(root, X[i], 0) for i in range(6)]
for i in range(icons.DIGIT):                      # the status icons
    icons.Icon(root, i * STEP, 14, i)
for n in range(10):                               # digits and inverted digits
    icons.Icon(root, n * STEP, 28, icons.DIGIT + n)
    inverted = icons.Icon(root, n * STEP, 42, icons.DIGIT + n)
    inverted.set_inverted(True)
print('icon sheet built in', (time.monotonic_ns() - t0) // 1000, 'us')
display.root_group = root

states = (
    (icons.NUM, icons.BLANK, icons.CAPS, icons.FLOPPY, icons.KBD, icons.USB),
    (icons.BLANK, icons.SCROLL, icons.BLANK, icons.BLANK, icons.KBD_OFF, icons.LINK),
    (icons.NUM, icons.SCROLL, icons.CAPS, icons.FLOPPY, icons.KBD, icons.LINK),
    (icons.BLANK, icons.BLANK, icons.BLANK, icons.BLANK, icons.KBD_OFF, icons.USB),
)
step = 0
while True:
    t = time.monotonic_ns()
    n = step % 10
    layer.set(icons.DIGIT + n)
    layer.set_inverted(n > 0)
    for icon, value in zip(strip, states[step % len(states)]):
        icon.set(value)
    print('update', (time.monotonic_ns() - t) // 1000, 'us, layer', n)
    step += 1
    time.sleep(1)
