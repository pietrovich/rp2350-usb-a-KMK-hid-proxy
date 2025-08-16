# board firmware

clone circuitpython wit board added from https://github.com/pietrovich/circuitpython.git
branch `ws_rp2350_usb_a`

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

