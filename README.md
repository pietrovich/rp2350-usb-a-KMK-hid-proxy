# board firmware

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

## Required: custom CircuitPython build (branch `ws_rp2350_usb_a_UART_VIA_USB`)

This project needs the fork <https://github.com/pietrovich/circuitpython.git>, branch
`ws_rp2350_usb_a_UART_VIA_USB` (CircuitPython 9.2.8 + `waveshare_rp2350_usb_a` board), **not** the stock
firmware and not the older branch `ws_rp2350_usb_a`.

Why: the stock board definition creates the USB host port on the USB-A pins (GPIO12 = D+, GPIO13 = D-) in
`board_init()` at every boot. This project uses those pins as a **PIO UART** (the link to the hid-host board),
and touching them from Python on the stock firmware crashes the board. In this branch `board_init()` is
empty, so the pins are free; Python creates the host port itself (`usb_host.Port(...)`) only when it needs
the direct-keyboard fallback. Note: `usb_host.Port` does not enumerate after a PIO UART ran on those pins in
the same boot (and CircuitPython 9.2 has no `Port.deinit()`), so the fallback is entered through a reset
(see `src/pie/auto_scanner.py`).

Rebuilding or flashing the stock firmware therefore breaks UART mode; flash the build from this branch
(`make -j8 BOARD=waveshare_rp2350_usb_a`, see below).

## Notes

clone circuitpython wit board added from https://github.com/pietrovich/circuitpython.git
branch `ws_rp2350_usb_a_UART_VIA_USB`

note to myself:
 - check this PR https://github.com/adafruit/circuitpython/pull/10320/files





setup build environment, then build firmware and stubs
```
~/apps/circus/circuitpython/ports/raspberrypi
make -j8 BOARD=waveshare_rp2350_usb_a
cd ~/apps/circus/circuitpython/
make stubs
```

 - find firmware in `~/apps/circus/circuitpython/ports/raspberrypi/build-waveshare_rp2350_usb_a` flash it to the board
 - find stubs in `~/apps/circus/circuitpython/dist`, install into project's venv with `pip install ./circuitpython_stubs-9.2.9.dev3+gffddf6a6b7.tar.gz`
   or better with `pip install ./pip install ./circuitpython_stubs-9.2.9.dev3+gffddf6a6b7.tar.gz`
 - 

