"""the party casts magic at the final boss: is he hit by the Magic command, and what does he answer.
usage: HOME ROM FRAMES SHOTS id=name ...   (a seed whose party knows spells: a playtest seed)"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, frames, shots = sys.argv[1:5]
NAMES = {int(n.split("=")[0]): n.split("=")[1] for n in sys.argv[5:]}
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
w = h.core.wram
for _ in range(60):
    if (w[0xe5] | w[0xe6] << 8 | w[0xe7] << 16) == 0xca0000 and w[0xe8] == 0: break
    h.press("A", hold = 2, wait = 20)
print("event pc %06x stack %d" % (w[0xe5] | w[0xe6] << 8 | w[0xe7] << 16, w[0xe8]))
start(h, "battle")
h.run(500)
w = h.core.wram
KEYS = os.environ.get("KEYS", "DOWN,DOWN,A,A,LEFT,A").split(",")
last = None; step = 0
for frame in range(0, int(frames), 2):
    if frame % 12 == 0:
        h.press(KEYS[step % len(KEYS)], hold = 2, wait = 0); step += 1
    for slot in range(4):
        if w[0x3ed8 + 2 * slot] != 0xff and not (w[0x3ee4 + 2 * slot] & 0x80):
            if h.core.read_u16(0x3bf4 + 2 * slot) < 2000: h.core.write_u16(0x3bf4 + 2 * slot, h.core.read_u16(0x3c1c + 2 * slot))
            h.core.write_u16(0x3c08 + 2 * slot, 500)
    hp0 = h.core.read_u16(0x3bf4 + 8)
    h.run(2)
    lo, hi, ev = (int(v) for v in os.environ.get("SHOTS", "0,999999,300").split(","))
    if shots != "-" and lo <= frame <= hi and frame % ev == 0: h.screenshot(f"{shots}/m_{frame:05d}.png")
    state = (w[0xb5], w[0xb6], w[0x3d48 + 8], w[0x3290 + 8], w[0x3eb0])
    hp = h.core.read_u16(0x3bf4 + 8)
    if state != last or hp != hp0:
        print(frame, "command %02x attack %02x %-10s | he was hit with command %02x by %02x | var0 %02x | his hp %d%s" % (state[0], state[1], NAMES.get(state[1], ""), state[2], state[3], state[4], hp, " (%+d)" % (hp - hp0) if hp != hp0 else ""))
    last = state
