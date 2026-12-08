"""dark unicorn: how often the party's blows land, by his statuses. usage: HOME ROM FRAMES
env HPPCT (his hp held), VISIBLE=1 (clear and image taken off him each frame)"""
import sys, os, tempfile, collections
from common import IDLE
from uc_common import boot, start
home, rom_path, frames = sys.argv[1:4]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
if os.environ.get("EVADE"): rom[0xf0000 + 32 * 298 + 3] = int(os.environ["EVADE"])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(500)
w = h.core.wram
acts = collections.Counter(); hits = collections.Counter(); atb = [0] * 4; seen = collections.Counter()
for frame in range(0, int(frames), 2):
    if frame % 40 == 0: h.press("A", hold = 2, wait = 0)
    if os.environ.get('HPPCT'): h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(os.environ['HPPCT']) // 100)
    if os.environ.get('VISIBLE'): w[0x3ee4 + 8] &= 0xef; w[0x3ee5 + 8] &= 0xfb
    for s in range(4):
        if w[0x3ed8 + 2 * s] != 0xff:
            h.core.write_u16(0x3c1c + 2 * s, 9999)
            if not w[0x3ee4 + 2 * s] & 0xc2 and h.core.read_u16(0x3bf4 + 2 * s) < 6000: h.core.write_u16(0x3bf4 + 2 * s, 9999)
            if os.environ.get('CLEAN'): w[0x3ee4 + 2 * s] &= 0xc2; w[0x3ee5 + 2 * s] = 0; w[0x3ef8 + 2 * s] &= 0x08; w[0x3ef9 + 2 * s] = 0
    st = ('clear ' if w[0x3ee4 + 8] & 0x10 else '') + ('image ' if w[0x3ee5 + 8] & 4 else '') or 'neither'
    blind = [s for s in range(4) if w[0x3ee4 + 2 * s] & 1]
    seen[st] += 1
    if st != globals().get('pst'): print(frame, 'his status:', st, '| last shown id', w[0xb6], '| his bytes', bytes(w[0x3ee4+8:0x3ee6+8]).hex(), bytes(w[0x3ef8+8:0x3efa+8]).hex())
    pst = st
    if blind and 'bl' not in globals(): bl = 1; print(frame, 'a character is blind', blind, '| last shown id', w[0xb6])
    boss0 = h.core.read_u16(0x3bf4 + 8); dmg0 = h.core.read_u16(0x33d0 + 8)
    h.run(2)
    dmg = h.core.read_u16(0x33d0 + 8)
    # a blow resolved on him: the damage he is to take is set (0xffff: none)
    boss = h.core.read_u16(0x3bf4 + 8)
    if boss0 - boss > 30: hits[st] += 1; total = globals().get('total', 0) + boss0 - boss
    for s in range(4):
        t = w[0x3219 + 2 * s]
        if t < atb[s] and atb[s] > 0x80: acts[st] += 1
        atb[s] = t
print('damage to him', globals().get('total', 0)); print('frames by his status', dict(seen)); print('party turns taken', dict(acts)); print('blows that set damage on him', dict(hits))
