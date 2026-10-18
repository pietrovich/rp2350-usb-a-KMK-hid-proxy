# 10x10 status icons for the OLED: pixel art as text ('#' = lit) kept in the source, converted once into a tile
# sheet (displayio.Bitmap) on first use. An Icon is a TileGrid over the sheet, so changing the icon is an integer
# write, like a TileText character. Icon 0 is blank.
import displayio

# every tile is 12x12; the 10x10 icons and the 8x10 digits are centered in it
ICON_W = 12
ICON_H = 12

BLANK = 0
NUM = 1        # num lock on (padlock)
CAPS = 2       # caps lock on
SCROLL = 3     # scroll lock on
FLOPPY = 4     # USB drive shown
KBD = 5        # keyboard present
KBD_OFF = 6    # keyboard absent
USB = 7        # direct USB (HID) mode
LINK = 8       # reader link (UART) mode
DIGIT = 9      # DIGIT + n = bold digit n (0..9); the layer tile is shown inverted for layers above 0

_ART = (
    None,
    (   # NUM
        '...####...',
        '..#....#..',
        '..#....#..',
        '..#....#..',
        '.########.',
        '.########.',
        '.###..###.',
        '.###..###.',
        '.########.',
        '.########.',
    ),
    (   # CAPS
        '....##....',
        '...####...',
        '..######..',
        '.########.',
        '...####...',
        '...####...',
        '...####...',
        '..........',
        '.########.',
        '.########.',
    ),
    (   # SCROLL
        '....##....',
        '...####...',
        '..######..',
        '....##....',
        '....##....',
        '....##....',
        '....##....',
        '..######..',
        '...####...',
        '....##....',
    ),
    (   # FLOPPY
        '##########',
        '#.##..##.#',
        '#.##..##.#',
        '#........#',
        '#........#',
        '#.######.#',
        '#.#....#.#',
        '#.#....#.#',
        '#.######.#',
        '##########',
    ),
    (   # KBD
        '..........',
        '##########',
        '#.#.#.#.##',
        '#........#',
        '#.#.#.#.##',
        '#........#',
        '#.######.#',
        '#........#',
        '##########',
        '..........',
    ),
    (   # KBD_OFF
        '..........',
        '##########',
        '#........#',
        '#........#',
        '#........#',
        '#........#',
        '#........#',
        '#........#',
        '##########',
        '..........',
    ),
    (   # USB
        '..........',
        '.########.',
        '.#......#.',
        '.#.#..#.#.',
        '.#......#.',
        '.########.',
        '...####...',
        '....##....',
        '....##....',
        '....##....',
    ),
    (   # LINK
        '...#......',
        '..##......',
        '.#########',
        '..##......',
        '...#......',
        '......#...',
        '......##..',
        '#########.',
        '......##..',
        '......#...',
    ),
)

_DIGITS = (
    (   # 0
        '.######.',
        '##....##',
        '##....##',
        '##....##',
        '##....##',
        '##....##',
        '##....##',
        '##....##',
        '##....##',
        '.######.',
    ),
    (   # 1
        '...##...',
        '..###...',
        '.####...',
        '...##...',
        '...##...',
        '...##...',
        '...##...',
        '...##...',
        '.######.',
        '.######.',
    ),
    (   # 2
        '.######.',
        '##....##',
        '......##',
        '......##',
        '.....##.',
        '...###..',
        '..##....',
        '.##.....',
        '##......',
        '########',
    ),
    (   # 3
        '.######.',
        '##....##',
        '......##',
        '......##',
        '..####..',
        '......##',
        '......##',
        '##....##',
        '##....##',
        '.######.',
    ),
    (   # 4
        '.....##.',
        '....###.',
        '...####.',
        '..##.##.',
        '.##..##.',
        '##...##.',
        '########',
        '########',
        '.....##.',
        '.....##.',
    ),
    (   # 5
        '########',
        '##......',
        '##......',
        '######..',
        '##...##.',
        '......##',
        '......##',
        '##....##',
        '##...##.',
        '.#####..',
    ),
    (   # 6
        '..#####.',
        '.##.....',
        '##......',
        '######..',
        '##...##.',
        '##....##',
        '##....##',
        '##....##',
        '.##..##.',
        '..####..',
    ),
    (   # 7
        '########',
        '......##',
        '......##',
        '.....##.',
        '....##..',
        '...##...',
        '...##...',
        '..##....',
        '..##....',
        '..##....',
    ),
    (   # 8
        '.######.',
        '##....##',
        '##....##',
        '.##..##.',
        '..####..',
        '.##..##.',
        '##....##',
        '##....##',
        '##....##',
        '.######.',
    ),
    (   # 9
        '.######.',
        '##....##',
        '##....##',
        '##....##',
        '.#######',
        '......##',
        '......##',
        '.....##.',
        '.#####..',
        '..###...',
    ),
)
_TILES = _ART + _DIGITS
COUNT = len(_TILES)

# transparent background: icons never erase what is drawn under them
_palette = displayio.Palette(2)
_palette[0] = 0x000000
_palette[1] = 0xFFFFFF
_palette.make_transparent(0)
# inverted: the tile background is lit and the art is cut out of it (layer tile above layer 0)
_palette_inverted = displayio.Palette(2)
_palette_inverted[0] = 0xFFFFFF
_palette_inverted[1] = 0x000000
_sheet = None


def sheet():
    global _sheet
    if _sheet is None:
        bitmap = displayio.Bitmap(ICON_W * COUNT, ICON_H, 2)
        for index in range(1, COUNT):
            art = _TILES[index]
            left = index * ICON_W + (ICON_W - len(art[0])) // 2
            top = (ICON_H - len(art)) // 2
            for y, row in enumerate(art):
                x = row.find('#')
                while x >= 0:
                    bitmap[left + x, top + y] = 1
                    x = row.find('#', x + 1)
        _sheet = bitmap
    return _sheet


class Icon:
    def __init__(self, group, x, y, icon=BLANK):
        self._icon = icon
        self._inverted = False
        self.grid = displayio.TileGrid(sheet(), pixel_shader=_palette, width=1, height=1,
                                       tile_width=ICON_W, tile_height=ICON_H, x=x, y=y)
        self.grid[0] = icon
        group.append(self.grid)

    def set(self, icon):
        if icon != self._icon:
            self._icon = icon
            self.grid[0] = icon

    def set_inverted(self, inverted):
        if inverted != self._inverted:
            self._inverted = inverted
            self.grid.pixel_shader = _palette_inverted if inverted else _palette
