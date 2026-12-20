"""star eater's answers to spells: the party really casts (every magic entry of its battle menus is SPELL, default ultima),
or fights (KEYS=A). usage: HOME ROM FRAMES    env: SPELL=id, KEYS=..., HELPERHP=n (living spirits kept at this hp), CASTUNTIL=frame (then KEYS2)"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, frames = sys.argv[1:4]
sys.path.insert(0, os.environ.get('WC', '.'))
from data.spell_names import id_name
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
if os.environ.get("WEAPON"):       # every character's right hand (a weapon's spell is cast 1 hit in 4)
    for c in range(16): h.core.wram[0x1600 + 37 * c + 0x1f] = int(os.environ["WEAPON"])
start(h, "battle"); h.run(300)
print("commands:", [[h.core.wram[0x202e + c * 12 + 3 * i] for i in range(4)] for c in range(4)])
w = h.core.wram
E = os.environ.get
from data.spell_names import name_id
MODE = E("SPELL", "Ultima")       # (WEAK / ABSORBED: a spell of the element he is weak to / absorbs now)
SPELL = name_id["Fire" if MODE in ("WEAK", "ABSORBED") else MODE]; target = rom[0x46ac0 + 14 * SPELL]
BY_ELEMENT = {0x01: "Fire", 0x02: "Ice", 0x04: "Bolt", 0x08: "Bio", 0x10: "Aero", 0x20: "Pearl", 0x40: "Quake", 0x80: "Flood"}
KEYS = E("KEYS", "DOWN,DOWN,A,A,A,A").split(","); KEYS2 = E("KEYS2", "A").split(","); until = int(E("CASTUNTIL", 10 ** 9))
last = None; step = 0; prev = {}; hits_hp = None; in_wallchange = False
for frame in range(0, int(frames), 2):
    keys = KEYS if frame < until else KEYS2
    if MODE in ("WEAK", "ABSORBED"):
        now = w[(0x3be0 if MODE == "WEAK" else 0x3bcc) + 8]
        if now in BY_ELEMENT: SPELL = name_id[BY_ELEMENT[now]]; target = rom[0x46ac0 + 14 * SPELL]
    if frame % 12 == 0: h.press(keys[step % len(keys)], hold = 2, wait = 0); step += 1
    for c in range(4):
        base = 0x208e + c * 0x13c
        w[0x202e + c * 12 + 6], w[0x202e + c * 12 + 7], w[0x202e + c * 12 + 8] = 2, 0, 0
        if E("MAGICFIRST"): w[0x202e + c * 12], w[0x202e + c * 12 + 1], w[0x202e + c * 12 + 2] = 2, 0, 0     # (magic in the place of fight: A alone casts)
        for i in range(1, 55): w[base + 4 * i], w[base + 4 * i + 1], w[base + 4 * i + 2], w[base + 4 * i + 3] = SPELL, 0, target, 0
        if w[0x3ed8 + 2 * c] != 0xff and not w[0x3ee4 + 2 * c] & 0x80:
            h.core.write_u16(0x3c1c + 2 * c, 9999)
            if not E("KEEPMP"): h.core.write_u16(0x3c08 + 2 * c, 900)
            if E("CLEAN"): w[0x3ee4 + 2 * c] = 0; w[0x3ee5 + 2 * c] = 0
            if E("SAFE"): w[0x3aa1 + 2 * c] |= 0x04          # protected from instant death
            if h.core.read_u16(0x3bf4 + 2 * c) < 6000: h.core.write_u16(0x3bf4 + 2 * c, 9999)
    if E("FAKEONCE") and frame == int(E("FAKEONCE")): w[0x3d48 + 8], w[0x3d49 + 8], w[0x3290 + 8], w[0x3291 + 8] = 2, SPELL, 0, 0; print(frame, "set: he was last hit with", id_name[SPELL], "by the first character")
    if E("KILLHELPERS") and frame == int(E("KILLHELPERS")):
        for n in range(1, 5): w[0x3ee4 + 8 + 2 * n] |= 0x80; h.core.write_u16(0x3bf4 + 8 + 2 * n, 0)
    if E("REFLECT"): w[0x3ef8 + 8] |= 0x80
    if E("WEAK"): w[0x3be0 + 8] = int(E("WEAK"), 16)       # the elements he is weak to
    if E("HPFROM") and frame >= int(E("HPFROM").split(":")[0]): h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(E("HPFROM").split(":")[1]) // 100)
    if E("MP") and frame == 300:
        for c in range(4): h.core.write_u16(0x3c30 + 2 * c, 999); h.core.write_u16(0x3c08 + 2 * c, int(E("MP")))
    if E("HPSET") and frame == int(E("HPSET").split(":")[0]): h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(E("HPSET").split(":")[1]) // 100)
    if E("HOLDHP"): h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(E("HOLDHP")) // 100)
    if E("NOREFLECT"): w[0x3ef8 + 8] &= 0x7f
    if E("LEVELS"):
        for c, v in enumerate(E("LEVELS").split(",")): w[0x3b18 + 2 * c] = int(v)
    if E("DEAD") and frame >= 400:          # these slots are dead from then on
        for c in E("DEAD").split(","): w[0x3ee4 + 2 * int(c)] |= 0x80; h.core.write_u16(0x3bf4 + 2 * int(c), 0)
    if E("HELPERHP"):
        for n in range(1, 5):
            e = 8 + 2 * n
            if w[0x3a75] & (1 << n) and not w[0x3ee4 + e] & 0x80 and h.core.read_u16(0x3bf4 + e) > 0: h.core.write_u16(0x3bf4 + e, int(E("HELPERHP")))
    h.run(2)
    if E("DEBUG") and frame in [int(v) for v in E("DEBUG").split(",")]: print(frame, "status", [(hex(w[0x3ee4 + 2 * c]), hex(w[0x3ee5 + 2 * c]), hex(w[0x3ef8 + 2 * c]), hex(w[0x3ef9 + 2 * c])) for c in range(4)], "list", bytes(w[0x208e:0x208e + 16]).hex(), "commands", bytes(w[0x202e:0x202e + 12]).hex(), "mp", [h.core.read_u16(0x3c08 + 2 * c) for c in range(4)])
    if E("SHOT") and frame in [int(v) for v in E("SHOT").split(",")]: h.screenshot("%s/c%05d.png" % (E("SHOTDIR"), frame))
    cur = {"shown": (w[0xb5], w[0xb6]), "he was hit with": (w[0x3d48 + 8], w[0x3d49 + 8], w[0x3290 + 8], w[0x3291 + 8]),
           "his hp": h.core.read_u16(0x3bf4 + 8), "his reflect": w[0x3ef8 + 8] >> 7, "his status 3": "%02x" % w[0x3ef8 + 8], "party mp": tuple(h.core.read_u16(0x3c08 + 2 * c) for c in range(4)), "his elements (weak, half, absorbed, nullified)": "%02x %02x %02x %02x" % (w[0x3be0 + 8], w[0x3be1 + 8], w[0x3bcc + 8], w[0x3bcd + 8]), "his float": w[0x3ef9 + 8] >> 7, "spirits": tuple(h.core.read_u16(0x3bf4 + 8 + 2 * n) if w[0x3a75] & (1 << n) else None for n in range(1, 5)),
           "spirits were hit by": w[0x3eb0 + 4], "turn variable": w[0x3eb0 + 2], "party stop/slow": " ".join(("stop" if w[0x3ef8 + 2 * c] & 0x10 else "slow" if w[0x3ef8 + 2 * c] & 0x04 else "-") for c in range(4)), "flags": w[0x3eb0], "vars 4-6": (w[0x3eb4], w[0x3eb5], w[0x3eb6]), "party hp": tuple(h.core.read_u16(0x3bf4 + 2 * c) for c in range(4))}
    for key, value in cur.items():
        if value != prev.get(key):
            text = value
            if key == "shown": text = "command %02x attack %s, targets %02x%02x, by %04x" % (value[0], id_name.get(value[1], value[1]), w[0xb9], w[0xb8], h.core.read_u16(0x3a7c))
            if key == "he was hit with": text = "command %02x spell %s by %02x (spell's attacker %02x)" % (value[0], id_name.get(value[1], value[1]), value[2], value[3])
            print(frame, key + ":", text)
    if E("HITS"):
        hp_now = h.core.read_u16(0x3bf4 + 8)
        if hits_hp is not None and hp_now != hits_hp: print(frame, "HIT his hp %+d | command %02x elements %02x | he is weak to %02x, absorbs %02x" % (hp_now - hits_hp, w[0x3d48 + 8], w[0x3d5d + 8], w[0x3be0 + 8], w[0x3bcc + 8]))
        hits_hp = hp_now
        if w[0xb6] == name_id["WallChange"] and not in_wallchange: print(frame, "WALLCHANGE")
        in_wallchange = w[0xb6] == name_id["WallChange"]
    prev = cur
    if w[0x3ee4 + 8] == 0xff and w[0x3ee5 + 8] == 0xff: print(frame, "the battle is over"); break
