"""dark unicorn after doom aegis: screenshots (shake, eye), then zombie on him and the end. usage: HOME ROM OUTDIR"""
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
w = h.core.wram; up = None; shots = 0
for frame in range(0, 9000):
    if frame == 100: h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) // 10)
    if frame % 40 == 0 and frame % 2 == 0: h.press("A", hold = 2, wait = 0)
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff and not w[0x3ee4 + 2 * s] & 0x80:
            h.core.write_u16(0x3c1c + 2 * s, 9999); w[0x3bb8 + 2 * s] = 250
            if h.core.read_u16(0x3bf4 + 2 * s) < 6000: h.core.write_u16(0x3bf4 + 2 * s, 9999)
    h.run(1)
    if frame == 60: h.screenshot(out + "/before.png")
    if up is None and w[0x3eb3] == 1: up = frame; print("aegis up at", frame)
    if up is not None:
        for t in (200, 201, 202, 203, 1500, 1501, 1502, 3000, 3001, 3002):
            if frame == up + t: h.screenshot(out + "/up%04d.png" % t); print(t, "shaking flag", w[0x6285], "eye", hex(h.core.read_u16(0x7d10)))
        if frame > up + 1000 and 'set_at' not in globals() and w[0xb6] == 191 and w[0xb6] != globals().get('pb6'):
            w[0x3dd4 + 8] |= int(os.environ.get("BIT", "0x02"), 16); set_at = frame; print("status set with a party member's blow, at", frame)
        pb6 = w[0xb6]
        if 'set_at' in globals():
            for t in range(100, 1500, 100):
                if frame == set_at + t: h.screenshot(out + "/end%04d.png" % t)
            if frame > set_at + 1500: break
