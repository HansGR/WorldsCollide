"""negarapa: where each one's condemned count starts, and when each runs out. usage: HOME ROM FRAMES"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, frames = sys.argv[1:4]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle")
h.run(300)
w = h.core.wram; last = [0] * 4
print("stamina", [w[0x3b40 + 2 * s] for s in range(4)])
for frame in range(0, int(frames), 2):
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff and not (w[0x3ee4 + 2 * s] & 0x80): h.core.write_u16(0x3c1c + 2 * s, 9999); h.core.write_u16(0x3bf4 + 2 * s, 9999)
    h.run(2)
    now = [w[0x3b05 + 2 * s] for s in range(4)]
    for s in range(4):
        if now[s] > last[s]: print(frame, "slot", s, "condemned: the count starts at", now[s] - 1)
        if last[s] and not now[s]: print(frame, "slot", s, "count over", "(dead)" if w[0x3ee4 + 2 * s] & 0x80 else "")
    last = now
