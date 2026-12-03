"""the final boss's fight, logged: what he does and what it does to the party.
usage: HOME ROM FRAMES DEF MDEF id=name...
env: WANT=icbn (per slot: image, clear, both, neither; set again each frame), HPPCT (his hp, forced),
PROT (slots 0 and 1 protected from instant death), MPSET (the party's mp)"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, frames, df, mdf = sys.argv[1:6]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle")
h.run(500)
w = h.core.wram
if os.environ.get('EXPSET'):
    for c in range(16):
        w[0x1611 + 37 * c:0x1611 + 37 * c + 3] = int(os.environ['EXPSET']).to_bytes(3, 'little')
KIND = {"i": (0, 4), "c": (0x10, 0), "b": (0x10, 4), "n": (0, 0)}
LAYOUT = os.environ.get("WANT", "nnnn")
WANT = {s: KIND[LAYOUT[s]] for s in range(4)}
NAMES = {int(n.split("=")[0]): n.split("=")[1] for n in sys.argv[6:]}
last = None; dead = set()
for frame in range(0, int(frames), 2):
    if frame % 40 == 0 and not os.environ.get('NOATTACK'): h.press("A", hold = 2, wait = 0)
    hp0 = {}; mp0 = {}
    if os.environ.get('HPPCT'): h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(os.environ['HPPCT']) // 100)
    for slot in range(4):
        if w[0x3ed8 + 2 * slot] != 0xff and not (w[0x3ee4 + 2 * slot] & 0x80):
            h.core.write_u16(0x3c1c + 2 * slot, 9999); w[0x3bb8 + 2 * slot] = int(df); w[0x3bb9 + 2 * slot] = int(mdf)
            if h.core.read_u16(0x3bf4 + 2 * slot) < 5000: h.core.write_u16(0x3bf4 + 2 * slot, 9999)
            if os.environ.get('PROT') and slot in (0, 1): w[0x3aa1 + 2 * slot] |= 4
            c, i = WANT[slot]
            w[0x3ee4 + 2 * slot] = (w[0x3ee4 + 2 * slot] & 0xee) | c      # no blind
            w[0x3ee5 + 2 * slot] = (w[0x3ee5 + 2 * slot] & 0xb3) | i      # no mute, sap
            if os.environ.get('MPSET'):
                h.core.write_u16(0x3c30 + 2 * slot, 999)
                if frame < 200 or h.core.read_u16(0x3c08 + 2 * slot) < 50: h.core.write_u16(0x3c08 + 2 * slot, int(os.environ['MPSET']) + 100 * slot)
            mp0[slot] = h.core.read_u16(0x3c08 + 2 * slot)
            hp0[slot] = h.core.read_u16(0x3bf4 + 2 * slot)
    boss0 = h.core.read_u16(0x3bf4 + 8)
    if os.environ.get('FAKECMD'): w[0x3d48 + 8] = int(os.environ['FAKECMD'])     # the command he was last hit with
    h.run(2)
    b6 = w[0xb6]
    if os.environ.get('SHOTAT'):
        ids = [int(v) for v in os.environ['SHOTAT'].split(',')]
        if b6 in ids and b6 != last: shot_until = frame + int(os.environ.get('SHOTLEN', 90)); shot_name = b6
        if frame < globals().get('shot_until', -1):
            if frame % int(os.environ.get('SHOTEVERY', 6)) == 0: h.screenshot('%s/a%03d_%05d.png' % (os.environ['SHOTDIR'], shot_name, frame))
            snd = (w[0x1300], w[0x1301], w[0x1302])
            if snd != globals().get('psnd'): print(frame, '  sound request %02x %02x %02x' % snd)
            psnd = snd
    if b6 != last and b6 in NAMES: print(frame, "attack", NAMES[b6])
    last = b6
    boss = h.core.read_u16(0x3bf4 + 8)
    bst = bytes(w[0x3ef8 + 8:0x3ef8 + 10]).hex() + ' ' + bytes(w[0x3ee4 + 8:0x3ee4 + 10]).hex()
    if bst != globals().get('pbst'): print(frame, ' boss status', bst)
    pbst = bst
    if boss > boss0 and not os.environ.get('HPPCT'): print(frame, " boss healed", boss - boss0, "[b6 %s]" % NAMES.get(b6, hex(b6)))
    for slot in range(4):
        a, b = w[0x3ee4 + 2 * slot], w[0x3ee5 + 2 * slot]
        if a & 0x80 and slot in hp0 and slot not in dead: print(frame, ' slot', slot, 'DEAD [b6 %s]' % NAMES.get(b6, hex(b6))); dead.add(slot)
        if a & 0x80 or slot not in hp0: continue
        c, i = WANT[slot]
        hp = h.core.read_u16(0x3bf4 + 2 * slot)
        notes = []
        if hp < hp0[slot]: notes.append("damage %d" % (hp0[slot] - hp))
        mpn = h.core.read_u16(0x3c08 + 2 * slot)
        if mpn < mp0[slot]: notes.append("mp %d -> %d" % (mp0[slot], mpn))
        if a & 1: notes.append("blind")
        if b & 8: notes.append("mute")
        if b & 0x40: notes.append("sap")
        if c and not a & 0x10: notes.append("CLEAR LOST")
        if i and not b & 4: notes.append("IMAGE LOST")
        if notes: print(frame, " slot", slot, ", ".join(notes), "[b6 %s]" % NAMES.get(b6, hex(b6)))
