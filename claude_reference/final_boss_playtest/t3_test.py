"""the final battle from its third tier (a playtest seed's second npc's script): the order screen, tier 3, and on to the boss.
usage: HOME ROM FRAMES SHOTDIR   env: KEYS (cycled, one every 20 frames, default A), EVERY (frames between screenshots), KILL=frame (girl and sleep die then)"""
import sys, os
from common import IDLE
from uc_common import boot, start
home, rom_path, frames, shots = sys.argv[1:5]
at = int(os.environ["SCRIPT"], 16) - 0xa0000      # (a call's address is from CA/0000)
h, nav = boot(home, rom_path, {"t3": [0xb2, at & 0xff, (at >> 8) & 0xff, at >> 16] + IDLE})
w = h.core.wram
for _ in range(80):
    if (w[0xe5] | w[0xe6] << 8 | w[0xe7] << 16) == 0xca0000 and w[0xe8] == 0: break
    h.press("A", hold = 2, wait = 20)
print("before: party info", " ".join("%02x" % w[0x1850 + c] for c in range(16)))
start(h, "t3")
w = h.core.wram
E = os.environ.get
KEYS = E("KEYS", "A").split(","); step = 0; every = int(E("EVERY", 200)); last = None; done = {}
for frame in range(0, int(frames), 2):
    if frame % 20 == 0 and KEYS[step % len(KEYS)] != "-": h.press(KEYS[step % len(KEYS)], hold = 2, wait = 0)
    if frame % 20 == 0: step += 1
    if E("KILL") and frame >= int(E("KILL")) and frame < int(E("KILL")) + int(E("KILLFOR", 400)) and w[0x3a75] == 0x0c:
        for e in (12, 14):
            if h.core.read_u16(0x3bf4 + e) > 1: h.core.write_u16(0x3bf4 + e, 1)
    if E("WIPE") and int(E("WIPE")) <= frame < int(E("WIPE")) + 200 and w[0x3a75]:
        for c in range(4): h.core.write_u16(0x3bf4 + 2 * c, 0); w[0x3ee4 + 2 * c] |= 0x80
    if E("PKILL") and frame == int(E("PKILL")):
        for c in (0, 1): h.core.write_u16(0x3bf4 + 2 * c, 0); w[0x3ee4 + 2 * c] |= 0x80
    if E("END") and frame >= int(E("END")) and frame < int(E("END")) + 300: h.core.write_u16(0x3bf4 + 8, 0); w[0x3ee4 + 8] |= 0x80
    if E("INFO") and frame in [int(v) for v in E("INFO").split(",")]: print(frame, "party info", " ".join("%02x" % w[0x1850 + c] for c in range(16)), "| order", " ".join("%02x" % w[0x205 + c] for c in range(12)), "| event pc %06x" % (w[0xe5] | w[0xe6] << 8 | w[0xe7] << 16), "| song %02x" % w[0x1305])
    if E("KEEP") and w[0x11e0] == 0x01 and w[0x11e1] == 0x02:       # (in the third tier)
        for c in range(4):
            if w[0x3ed8 + 2 * c] != 0xff and h.core.read_u16(0x3c1c + 2 * c):
                h.core.write_u16(0x3c1c + 2 * c, 9999); h.core.write_u16(0x3bf4 + 2 * c, 9999); w[0x3ee4 + 2 * c] &= 0x3d; w[0x3ee5 + 2 * c] &= 0xfe
        if w[0x3a75] == 0 and not done.get("pkill") and frame > 600:
            done["pkill"] = 1; print(frame, "the tier's monsters are gone: slots 0 and 1 are killed")
            for c in (0, 1): h.core.write_u16(0x3bf4 + 2 * c, 0); w[0x3ee4 + 2 * c] |= 0x80
    if done.get("pkill"):
        for c in (0, 1):
            if w[0x11e0] == 0x01 and w[0x11e1] == 0x02: h.core.write_u16(0x3bf4 + 2 * c, 0); w[0x3ee4 + 2 * c] |= 0x80
    h.run(2)
    if frame in (100, 300): print(frame, "party info", " ".join("%02x" % w[0x1850 + c] for c in range(16)), "bits", " ".join("%02x" % w[0x1e80 + (0x1f0 >> 3) + i] for i in range(2)))
    if frame % every == 0: h.screenshot("%s/t%05d.png" % (shots, frame))
    cur = (h.core.read_u16(0x11e0), tuple(w[0x3ed8 + 2 * c] for c in range(4)), tuple(h.core.read_u16(0x3bf4 + 8 + 2 * n) for n in range(4)), w[0x3a75])
    if cur != last: print(frame, "formation %03x" % cur[0], "characters", cur[1], "monster hp", cur[2], "monsters in the battle %02x" % cur[3])
    last = cur
