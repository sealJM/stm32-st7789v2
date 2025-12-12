import machine
import st7789
import utime
import urandom

key = machine.Pin("A0", machine.Pin.IN, machine.Pin.PULL_UP) # External Button

display = st7789.ST7789(
    spi=machine.SPI(2, baudrate=80000000, polarity=0), # SPI bus 2
    cs=machine.Pin("B12", machine.Pin.OUT), # Chip Select
    dc=machine.Pin("B3", machine.Pin.OUT),  # Data/Command
    rst=machine.Pin("B4", machine.Pin.OUT), # Reset
    blp='B5',     # Pin for backlight
    tim=3,        # Select a timer for the pin
    ch=2,         # Select a channel for the timer
    width=240,
    height=280
    )
display.init()
display.backlight(50)
display.write(st7789.COLMOD)
display.write(None, bytes([0x55]))
display.write(st7789.INVON)

# while True:
#     i = urandom.randint(0, len(st7789.colors)-1)
#     display.fill(st7789.colors[i])

display.fill(st7789.BLACK)
FRAME_SIZE = 28 * 28 * 2
with open("frames_combined.bin", "rb") as f:
    while True:
        frame = f.read(FRAME_SIZE)

        # EOF → loop back to beginning
        if len(frame) < FRAME_SIZE:
            f.seek(0)
            continue

        display.draw(frame, 28, 28)
        utime.sleep(0.15)