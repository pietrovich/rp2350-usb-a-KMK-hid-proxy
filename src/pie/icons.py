# 10x10 status icons for the OLED: pixel art as text ('#' = lit) kept in the source, converted once into a tile
# sheet (displayio.Bitmap) on first use. An Icon is a TileGrid over the sheet, so changing the icon is an integer
# write, like a TileText character. Icon 0 is blank.
import displayio

ICON_W = 10
ICON_H = 10

BLANK = 0
NUM = 1        # num lock on (padlock)
CAPS = 2       # caps lock on
SCROLL = 3     # scroll lock on
FLOPPY = 4     # USB drive shown
KBD = 5        # keyboard present
KBD_OFF = 6    # keyboard absent
USB = 7        # direct USB (HID) mode
LINK = 8       # reader link (UART) mode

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
COUNT = len(_ART)

# transparent background: icons never erase what is drawn under them
_palette = displayio.Palette(2)
_palette[0] = 0x000000
_palette[1] = 0xFFFFFF
_palette.make_transparent(0)
_sheet = None


def sheet():
    global _sheet
    if _sheet is None:
        bitmap = displayio.Bitmap(ICON_W * COUNT, ICON_H, 2)
        for index in range(1, COUNT):
            left = index * ICON_W
            for y, row in enumerate(_ART[index]):
                for x in range(ICON_W):
                    if row[x] == '#':
                        bitmap[left + x, y] = 1
        _sheet = bitmap
    return _sheet


class Icon:
    def __init__(self, group, x, y, icon=BLANK):
        self._icon = icon
        self.grid = displayio.TileGrid(sheet(), pixel_shader=_palette, width=1, height=1,
                                       tile_width=ICON_W, tile_height=ICON_H, x=x, y=y)
        self.grid[0] = icon
        group.append(self.grid)

    def set(self, icon):
        if icon != self._icon:
            self._icon = icon
            self.grid[0] = icon
