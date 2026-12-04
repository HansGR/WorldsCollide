"""ultimaro: poison is set on him now and then (as if the party had); logged: his first status byte around u'ghaaaa. usage: HOME ROM HPPCT"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, pct = sys.argv[1:4]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(500)
w = h.core.wram; last = None; lb = None; goner_at = None; wrote = False
for frame in range(0, 9000, 2):
    h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(pct) // 100)
    for s in range(4): h.core.write_u16(0x3c1c + 2 * s, 9999); h.core.write_u16(0x3bf4 + 2 * s, 9999)
    if frame == 100: w[0x3ee4 + 8] |= 0x04; print(frame, "poison written on him")
    h.run(2)
    b6 = w[0xb6]; st = w[0x3ee4 + 8] & 0x04
    if b6 != lb and b6 in (222, 140): print(frame, "b6", {222: "U'ghaaaa", 140: "cherry text"}[b6])
    if st != last: print(frame, "poisoned" if st else "NOT poisoned")
    last, lb = st, b6
