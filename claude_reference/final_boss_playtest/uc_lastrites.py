"""negarapa's last rites: who is condemned after it. usage: HOME ROM. slots 0 and 1 are protected from instant death;
condemned is taken off everyone before it (the opener's), so what is seen is last rites' own"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path = sys.argv[1:3]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(500)
w = h.core.wram; seen = False; after = 0
for frame in range(0, 4000, 2):
    h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) // 2)
    for s in range(4):
        h.core.write_u16(0x3c1c + 2 * s, 9999); h.core.write_u16(0x3bf4 + 2 * s, 9999)
        if s < 2: w[0x3aa1 + 2 * s] |= 4
        if not seen: w[0x3ee5 + 2 * s] &= 0xfe
    h.run(2)
    if w[0xb6] == 222: seen = True
    if seen:
        after += 1
        if after == 400:
            print("frame", frame, ["condemned %d" % w[0x3b05 + 2 * s] if w[0x3ee5 + 2 * s] & 1 else "-" for s in range(4)]); break
