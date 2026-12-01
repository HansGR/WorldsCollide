"""a final boss casts his own attacks on himself, one a turn, and what each does to him is logged
(what sketching him would do with his stats). usage: HOME ROM FRAMES id=name ...  (cast in that order, again and again)"""
import sys, os, tempfile, struct
from common import IDLE
from uc_common import boot, start
home, rom_path, frames = sys.argv[1:4]
NAMES = [(int(n.split("=")[0]), n.split("=")[1]) for n in sys.argv[4:]]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
p = 0xf8700 + struct.unpack("<H", rom[0xf8400 + 298 * 2:0xf8402 + 298 * 2])[0]
script = []
for attack, _ in NAMES: script += [0xf1, 0x36, attack, 0xfd]
script = script[:-1] + [0xff, 0xff]
rom[p:p + len(script)] = bytes(script)
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle")
h.run(500)
w = h.core.wram
names = dict(NAMES); last = None
print("boss hp", h.core.read_u16(0x3bf4 + 8), "of", h.core.read_u16(0x3c1c + 8), "mp", h.core.read_u16(0x3c08 + 8))
for frame in range(0, int(frames), 2):
    for slot in range(4):
        if w[0x3ed8 + 2 * slot] != 0xff and not (w[0x3ee4 + 2 * slot] & 0x80):
            h.core.write_u16(0x3c1c + 2 * slot, 9999); h.core.write_u16(0x3bf4 + 2 * slot, 9999)
    hp0 = h.core.read_u16(0x3bf4 + 8)
    if hp0 < 30000: h.core.write_u16(0x3bf4 + 8, 60000); hp0 = 60000
    h.run(2)
    b6 = w[0xb6]
    if b6 != last and b6 in names: print(frame, "casts", names[b6])
    last = b6
    hp = h.core.read_u16(0x3bf4 + 8)
    if hp != hp0: print(frame, "  boss", "damage" if hp < hp0 else "HEALED", abs(hp0 - hp), "[b6 %s]" % names.get(b6, hex(b6)))
