"""the final boss uses his special on the party, shown with a given blow graphic (the byte an enemy's
special is shown with): screenshots and sound requests. usage: HOME ROM GRAPHIC SHOTS"""
import sys, os, tempfile, struct
from common import IDLE
from uc_common import boot, start
home, rom_path, graphic, shots = sys.argv[1:5]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
p = 0xf8700 + struct.unpack("<H", rom[0xf8400 + 298 * 2:0xf8402 + 298 * 2])[0]
script = [0xf1, 0x44, 0xef, 0xfd, 0xf1, 0x44, 0xef, 0xff, 0xff]
rom[p:p + len(script)] = bytes(script)
rom[0xf37c0 + 298] = int(graphic, 16)
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle")
h.run(300)
w = h.core.wram; psnd = None; hp0 = None; taken = 0
for frame in range(0, 1500, 2):
    hp = [h.core.read_u16(0x3bf4 + 2 * s) for s in range(4)]
    if hp0 and any(a > b for a, b in zip(hp0, hp)) and taken < 2: print(frame, "damage", [a - b for a, b in zip(hp0, hp)], "special graphic in memory %02x" % w[0x3c81 + 8]); taken += 1
    hp0 = hp
    for slot in range(4):
        if w[0x3ed8 + 2 * slot] != 0xff:
            h.core.write_u16(0x3c1c + 2 * slot, 9999)
            if h.core.read_u16(0x3bf4 + 2 * slot) < 9000: h.core.write_u16(0x3bf4 + 2 * slot, 9999)
    snd = (w[0x1300], w[0x1301], w[0x1302])
    if snd != psnd: print(frame, "sound request %02x %02x %02x" % snd, "b5 %02x b6 %02x b7 %02x" % (w[0xb5], w[0xb6], w[0xb7]))
    psnd = snd
    st = (w[0xb5], w[0xb6], w[0xb7])
    if st != globals().get('pst'): print(frame, 'b5 %02x b6 %02x b7 %02x' % st, 'hp', hp)
    pst = st
    h.run(2)
    if frame % 4 == 0 and taken == 1: h.screenshot(f"{shots}/s{graphic}_{frame:05d}.png")
