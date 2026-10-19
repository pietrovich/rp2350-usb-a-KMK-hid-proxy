# TODO.md (handoff, updated 2026-10-16)

Read `CLAUDE.md` first, then `../hid-to-serial-proxy/GOTCHA.md` and `../hid-to-serial-proxy/reader-brain-communication.md`.

## Done
- Link reader -> brain verified; `UartScanner` (`src/pie/uart_scanner.py`) feeds KMK; typing reaches the PC.
- OLED link indicator (`WAIT` / `UART K` / `UART -`), driven by the reader's 1 s STATUS heartbeat (reader commit `a9495b9`; reader must be flashed with it).
- Cleanup: real app is `src/code.py`, link test in `tools/`, debug flags off.
- Brain -> reader works (PIO TX on D-/GPIO13, tested with `tools/link_tx_test.py`: pings answered in 2-10 ms): startup ping, and `L hh` LED sync on every PC lock-state change plus a resend when the keyboard reappears. Num/Caps verified on the keyboard. Scroll Lock LED does not follow: Windows never reports the Scroll Lock bit back (the jiggler taps SLCK every 30 s too); left as is by decision.
- OLED: redraws only on change and when idle, 400 kHz I2C, `CIRCUITPY_PYSTACK_SIZE = 4096` in `src/settings.toml` (the default overflowed in Label creation).
- HID fallback done (`pie/auto_scanner.py`): 5 s probe -> UART, else nvm flag + self-reset -> USB host mode. Reason for the reset: `usb_host.Port` does not enumerate after any PIO UART use on GPIO12/13 in the same boot (see CLAUDE.md). Verified with a keyboard plugged straight into the brain.
- Latency: the "sluggish" feeling was the first test keyboard (same when plugged straight into the PC); a faster keyboard through the reader feels fine (user, 2026-10-16). To be confirmed by a few days of use. Brain loop ~0.8 ms/scan; the OLED used to cost most (full label rebuild + I2C push per redraw), fixed. Unexplained: a ~23 ms loop stall ~3x/s seen with the OLED off (jiggler? KMK housekeeping?) - re-measure only if latency complaints come back (temporary scan-gap counter in `UartScanner.scan_for_changes` did the job).

## Next steps
1. (done 2026-10-18: LEDs for a directly attached keyboard via SET_REPORT, plus SET_IDLE against lost key releases, see CLAUDE.md)
2. Publish a prebuilt UF2 of the fork build (README documents the requirement and branch).

- **Known bug: HID hot-plug does not work (2026-10-18, shelved by the user: "I'll live w/o hotplug for now").** Booting WITH the keyboard attached works (`keyboard attached: 09da:0260`, `HID K`). A keyboard plugged in after boot is never seen (`usb.core.find` count stays 0) and an unplug is never noticed (the device stays mounted, reads only time out, stuck keys stay down). Months ago (stock-style firmware, Port created in `board_init()`) hot-plug worked.
  - Ruled out: the scanner logic. Lazy `usb_host.Port` creation after `usb_connected`, a liveness check with `usb.core.find(idVendor, idProduct)` every 250 ms, releasing all keys on loss: none changed anything, the host never reports the change. The Pico-PIO-USB source (`ports/raspberrypi/lib/Pico-PIO-USB/src/pio_usb_host.c`) detects connect/disconnect by line state in the core-1 SOF loop and looks fine.
  - Prime suspect (unproven): fork commit `c8af9e7ef1` (empty `board_init()`, the host Port is created from Python after the VM is up). Next experiments: (1) run `tools/hotplug_test.py` (bare host loop, no KMK) with `scripts/run-on-board.sh` while `make connect` is CLOSED (a second reader on the tty swallows Ctrl-C/Ctrl-D and output; the first attempt was inconclusive); (2) build the fork with the original `board_init()` creating the Port and test hot-plug; if that fixes it, make the empty `board_init()` a build option, since the UART link needs the empty one.
  - Workaround: replug the keyboard BEFORE (re)plugging the brain's USB-C, or reboot with Alt+Del on layer 1 after attaching it.

- Unexplained: once, after trying the drive toggle, the brain hung and had to be replugged (2026-10-18). Second sighting 2026-10-19: Alt+Del on layer 1 (`microcontroller.reset()`) with the keyboard attached; the OLED came back but the keyboard never woke until a power cycle (not yet known whether the OLED showed `HID -` or `HID K`; this was right after the lag-stats deploy, which only touches display/lag code). If it comes back, capture the serial console around a `microcontroller.reset()` taken while the USB host is active (the toggle resets in HID mode, the old self-reset only happened in UART mode).
- **Idea, not built: serial print of slow lag events (2026-10-19).** The OLED lag row (`src/pie/lag_stats.py`, `LAG_MODE`) showed median/p95/p99/max = 3/4/8/29 ms, later p95 grew to 25 ms. Hypothesis (unverified): the HID endpoint holds one report, `send_report` waits for the PC's 8 ms poll (`bInterval` 8 in the CircuitPython HID descriptor), so rolling keys queue behind each other (about 8 ms per extra report). To check, add a temporary print in `LagStats.after_hid_send` for any lag above ~20 ms with: lag, press/release, key (`keyboard.matrix_update.key_number`), ms since the previous event, `len(keyboard.matrix_update_queue)`. Print only above the threshold (never in the normal path) and read it over `make connect`. Also compare slow typing vs fast bursts after a double-Del reset. Possible follow-up: `bInterval` 1 in `shared-module/usb_hid/__init__.c` of the fork (needs a rebuild) for a 1000 Hz report rate.

## Gotchas learned
- KMK `Debug.enabled` is ONE global flag shared by all modules (last assignment wins), and `Debug.__call__` prints unconditionally; only code that checks `debug.enabled` first is silenced. `lock_status.py` / `scroll_jiggler.py` call `debug(...)` unguarded, harmless (rare events).
- Soft reload / file save is not enough after deploying: replug the brain (auto-reload is off, and the reader needs the power cycle).
- HID mode needs a PIO-UART-free boot (see CLAUDE.md, `pie/auto_scanner.py`); hot-plugging the reader after the brain fell back to HID needs a power cycle.

## Hardware notes
- Brain UID `BABAE57E0BF0D289`, CIRCUITPY at `/mnt/CIRCUITPY` in the VM, serial `/dev/serial/by-id/*KMK_Keyboards*`. Reader: `uart_on_usbc` build, no USB enumeration, BOOTSEL to reflash, debug console on UART0 GPIO0/1 (no wires available).
- Deploy with `make deploy` (`scripts/`, paths in `.env`, mount is `/mnt/CIRCUITPY`), then replug the brain. Auto-reload is off.
- Use `/usr/bin/python3` for pyserial scripts. The VM sometimes loses USB passthrough when the reader is flashed; replug.
- Reader NeoPixel: red = key report, green = valid command from brain, blue = pads re-asserted. The user has no multimeter/jumpers/breadboard and prefers short (10 s) tests with a clear cue.
- Do not `pkill -f` / `pgrep -f` a pattern that appears in your own command line.
