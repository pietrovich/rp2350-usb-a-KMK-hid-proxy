# Board firmware

CircuitPython + [KMK](https://github.com/KMKfw/kmk_firmware) firmware for the **Waveshare RP2350-USB-A** board
([product page](https://www.waveshare.com/rp2350-usb-a.htm), [wiki](https://www.waveshare.com/wiki/RP2350-USB-A)). It
sits between an ordinary USB keyboard (plugged into the board's USB-A port) and the PC (USB-C) and adds layers, combos,
macros and tap-dance to it.

[![Waveshare RP2350-USB-A board](https://www.waveshare.com/w/upload/b/b4/360px-RP2350-USB-A-1.jpg)](https://www.waveshare.com/rp2350-usb-a.htm)

*Photo: [Waveshare](https://www.waveshare.com/wiki/RP2350-USB-A), loaded from their site.*

## Current mode

The reader (UART) link is **disabled**: `UART_LINK_ENABLED = False` in `src/pie/auto_scanner.py`, so the board acts
as a USB host for a keyboard plugged straight into its USB-A port. To use the two-board setup (hid-host reader on the
cable) set it to `True` and run `make deploy`. Deploy: `make deploy` (own files, `pie/` precompiled to `.mpy`),
`make deploy-full` (also `kmk/` and `lib/`, after adding a library), `make connect` for the serial console; see
`Makefile`, `scripts/` and `.env`.

The CIRCUITPY USB drive is **hidden by default**. Show it with `make drive-show` (serial console, board resets) or a
double tap on Break on layer 1 (hold the Caps Lock position); the same double tap hides it again. `make deploy` needs
the drive visible. Details and the manual fallback: `CLAUDE.md`.

Not planned: forwarding a mouse plugged into the keyboard's built-in USB hub to the PC. Ideas and reasons are in
[`MOUSE.md`](MOUSE.md); decided against it for now ("probably never").

## Firmware: stock CircuitPython 10.3.1 (no custom build)

Flash a stock UF2 in BOOTSEL mode (hold BOOT while plugging in, copy the file to the `RP2350` drive); both were tested on the
RP2350-USB-A:

- Raspberry Pi Pico 2: <https://downloads.circuitpython.org/bin/raspberry_pi_pico2/en_US/adafruit-circuitpython-raspberry_pi_pico2-en_US-10.3.1.uf2>
- Waveshare RP2350-Zero: <https://downloads.circuitpython.org/bin/waveshare_rp2350_zero/en_US/adafruit-circuitpython-waveshare_rp2350_zero-en_US-10.3.1.uf2>

Facts to know (measured, see [`HWINFO.txt`](HWINFO.txt)):

- The board has a **2 MB flash**. CircuitPython reads the flash size from the chip at every boot: the first 1 MB is the
  firmware, the rest is the CIRCUITPY drive, so the drive is 1 MB (the app uses ~300 KB). A stock build made for a 4 MB board
  works on it.
- The stock builds do not define `board.USB_HOST_DATA_PLUS` / `_MINUS`; the code uses `board.GP12` (D+) and `board.GP13` (D-)
  when those names are missing (`src/pie/upstream.py`, `src/pie/uart_scanner.py`).
- The stock builds poll the HID endpoint every 8 ms. The old custom "overclocked" board polled every 2 ms; that cannot be
  set from Python and was not missed.
- Only the **direct keyboard mode** (UART link disabled, the current mode) was tested on 10.3.1. The UART link to the
  hid-host reader was verified on the old 9.2.8 build; the stock builds leave GPIO12/13 free like that custom board did, but
  the link has not been re-tested.

## Tools

- `mpy-cross` 10.3.1 (compiles `pie/` to `.mpy`, set `MPY_CROSS` in `.env`):
  <https://adafruit-circuit-python.s3.amazonaws.com/bin/mpy-cross/linux-amd64/mpy-cross-linux-amd64-10.3.1.static>
- `.env` holds paths and the serial port; `.env.local` (not tracked, template in `.env.local.example`) holds `BOARD_UID`,
  the UID line of the board's `boot_out.txt`. Deploys refuse a board that is not in that list; with none set they do not check.
- Optional type stubs for the IDE: `pip install circuitpython-stubs`.
- Do not deploy while someone is typing on the board: writes to the CIRCUITPY drive stall the board for seconds. The deploy
  scripts write only files whose content changed.

## History: the custom firmware that is no longer needed

Until 2026-10 this project needed a custom build, branch `ws_rp2350_usb_a_UART_VIA_USB` of
<https://github.com/pietrovich/circuitpython.git> (CircuitPython 9.2.8). The stock `waveshare_rp2350_usb_a` board creates the
USB host port on GPIO12/13 in `board_init()`, so those pins could not be used as a PIO UART. The stock Pico 2 and
RP2350-Zero builds do not claim the pins, which made the fork unnecessary.

## License and credits

My own code, scripts and docs are under the [WTFPL](LICENSE). Not everything here is mine, so there are exceptions:

| Part | License |
|---|---|
| `src/kmk/` (KMK), `src/pie/lean_kbd.py`, `src/pie/lock_status.py` (derived from KMK) | [GPL-3.0](LICENSES/GPL-3.0.txt) |
| `src/lib/` (Adafruit libraries) | MIT, BSD-3-Clause ([notices](THIRD_PARTY_LICENSES.md)) |

The firmware as a whole includes KMK, so it can only be redistributed under the terms of the GPL-3.0.

It is built on, and ships copies of, other people's work:

- [KMK](https://github.com/KMKfw/kmk_firmware) (`src/kmk/`), the keyboard firmware that does the actual work here.
- [Adafruit CircuitPython libraries](https://github.com/adafruit) (`src/lib/`); the PIO UART library also contains code by
  Raspberry Pi.
