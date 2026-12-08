"""atmorpheus: what his attacks do to him and to the party. usage: HOME ROM FRAMES [id=name ...]
env FLOAT=slots (float kept on them), ATTACK=1 (the party attacks: his counters), HPPCT (his hp, set once),
DROP=pct (his hp set to this when he first glows; DROPS=n: at the first n glows)"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, frames = sys.argv[1:4]; NAMES = {int(n.split("=")[0]): n.split("=")[1] for n in sys.argv[4:]}
fl = [int(v) for v in os.environ.get("FLOAT", "").split(",") if v]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(300)
w = h.core.wram
for frame in range(0, int(frames), 2):
    if os.environ.get("ATTACK") and frame % 40 == 0: h.press("A", hold = 2, wait = 0)
    if frame == 100 and os.environ.get("HPPCT"): h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(os.environ["HPPCT"]) // 100)
    if os.environ.get('HOLD') and frame >= 1500 and h.core.read_u16(0x3bf4 + 8) > int(os.environ['HOLD']): h.core.write_u16(0x3bf4 + 8, int(os.environ['HOLD'])); w[0x3ef8 + 8] &= 0xfd
    if os.environ.get('DROP') and w[0xb6] == 12 and globals().get('glows', 0) < int(os.environ.get('DROPS', 1)) and globals().get('lastb') != 12:
        glows = globals().get('glows', 0) + 1; h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(os.environ['DROP']) // 100); print(frame, 'hp dropped to', os.environ['DROP'], '% at the glow')
    if w[0xb6] != globals().get('lastb') and w[0xb6] in NAMES: print(frame, 'attack', NAMES[w[0xb6]])
    lastb = w[0xb6]
    hp0 = {}
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff and not w[0x3ee4 + 2 * s] & 0x80:
            h.core.write_u16(0x3c1c + 2 * s, 9999); w[0x3bb9 + 2 * s] = 100
            if h.core.read_u16(0x3bf4 + 2 * s) < 6000: h.core.write_u16(0x3bf4 + 2 * s, 9999)
            if s in fl: w[0x3ef9 + 2 * s] |= 0x80
            hp0[s] = h.core.read_u16(0x3bf4 + 2 * s)
    boss0 = h.core.read_u16(0x3bf4 + 8)
    h.run(2)
    b6 = NAMES.get(w[0xb6], w[0xb6]); boss = h.core.read_u16(0x3bf4 + 8)
    out = ["slot %d %+d" % (s, h.core.read_u16(0x3bf4 + 2 * s) - v) for s, v in hp0.items() if h.core.read_u16(0x3bf4 + 2 * s) != v]
    if boss != boss0: out.append("HIM %+d (%d)" % (boss - boss0, boss))
    if w[0x3ee4 + 8] == 0xff and 'over' not in globals(): over = 1; print(frame, 'the battle is over')
    if out: print(frame, "[%s]" % b6, ", ".join(out))
