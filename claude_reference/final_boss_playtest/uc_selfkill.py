"""atmorpheus dies of his own attack (the party does nothing): frames after. usage: HOME ROM OUTDIR MODE
MODE quake: his hp is 1240 before his opening quake.  MODE recoil: from frame 1500 his hp is held at 1500 or less,
until ravage or despoil takes it (his own quake and merton are undone, so that it is the recoil that kills)"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, out, mode = sys.argv[1:5]
NAMES = {170: "Ravage", 209: "Despoil", 21: "Quake", 23: "Merton", 222: "Empower"}
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(300)
w = h.core.wram; dead_at = None; prev = None
for frame in range(0, 16000):
    hp = h.core.read_u16(0x3bf4 + 8)
    if dead_at is None:
        if mode == "quake" and frame == 100: h.core.write_u16(0x3bf4 + 8, 1240)
        if mode == "recoil" and frame >= 1500:
            b6 = w[0xb6]
            if b6 in (21, 23) and hp < 1500 and prev is not None and hp < prev: h.core.write_u16(0x3bf4 + 8, 1500)      # not by quake or merton
            elif hp > 1500: h.core.write_u16(0x3bf4 + 8, 1500); w[0x3ef8 + 8] &= 0xfd
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff and not w[0x3ee4 + 2 * s] & 0x80: h.core.write_u16(0x3c1c + 2 * s, 9999); h.core.write_u16(0x3bf4 + 2 * s, 9999)
    if os.environ.get("ATTACK") and frame % 40 == 0 and dead_at is None: h.press("A", hold = 2, wait = 0)
    if mode == "ravage" and dead_at is None and frame >= 600 and h.core.read_u16(0x3bf4 + 8) != 0: h.core.write_u16(0x3bf4 + 8, 1500); w[0x3bcc + 8] |= 0x40     # (mode ravage: 1500 hp, and his quake heals him, so that a counter with ravage is what kills)
    prev = h.core.read_u16(0x3bf4 + 8)
    h.run(1)
    if dead_at is None and frame > 200 and h.core.read_u16(0x3bf4 + 8) == 0:
        dead_at = frame; print("his hp is 0 at frame", frame, "during", NAMES.get(w[0xb6], w[0xb6]))
    if dead_at is not None:
        t = frame - dead_at
        if t % 150 == 0: h.screenshot(out + "/t%04d.png" % t)
        if w[0x3ee4 + 8] == 0xff: print("the battle is over", t, "frames later"); break
        if t > 4500: break
