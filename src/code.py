import sys

sys.path.insert(0, './kmk')

# the keyboard setup (keymap, macros, combos) lives in pie/app.py so that it gets precompiled by `make deploy`
from pie.app import pKbd

if __name__ == '__main__':
    pKbd.go()
