"""kijin (and any final boss): a log of what is shown and what changes. usage: HOME ROM FRAMES
env: KEYS (default A), MAGICFIRST=1 with SPELL=name (magic in fight's place), HP=n (the party's hp and most hp, set at frame 300),
TOPUP=1 (the party's hp kept full), BACK=slots (in the back row from frame 300), KILL=frame:slot,..., SAFE=1 (death protected),
HISHP=frame:pct, SHOT=frames, SHOTDIR, FLOAT=slots"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, frames = sys.argv[1:4]
sys.path.insert(0, os.environ.get('WC', '.'))
from data.spell_names import id_name, name_id
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
if os.environ.get("PATCH"):      # find:replace, in hex
    find, new = (bytes.fromhex(v) for v in os.environ["PATCH"].split(":"))
    assert rom.count(find) == 1, rom.count(find); at = rom.index(find); rom[at:at + len(new)] = new
if os.environ.get("PATCH2"):
    find, new = (bytes.fromhex(v) for v in os.environ["PATCH2"].split(":"))
    assert rom.count(find) == 1, rom.count(find); at = rom.index(find); rom[at:at + len(new)] = new
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
if os.environ.get("BACKSTART"):
    for c in range(16): h.core.wram[0x1850 + c] |= 0x20
start(h, "battle"); h.run(300)
w = h.core.wram; E = os.environ.get
SPELL = name_id[E("SPELL", "Ultima")]; target = rom[0x46ac0 + 14 * SPELL]
KEYS = E("KEYS", "A").split(","); step = 0; prev = {}
kills = dict((int(k.split(":")[0]), int(k.split(":")[1])) for k in E("KILL", "").split(",") if k)
for frame in range(0, int(frames), 2):
    if frame % 12 == 0 and KEYS != ["-"] and frame < int(E("KEYSUNTIL", 10**9)): h.press(KEYS[step % len(KEYS)], hold = 2, wait = 0); step += 1
    for c in range(4):
        base = 0x208e + c * 0x13c
        if E("MAGICFIRST"):
            w[0x202e + c * 12], w[0x202e + c * 12 + 1], w[0x202e + c * 12 + 2] = 2, 0, 0
            for i in range(1, 55): w[base + 4 * i], w[base + 4 * i + 1], w[base + 4 * i + 2], w[base + 4 * i + 3] = SPELL, 0, target, 0
            h.core.write_u16(0x3c08 + 2 * c, 900)
        if E("CMD") and (not E("CMDSLOT") or str(c) in E("CMDSLOT").split(",")): w[0x202e + c * 12], w[0x202e + c * 12 + 1], w[0x202e + c * 12 + 2] = int(E("CMD"), 16), 0, 0
        alive = w[0x3ed8 + 2 * c] != 0xff and not w[0x3ee4 + 2 * c] & 0x80
        if alive and E("TOPUP"): h.core.write_u16(0x3bf4 + 2 * c, h.core.read_u16(0x3c1c + 2 * c))
        if alive and E("SAFE"): w[0x3aa1 + 2 * c] |= 0x04
        if E("DEF"): w[0x3bb8 + 2 * c] = int(E("DEF"))      # the party's defense, and magic defense
        if E("MDEF"): w[0x3bb9 + 2 * c] = int(E("MDEF"))
        if frame == 300 and E("HP"): h.core.write_u16(0x3c1c + 2 * c, int(E("HP"))); h.core.write_u16(0x3bf4 + 2 * c, int(E("HP")))
        if frame == 300 and str(c) in E("BACK", "").split(","): w[0x3aa1 + 2 * c] |= 0x20
        if frame >= 300 and str(c) in E("FLOAT", "").split(","): w[0x3ef9 + 2 * c] |= 0x80
    if E("RNG") and int(E("RNG").split(":")[0]) <= frame <= int(E("RNG").split(":")[1]): w[0xbe] = int(E("RNG").split(":")[2])
    if E("HISMP") and frame == int(E("HISMP").split(":")[0]): h.core.write_u16(0x3c08 + 8, int(E("HISMP").split(":")[1]))
    if frame == 300 and E("PARTYHASTE"):
        for c in E("PARTYHASTE").split(","): w[0x3ef8 + 2 * int(c)] |= 8
    if frame == 300 and E("PARTYSLOW"):
        for c in E("PARTYSLOW").split(","): w[0x3ef8 + 2 * int(c)] |= 4
    if frame == 300 and E("PARTYMP"):
        for c in range(4): h.core.write_u16(0x3c30 + 2 * c, 999); h.core.write_u16(0x3c08 + 2 * c, int(E("PARTYMP")))
    if E("HPS"):
        for part in E("HPS").split(";"):
            f, values = part.split(":")
            if frame >= int(f.split("-")[0]) and frame <= int(f.split("-")[-1]):
                for n, v in enumerate(values.split(",")):
                    if v != "" and not w[0x3ee4 + 8 + 2 * n] & 0x80: h.core.write_u16(0x3bf4 + 8 + 2 * n, int(v))
    if E("PHPS"):       # from-to:h0,h1,h2,h3 ; ... the party's hp (and most hp when larger), kept there
        for part in E("PHPS").split(";"):
            f, values = part.split(":")
            if int(f.split("-")[0]) <= frame <= int(f.split("-")[-1]):
                for c, v in enumerate(values.split(",")):
                    if v != "" and w[0x3ed8 + 2 * c] != 0xff and not w[0x3ee4 + 2 * c] & 0x80:
                        if h.core.read_u16(0x3c1c + 2 * c) < int(v): h.core.write_u16(0x3c1c + 2 * c, int(v))
                        h.core.write_u16(0x3bf4 + 2 * c, int(v))
    if frame == 302 and E("PARTYHPNOW"):
        for c, v in enumerate(E("PARTYHPNOW").split(",")): h.core.write_u16(0x3bf4 + 2 * c, int(v))
    if E("POKE") and frame >= 600: w[int(E("POKE").split(":")[0], 16)] = int(E("POKE").split(":")[1], 16)
    if frame in kills: c = kills[frame]; w[0x3ee4 + 2 * c] |= 0x80; h.core.write_u16(0x3bf4 + 2 * c, 0); print(frame, "killed slot", c)
    if E("HISHP") and frame == int(E("HISHP").split(":")[0]): h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) * int(E("HISHP").split(":")[1]) // 100)
    h.run(2)
    if E("SHOTEVERY") and frame % int(E("SHOTEVERY")) == 0 and frame >= int(E("SHOTFROM", 0)): h.screenshot("%s/e%05d.png" % (E("SHOTDIR"), frame))
    if E("SHOT") and frame in [int(v) for v in E("SHOT").split(",")]: h.screenshot("%s/c%05d.png" % (E("SHOTDIR"), frame))
    cur = {"shown": (w[0xb5], w[0xb6], w[0xb8]), "his hp": h.core.read_u16(0x3bf4 + 8),
           "party hp": tuple(h.core.read_u16(0x3bf4 + 2 * c) for c in range(4)),
           "back row": "".join("B" if w[0x3aa1 + 2 * c] & 0x20 else "f" for c in range(4)),
           "berserk": "".join("Z" if w[0x3ee5 + 2 * c] & 0x10 else "-" for c in range(4)),
           "stop": "".join("S" if w[0x3ef8 + 2 * c] & 0x10 else "-" for c in range(4)),
           "his haste": (w[0x3ef8 + 8] >> 3) & 1,
           "marked": w[0x3eb4], "heals from": w[0x3eb5], "sum": w[0x3eb6] + 256 * w[0x3eb7], "flags": w[0x3eb0],
           "his mp": h.core.read_u16(0x3c08 + 8), "party mp": tuple(h.core.read_u16(0x3c08 + 2 * c) for c in range(4)),
           "party haste/slow/stop/frozen": " ".join(("H" if w[0x3ef8 + 2 * c] & 8 else "") + ("L" if w[0x3ef8 + 2 * c] & 4 else "") + ("S" if w[0x3ef8 + 2 * c] & 0x10 else "") + ("F" if w[0x3ef9 + 2 * c] & 2 else "") or "-" for c in range(4)),
           "party st": " ".join("%02x%02x%02x%02x" % (w[0x3ee4+2*c], w[0x3ee5+2*c], w[0x3ef8+2*c], w[0x3ef9+2*c]) for c in range(4)),
           "party def/mdef": " ".join("%d/%d" % (w[0x3bb8 + 2 * c], w[0x3bb9 + 2 * c]) for c in range(4)),
           "dp00": bytes(w[0:4]).hex(),
           "vars23": "%02x %02x" % (w[0x3eb2], w[0x3eb3]),
           "mon st": " ".join("%02x%02x%02x%02x" % (w[0x3ee4+m], w[0x3ee5+m], w[0x3ef8+m], w[0x3ef9+m]) for m in (8, 10, 12)),
           "mon block": " ".join("%02x%02x%02x%02x" % (w[0x331c+m], w[0x331d+m], w[0x3330+m], w[0x3331+m]) for m in (8, 10, 12)),
           "seizure": "".join("z" if w[0x3ee5 + 2 * c] & 0x40 else "-" for c in range(4)), "undead": "".join("u" if w[0x3c95 + 2 * c] & 0x80 else "-" for c in range(4)),
           "condemned": "".join("c" if w[0x3ee5 + 2 * c] & 0x01 else "-" for c in range(4)),
           "c1 rows": "".join(str(w[0x2ec5 + 0x20 * c] & 1) for c in range(4)), "waits": tuple(w[0x3219 + 2 * n] for n in (0, 1, 2, 3, 4, 5, 6)), "others hp": (h.core.read_u16(0x3bf4 + 10), h.core.read_u16(0x3bf4 + 12)), "monsters dead": "".join("D" if w[0x3ee4 + 8 + 2 * n] & 0x80 else "-" for n in range(3)), "monsters present": "%02x" % w[0x3a75], "his evade byte": w[0x3b54 + 8], "his null/absorb": "%02x %02x" % (w[0x3bcd + 8], w[0x3bcc + 8])}
    for key, value in cur.items():
        if value != prev.get(key):
            text = value
            if key == "shown": text = "command %02x attack %s (%d), targets %02x%02x" % (value[0], id_name.get(value[1], value[1]), value[1], w[0xb9], w[0xb8])
            print(frame, key + ":", text)
    prev = cur
    if E("STATE") and frame in [int(v) for v in E("STATE").split(",")]: print(frame, "state b0", bytes(w[0xb0:0xc0]).hex(), "11a0", bytes(w[0x11a0:0x11b0]).hex(), "3a28", bytes(w[0x3a28:0x3a30]).hex(), "3a7a", bytes(w[0x3a7a:0x3a90]).hex(), "32f4", bytes(w[0x32f4:0x3308]).hex(), "3410", bytes(w[0x3410:0x3418]).hex(), "f0", bytes(w[0xf0:0x100]).hex(), "2c6e", bytes(w[0x2c6e:0x2c8e]).hex())
    if E("DUMP") and frame in [int(v) for v in E("DUMP").split(":")[2].split(",")]: print(frame, "dump", bytes(w[int(E("DUMP").split(":")[0], 16):][:int(E("DUMP").split(":")[1])]).hex())
    if E("BEACON") and frame % 2 == 0 and (any(w[0x1e00:0x1e08]) or frame >= int(frames) - 4): print(frame, "beacon", bytes(w[0x1e00:0x1e08]).hex(), "88d3 %s 7bae %02x 13 %02x 14 %02x" % (bytes(w[0x88d3:0x88d7]).hex(), w[0x7bae], w[0x13], w[0x14]), "b5 %02x 3a7c %02x 3a7d %02x 3411 %02x 3412 %02x" % (w[0xb5], w[0x3a7c], w[0x3a7d], w[0x3411], w[0x3412]), "c1 q", bytes(w[0x2d6e:0x2d8e]).hex(), "ptr76 %02x%02x ptr78 %02x%02x" % (w[0x77], w[0x76], w[0x79], w[0x78]), "at78", bytes(w[w[0x78] + 256 * w[0x79]:][:8]).hex()); w[0x1e00:0x1e08] = bytes(8)
    if w[0x3ee4 + 8] == 0xff and w[0x3ee5 + 8] == 0xff: print(frame, "the battle is over"); break
