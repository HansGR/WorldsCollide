"""ultimaro's ice age: who is frozen after each, with these slots dead before it. usage: HOME ROM [dead slots, e.g. 1,2]
env KILLBY=slot: that slot has 1 hp, so ice age itself kills it"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path = sys.argv[1:3]; gone = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
killby = [int(v) for v in os.environ.get("KILLBY", "").split(",") if v]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
h.run(int(os.environ.get("WAIT", 0)))
start(h, "battle"); h.run(300)
w = h.core.wram; lb = None; since = None; n = 0; tally = {}
for frame in range(0, 14000, 2):
    for s in range(4):
        if w[0x3ed8 + 2 * s] == 0xff: continue
        if s in gone: h.core.write_u16(0x3bf4 + 2 * s, 0); w[0x3ee4 + 2 * s] |= 0x80; continue
        h.core.write_u16(0x3c1c + 2 * s, 9999)
        if s in killby:
            if since is None: h.core.write_u16(0x3bf4 + 2 * s, 1)
        elif h.core.read_u16(0x3bf4 + 2 * s) < 5000: h.core.write_u16(0x3bf4 + 2 * s, 9999)
        if since is None: w[0x3ef9 + 2 * s] &= 0xfd     # thawed before the next one
    h.run(2)
    b6 = w[0xb6]
    if b6 == 170 and lb != 170: since = 0
    lb = b6
    if since is not None:
        since += 1
        if since == int(os.environ.get('AFTER', 260)):
            r = tuple("dead" if w[0x3ee4 + 2 * s] & 0x80 else "FROZEN" if w[0x3ef9 + 2 * s] & 2 else "-" for s in range(4))
            print(frame, r); tally[r] = tally.get(r, 0) + 1; since = None; n += 1
            if n >= int(os.environ.get('N', 1)): break
