"""dark unicorn: deathaegis raised, healed out of it, and raised again. usage: HOME ROM"""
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
w = h.core.wram; last = None; stage = 0; t = None; mx = None
for frame in range(0, 14000, 2):
    if frame % 40 == 0: h.press("A", hold = 2, wait = 0)
    mx = h.core.read_u16(0x3c1c + 8)
    if frame == 100: h.core.write_u16(0x3bf4 + 8, mx // 10)
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff and not w[0x3ee4 + 2 * s] & 0x80:
            h.core.write_u16(0x3c1c + 2 * s, 9999); w[0x3bb8 + 2 * s] = 250
            if h.core.read_u16(0x3bf4 + 2 * s) < 6000: h.core.write_u16(0x3bf4 + 2 * s, 9999)
    boss0 = h.core.read_u16(0x3bf4 + 8)
    h.run(2)
    boss = h.core.read_u16(0x3bf4 + 8)
    st = (w[0x3eb3], w[0x6285], hex(h.core.read_u16(0x7d10)), "", "%02x %02x" % (w[0x331c + 8], w[0x331d + 8]), w[0x3aa1 + 8] & 4, w[0x3c80 + 8] & 0x80)
    if st != last: print(frame, "aegis %d shaking %d eye %s %s vulnerable %s death protection %d no control %d" % st, "| his hp", boss)
    last = st
    if boss < boss0 and stage in (2,): print(frame, "his hp %d -> %d [b6 %d]" % (boss0, boss, w[0xb6]))
    if stage == 0 and w[0x3eb3] == 1: stage = 1; t = frame
    if stage == 1 and frame == t + 1200: h.core.write_u16(0x3bf4 + 8, mx * 30 // 100); print(frame, "HEALED to 30%"); stage = 2; t = frame
    if stage == 2 and frame == t + 2500: h.core.write_u16(0x3bf4 + 8, mx // 10); print(frame, "his hp set to 10% again"); stage = 3; t = frame
    if stage == 3 and frame == t + 2500: break
