"""atmorpheus's charged empower: the party attacks only while he charges up, and then only after. logged: his
attacks, and the party's hits on him. usage: HOME ROM"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path = sys.argv[1:3]
NAMES = {170: "Ravage", 209: "Despoil", 222: "Empower", 21: "Quake", 23: "Merton", 101: "text", 12: "GLOW", 11: "RELEASE", 187: "Battle", 119: "Battle/special"}
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(300)
w = h.core.wram; last = None; phase = "before"; hits = {"charging": 0, "after": 0}; answers = {"charging": [], "after": []}; t = 0
for frame in range(0, 9000):
    if frame == 100: h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * 45 // 100)
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff and not w[0x3ee4 + 2 * s] & 0x80: h.core.write_u16(0x3c1c + 2 * s, 9999); h.core.write_u16(0x3bf4 + 2 * s, 9999)
    charging = w[0x3eb0] & 1
    if phase == "before" and charging: phase = "charging"; print(frame, "he is charging (the bit is set)")
    if phase == "charging" and not charging: phase = "after"; t = frame; print(frame, "no longer charging")
    if phase in hits and frame % 40 == 0: w[0x4218] = 0     # (press below)
    boss0 = h.core.read_u16(0x3bf4 + 8)
    if phase in hits and frame % 40 < 2: h.core.set_buttons(["A"]) if hasattr(h.core, "set_buttons") else None
    h.run(1)
    if phase in hits and frame % 40 == 0: h.press("A", hold = 2, wait = 0)
    b6 = w[0xb6]; boss = h.core.read_u16(0x3bf4 + 8)
    if b6 != last and b6 in NAMES:
        print(frame, phase, "he:", NAMES[b6])
        if phase in answers and b6 in (170, 209, 21, 187, 119): answers[phase].append(NAMES[b6])
    if boss < boss0 and b6 == 191 and phase in hits: hits[phase] += 1
    last = b6
    if phase == "after" and frame > t + 1500: break
print("party hits on him while charging:", hits["charging"], "his answers:", answers["charging"])
print("party hits on him after:", hits["after"], "his answers:", answers["after"])
