"""another monster's wallchange in a rom (is it the game's?): usage HOME ROM FORMATION FRAMES
the party casts Fire with A; prints the first monster's element bytes whenever they change"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, formation, frames = sys.argv[1:5]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = int(formation, 0).to_bytes(2, "little") * 2
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x05] + IDLE})
start(h, "battle"); h.run(300)
w = h.core.wram
last = None; FIRE = 0; target = rom[0x46ac0 + 14 * FIRE]
for frame in range(0, int(frames), 2):
    if frame % 12 == 0: h.press("A", hold = 2, wait = 0)
    for c in range(4):
        base = 0x208e + c * 0x13c
        w[0x202e + c * 12], w[0x202e + c * 12 + 1], w[0x202e + c * 12 + 2] = 2, 0, 0
        for i in range(1, 55): w[base + 4 * i], w[base + 4 * i + 1], w[base + 4 * i + 2], w[base + 4 * i + 3] = FIRE, 0, target, 0
        if w[0x3ed8 + 2 * c] != 0xff:
            h.core.write_u16(0x3c1c + 2 * c, 9999); h.core.write_u16(0x3bf4 + 2 * c, 9999); h.core.write_u16(0x3c08 + 2 * c, 900); w[0x3ee4 + 2 * c] = 0; w[0x3ee5 + 2 * c] = 0
    for e in range(8, 20, 2):
        if h.core.read_u16(0x33a8 + e) != 0xffff and h.core.read_u16(0x3bf4 + e) < 3000 and not w[0x3ee4 + e] & 0x80: h.core.write_u16(0x3bf4 + e, h.core.read_u16(0x3c1c + e))
    h.run(2)
    cur = tuple((h.core.read_u16(0x33a8 + e), w[0x3be0 + e], w[0x3be1 + e], w[0x3bcc + e], w[0x3bcd + e]) for e in range(8, 20, 2) if h.core.read_u16(0x33a8 + e) != 0xffff)
    if cur != last:
        for one in cur: print(frame, "enemy %d | weak %02x half %02x absorbed %02x nullified %02x" % one)
    last = cur
