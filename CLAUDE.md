# CLAUDE.md

Branch: `serial-to-hid-mode` (from `master`). Project: CircuitPython + KMK firmware for the Waveshare RP2350-USB-A.

## Where this project is going
`master` is a single-board prototype ("smartifier" for ordinary USB keyboards): it reads the USB keyboard itself through the board's USB-A port (PIO USB host), turns HID reports into a KMK virtual matrix (`src/pie/scanner.py`) and lets KMK do the fancy stuff (layers, combos, macros, tap-dance, jiggler, display). It stutters: USB host polling and KMK on one core do not mix well.

**The idea of this branch:** split the job in two boards.
- **hid-host** (sibling repo `../hid-to-serial-proxy`, C++/PlatformIO, also an RP2350-USB-A): owns the USB keyboard, handles disconnects, converts HID reports to KMK matrix events and sends them over UART. See its `CLAUDE.md` for the full details.
- **kmk-brain** (THIS repo/branch): no USB host any more. Reads matrix events from the UART link and feeds them to KMK as if they came from a key matrix, so KMK is never interrupted by USB host work. It then acts as the USB HID keyboard towards the PC through its USB-C port as today.

Aliases the user uses: this project = **kmk-brain** / kmk-side / receiver / "main"; the other one = **hid-host** / hid-transmitter / transmitter / "peripheral"; the UART between them = **the link**.

## Daisy chain = the current two-board setup (clarified by the user 2026-10-16)
"Daisy chain" only means: `PC -> USB-C [kmk-brain] USB-A -> USB-C [hid-host/reader] USB-A -> keyboard`, two essentially identical MCU boards linked by one C-to-A cable (VBUS powers the reader, D+/D- carry the UART protocol below). There is NO further topology planned (no extra sources, no relaying, no per-source index offsets). `UartScanner.offset` / `UKbdScanner.offset` are unused leftovers.

## Link protocol (produced by hid-host, to be consumed here)
UART 8N1, **115200 baud**. Fixed **3-byte packet** per key event:
1. machine byte: `bit7 = 1 key DOWN / 0 UP`, `bits6..0 = matrix index (0..125)` = `row * 21 + col` of the 6x21 virtual matrix (same layout as `src/pie/ansi104.py` / `keymap.py`, so it indexes the existing keymap directly; this equals the old `KeypadEvent.key_number`).
2. human byte: printable ASCII label of the key (debug only, ignore when decoding).
3. human byte: `'1'` pressed, `'0'` released (debug only; redundant with bit 7).
Control packet `7F 'R' '0'` = RELEASE_ALL (sent by hid-host on boot and when the keyboard is unplugged): release every key currently down so nothing sticks. Byte 0 = `0xFF` is reserved (future hello/heartbeat).
A decoder only needs byte 0 and may skip bytes 1-2, but it should still consume all 3 per packet. Resync hint: bytes 1-2 are always 0x20..0x7E and every DOWN packet starts with a byte >= 0x80; a missing byte shifts the stream by one, so be ready to resync (e.g. by gap timing: a packet's 3 bytes arrive back-to-back, ~0.26 ms total).
**Upstream extra:** `FF 'H' '1'|'0'` = STATUS/hello from hid-host (byte 2: keyboard attached or not). Sent at hid-host boot, every 1 s (heartbeat, since the brain boots much later than the reader and misses the boot packet), whenever the keyboard appears/disappears and as the reply to a ping. Not a key event - do not feed it to KMK (byte 0 = 0xFF is "index 0x7F, down").
**Downstream (brain -> hid-host, implemented on the hid-host side, brain TX not written yet):** 3 printable ASCII bytes. `'L' h h` = set keyboard LEDs, 2 hex digits, HID LED bits 01 Num / 02 Caps / 04 Scroll / 08 Compose / 10 Kana (e.g. `L05`; the brain should send it when the PC changes lock-LED state, `src/pie/lock_status.py` already tracks it); no reply; hid-host re-applies the last mask on keyboard replug. `'P' '?' '?'` = ping; hid-host answers with STATUS. Brain logic: ping periodically; no STATUS after a few pings => hid-host offline => switch to the waiting-for-HID mode. Brain TX needs a TX path on the same wires (hid-host RX is D- = GPIO13 on the cable variant; GPIO13 is hardware UART0 RX only, so brain TX on it needs PIO as well).
Spec lives in `../hid-to-serial-proxy/src/protocol.h` (authoritative) and its `CLAUDE.md`.

## Physical link (important constraints)
Production cable: hid-host USB-C -> kmk-brain USB-A, straight cable: D+ <-> D+, D- <-> D-. hid-host transmits on its D+ (UART1 TX muxed onto the USB_DP pad) and has RX on D-.
kmk-brain's USB-A pins are **GPIO12 = D+, GPIO13 = D-** (`board.USB_HOST_DATA_PLUS` / `_MINUS`; CircuitPython board `waveshare_rp2350_usb_a`). So the incoming data arrives on **GPIO12**. Hardware UART0 can only use GPIO12 as TX (GPIO13 as RX), therefore **RX must be done with a PIO UART receiver on GPIO12** (GPIO12 has PIO0/1/2 functions) - not `busio.UART`. The link is used one-way for now (brain TX not needed yet).
**Firmware requirement:** stock CircuitPython claims GPIO12/13 for `usb_host` in `board_init()` and crashes if Python touches them. Use the fork branch `ws_rp2350_usb_a_UART_VIA_USB` (`pietrovich/circuitpython`, local `~/apps/circuitpython`, 9.2.8-6-gc8af9e7ef1) whose `board_init()` is empty. A `usb_host.Port(...)` constructed from Python (as `pie/upstream.py` does) keeps the pins in host mode until reset (no `Port.deinit()`), so UART -> USB works at runtime, USB -> UART needs `microcontroller.reset()`.
For development before the two-board cable setup exists, the hid-host's default build sends the same link on UART0 (GPIO0 TX / GPIO1 RX) - easier to wire on a breadboard (`make build` there; `make build ENV=uart_on_usbc` for the cable variant). **Verified on hardware (2026-10-16):** the brain's USB-A port powers the hid-host; the one-way link works (reader `USB_MUXING.TO_PHY` fix, see reader `GOTCHA.md`), keys reach the PC through `UartScanner`, heartbeat shows `UART K` on the OLED right after boot. Still untested: brain -> reader direction (PIO TX on GPIO13, `P??` ping, `L hh` LEDs). Never drive GPIO12/13 from the brain while the reader or a keyboard drives the line.
After deploying, do a hard restart (USB replug) of the brain: after a soft reload the reader lost power/stopped talking and had to be reconnected.

## How the existing code works (src/)
- `code.py`: builds `UsbAnsiKeyboard`, adds KMK modules (Layers, Combos, Macros, TapDance), defines macros/combos/keymap (2 layers, 6x21 each), then `pKbd.go()`.
- `boot.py`: `kmk.bootcfg` (USB id, storage on, no midi/mouse, autoreload off).
- `pie/keyboard.py`: `UsbAnsiKeyboard(KMKKeyboard)` - sets `self.matrix = UartScanner()`, display + lock-status extension + scroll jiggler module.
- `pie/scanner.py`: `UKbdScanner(kmk.scanners.Scanner)`. KMK calls `scan_for_changes()` in its main loop; it must return one `keypad.Event(key_number, pressed)` or `None`, quickly and without blocking. Current implementation reads the USB keyboard via `pie/upstream.py`, diffs boot reports against known state and queues events (releases first). The USB host scanner of `master`, now the HID fallback of `AutoScanner` (prints removed, keyboard search rate-limited to 2/s, `usb_host.Port` created once in `Upstream`).
- `pie/auto_scanner.py`: `AutoScanner`, what `UsbAnsiKeyboard` uses. Mode is decided once per boot: PROBE (5 s listening for link packets) -> UART, or, if silent, HID = USB host for a keyboard plugged straight into USB-A (`UKbdScanner`, legacy `pie/scanner.py` + `pie/upstream.py`). **HID needs a clean boot:** once a PIO UART has run on GPIO12/13, `usb_host.Port` never enumerates anything (tested: even after `deinit()` and a digitalio pin reset). So after a silent probe the brain sets nvm[-1] = 0xA5 and resets itself; the next boot clears the flag and starts the host without any PIO UART. A power cycle probes UART again. HID keyboard enumeration takes ~6-10 s after the port is created; OLED shows `HID K` / `HID -`. LEDs are not sent to a directly attached keyboard.
- `pie/uart_scanner.py`: `UartScanner(Scanner)`, the UART-mode scanner (TX is created only after the first valid packet, so the pins are never driven before a reader is known to be there). PIO UART RX on `board.USB_HOST_DATA_PLUS`, 3-byte packet decoder with resync (non-ASCII in bytes 1-2 or a >5 ms gap inside a packet), held-key bitmap, `7F` = release all, `FF` = STATUS (not a key). Exposes `link_str` (`WAIT` / `UART` / `UART K` / `UART -`, back to `WAIT` after 3.5 s without packets) shown on the OLED, plus counters and modifier letters for the display. 
- `tools/link_listen_test.py`: passive link listener used for bring-up.
- `pie/ansi104.py`: `qwerty` usage table (6x21, 125 entries; index = matrix position). Used by `UartScanner` only to find the modifier key indexes for the OLED.
- `pie/keymap.py`, `pie/display.py`, `pie/lock_status.py`, `pie/scroll_jiggler.py`, `pie/usb_kbd.py` (host-side keyboard helpers, partly host-specific).
- `src/kmk/` is a vendored KMK tree (CircuitPython); `src/lib/` holds Adafruit libs.

## Workflow
- Deploy: `./deploy.sh` rsyncs `src/` to the mounted `CIRCUITPY` drive (checks board UID in `boot_out.txt`; edit the expected UID for the board in use), `./connect.sh` opens the serial console with `tio`, `./deploy-and-connect.sh` does both. `.rsyncignore` excludes `__pycache__`, `.idea`, `.vscode`.
- Board firmware: custom CircuitPython build, see README.md (fork `pietrovich/circuitpython`, branch `ws_rp2350_usb_a_UART_VIA_USB`, see Physical link). Deploy in the VM by plain `cp` to `/mnt/CIRCUITPY`.
- Performance is the whole point of this branch: keep the scan path non-blocking, avoid prints/allocations in the hot loop (all `debug.enabled` flags are off now; keep prints out of `UartScanner`). Measured: ~0.8 ms per KMK loop with the OLED off.
