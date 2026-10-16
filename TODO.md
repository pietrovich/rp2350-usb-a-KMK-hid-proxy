# TODO.md (handoff, updated 2026-10-16)

Read `CLAUDE.md` first, then `../hid-to-serial-proxy/GOTCHA.md` and `../hid-to-serial-proxy/reader-brain-communication.md`.

## Done
- Link reader -> brain verified; `UartScanner` (`src/pie/uart_scanner.py`) feeds KMK; typing reaches the PC.
- OLED link indicator (`WAIT` / `UART K` / `UART -`), driven by the reader's 1 s STATUS heartbeat (reader commit `a9495b9`; reader must be flashed with it).
- Cleanup: real app is `src/code.py`, link test in `tools/`, debug flags off.
- Latency check: with OLED off the KMK loop runs ~0.8 ms/scan; feeling "sluggish" was the test keyboard (same direct to PC). Re-check with the faster keyboard. Unexplained: a ~23 ms loop stall ~3x/s (jiggler? KMK housekeeping?) - measure again if latency is still noticeable. OLED redraw pushes a full I2C frame in the KMK loop; if it hurts: faster I2C (400 kHz), render less often.

## Next steps
1. Brain -> reader: PIO UART TX on GPIO13 (`'P' '?' '?'` ping -> STATUS reply, `'L' h h` LEDs from `pie/lock_status.py` `notify_upstream`, currently a no-op). Test ping first (reader NeoPixel flashes green on a valid command). Never drive GPIO13 while a keyboard is plugged directly into the brain's port.
2. HID fallback / auto mode (UART vs direct USB keyboard): deliberately NOT done, only UART is expected for now. Rules from earlier plan: if nothing responds, switch to direct USB (`usb_host.Port` + legacy `UKbdScanner`), keep retrying; UART -> HID works at runtime, HID -> UART needs a reset.
3. Daisy chain topology: still unspecified by the user. ASK, do not invent (`UartScanner.offset` is the per-source offset hook).
4. Remove unused legacy code once the fallback decision is made (`pie/scanner.py`, `pie/upstream.py`, `pie/usb_kbd.py`); `pie/upstream.py` has a whitespace-only edit not made by Claude (uncommitted).
5. Publish the CircuitPython fork build / note the firmware requirement in README.md.

## Hardware notes
- Brain UID `BABAE57E0BF0D289`, CIRCUITPY at `/mnt/CIRCUITPY` in the VM, serial `/dev/serial/by-id/*KMK_Keyboards*`. Reader: `uart_on_usbc` build, no USB enumeration, BOOTSEL to reflash, debug console on UART0 GPIO0/1 (no wires available).
- Deploy by hand in the VM (`cp src/pie/*.py /mnt/CIRCUITPY/pie/` etc.), then replug the brain. Auto-reload is off. `deploy.sh` expects `/media/pietrovich/CIRCUITPY`.
- Use `/usr/bin/python3` for pyserial scripts. The VM sometimes loses USB passthrough when the reader is flashed; replug.
- Reader NeoPixel: red = key report, green = valid command from brain, blue = pads re-asserted. The user has no multimeter/jumpers/breadboard and prefers short (10 s) tests with a clear cue.
- Do not `pkill -f` / `pgrep -f` a pattern that appears in your own command line.
