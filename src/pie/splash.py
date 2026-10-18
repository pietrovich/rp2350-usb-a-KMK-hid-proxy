# Early "boot..." message: imported first thing in code.py, before the slow KMK imports, so the OLED shows life
# as soon as possible. Display.__init__ calls hide() to hand the I2C pins over to the real (KMK) display.
import board
import busio
import displayio
import terminalio
import adafruit_displayio_ssd1306
from adafruit_display_text import label

try:
    from i2cdisplaybus import I2CDisplayBus
except ImportError:
    from displayio import I2CDisplay as I2CDisplayBus

I2C_SCL = board.GP27
I2C_SDA = board.GP26
I2C_FREQUENCY = 1000000

_i2c = None


def show(text='boot...'):
    global _i2c
    try:
        displayio.release_displays()
        _i2c = busio.I2C(I2C_SCL, I2C_SDA, frequency=I2C_FREQUENCY)
        display = adafruit_displayio_ssd1306.SSD1306(I2CDisplayBus(_i2c, device_address=0x3C), width=128, height=64)
        group = displayio.Group()
        group.append(label.Label(terminalio.FONT, text=text, scale=2, x=8, y=32))
        display.root_group = group
    except Exception as e:
        print('splash failed:', e)
        hide()


def hide():
    global _i2c
    try:
        displayio.release_displays()
        if _i2c is not None:
            _i2c.deinit()
    except Exception as e:
        print('splash release failed:', e)
    _i2c = None
