# Mouse / USB hub support: notes (decision: NOT pursued)

2026-10-18. Idea: the user's keyboard (A4Tech KV-300H, old, no media keys) has a built-in two-port USB hub. A mouse
plugged into the keyboard would reach the brain's USB-A port through that hub. Could the brain proxy the mouse reports
raw to the PC?

**Decision: not pursued at this stage, probably never.** The notes below are what was found while thinking it through,
in case it comes back.

## What was checked (nothing was built or tried on hardware)
- **Hub support in the firmware:** the CircuitPython build supports USB hubs. `supervisor/shared/usb/tusb_config.h`
  has `CFG_TUH_HUB = 2`, `CFG_TUH_DEVICE_MAX = 4`, `CFG_TUH_HID = 4`. The keyboard and a mouse behind its hub should
  both show up in `usb.core.find(find_all=True)` as separate devices. Not verified on the board.
- **PC side:** KMK already ships a mouse HID device, `src/kmk/hid_reports/pointer.py`: report ID 2, 5 bytes
  (buttons, X, Y, wheel, AC Pan, all relative signed 8-bit). It is switched off in `src/boot.py` with `mouse=False`
  (`bootcfg`); turning it on needs a replug, then the PC sees an extra mouse.
- **Reading the mouse:** `adafruit_usb_host_descriptors.find_boot_mouse_endpoint()` and `lib/adafruit_usb_host_mouse`
  exist. A typical office mouse sends `[buttons, dx, dy, wheel]` (4 bytes). Proxy sketch: map it to the 5-byte KMK
  report (pan = 0) and `usb_hid.devices[...].send_report(...)`. Boot protocol (SET_PROTOCOL 0) would give only 3 bytes,
  no wheel.

## Costs / why it was dropped
- **One thread, blocking reads.** Every `usb.core` read blocks until a report arrives or its timeout expires. A second
  device means a second blocking read per KMK loop. With ~10 ms for the keyboard and ~1-2 ms for the mouse the loop
  stays around 12 ms, so the cursor would update at ~80 Hz instead of the mouse's usual 125 Hz. Mice accumulate
  movement between polls, so little is lost, but fast moves can clip at +-127 per report and it will feel coarser. This
  is the same "USB host polling and KMK on one core do not mix well" problem that started the two-board design.
- **Mice with more than 4 bytes** (gaming mice: 16-bit deltas, report IDs) need real report descriptor parsing.
- **Power:** the mouse would draw from the brain's USB-A through the keyboard hub.
- **Better place if ever wanted:** the hid-host reader board (see `../hid-to-serial-proxy`), relaying deltas over the
  link with a new packet type. That is a bigger job (protocol change on both sides) and the link is disabled for now.

## If it comes back: first step
Plug a mouse into the keyboard's second port and print the devices the brain sees (vendor/product, interface
class/subclass/protocol, endpoints), to confirm the hub passes through and what the mouse reports look like. Then decide
between the direct approach (above) and the reader board.
