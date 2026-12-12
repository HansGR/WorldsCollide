"""the real final battle from its first tier, each tier's monsters brought to 1 hp: what the game sends to the sound program, and when.
usage: HOME ROM FRAMES SHOTDIR"""
import sys, os
from common import IDLE
from uc_common import boot, start
home, rom_path, frames, shots = sys.argv[1:5]
script = os.environ.get("SCRIPT")
if script:
    at = int(script, 16) - 0xa0000
    h, nav = boot(home, rom_path, {"t": [0xb2, at & 0xff, (at >> 8) & 0xff, at >> 16] + IDLE})
else:
    h, nav = boot(home, rom_path, {"t": [0xf0, 0x00, 0x9d, 0x4d, 0x65, 0x73] + IDLE})
w = h.core.wram
for _ in range(80):
    if (w[0xe5] | w[0xe6] << 8 | w[0xe7] << 16) == 0xca0000 and w[0xe8] == 0: break
    h.press("A", hold = 2, wait = 20)
start(h, "t")
w = h.core.wram
last = None; every = int(os.environ.get("EVERY", 100000)); lo = int(os.environ.get("FROM", 0))
for frame in range(0, int(frames), 2):
    if frame % 20 == 0: h.press("START" if frame < 400 else "A", hold = 2, wait = 0)
    form = h.core.read_u16(0x11e0)
    if form in (0x1d7, 0x200, 0x201) and frame > 500:
        for n in range(6):
            e = 8 + 2 * n
            if w[0x3a75] & (1 << n) and h.core.read_u16(0x3bf4 + e) > 1: h.core.write_u16(0x3bf4 + e, 1)
        for c in range(4):
            if w[0x3ed8 + 2 * c] != 0xff and h.core.read_u16(0x3c1c + 2 * c):
                h.core.write_u16(0x3c1c + 2 * c, 9999); h.core.write_u16(0x3bf4 + 2 * c, 9999); w[0x3ee4 + 2 * c] &= 0x3d; w[0x3ee5 + 2 * c] &= 0xfe
    h.run(2)
    if frame >= lo and frame % every == 0: h.screenshot("%s/m%05d.png" % (shots, frame))
    cur = (form, w[0x1300], w[0x1301], w[0x1302], w[0x1303], w[0x1304], w[0x1305], w[0x3a75], w[0x6282], w[0xe9e6])
    if cur != last: print(frame, "formation %03x | sound %02x %02x %02x %02x | song now %02x %02x | monsters %02x | $6282 %02x $e9e6 %02x" % cur)
    last = cur
