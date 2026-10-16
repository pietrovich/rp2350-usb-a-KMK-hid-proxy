# TODO.md (handoff, updated 2026-10-16)

Read `CLAUDE.md` first, then `../hid-to-serial-proxy/GOTCHA.md` and `../hid-to-serial-proxy/reader-brain-communication.md`.

## Done
- Link reader -> brain verified; `UartScanner` (`src/pie/uart_scanner.py`) feeds KMK; typing reaches the PC.
- OLED link indicator (`WAIT` / `UART K` / `UART -`), driven by the reader's 1 s STATUS heartbeat (reader commit `a9495b9`; reader must be flashed with it).
- Cleanup: real app is `src/code.py`, link test in `tools/`, debug flags off.
- Brain -> reader works (PIO TX on D-/GPIO13, tested with `tools/link_tx_test.py`: pings answered in 2-10 ms): startup ping, and `L hh` LED sync on every PC lock-state change plus a resend when the keyboard reappears. Num/Caps verified on the keyboard. Scroll Lock LED does not follow: Windows never reports the Scroll Lock bit back (the jiggler taps SLCK every 30 s too); left as is by decision.
- OLED: redraws only on change and when idle, 400 kHz I2C, `CIRCUITPY_PYSTACK_SIZE = 4096` in `src/settings.toml` (the default overflowed in Label creation).
- HID fallback done (`pie/auto_scanner.py`): 5 s probe -> UART, else nvm flag + self-reset -> USB host mode. Reason for the reset: `usb_host.Port` does not enumerate after any PIO UART use on GPIO12/13 in the same boot (see CLAUDE.md). Verified with a keyboard plugged straight into the brain.
- Latency check: with OLED off the KMK loop runs ~0.8 ms/scan; feeling "sluggish" was the test keyboard (same direct to PC). Re-check with the faster keyboard. Unexplained: a ~23 ms loop stall ~3x/s (jiggler? KMK housekeeping?) - measure again if latency is still noticeable. OLED redraw pushes a full I2C frame in the KMK loop; if it hurts: faster I2C (400 kHz), render less often.

## Next steps
1. Send keyboard LEDs also to a directly attached HID keyboard (control transfer SET_REPORT, `UKbdScanner`/`Upstream`), currently only UART mode syncs LEDs.
2. `pie/usb_kbd.py` is dead code (module-level side effects); delete it.
3. Publish the CircuitPython fork build / note the firmware requirement in README.md.

## Hardware notes
- Brain UID `BABAE57E0BF0D289`, CIRCUITPY at `/mnt/CIRCUITPY` in the VM, serial `/dev/serial/by-id/*KMK_Keyboards*`. Reader: `uart_on_usbc` build, no USB enumeration, BOOTSEL to reflash, debug console on UART0 GPIO0/1 (no wires available).
- Deploy by hand in the VM (`cp src/pie/*.py /mnt/CIRCUITPY/pie/` etc.), then replug the brain. Auto-reload is off. `deploy.sh` expects `/media/pietrovich/CIRCUITPY`.
- Use `/usr/bin/python3` for pyserial scripts. The VM sometimes loses USB passthrough when the reader is flashed; replug.
- Reader NeoPixel: red = key report, green = valid command from brain, blue = pads re-asserted. The user has no multimeter/jumpers/breadboard and prefers short (10 s) tests with a clear cue.
- Do not `pkill -f` / `pgrep -f` a pattern that appears in your own command line.
