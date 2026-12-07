"""dark unicorn's doom aegis. usage: HOME ROM MODE
MODE aegis: his hp is set to 10% once; the party attacks; logged: his hp, and what the party takes. then death is
put among his statuses to set (as a spell that kills would), and what follows.  MODE early: death is put to set in
his first stage (he is protected: nothing should happen)"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, mode = sys.argv[1:4]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(500)
w = h.core.wram; last = None; up_at = None; killed = False
for frame in range(0, 9000, 2):
    if frame % 40 == 0: h.press("A", hold = 2, wait = 0)
    if mode == "aegis" and frame == 100: h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) // 10)
    hp0 = [h.core.read_u16(0x3bf4 + 2 * s) for s in range(4)]
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff and not w[0x3ee4 + 2 * s] & 0x80:
            h.core.write_u16(0x3c1c + 2 * s, 9999); w[0x3bb8 + 2 * s] = 250       # defense: his blows do little
            if h.core.read_u16(0x3bf4 + 2 * s) < 6000: h.core.write_u16(0x3bf4 + 2 * s, 9999)
            hp0[s] = h.core.read_u16(0x3bf4 + 2 * s)
            w[0x1f64] = 0
    boss0 = h.core.read_u16(0x3bf4 + 8)
    h.run(2)
    boss = h.core.read_u16(0x3bf4 + 8); st = bytes(w[0x3ee4 + 8:0x3ee6 + 8]).hex()
    if w[0x3eb3] == 1 and up_at is None: up_at = frame; print(frame, "DOOM AEGIS UP, his hp", boss, "immunity bytes %02x %02x, death protection %d, no control %d" % (w[0x331c + 8], w[0x331d + 8], w[0x3aa1 + 8] & 4, w[0x3c80 + 8] & 0x80))
    if boss != boss0: print(frame, "his hp %d -> %d" % (boss0, boss), "[b6 %d]" % w[0xb6])
    if st != last: print(frame, "his statuses", st)
    last = st
    for s in range(4):
        hp = h.core.read_u16(0x3bf4 + 2 * s)
        if 0 < hp0[s] - hp < 400: print(frame, " slot", s, "takes", hp0[s] - hp, "[b6 %d]" % w[0xb6])
    if not killed and ((mode == "aegis" and up_at is not None and frame > up_at + 2500) or (mode == "early" and frame == 1500)):
        w[0x3dd4 + 8] |= int(os.environ.get("BIT", "0x80"), 16); killed = True; print(frame, "status bit", os.environ.get("BIT", "0x80"), "put among his statuses to set")
    if st == "ffff": print(frame, "the battle is over"); break
