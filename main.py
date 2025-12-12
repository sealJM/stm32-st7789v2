import machine
import st7789
import utime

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

display.fill(st7789.BLACK)
while True:
    for i in range(0, 13):
        with open(f"./{i}.bin", "rb") as f:
            goob = f.read()
            f.close()
            
        display.draw(goob, 28, 28)
        utime.sleep(0.2)