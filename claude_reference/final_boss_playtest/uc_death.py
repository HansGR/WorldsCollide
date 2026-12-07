"""an ordinary kill (his hp is 1, a party member's blow): frames after. usage: HOME ROM OUTDIR"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, out = sys.argv[1:4]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(500)
w = h.core.wram; dead_at = None
for frame in range(0, 6000):
    if frame % 40 == 0: h.press("A", hold = 2, wait = 0)
    if dead_at is None and frame > 1200: h.core.write_u16(0x3bf4 + 8, 1); w[0x3ee4 + 8] &= 0xef      # 1 hp, and not clear
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff and not w[0x3ee4 + 2 * s] & 0x80: h.core.write_u16(0x3c1c + 2 * s, 9999); h.core.write_u16(0x3bf4 + 2 * s, 9999); w[0x3bb8 + 2 * s] = 250
    h.run(1)
    if dead_at is None and frame > 1200 and h.core.read_u16(0x3bf4 + 8) == 0: dead_at = frame; print("dead at", frame)
    if dead_at is not None:
        if (frame - dead_at) % 20 == 0 and frame - dead_at >= 60: h.screenshot(out + "/hp%04d.png" % (frame - dead_at))
        if frame > dead_at + 400: break
