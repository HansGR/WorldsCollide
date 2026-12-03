"""king pug's opening grudge ray: who is stopped and who is slow. usage: HOME ROM [times the battle is waited before, to vary the rolls]"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path = sys.argv[1:3]; wait = int(sys.argv[3]) if len(sys.argv) > 3 else 0
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
h.run(wait)
start(h, "battle")
w = h.core.wram; seen = [0] * 4
levels = [int(v) for v in os.environ.get("LEVELS", "").split(",") if v]
gone = [int(v) for v in os.environ.get("GONE", "").split(",") if v]
for frame in range(0, 1600, 2):
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff:
            if s in gone:
                h.core.write_u16(0x3bf4 + 2 * s, 0); h.core.write_u8(0x3ee4 + 2 * s, w[0x3ee4 + 2 * s] | 0x80)
            else:
                h.core.write_u16(0x3c1c + 2 * s, 9999); h.core.write_u16(0x3bf4 + 2 * s, 9999)
            if levels: h.core.write_u8(0x3b18 + 2 * s, levels[s])
    h.run(2)
    if frame > 200:
        for s in range(4): seen[s] |= w[0x3ef8 + 2 * s] & 0x14
print("levels", levels, "gone", gone, "alive mask %02x" % w[0x3a74], ["stop" if v & 0x10 else "slow" if v & 0x04 else "-" for v in seen], "stopped:", sum(1 for v in seen if v & 0x10))
