# Fixed-width text fields drawn as TileGrids over the built-in terminal font bitmap (6x12 cells, 21 columns on a
# 128 px OLED). Changing a character is a tile index write, so a redraw costs ~0.5 ms instead of the 4-30 ms the
# pure Python Label needs to rebuild its bitmap; displayio then sends just the dirty rectangle.
import displayio
import terminalio

FONT = terminalio.FONT
CELL_W, CELL_H = FONT.get_bounding_box()

# transparent background: overlapping fields never erase each other
_palette = displayio.Palette(2)
_palette[0] = 0x000000
_palette[1] = 0xFFFFFF
_palette.make_transparent(0)

# tile index per printable ASCII character, looked up once
_tile_of = {}
for _code in range(32, 127):
    _glyph = FONT.get_glyph(_code)
    _tile_of[chr(_code)] = _glyph.tile_index if _glyph else 0
_BLANK = _tile_of[' ']


class TileText:
    def __init__(self, group, x, y, width, text='', right=False):
        self.width = width
        self._right = right
        self._text = None
        self._chars = [' '] * width
        self.grid = displayio.TileGrid(FONT.bitmap, pixel_shader=_palette, width=width, height=1,
                                       tile_width=CELL_W, tile_height=CELL_H, x=x, y=y)
        for i in range(width):
            self.grid[i] = _BLANK
        group.append(self.grid)
        self.set(text)

    def set(self, text):
        if text == self._text:
            return
        self._text = text
        width = self.width
        text = text[-width:] if self._right else text[:width]
        if self._right:
            text = ' ' * (width - len(text)) + text
        chars = self._chars
        grid = self.grid
        n = len(text)
        for i in range(width):
            ch = text[i] if i < n else ' '
            if ch != chars[i]:
                chars[i] = ch
                grid[i] = _tile_of.get(ch, _BLANK)
