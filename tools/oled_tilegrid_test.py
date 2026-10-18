# Standalone OLED test: text drawn as a TileGrid over the built-in terminal font bitmap, so changing a character
# is just a tile index write (no Label bitmap rebuild). Run it on the board in place of code.py:
#   make oled-test   (see Makefile; `make deploy` puts the real code.py back)
import time

import board
import busio
import displayio
import i2cdisplaybus
import terminalio
import adafruit_displayio_ssd1306

I2C_SCL = board.GP27
I2C_SDA = board.GP26

displayio.release_displays()
i2c = busio.I2C(I2C_SCL, I2C_SDA, frequency=1000000)
display = adafruit_displayio_ssd1306.SSD1306(i2cdisplaybus.I2CDisplayBus(i2c, device_address=0x3C), width=128, height=64)

font = terminalio.FONT
cell_w, cell_h = font.get_bounding_box()
palette = displayio.Palette(2)
palette[0] = 0x000000
palette[1] = 0xFFFFFF

# glyph tile index per ASCII code, looked up once
tile_of = {}
for code in range(32, 127):
    glyph = font.get_glyph(code)
    tile_of[chr(code)] = glyph.tile_index if glyph else 0
BLANK = tile_of[' ']


class TileText:
    """Fixed-width text field made of tiles; set() rewrites only the characters that changed."""

    def __init__(self, group, x, y, width, text=''):
        self.width = width
        self.grid = displayio.TileGrid(font.bitmap, pixel_shader=palette, width=width, height=1,
                                       tile_width=cell_w, tile_height=cell_h, x=x, y=y)
        self._chars = [' '] * width
        for i in range(width):
            self.grid[i] = BLANK
        group.append(self.grid)
        self.set(text)

    def set(self, text):
        chars = self._chars
        grid = self.grid
        for i in range(self.width):
            ch = text[i] if i < len(text) else ' '
            if ch != chars[i]:
                chars[i] = ch
                grid[i] = tile_of.get(ch, BLANK)


root = displayio.Group()
layer = TileText(root, 0, 0, 12, 'Layer: 123')
uptime = TileText(root, 0, 64 - cell_h, 12)
# three 21-character rows that cycle through all printable ASCII (94 characters, 63 per page) to judge the font
FIELD_CHARS = display.width // cell_w
rulers = [TileText(root, 0, 16 + 12 * i, FIELD_CHARS) for i in range(3)]
charset = ''.join(chr(c) for c in range(33, 127))
page_size = FIELD_CHARS * len(rulers)
pages = [charset[i:i + page_size] for i in range(0, len(charset), page_size)]
display.root_group = root
print('font cell', cell_w, 'x', cell_h, '->', FIELD_CHARS, 'chars per row,', len(pages), 'pages')

t_start = time.monotonic()
last = -1
total = 0
count = 0
worst = 0
t_report = t_start
shown_page = -1
while True:
    now = time.monotonic()
    tenths = int((now - t_start) * 10)
    if tenths != last:
        last = tenths
        t0 = time.monotonic_ns()
        uptime.set('%d.%d' % (tenths // 10, tenths % 10))
        us = (time.monotonic_ns() - t0) // 1000
        total += us
        count += 1
        if us > worst:
            worst = us
    page = int((now - t_start) / 4) % len(pages)
    if page != shown_page:
        shown_page = page
        for i, ruler in enumerate(rulers):
            ruler.set(pages[page][i * FIELD_CHARS:(i + 1) * FIELD_CHARS])
    if now - t_report >= 5:
        t_report = now
        print('TILE set() avg %d us, max %d us over %d updates' % (total // max(count, 1), worst, count))
        total = count = worst = 0
