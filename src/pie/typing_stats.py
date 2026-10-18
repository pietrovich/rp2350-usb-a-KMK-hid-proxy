# Typing statistics for the OLED: WPM over the last WINDOW_S seconds and the number of words typed since the last
# reset. KMK has no such module. Only key presses are seen (not the text on the PC), so auto-repeat and deletions in
# an editor skew the numbers a bit; fine for a rough display. Shortcuts (Ctrl/Alt/GUI held) and non-printing keys are
# ignored; backspace takes one character back off the total.
#   WPM  = characters in the window / 5 / minutes of the window  (the usual "5 characters = 1 word")
#   words = a space or Enter pressed after at least one printable character
import time

from kmk.keys import KeyboardKey, ModifiedKey, ModifierKey
from kmk.modules import Module

WINDOW_S = 30
CHARS_PER_WORD = 5

_SHIFTS = 0x22  # left + right shift: the only modifiers allowed while typing text
_ENTER = 0x28
_BACKSPACE = 0x2A
_SPACE = 0x2C
_KP_ENTER = 0x58


def _is_char(code):
    return (
        0x04 <= code <= 0x27  # letters, digits
        or 0x2D <= code <= 0x38  # - = [ ] \ # ; ' ` , . /
        or 0x54 <= code <= 0x57  # keypad / * - +
        or 0x59 <= code <= 0x63  # keypad digits and .
    )


class TypingStats(Module):
    def __init__(self):
        self._buckets = [0] * WINDOW_S  # characters per second, ring indexed by second % WINDOW_S
        self._second = int(time.monotonic())
        self.chars = 0
        self.words = 0
        self._in_word = False

    def reset(self):
        """Zero WPM, characters and words (to be bound to a hotkey)."""
        for i in range(WINDOW_S):
            self._buckets[i] = 0
        self._second = int(time.monotonic())
        self.chars = 0
        self.words = 0
        self._in_word = False

    def _advance(self):
        now = int(time.monotonic())
        gap = now - self._second
        if gap <= 0:
            return
        buckets = self._buckets
        if gap >= WINDOW_S:
            for i in range(WINDOW_S):
                buckets[i] = 0
        else:
            for i in range(1, gap + 1):
                buckets[(self._second + i) % WINDOW_S] = 0
        self._second = now

    def snapshot(self):
        """(wpm, words), called by the display."""
        self._advance()
        return (sum(self._buckets) * 60 // (WINDOW_S * CHARS_PER_WORD), self.words)

    def process_key(self, keyboard, key, is_pressed, int_coord):
        if not is_pressed:
            return key
        code = None
        if isinstance(key, KeyboardKey):
            code = key.code
        elif isinstance(key, ModifiedKey):
            inner = key.key
            if isinstance(inner, KeyboardKey) and not key.modifier.code & ~_SHIFTS:
                code = inner.code
        if code is None:
            return key
        for held in keyboard.keys_pressed:
            if isinstance(held, ModifierKey) and held.code & ~_SHIFTS:
                return key  # Ctrl/Alt/GUI combination: a shortcut, not typing
        if _is_char(code):
            self._advance()
            self._buckets[self._second % WINDOW_S] += 1
            self.chars += 1
            self._in_word = True
        elif code == _SPACE or code == _ENTER or code == _KP_ENTER:
            if self._in_word:
                self.words += 1
                self._in_word = False
        elif code == _BACKSPACE:
            if self.chars:
                self.chars -= 1
        return key

    def during_bootup(self, keyboard):
        return

    def before_matrix_scan(self, keyboard):
        return

    def after_matrix_scan(self, keyboard):
        return

    def before_hid_send(self, keyboard):
        return

    def after_hid_send(self, keyboard):
        return

    def on_powersave_enable(self, keyboard):
        return

    def on_powersave_disable(self, keyboard):
        return
