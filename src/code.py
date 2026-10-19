import sys

sys.path.insert(0, './kmk')

# show life on the OLED before the slow KMK imports below
from pie import splash

splash.show('boot...')

# the keyboard setup (keymap, macros, combos) lives in pie/app.py so that it gets precompiled by `make deploy`
from pie.app import pKbd

# the imports and the setup leave a lot of garbage; collect it now so the first big collection does not land in the
# middle of the first key events
import gc

gc.collect()

if __name__ == '__main__':
    pKbd.go()
