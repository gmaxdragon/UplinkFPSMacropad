"""DropLab | original XIAO RP2040, CircuitPython + KMK.
Copy kmk/ from KMKfw/kmk_firmware (8afe56905af4df3b9e4dcb0a21b670a1bd3aab18)
and this main.py to CIRCUITPY. Remove the default code.py first. Use standard
USB keyboard, mouse and consumer devices. No other libraries are required.
J2: GND, 3V3, X, Y, SW. Center a 3.3 V compatible stick at startup.
J1: GND, 3V3, SCL, SDA. Screen and key rows share D5/D4.
D21 DIN terminates at TP1. The optional RGB wire must come from GP17
on the MCU side of the onboard red LED resistor. It is not a header pin.
3.3 V data into 5 V pixels is not guaranteed. Leave RGB off if unreliable.
"""
import time
import board
import digitalio
import analogio
import busio
import usb_hid
from keypad import Event
from microcontroller import delay_us
from kmk.kmk_keyboard import KMKKeyboard
from kmk.keys import KC
from kmk.scanners import Scanner
from kmk.kmktime import ticks_diff
from supervisor import ticks_ms

USE_STICK = True       # Set False if the joystick is unplugged. Click still works.
STICK_WASD = False     # Default is arrows. True merges stick with physical WASD.
SWAP_XY = False
FLIP_X, FLIP_Y = False, False
USE_OLED = True
USE_RGB = True         # Requires the TP1 jumper described above.
TURN_STEPS = 4         # Set to 2 for half-cycle EC11 detents.
VOLUME_SIGN, WHEEL_SIGN = 1, 1
DEBOUNCE_MS = 5
SETTLE_US = 30

# Physical order SW1..16, E1 press, E2 press, then the four stick directions.
# J2 click shares logical key 15 with SW16. Both must release to stop jumping.
KEYS = (
    KC.N1, KC.N2, KC.N3, KC.N4, KC.N5,
    KC.TAB, KC.Q, KC.W, KC.E, KC.R,
    KC.LSHIFT, KC.A, KC.S, KC.D,
    KC.LCTRL, KC.SPACE,
    KC.F, KC.CAPS,
    KC.LEFT, KC.RIGHT, KC.UP, KC.DOWN,
)
# Electrical row, column. Encoder contacts are read separately at R0/R1 C2/C3.
SWITCHES = (
    (2,2), (0,4), (1,4), (2,4), (3,4),
    (2,3), (3,2), (0,0), (0,1), (3,3),
    (2,1), (1,0), (2,0), (3,0),
    (3,1), (1,1),
)
COLUMNS = (board.D2, board.D3, board.D6, board.D7, board.D9)
ROWS = (board.D5, board.D4, board.D8, board.D10)

def legend():
    # One static 128x32 SSD1306 frame before enabling the shared matrix.
    # Each glyph is five columns, low bit at the top.
    glyphs = {
        ' ': (0,0,0,0,0), '1': (0,66,127,64,0), '2': (66,97,81,73,70),
        '3': (33,65,69,75,49), '4': (24,20,18,127,16), '5': (39,69,69,69,57),
        'A': (126,9,9,9,126), 'B': (127,73,73,73,54), 'C': (62,65,65,65,34),
        'D': (127,65,65,34,28), 'E': (127,73,73,73,65), 'F': (127,9,9,9,1),
        'H': (127,8,8,8,127), 'I': (0,65,127,65,0), 'J': (32,64,65,63,1),
        'K': (127,8,20,34,65), 'L': (127,64,64,64,64), 'O': (62,65,65,65,62),
        'P': (127,9,9,9,6), 'Q': (62,65,81,33,94), 'R': (127,9,25,41,70),
        'S': (38,73,73,73,50), 'T': (1,1,127,1,1), 'U': (63,64,64,64,63), 'V': (31,32,64,32,31),
        'W': (63,64,56,64,63), 'Y': (7,8,112,8,7), ':': (0,0,36,0,0),
    }
    lines = ('DROPLAB  1 2 3 4 5', 'TAB Q W E R   SHIFT',
             'VOL:F   SCROLL:CAPS', 'PUSH:SPACE ' + ('WASD' if STICK_WASD else 'ARROWS'))
    with busio.I2C(board.D5, board.D4, frequency=100000) as bus:
        for _ in range(20):
            if bus.try_lock():
                break
            time.sleep(0.002)
        else:
            return
        try:
            devices = bus.scan()
            addr = 0x3c if 0x3c in devices else 0x3d
            if addr not in devices:
                return
            bus.writeto(addr, bytes((0,0xae,0xd5,0x80,0xa8,31,0xd3,0,0x40,
                0x8d,0x14,0x20,0,0xa1,0xc8,0xda,2,0x81,0x45,0xd9,0xf1,
                0xdb,0x40,0xa4,0xa6,0x21,0,127,0x22,0,3)))
            for line in lines:
                page = bytearray(129)
                page[0] = 0x40
                x = 1 + (128 - 6 * len(line)) // 2
                for char in line:
                    for col in glyphs[char]:
                        page[x] = col
                        x += 1
                    x += 1
                bus.writeto(addr, page)
            bus.writeto(addr, bytes((0,0xaf)))
        finally:
            bus.unlock()

def input_pin(pin):
    p = digitalio.DigitalInOut(pin)
    p.switch_to_input(pull=digitalio.Pull.UP)
    return p

def bits(cols):
    return ((not cols[0].value) | ((not cols[1].value)<<1) |
            ((not cols[2].value)<<2) | ((not cols[3].value)<<3) |
            ((not cols[4].value)<<4))

def sample(cols, pins, rows):
    scl, sda, r2, r3 = pins
    before = bits(cols)
    # Change SDA only with SCL low to avoid OLED START/STOP conditions.
    # Release shared lines instead of ever driving them high.
    scl.switch_to_output(value=False)
    delay_us(SETTLE_US)
    rows[0] = bits(cols)
    sda.switch_to_output(value=False)
    delay_us(SETTLE_US)
    scl.switch_to_input(pull=digitalio.Pull.UP)
    delay_us(SETTLE_US)
    rows[1] = bits(cols)
    scl.switch_to_output(value=False)
    delay_us(SETTLE_US)
    sda.switch_to_input(pull=digitalio.Pull.UP)
    delay_us(SETTLE_US)
    scl.switch_to_input(pull=digitalio.Pull.UP)
    delay_us(SETTLE_US)
    for i in (2,3):
        pins[i].switch_to_output(value=False)
        delay_us(SETTLE_US)
        rows[i] = bits(cols)
        pins[i].switch_to_input(pull=digitalio.Pull.UP)
        delay_us(SETTLE_US)
    # Clicks pull entire columns to ground. Ignore ambiguous matrix samples.
    return (before | bits(cols)) & 28

class Dial:
    transitions = (0,1,-1,0,-1,0,0,1,1,0,0,-1,0,-1,1,0)
    def __init__(self):
        self.last = None
        self.count = 0

    def turn(self, ab, masked):
        if masked or self.last is None or self.last ^ ab == 3:
            self.count = 0
        else:
            self.count += self.transitions[4*self.last + ab]
        self.last = None if masked else ab
        if abs(self.count) >= TURN_STEPS:
            result = 1 if self.count > 0 else -1
            self.count = 0
            return result
        return 0

def direction(value, center, old):
    delta = value - center
    if abs(delta) > 14000:
        return 1 if delta > 0 else -1
    return old if old * delta > 9000 else 0

def dial_report(volume, wheel):
    # One volume step or one wheel tick per detent, no repeat timers.
    if not (volume or wheel):
        return
    for dev in usb_hid.devices:
        try:
            if volume and dev.usage_page == 12 and dev.usage == 1:
                dev.send_report(bytes((0xe9 if volume > 0 else 0xea, 0)))
                dev.send_report(bytes(2))
            if wheel and dev.usage_page == 1 and dev.usage == 2:
                dev.send_report(bytes((0,0,0,wheel & 255)))
                dev.send_report(bytes(4))
        except (OSError, ValueError):
            pass  # USB may be suspended or use a nonstandard descriptor.

class DropLab(Scanner):
    @property
    def key_count(self):
        return len(KEYS)

    def __init__(self):
        if USE_OLED:
            try:
                legend()
            except (ValueError, OSError, RuntimeError):
                print("OLED unavailable")
        self.cols = tuple(input_pin(p) for p in COLUMNS)
        self.pins = tuple(input_pin(p) for p in ROWS)
        self.rows = [0]*4
        self.dials = (Dial(), Dial())
        self.axes = ()
        self.dirs = [0,0]
        if USE_STICK:
            axes = (analogio.AnalogIn(board.A0), analogio.AnalogIn(board.A1))
            time.sleep(0.04)
            center = [sum(pin.value for _ in range(32))//32 for pin in axes]
            if all(15500 < v < 50000 for v in center):
                self.axes, self.center = axes, center
            else:
                print("Center stick and reset for analog input")
        self.rgb = None
        self.color = -1
        if USE_RGB:
            try:
                from neopixel_write import neopixel_write
                self.write_frame = neopixel_write
                self.rgb = digitalio.DigitalInOut(board.LED_RED)
                self.rgb.switch_to_output(value=False)
                self.frames = [bytes([8 if c & bit else 0 for bit in (2,4,1)]*8)
                               for c in range(8)]
            except (ImportError, AttributeError, ValueError, RuntimeError):
                self.rgb = None
        self.blocked = [False]*16
        self.up = [None]*16
        self.raw = [False]*len(KEYS)
        self.candidate = self.raw[:]
        self.since = [0]*len(KEYS)
        self.stable = self.raw[:]
        self.events = []
        delay_us(SETTLE_US)

    def update(self, rows, clicks, now):
        raw = self.raw
        for i, (row,col) in enumerate(SWITCHES):
            mask = 1 << col
            down = bool(rows[row] & mask)
            if clicks & mask:
                self.blocked[i] = True
                self.up[i] = None
            elif self.blocked[i]:
                if down:
                    self.up[i] = None
                elif self.up[i] is None:
                    self.up[i] = now
                elif ticks_diff(now,self.up[i]) >= DEBOUNCE_MS:
                    self.blocked[i] = False
            raw[i] = down and not self.blocked[i]
        raw[15] |= bool(clicks & 8)
        raw[16] = bool(clicks & 4)
        raw[17] = bool(clicks & 16)
        for i,pin in enumerate(self.axes):
            self.dirs[i] = direction(pin.value,self.center[i],self.dirs[i])
        x,y = self.dirs
        if SWAP_XY:
            x,y = y,x
        if FLIP_X:
            x = -x
        if FLIP_Y:
            y = -y
        for i,down in enumerate((x<0,x>0,y<0,y>0)):
            if STICK_WASD:
                raw[(11,13,7,12)[i]] |= down
            else:
                raw[18+i] = down
        for i,down in enumerate(raw):
            if self.candidate[i] != down:
                self.candidate[i], self.since[i] = down, now
            elif self.stable[i] != down and ticks_diff(now,self.since[i]) >= DEBOUNCE_MS:
                self.stable[i] = down
                self.events.append(Event(self.offset+i, down))
        volume = self.dials[0].turn((rows[0]>>2)&3, clicks&12)
        wheel = self.dials[1].turn((rows[1]>>2)&3, clicks&12)
        dial_report(volume*VOLUME_SIGN, wheel*WHEEL_SIGN)

    def scan_for_changes(self):
        if not self.events:
            clicks = sample(self.cols,self.pins,self.rows)
            self.update(self.rows, clicks, ticks_ms())
            if self.rgb:
                held = self.stable
                c = 5 if held[15] else 4 if held[16] else 3 if held[10] else 2 if any(held) else 1
                if c != self.color:
                    try:
                        self.write_frame(self.rgb,self.frames[c])
                    except (RuntimeError, OSError, ValueError):
                        self.rgb = None
                    self.color = c
        if self.events:
            return self.events.pop(0)

def build():
    keyboard = KMKKeyboard()
    keyboard.matrix = (DropLab(),)
    keyboard.keymap = [KEYS]
    return keyboard

if __name__ == '__main__':
    build().go()
