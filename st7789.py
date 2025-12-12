import utime
import pyb
import urandom

# commands
NOP = const(0x00)
SWRESET = const(0x01)
RDDID = const(0x04)
RDDST = const(0x09)

SLPIN = const(0x10)
SLPOUT = const(0x11)
PTLON = const(0x12)
NORON = const(0x13)

INVOFF = const(0x20)
INVON = const(0x21)
DISPOFF = const(0x28)
DISPON = const(0x29)
CASET = const(0x2A)
RASET = const(0x2B)
RAMWR = const(0x2C)
RAMRD = const(0x2E)

PTLAR = const(0x30)
COLMOD = const(0x3A)
MADCTL = const(0x36)

WHITE   = const(0xFFFF)
BLACK   = const(0x0000)
RED     = const(0xF800)
GREEN   = const(0x07E0)
BLUE    = const(0x001F)
YELLOW  = const(0xFFE0)
CYAN    = const(0x07FF)
MAGENTA = const(0xF81F)
GRAY    = const(0x8410)
ORANGE  = const(0xFC00)
PURPLE  = const(0x8010)
TEAL    = const(0x0410)
RANDOM = True
colors = [WHITE, BLACK, RED, GREEN, BLUE, YELLOW, CYAN, MAGENTA, GRAY, ORANGE, PURPLE, TEAL]

class ST7789:
    def __init__(self, spi, cs, dc, rst, blp=None, tim=None, ch=None, width=240, height=280):
        # SPI Pins
        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.rst = rst

        self.start_x=0
        self.end_x=width
        self.start_y=20
        self.end_y=height+20

        #Backlight PWM
        if blp and tim and ch:
            self.setbacklight(blp, tim, ch)
            self.backlight(50)

        self.width = width
        self.height = height
        
        self.buf = bytearray(int((self.width*self.height)/2)*2)
    
    def setbacklight(self, blp, tim, ch):
        self.blp = pyb.Pin(blp)
        self.tim = pyb.Timer(tim, freq=1000)
        self.bl = self.tim.channel(ch, pyb.Timer.PWM, pin=self.blp)

    def backlight(self, value):
        if self.bl:
            if value:
                self.bl.pulse_width_percent(value)
            else:
                self.bl.pulse_width_percent(0)

    def byte_2(self, s,e):
        return bytearray(s.to_bytes(2, "big") + e.to_bytes(2, "big"))

    def write(self, cmd=None, data=None, pixels=False, loop=0):
        self.cs.off()
        if not pixels:
            if cmd is not None:
                self.dc.off()
                self.spi.write(bytes([cmd]))
            if data is not None:
                self.dc.on()
                self.spi.write(data)
        else:
            self.dc.on()
            for i in range(0, loop+1):
                self.spi.write(data)
        self.cs.on()

    def h_reset(self):
        self.cs.off()
        self.rst.on()
        utime.sleep_ms(100)
        self.rst.off()
        utime.sleep_ms(100)
        self.rst.on()
        utime.sleep_ms(100)
        self.cs.on()

    def s_reset(self):
        self.write(SWRESET)
        utime.sleep_ms(150)

    def sleep_mode(self, value):
        if value:
            self.write(SLPIN)
        else:
            self.write(SLPOUT)

    def init(self):
        self.h_reset()
        self.s_reset()
        self.sleep_mode(False)
        self.write(DISPON)

    def fill(self, color=BLACK):
        self.write(CASET, self.byte_2(self.start_x, self.end_x))
        self.write(RASET, self.byte_2(self.start_y,self.end_y))
        self.write(RAMWR)

        self.cs.off()
        self.dc.on()
        if color == RANDOM:
            for i in range(0, 2):    
                for j in range(0, len(self.buf), 2):
                    r = urandom.getrandbits(16)
                    self.buf[j] = (r << 0) & 0xFF
                    self.buf[j+1] = (r >> 8) & 0xFF
                    # self.buf[j+2] = (r >> 10) & 0xFC
                self.write(None, self.buf, True)
        else:
            for i in range(0, len(self.buf), 2):
                self.buf[i] = (color >> 8) & 0xFF
                self.buf[i+1] = (color >> 0) & 0xFF
                # self.buf[i+2] = (color >> 0) & 0xFC
            # for i in range(0, 4):
            self.write(None, self.buf, True, 2)
        self.cs.on()

    def draw(self, frame, w, h):
        self.write(CASET, self.byte_2(int((self.width)/2)-int(w/2),int((self.width)/2)+int(w/2)-1))
        self.write(RASET, self.byte_2(int((self.height+20)/2)-int(h/2),int((self.height+20)/2)+int(h/2)-1))
        self.write(RAMWR)

        self.cs.off()
        self.dc.on()

        self.write(None, bytes(frame), True)
        self.cs.on()