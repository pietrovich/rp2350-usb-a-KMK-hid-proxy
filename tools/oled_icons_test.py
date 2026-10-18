# Preview of the OLED icons on the board (needs pie/icons.py deployed): the whole sheet on top, the final top-right
# strip below, cycling through its states once a second. Run it in place of code.py: `make oled-icons-test`
# (`make deploy` puts the real code.py back).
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
for i in range(icons.COUNT):
    icons.Icon(root, 2 + i * 12, 2, i)
print('icon sheet built in', (time.monotonic_ns() - t0) // 1000, 'us')

# the strip as it will sit in the corner: Num, Scroll, Caps | drive | keyboard | mode
X = (58, 70, 82, 94, 106, 118)
strip = [icons.Icon(root, X[i], 26) for i in range(6)]
states = (
    (icons.NUM, icons.BLANK, icons.CAPS, icons.FLOPPY, icons.KBD, icons.USB),
    (icons.BLANK, icons.SCROLL, icons.BLANK, icons.BLANK, icons.KBD_OFF, icons.LINK),
    (icons.NUM, icons.SCROLL, icons.CAPS, icons.FLOPPY, icons.KBD, icons.LINK),
    (icons.BLANK, icons.BLANK, icons.BLANK, icons.BLANK, icons.KBD_OFF, icons.USB),
)
display.root_group = root

step = 0
while True:
    t = time.monotonic_ns()
    for icon, value in zip(strip, states[step % len(states)]):
        icon.set(value)
    print('strip update', (time.monotonic_ns() - t) // 1000, 'us')
    step += 1
    time.sleep(1)
