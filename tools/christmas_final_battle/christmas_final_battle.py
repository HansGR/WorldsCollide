#!/usr/bin/env python3
"""A Christmas final battle for a rolled Worlds Collide rom.

usage: python3 christmas_final_battle.py IN.smc OUT.smc [christmas_data.json]

The three tiers of the Statue of the Gods become three stories of a christmas tree with reindeer,
and final Kefka becomes Santa in his sleigh on top of it. Only looks change: every enemy keeps its
stats and its script, and the enemies of the tiers are where the reindeer are.

It runs on a rom that Worlds Collide has made (4 MB, with the default final boss: not with -fb),
needs nothing but python, and changes nothing if anything is not as it expects.

What it writes:
  - tiers 1 to 3 are battle backgrounds 0x33 to 0x35:
    2 sets of 128 tiles, a tilemap and 2 palettes of 16 colors each (what the scroll from one tier
    to the next has room for), and tier 4's (0x36) as well.
    The sets and tilemaps go to a bank of the rom that is empty, and the tilemaps, which the game
    takes from bank E7 only, get a pointer table of their own there with the code to read it
  - Santa is final Kefka's sprite: its tiles (he has room for 149), its mold and its palette, and
    his name
  - the enemies of the tiers get a sprite that is not seen (they all have the same beast's)
  - the positions of the enemies in the three tiers' formations, and Santa's
  - Santa's attacks, in looks only: Goner is Ho Ho Ho, with "...and to all a good night!" and a
    present where Kefka's laughing head was; Havoc Wing is Havoc Whip, shown as a whip's blow;
    HyperDrive is Coal, in black; Revenger is Nice List; Train is Polar Xprs; Fallen One is
    Angel Host. Before the Ultima he counters with when he is nearly dead, he says "Jingle this!"
  - Ultros (2 to 4) in a santa hat with bells and Chupon in a coat with presents: their sprites go
    to the empty bank, with a table of their own for the code that loads a monster's graphics
christmas_data.json has all of them, made from the pictures by build_data.py and build_costumes.py.
"""
import json, os, sys

PROPERTIES, PROPERTY_SIZE = 0x270000, 6     # a battle background: 3 tile sets, 2 tilemaps, palette
SET_POINTERS = 0x271650                     # 3 bytes each. the index is taken times 3 in a byte: 0x55 is the last
PALETTES, PALETTE_SIZE = 0x270150, 0x60
NEW_SETS = {0x33: 0x4b, 0x34: 0x4c, 0x35: 0x4d, 0x36: 0x4e}     # a third set, for a background that has one: indices the game does not use
NEW_MAPS = {0x33: 0x40, 0x34: 0x41, 0x35: 0x42, 0x36: 0x43}     # tilemaps from this index on are in the new table

LOAD_MAP, LOAD_MAP_CODE = 0x011c85, bytes.fromhex("0aaabf4818e785f3bf4918e785f4a9e785f5")    # C1/1C85: the tilemap's address

KEFKA = 298
SPECS, GRAPHICS, LARGE_MOLDS, MONSTER_PALETTES = 0x127000, 0x297000, 0x12ac24, 0x127820
KEFKA_SPEC = bytes.fromhex("3650820c20")
KEFKA_TILES = 149
SMALL_MOLDS, SMALL_MOLD_COUNT, ENEMIES = 0x12a824, 128, 384

FORMATIONS, FORMATION_SIZE, SLOTS, FORMATION_COUNT = 0xf6200, 15, 6, 576
ENEMY_NAMES, ENEMY_NAME_SIZE = 0xfc050, 10
BATTLE_TEXT_POINTERS, BATTLE_TEXTS, GONER_TEXT = 0xfdfe0, 0xf0000, 140
SPECIAL_GRAPHICS, SPECIAL_GRAPHICS_DATA = 0xf37c0, 0x2ce6e8
LETTERS = {**{chr(ord('A') + n): 0x80 + n for n in range(26)}, **{chr(ord('a') + n): 0x9a + n for n in range(26)}}
KEFKA_FORMATION = 0x202
LOAD_GRAPHICS, LOAD_GRAPHICS_CODE = 0x01210b, bytes.fromhex("a5641869008564a56569708565a56669e98566")   # C1/210B: a monster's graphics
OWN_GRAPHICS = 0x7ff0                       # graphics pointers from here to 0x7fff are no monster's: the costumes'
# a formation's mold: how its monsters share the 16x16 tiles of monster graphics
MOLD_POINTERS, MOLD_COUNT, MOLD_DATA, MOLD_DATA_END = 0x2d01a, 13, 0x2d034, 0x2d0f4      # C2/D01A: a pointer for each, then 4 bytes for each of its monsters
MOLD_POINTER_USERS, MOLD_BANK_USERS = [0x0120d1, 0x01254a], [0x0120c6, 0x012540]          # lda $c2d01a,x and lda #$c2
MOLD_SPRITES, MOLD_SPRITES_SIZE, MOLD_SPRITES_USERS = 0x2c4a4, 12, [0x013e97, 0x013e9d]   # C2/C4A4: 6 pointers for each mold, lda $c2c4a4,x and lda $c2c4a5,x
SPRITE_LISTS, SPRITE_LISTS_END, SPRITE_LISTS_BANK_USER = 0x2c540, 0x2c689, 0x013ea3       # C2/C540: what they point to, and lda #$c2
# monster scripts: pointers (CF/8400) into CF/8700, and room that is free in the game within their reach
SCRIPT_POINTERS, SCRIPTS, FREE_BY_SCRIPTS, FREE_BY_SCRIPTS_END = 0xf8400, 0xf8700, 0xfcf50, 0xfd0d0
CONDITIONS, UNUSED_CONDITION, CHANCE = 0x021d55, 0x1d2c, 0x0a      # C2/1D55: a pointer for each script condition; 0x0a is none of the game's
C2_FREE, C2_FREE_END = 0x026469, 0x026800                           # free in the game
ULTIMA_COUNTER = bytes.fromhex("fc050000" "f147" "f0feee14" "fe")   # if attacked: target everyone, nothing / battle / ultima (after two conditions more)
TIER_ENEMIES = {0x1d7: [343, 344, 345], 0x200: [349, 346, 347, 348], 0x201: [350, 351]}

def fail(why):
    sys.exit("christmas_final_battle: " + why + " (nothing was written)")

def formation_slots(rom, formation):
    at = FORMATIONS + formation * FORMATION_SIZE
    used, high = rom[at + 1] & 0x3f, rom[at + 14]
    return at, [(slot, rom[at + 2 + slot] | (0x100 if high & (1 << slot) else 0)) for slot in range(SLOTS) if used & (1 << slot)]

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    data_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "christmas_data.json")
    rom = bytearray(open(sys.argv[1], "rb").read())
    data = json.load(open(data_path))

    # is it what this expects?
    if len(rom) != 0x400000:
        fail("the rom is not 4 MB: it is not one Worlds Collide has made")
    if rom[LOAD_MAP:LOAD_MAP + len(LOAD_MAP_CODE)] != LOAD_MAP_CODE:
        fail("the code that loads a battle background's tilemap is not the game's (is it patched already?)")
    spec = SPECS + KEFKA * 5
    if rom[spec:spec + 5] != KEFKA_SPEC:
        fail("final Kefka's sprite is not the game's: the rom has another final boss (-fb)")
    for index in NEW_SETS.values():
        if any(rom[SET_POINTERS + index * 3:SET_POINTERS + index * 3 + 3]):
            fail("a tile set this needs is in use")
    for formation, enemies in list(TIER_ENEMIES.items()) + [(KEFKA_FORMATION, [KEFKA])]:
        if [enemy for slot, enemy in formation_slots(rom, formation)[1]] != enemies:
            fail(f"formation {formation:#x} does not have the final battle's enemies")
    banks = [bank for bank in range(0xff, 0xf0, -1) if all(byte == 0xff for byte in rom[(bank - 0xc0) << 16:(bank - 0xbf) << 16])]
    if not banks:
        fail("no bank of the rom is empty")
    bank = banks[0]
    at = (bank - 0xc0) << 16                # where the next of what is new goes

    def write(blob):
        nonlocal at
        start = at
        if (at & 0xffff) + len(blob) > 0x10000:
            fail("the empty bank has no room")
        rom[at:at + len(blob)] = blob
        at += len(blob)
        return start + 0xc00000             # its address in the game

    # the tilemaps' own pointer table (3 bytes each, from index 0x40), and the code that reads it
    table = write(bytes(3 * len(NEW_MAPS)))
    code = bytes.fromhex(
        "c940" "b013"                       # cmp #$40 / bcs own (past the 19 bytes of the game's)
        "0a" "aa" "bf4818e7" "85f3" "bf4918e7" "85f4" "a9e7" "85f5" "6b"   # the game's: the tilemap is in bank E7
        "38e940" "85f3" "0a" "1865f3" "aa") # own: x = (index - 0x40) * 3
    for byte, to in enumerate((0xf3, 0xf4, 0xf5)):
        address = table + byte
        code += bytes([0xbf, address & 0xff, (address >> 8) & 0xff, address >> 16, 0x85, to])       # lda table + byte,x / sta
    code += bytes([0x6b])
    routine = write(code)
    rom[LOAD_MAP:LOAD_MAP + len(LOAD_MAP_CODE)] = bytes([0x22, routine & 0xff, (routine >> 8) & 0xff, routine >> 16]) + bytes([0xea] * (len(LOAD_MAP_CODE) - 4))

    # the four backgrounds
    for bg, new in data["backgrounds"].items():
        bg = int(bg)
        properties = PROPERTIES + bg * PROPERTY_SIZE
        sets = [rom[properties] & 0x7f, rom[properties + 1] & 0x7f, NEW_SETS[bg]][:len(new["sets"])]
        for index, blob in zip(sets, new["sets"]):
            address = write(bytes.fromhex(blob))
            rom[SET_POINTERS + index * 3:SET_POINTERS + index * 3 + 3] = bytes([address & 0xff, (address >> 8) & 0xff, address >> 16])
        address = write(bytes.fromhex(new["tilemap"]))
        entry = (table - 0xc00000) + (NEW_MAPS[bg] - 0x40) * 3
        rom[entry:entry + 3] = bytes([address & 0xff, (address >> 8) & 0xff, address >> 16])
        rom[properties:properties + 5] = bytes((sets + [0xff])[:3] + [NEW_MAPS[bg], NEW_MAPS[bg]])
        palette = PALETTES + (rom[properties + 5] & 0x7f) * PALETTE_SIZE
        rom[palette:palette + PALETTE_SIZE] = bytes.fromhex(new["palette"])

    # santa: final kefka's sprite, in his own tiles, mold and palette
    santa = data["santa"]
    graphics, mold, palette = (bytes.fromhex(santa[name]) for name in ("graphics", "mold", "palette"))
    if len(graphics) > KEFKA_TILES * 32:
        fail("santa has more tiles than final Kefka")
    pointer = (rom[spec] | (rom[spec + 1] << 8)) & 0x7fff
    rom[GRAPHICS + pointer * 8:GRAPHICS + pointer * 8 + len(graphics)] = graphics
    rom[LARGE_MOLDS + rom[spec + 4] * 32:LARGE_MOLDS + rom[spec + 4] * 32 + 32] = mold
    at_palette = MONSTER_PALETTES + (((rom[spec + 2] & 0x03) << 8) | rom[spec + 3]) * 16
    rom[at_palette:at_palette + 32] = palette

    # the enemies of the three tiers have a sprite (all nine have the same, a beast that was a part
    # of the statue's picture): they get one that is not seen, of one tile of the monsters'
    # graphics that is empty. the hand that points at an enemy is where its sprite is: a position
    # is in steps of 8 pixels and no more than 15 of them, so the one tile is also this many tiles
    # to the right in its mold (the battle hangs on a mold with nothing in its first row: the tile
    # is in it). the molds are written over ones that no enemy has
    empty = [address for address in range(GRAPHICS, GRAPHICS + 0x7fff * 8, 8) if not any(rom[address:address + 32])]
    used = {rom[SPECS + enemy * 5 + 4] for enemy in range(ENEMIES) if not rom[SPECS + enemy * 5 + 2] & 0x80}
    free = [index for index in range(SMALL_MOLD_COUNT - 1, -1, -1) if index not in used]
    positions = {int(formation): where for formation, where in data["positions"].items()}
    shifts = sorted({shift for where in positions.values() for x, y, shift in where})
    if not empty or len(free) < len(shifts):
        fail("no empty tile, or no molds that are not in use, for the enemies of the tiers")
    molds = {}
    for shift, index in zip(shifts, free):
        rom[SMALL_MOLDS + index * 8:SMALL_MOLDS + index * 8 + 8] = bytes([0x80 >> shift, 0, 0, 0, 0, 0, 0, 0])
        molds[shift] = index
    pointer = (empty[0] - GRAPHICS) // 8
    for formation, enemies in TIER_ENEMIES.items():
        for enemy, (x, y, shift) in zip(enemies, positions[formation]):
            tier_spec = SPECS + enemy * 5
            rom[tier_spec:tier_spec + 5] = bytes([pointer & 0xff, pointer >> 8, rom[tier_spec + 2] & 0x03, rom[tier_spec + 3], molds[shift]])

    # ultros and chupon in costume: their sprites have more tiles than fit where the game's are
    # (and a monster's graphics pointer does not reach the empty bank). they get pointers that no
    # monster has, which the code that loads a monster's graphics takes from a table of its own.
    # each keeps its mold's and its palette's place: no other monster has them
    costumes = data.get("costumes", [])
    if costumes and rom[LOAD_GRAPHICS:LOAD_GRAPHICS + len(LOAD_GRAPHICS_CODE)] != LOAD_GRAPHICS_CODE:
        print("the code that loads a monster's graphics is not the game's: no costumes")
        costumes = []
    def is_the_games(costume):       # ("specs": one for each of its enemies, when their palettes are not the same)
        specs = costume.get("specs", [costume.get("spec")] * len(costume["enemies"]))
        return all(rom[SPECS + enemy * 5:SPECS + enemy * 5 + 5] == bytes.fromhex(spec) for enemy, spec in zip(costume["enemies"], specs))
    costumes = [costume for costume in costumes if is_the_games(costume)
                or print(f"{costume['name']}'s sprite is not the game's: no costume")]
    layout = data.get("layout")
    if costumes and layout:
        shared = FORMATIONS + layout["formation"] * FORMATION_SIZE
        as_expected = ([rom[user:user + 4] for user in MOLD_POINTER_USERS] == [bytes([0xbf]) + (MOLD_POINTERS + 0xc00000).to_bytes(3, "little")] * 2
                       and [rom[user:user + 2] for user in MOLD_BANK_USERS + [SPRITE_LISTS_BANK_USER]] == [bytes([0xa9, 0xc2])] * 3
                       and [rom[user:user + 4] for offset, user in enumerate(MOLD_SPRITES_USERS)] == [bytes([0xbf]) + (MOLD_SPRITES + offset + 0xc00000).to_bytes(3, "little") for offset in range(2)]
                       and [rom[shared + 2 + slot] | (0x100 if rom[shared + 14] & (1 << slot) else 0) for slot in range(len(layout["enemies"]))] == layout["enemies"]
                       and len(costumes) == len(data["costumes"]))
        if not as_expected:
            print("the formation of Ultros and Chupon, or the code that reads the molds, is not the game's: no costumes")
            costumes = []
    if costumes and layout:
        # chupon with his presents is wider than his part of the monsters' graphics in the fight he
        # shares with ultros. the formation gets a mold of its own, one more than the game's: the
        # molds and their pointers go to the empty bank with it after them, and so do each mold's
        # lists of sprites and the pointers to them
        molds = write(rom[MOLD_DATA:MOLD_DATA_END] + bytes.fromhex(layout["mold"]))
        pointers = [int.from_bytes(rom[MOLD_POINTERS + index * 2:MOLD_POINTERS + index * 2 + 2], "little") for index in range(MOLD_COUNT)]
        pointers = [pointer - (MOLD_DATA & 0xffff) + (molds & 0xffff) for pointer in pointers] + [(molds & 0xffff) + MOLD_DATA_END - MOLD_DATA]
        table = write(b"".join(pointer.to_bytes(2, "little") for pointer in pointers))
        for user in MOLD_POINTER_USERS:
            rom[user + 1:user + 4] = table.to_bytes(3, "little")
        for user in MOLD_BANK_USERS:
            rom[user + 1] = molds >> 16
        # a mold's sprites: for each of its monsters a list (where its first is, then which of the
        # 16 that cover the 16x16 tiles are its own, then 0xff), the six one after the other
        lists = write(rom[SPRITE_LISTS:SPRITE_LISTS_END] + bytes.fromhex(layout["sprites"]))
        rom[SPRITE_LISTS_BANK_USER + 1] = lists >> 16
        pointers = [int.from_bytes(rom[MOLD_SPRITES + index * 2:MOLD_SPRITES + index * 2 + 2], "little") for index in range(MOLD_COUNT * MOLD_SPRITES_SIZE // 2)]
        pointers = [pointer - (SPRITE_LISTS & 0xffff) + (lists & 0xffff) for pointer in pointers] + [(lists & 0xffff) + SPRITE_LISTS_END - SPRITE_LISTS] * (MOLD_SPRITES_SIZE // 2)
        table = write(b"".join(pointer.to_bytes(2, "little") for pointer in pointers))
        for offset, user in enumerate(MOLD_SPRITES_USERS):
            rom[user + 1:user + 4] = (table + offset).to_bytes(3, "little")
        rom[shared] = (MOLD_COUNT << 4) | (rom[shared] & 0x0f)
    if costumes:
        table = write(bytes(3 * len(costumes)))
        own = bytes.fromhex("290f00" "8564" "0a" "18" "6564" "da" "aa" "e220")    # x = (pointer - 0x7ff0) * 3, 8 bit a
        for byte, to in enumerate((0x64, 0x65, 0x66)):
            address = table + byte
            own += bytes([0xbf, address & 0xff, (address >> 8) & 0xff, address >> 16, 0x85, to])     # lda table + byte,x / sta
        own += bytes.fromhex("fa" "6b")     # plx / rtl
        code = (bytes.fromhex("c220" "ada881")                          # rep #$20 / lda $81a8: the monster's graphics pointer
                + bytes.fromhex("c9f07f") + bytes([0x90, len(own) + 5]) # cmp #$7ff0 / bcc the game's
                + bytes.fromhex("c90080") + bytes([0xb0, len(own)])     # cmp #$8000 / bcs the game's (3bpp graphics)
                + own
                + bytes.fromhex("e220") + LOAD_GRAPHICS_CODE + bytes([0x6b]))
        routine = write(code)
        rom[LOAD_GRAPHICS:LOAD_GRAPHICS + len(LOAD_GRAPHICS_CODE)] = bytes([0x22, routine & 0xff, (routine >> 8) & 0xff, routine >> 16]) + bytes([0xea] * (len(LOAD_GRAPHICS_CODE) - 4))
        for index, costume in enumerate(costumes):
            address = write(bytes.fromhex(costume["graphics"]))
            entry = (table - 0xc00000) + index * 3
            rom[entry:entry + 3] = bytes([address & 0xff, (address >> 8) & 0xff, address >> 16])
            first = SPECS + costume["enemies"][0] * 5
            mold, palette = bytes.fromhex(costume["mold"]), bytes.fromhex(costume["palette"])
            at_mold = LARGE_MOLDS + rom[first + 4] * 32 if costume["large"] else SMALL_MOLDS + rom[first + 4] * 8
            rom[at_mold:at_mold + len(mold)] = mold
            for enemy in costume["enemies"] if costume.get("every_palette") else costume["enemies"][:1]:
                at_spec = SPECS + enemy * 5
                at_palette = MONSTER_PALETTES + (((rom[at_spec + 2] & 0x03) << 8) | rom[at_spec + 3]) * 16
                rom[at_palette:at_palette + len(palette)] = palette
            for enemy in costume["enemies"]:
                rom[SPECS + enemy * 5] = (OWN_GRAPHICS + index) & 0xff
                rom[SPECS + enemy * 5 + 1] = (OWN_GRAPHICS + index) >> 8
            # a sprite with rows added above it is that much higher (in steps of 8 pixels), wherever it is
            for formation in range(FORMATION_COUNT):
                start = FORMATIONS + formation * FORMATION_SIZE
                for slot in range(SLOTS):
                    enemy = rom[start + 2 + slot] | (0x100 if rom[start + 14] & (1 << slot) else 0)
                    if enemy in costume["enemies"] and costume["raise"] and not (rom[start + 2 + slot] == 0xff and not rom[start + 14] & (1 << slot)):
                        x, y = rom[start + 8 + slot] >> 4, rom[start + 8 + slot] & 0x0f
                        rom[start + 8 + slot] = (x << 4) | max(0, y - costume["raise"])
    if costumes and layout:
        for slot, x in enumerate(layout["columns"]):       # where each is, from the left (in steps of 8 pixels): they are side by side
            rom[shared + 8 + slot] = (x << 4) | (rom[shared + 8 + slot] & 0x0f)

    # his name, where the enemies are named
    name = ENEMY_NAMES + KEFKA * ENEMY_NAME_SIZE
    rom[name:name + ENEMY_NAME_SIZE] = bytes(LETTERS[letter] for letter in "Santa") + bytes([0xff] * (ENEMY_NAME_SIZE - 5))

    # santa's attacks: their names, the present in the laughing head's place and coal's black
    for address, new in data["patches"]:
        new = bytes.fromhex(new)
        rom[address:address + len(new)] = new

    # what he says before ho ho ho: where the game's text is, if it is no longer
    pointer = BATTLE_TEXT_POINTERS + GONER_TEXT * 2
    said = BATTLE_TEXTS + (rom[pointer] | (rom[pointer + 1] << 8))
    new = bytes.fromhex(data["goner_text"])
    if len(new) <= rom.index(0, said) + 1 - said:
        rom[said:said + len(new)] = new
    else:
        print("the text before goner is shorter than santa's: it is left as it is")

    # "Jingle this!" before the ultima he counters with when he is nearly dead. the counter is one
    # of nothing / battle / ultima at random, and a script has no way to say something before one
    # of the three: it becomes three counters with the same conditions, in turn. the first, 1 time
    # in 3, says it and casts ultima; the second, 1 time in 2 of the rest, is battle; the third is
    # nothing. "1 time in 3" is a script condition the game does not have (0x0a: true n times in
    # 256), 12 bytes of code in bank C2. the script is longer, and goes to room the game does not
    # use that the script pointers reach, with the text (one of the texts no script has) after it
    jingle = data.get("jingle")
    if jingle:
        pointer = SCRIPT_POINTERS + KEFKA * 2
        start = SCRIPTS + (rom[pointer] | (rom[pointer + 1] << 8))
        others = [rom[SCRIPT_POINTERS + enemy * 2] | (rom[SCRIPT_POINTERS + enemy * 2 + 1] << 8) for enemy in range(ENEMIES)]
        end = min([SCRIPTS + other for other in others if SCRIPTS + other > start], default = start)     # the scripts are one after the other
        script = bytes(rom[start:end])
        at_counter = script.find(ULTIMA_COUNTER) - 8
        conditions = script[at_counter:at_counter + 12]
        text, text_id = bytes.fromhex(jingle["text"]), jingle["text_id"]
        text_pointer = BATTLE_TEXT_POINTERS + text_id * 2
        free = [address for address in range(C2_FREE, C2_FREE_END - 12) if all(byte == 0xff for byte in rom[address - 1:address + 13])]
        if (script.count(ULTIMA_COUNTER) != 1 or at_counter < 0 or conditions[0::4] != b"\xfc\xfc\xfc"
                or rom[CONDITIONS + CHANCE * 2:CONDITIONS + CHANCE * 2 + 2] != UNUSED_CONDITION.to_bytes(2, "little")
                or any(byte != 0xff for byte in rom[FREE_BY_SCRIPTS:FREE_BY_SCRIPTS_END]) or not free
                or rom[text_pointer:text_pointer + 2] != rom[text_pointer + 2:text_pointer + 4]):
            print("santa's script, or the room for a longer one, is not as expected: he does not say \"Jingle this!\"")
        else:
            code = free[-1]                 # the end of the room: jsr random (0 to 255) / cmp the condition's value / bcc true / clc / rts / true: sec / rts
            rom[code:code + 12] = bytes.fromhex("205a4b" "cd2e3a" "9002" "1860" "3860")
            rom[CONDITIONS + CHANCE * 2:CONDITIONS + CHANCE * 2 + 2] = (code & 0xffff).to_bytes(2, "little")
            counters = (conditions + bytes([0xfc, CHANCE, 256 // 3, 0]) + bytes([0xf3, text_id & 0xff, text_id >> 8]) + bytes.fromhex("f147" "14" "fe")
                        + conditions + bytes([0xfc, CHANCE, 256 // 2, 0]) + bytes.fromhex("f147" "ee" "fe")
                        + conditions + bytes.fromhex("fe"))
            script = script[:at_counter] + counters + script[at_counter + 8 + len(ULTIMA_COUNTER):]
            rom[FREE_BY_SCRIPTS:FREE_BY_SCRIPTS + len(script)] = script
            rom[pointer:pointer + 2] = (FREE_BY_SCRIPTS - SCRIPTS).to_bytes(2, "little")
            said = FREE_BY_SCRIPTS + len(script)
            rom[said:said + len(text)] = text
            rom[text_pointer:text_pointer + 2] = (said - BATTLE_TEXTS).to_bytes(2, "little")

    # havoc whip is shown as a whip's blow: one of the blows of specials that no monster has
    graphic = data["whip"]["graphic"]
    if graphic in rom[SPECIAL_GRAPHICS:SPECIAL_GRAPHICS + ENEMIES]:
        print("the blow for santa's whip is in use: his special is shown as it was")
    else:
        rom[SPECIAL_GRAPHICS_DATA + graphic * 8:SPECIAL_GRAPHICS_DATA + graphic * 8 + 8] = bytes.fromhex(data["whip"]["data"])
        rom[SPECIAL_GRAPHICS + KEFKA] = graphic

    # where the enemies are
    positions[KEFKA_FORMATION] = [santa["position"] + [0]]
    for formation, where in positions.items():
        start, slots = formation_slots(rom, formation)
        for (slot, enemy), (x, y, shift) in zip(slots, where):
            rom[start + 8 + slot] = (x << 4) | y

    open(sys.argv[2], "wb").write(rom)
    print(f"written: {sys.argv[2]} (the new graphics are in bank {bank:02X}, {(at & 0xffff):#x} bytes)")

if __name__ == "__main__":
    main()
