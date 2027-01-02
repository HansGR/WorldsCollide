"""Play a Boss Rush seed from start to finish with a cheating party.

Boots the seed, drafts the first three candidates in the party menu, then
does nothing but press A: that talks to the promoter (the party starts in
front of the carpet and is walked up to him), accepts each chunk, and fights.  Every frame of battle the monsters are pinned to
1 HP and the party to full HP, so the run tests the *plumbing* of the mode
(the right battles in the right order, the chunk counter, the way into the
ending), not its balance.

The party is also kept under Life 3, since full HP is no help against Doom
or a parting Ultima, and a battle that outlasts 45 seconds has every monster
handed a death (Wrexsoul's SoulSavers).  One boss would still beat the cheat:
Wrexsoul hiding in a character, which the mode's preset switches off (-wnz).

The formations met, and the level each chunk's bosses are scaled to, are
checked against the seed's spoiler log, so build the seed with -sl:

    python3 wc.py -i vanilla.smc -o seed.smc -rush -sl
    python3 tools/playtest/boss_rush_run.py seed.smc [shot_dir]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.playtest.harness import Harness
from tools.playtest import boss_rush_affixes as affixes
from data.bosses import name_pack
from boss_rush import treasure, treasure_room as room

COLISEUM = 0x19d
FINAL_ROOM = 0x164          # the final battle is fought, and the ending begins, here
GAME_OVER_MAP = 0x003
PROMOTER_FRONT = (23, 6)
BACKSTAGE = 0x19e           # the back room: the same map data, its own people (event/boss_rush.py)
BACK_DOOR_FRONT = (28, 4)   # in the hall; the door is two steps up
OBJECT_FLAGS, OBJECT_SIZE, OBJECTS, OBJECT_EXISTS = 0x0867, 0x29, 48, 0x40     # the map's objects: characters, then npcs
SPRITES_DRAWN = 23          # event/boss_rush.py
BACKSTAGE_DOOR = (48, 20)   # where the party comes in backstage; the way out is one step down
STAIRS_X, AISLE_X = 23, 24  # hall: the column of the stairs, and a column clear from row 4 to row 7
LOWER_ROW, HEAD_ROW, UPPER_ROW, BACK_ROW = 12, 7, 6, 4  # hall rows: below the counters (clear from wall to wall),
                                                        # at the stairs' head, above it (clear too), by the doors
BACKSTAGE_ROW = 18          # a row of the back room that is clear from wall to wall
FINAL_KEFKA_PACK = 305
CHUNK_WORD = 1              # data.event_word.BOSS_RUSH_CHUNK (that module writes to the rom on import)

PACK2_START = 0xf5000       # event battle groups: two formation ids each
ACTORS = 0x3ed8             # battle actor table: $ff on the field
HP, MAX_HP = 0x3bf4, 0x3c1c # words, party slots 0-3 then monsters 4-9
STATUS_4 = 0x3ef9           # per entity, two bytes apart
LIFE_3 = 0x04
STATUS_TO_SET = 0x3dd4      # per entity, two bytes apart: statuses the engine applies next
WOUND = 0x80
LONG_BATTLE = 60 * 45       # frames after which a battle is ended the blunt way
PARTY_OF = 0x1850           # per character: low three bits = the party they are in
RECRUITED, AVAILABLE = 0x1edc, 0x1ede   # words, one bit per character
CHARACTERS_AVAILABLE_WORD = 2
DRAFT_PICKS = 3
ESPERS_FOUND_WORD = 3
ESPER_PICKS = 3
ESPER_PEDESTALS = [(17, 5), (18, 5), (19, 5), (20, 5), (26, 5), (27, 5), (28, 5), (29, 5)]   # event/boss_rush.py
UPPER_FLOOR_Y = 6           # the row the pedestals are looked at from
LEARNED_SPELLS = 0x1a6e     # a byte per spell, 54 per character: $ff = learned
SPELL_COUNT = 54
# skills known: (first byte, bytes), a bit per skill; the names are the spoiler log's, cut to their stem
MAGITEK_TEXT = "MagiTek upgrade"        # boss_rush.roster.MAGITEK_TEXT
MAGITEK_UPGRADE = 0x6d9                 # data.npc_bit.BOSS_RUSH_MAGITEK_UPGRADE
SKILLS_KNOWN = {"SwdTech" : (0x1cf7, 1), "Blitz" : (0x1d28, 1), "Lor" : (0x1d29, 3), "Rag" : (0x1d2c, 32), "Danc" : (0x1d4c, 1)}
FORMATION = 0x11e0
SCALE_LEVELS = 0x3ecc       # level, hp/mp, exp/gp scale levels of the battle (constants/battle_addresses.py)
LEVEL = 0x3b18              # per entity, two bytes apart
SCALES_READ_AT = 240        # frames into a battle, by when its scale levels are set

def planned_levels(log_path):
    """The scale level of each chunk, from the flags in the spoiler log; None unless all three scale by chunk."""
    from boss_rush.scaling import chunk_levels
    flags = next(line for line in open(log_path) if line.startswith("Flags")).split()
    def value(flag, default = None):
        return int(flags[flags.index(flag) + 1]) if flag in flags else default
    first = {value(flag) for flag in ("-lsbr", "-hmbr", "-xgbr")}
    if len(first) != 1 or None in first:
        return None
    return chunk_levels(value("-brc", 7), first.pop(), value("-msl", 99))

def planned_packs(log_path):
    """[[pack, pack, pack], ...] per chunk, from the spoiler log's Boss Rush section."""
    chunks = []
    for line in open(log_path):
        match = re.match(r"Chunk \d+ \(.*?\)\s+(.*)", line)
        if not match:
            continue
        names = [re.sub(r" \[\d\]$", "", name) for name in match.group(1).strip().split(", ")]
        chunks.append([FINAL_KEFKA_PACK if name == "Kefka (Final)" else name_pack[name] for name in names])
    return chunks

TREASURE_ROOM = 0x2d        # event/boss_rush.py; its layout is boss_rush/treasure_room.py
TREASURE_DOOR_FRONT = (18, 4)   # in the hall; the door is two steps up
LOOTED = 0x6e4              # data.npc_bit.BOSS_RUSH_LOOTED
TREASURE_WORD = 4           # data.event_word.BOSS_RUSH_TREASURE
INVENTORY, QUANTITIES = 0x1869, 0x1969     # 256 slots: item ids ($ff: none) and how many

MARSHAL_FORMATION = 4       # data.bosses.name_formation["Marshal"]
FORMATION_ENEMIES, FORMATION_SIZE = 0xf6200, 15     # per formation: mold, slots, six enemy ids ...

def planned_marshal(log_path):
    """The monster Marshal brings two of, if the log schedules him."""
    for line in open(log_path):
        match = re.match(r"Marshal brings\s+(.*) x2", line)
        if match:
            return match.group(1)
    return None

def planned_treasure(log_path):
    """The treasure room's rows, from the head of each down: [[(item name, how many), ...], ...]."""
    rows = []
    lines = iter(open(log_path))
    for line in lines:
        if line.startswith("Treasure room ("):
            for line in lines:
                if not line.strip():
                    break
                chests = []
                for text in line.split(":", 1)[1].strip().split(", "):
                    match = re.match(r"(.*) x(\d+)$", text)
                    chests.append((match.group(1), int(match.group(2))) if match else (text, 1))
                rows.append(chests)
    return rows

def planned_roster(log_path):
    """(starting spells {character : [spell ids]}, skills granted after each chunk [{name : count}])"""
    from constants.spells import spell_id
    from constants.entities import id_character     # (data.characters would parse the command line)
    names_by_default = [id_character[character] for character in range(14)]
    spells, skills = {}, []
    in_spells = False
    for line in open(log_path):
        match = re.match(r"After chunk \d+\s+\S+; (.*)", line)
        if match:
            grants = match.group(1).split(", ")
            skills.append({name.rstrip("es").rstrip("e") : int(count) for count, name in
                           (grant.split() for grant in grants if grant[0].isdigit())})
            if MAGITEK_TEXT in grants:
                skills[-1][MAGITEK_TEXT] = 1
        elif line.startswith("Starting spells"):
            in_spells = True
        elif in_spells and line.startswith("    "):
            name, names = line[4:40].strip(), line[40:].strip()
            if name in names_by_default:
                spells[names_by_default.index(name)] = [spell_id[spell] for spell in names.split(", ")]
        elif in_spells:
            in_spells = False
    return spells, skills

def planned_economy(log_path):
    """What the spoiler log says of the tournament's money:
    {"gp" : starting gp,
     "rounds" : [{"inn", "scouting", "sparring", "study" : prices, "sparring experience" : each,
                  "purse" : (gp, experience each, magic points), "vault" : [prize text, ...]}],
     "vendors" : [(round they arrive after, [(item name, count, price of the lot)])]}
    (the last round, the final, has neither purse nor vault)."""
    economy = {"gp" : None, "rounds" : [], "vendors" : []}
    in_vendors = False
    for line in open(log_path):
        line = line.rstrip("\n")
        match = re.match(r"Starting GP: (\d+)", line)
        if match:
            economy["gp"] = int(match.group(1))
        match = re.match(r"Round \d+: inn (\d+), scouting (\d+), sparring (\d+) \((\d+) Exp. each\), study (\d+)", line)
        if match:
            inn, scouting, sparring, experience, study = (int(value) for value in match.groups())
            economy["rounds"].append({"inn" : inn, "scouting" : scouting, "sparring" : sparring, "study" : study,
                                      "sparring experience" : experience})
        match = re.match(r"    Purse: (\d+) GP, (\d+) Exp., (\d+) magic points", line)
        if match:
            economy["rounds"][-1]["purse"] = tuple(int(value) for value in match.groups())
        if line.startswith("    Vault: "):
            economy["rounds"][-1]["vault"] = re.split(r" / (?![^(]*\))", line[len("    Vault: "):])
        if line == "Vendors":
            in_vendors = True
        elif in_vendors:
            match = re.match(r"    \w+ +\((start|after round (\d+))\): (.*)", line)
            if not match:
                in_vendors = False
                continue
            stock = []
            for ware in match.group(3).split(", "):
                name, count, price = re.match(r"(.*?)(?: x(\d+))? (\d+)$", ware).groups()
                stock.append((name, int(count or 1), int(price)))
            economy["vendors"].append((int(match.group(2) or 0), stock))
    return economy

def pack_formations(rom, pack):
    start = PACK2_START + (pack - 0x100) * 4
    return {int.from_bytes(rom[start + i : start + i + 2], "little") & 0x7fff for i in (0, 2)}

class Run:
    def __init__(self, rom_path, shots = None):
        self.h = Harness(rom_path)
        self.core = self.h.core
        self.rom = open(rom_path, "rb").read()
        self.shots = shots
        self.battles = []       # formation of every battle met, in order
        self.scales = []        # ((level, hp/mp, exp/gp scale level), [monster levels]) of each
        self.snapshots = []     # ... and its monsters as the battle made them (boss_rush_affixes.snapshot)

    def in_battle(self):
        return any(self.core.read_u8(ACTORS + slot) != 0xff for slot in (0, 2, 4, 6))

    def chunk(self):
        return self.h.event_word(CHUNK_WORD)

    def shot(self, name):
        if self.shots:
            self.h.screenshot(os.path.join(self.shots, name + ".png"))

    def pin_hp(self):
        for slot in range(4):
            max_hp = self.core.read_u16(MAX_HP + 2 * slot)
            if 0 < max_hp < 0xffff:
                self.core.write_u16(HP + 2 * slot, max_hp)
            if self.core.read_u8(ACTORS + 2 * slot) != 0xff:
                # full hp is no help against Doom or a 9999 point Ultima: a standing Life 3 is
                status = self.core.read_u8(STATUS_4 + 2 * slot)
                self.core.write_u8(STATUS_4 + 2 * slot, status | LIFE_3)
        for slot in range(4, 10):
            hp = self.core.read_u16(HP + 2 * slot)
            if 1 < hp < 0xffff:
                self.core.write_u16(HP + 2 * slot, 1)

    def party(self):
        return [character for character in range(14) if self.core.read_u8(PARTY_OF + character) & 0x07]

    def keys(self, sequence):
        for key in sequence.split(","):
            self.h.press(key, hold = 4, wait = 30)

    def draft(self):
        """Take the first three candidates in the party menu; check nobody else stays recruited."""
        self.h.press("A")           # the promoter's welcome
        self.h.run(300)             # fade out, party menu
        offered = self.core.read_u16(AVAILABLE) & 0x3fff
        assert bin(offered).count("1") == 5, f"{bin(offered).count('1')} candidates offered, expected 5"

        # pick up with A, carry down into the party box (two slots wide), drop with A
        self.keys("A,DOWN,DOWN,A")
        self.keys("UP,UP,RIGHT,A,DOWN,DOWN,A")
        self.keys("UP,UP,RIGHT,A,DOWN,DOWN,DOWN,LEFT,A")
        self.keys("START")
        self.h.run(60)
        self.keys("A")
        self.h.run(600)

        party = self.party()
        mask = sum(1 << character for character in party)
        assert len(party) == DRAFT_PICKS, f"drafted {party}"
        assert self.core.read_u16(RECRUITED) & 0x3fff == mask, "a character outside the party is still recruited"
        assert self.core.read_u16(AVAILABLE) & 0x3fff == mask, "a character outside the party is still available"
        assert self.h.event_word(CHARACTERS_AVAILABLE_WORD) == DRAFT_PICKS
        assert mask & offered == mask, "drafted somebody who was not offered"
        print(f"drafted characters {party}")
        self.shot("drafted")

    def espers(self):
        return self.h.event_word(ESPERS_FOUND_WORD)

    def skills_known(self):
        known = {name : sum(bin(self.core.read_u8(start + offset)).count("1") for offset in range(size))
                 for name, (start, size) in SKILLS_KNOWN.items()}
        known[MAGITEK_TEXT] = int(self.h.event_bit(MAGITEK_UPGRADE))
        return known

    def check_starting_spells(self, spells):
        for character, learned in spells.items():
            for spell in learned:
                value = self.core.read_u8(LEARNED_SPELLS + character * SPELL_COUNT + spell)
                assert value == 0xff, f"character {character} does not start with spell {spell} (learned byte {value:#x})"
        print(f"starting spells learned: {sum(len(learned) for learned in spells.values())} over {len(spells)} characters")

    def walk_to(self, x, y):
        """Walk in a straight line along x, then along y (the caller knows the way is clear)."""
        for axis, target, back, forth in ((0, x, "LEFT", "RIGHT"), (1, y, "UP", "DOWN")):
            for _ in range(600):
                here = self.h.party_xy[axis]
                if here == target:
                    break
                self.h.hold(back if here > target else forth, frames = 4)
                self.h.run(16)      # let the step finish, or the next one overshoots
            self.h.run(20)
        assert self.h.party_xy == (x, y), f"party at {self.h.party_xy}, not at {(x, y)}"

    def talk(self, quiet = 45):
        """Press A, then keep pressing while dialogs are up; done once none has been for `quiet` frames."""
        self.h.press("A", hold = 4, wait = 20)
        closed = 0
        for _ in range(3600):
            if self.h.dialog_open:
                closed = 0
                self.h.press("A", hold = 4, wait = 20)
            else:
                closed += 1
                self.h.run(1)
                if closed >= quiet:
                    return
        raise AssertionError("a dialog would not close")

    def inventory(self):
        held = {}
        for slot in range(256):
            item = self.core.read_u8(INVENTORY + slot)
            if item != 0xff:
                held[item] = held.get(item, 0) + self.core.read_u8(QUANTITIES + slot)
        return held

    def to_treasure_room(self):
        self.upstairs()
        self.walk_to(AISLE_X, BACK_ROW)
        self.walk_to(*TREASURE_DOOR_FRONT)
        self.through_door("UP", TREASURE_ROOM)
        assert self.h.party_xy == room.ARRIVAL, f"in the treasure room at {self.h.party_xy}"
        assert self.h.dialog_open, "nobody explains the treasure room"
        self.talk()

    def open_chest(self, row, number):
        """Open a chest of the treasure room from the aisle on its left; what the inventory gained: {item id: count}."""
        x, y = room.chest(row, number)
        if self.h.party_xy[0] != x - 1 or self.h.party_xy[1] < room.HEAD_ROW + 1:
            self.walk_to(self.h.party_xy[0], room.LAST_ROW)
            self.walk_to(x - 1, room.LAST_ROW)
        self.walk_to(x - 1, y)
        self.h.hold("RIGHT", frames = 8)
        self.h.run(10)
        before = self.inventory()
        self.talk()
        after = self.inventory()
        return {item : count - before.get(item, 0) for item, count in after.items() if count != before.get(item, 0)}

    def loot(self, chests = None, planned = None):
        """Open chests (row, number) of the treasure room: by default the first three of every row, which is
        all a party may.  Each has to hold what the spoiler log says (planned_treasure), if that is given."""
        from constants.items import name_id
        if chests is None:
            chests = [(row, number) for row in range(len(treasure.ROWS)) for number in range(3)]
        if self.h.map_id != TREASURE_ROOM:
            self.to_treasure_room()
        for opened, (row, number) in enumerate(chests, self.h.event_word(TREASURE_WORD) + 1):
            gained = self.open_chest(row, number)
            if planned is not None:
                name, count = planned[row][number]
                assert gained == {name_id[name] : count}, \
                       f"chest {number} of row {row} gave {gained}, planned {name} ({name_id[name]}) x{count}"
            else:
                assert len(gained) == 1, f"chest {number} of row {row} gave {gained}"
            if opened < treasure.PICKS:
                assert self.h.map_id == TREASURE_ROOM and self.h.event_word(TREASURE_WORD) == opened, \
                       f"{opened} chests opened, counted {self.h.event_word(TREASURE_WORD)}"
            else:
                self.h.run(300)
                self.check_looted()
        print(f"opened {len(chests)} chests of the treasure room")

    def check_looted(self):
        assert self.h.map_id == COLISEUM and self.h.party_xy == TREASURE_DOOR_FRONT, \
               f"out of the treasure room on map {self.h.map_id:#x} at {self.h.party_xy}"
        assert self.h.event_bit(LOOTED) and self.h.event_word(TREASURE_WORD) == 0, "the treasure room is not closed"

    def draft_espers(self, picks = (0, 3, 7)):
        """Take the magicite on the given pedestals; check the promoter sends the party to them first."""
        self.walk_to_promoter(loot = False)
        self.talk()
        assert not self.in_battle() and self.chunk() == 0, "the promoter started a chunk before the esper draft"

        before = self.espers()
        for number, pick in enumerate(picks, 1):
            x, _ = ESPER_PEDESTALS[pick]
            self.walk_to(x, UPPER_FLOOR_Y)
            self.h.hold("UP", frames = 8)       # face the pedestal
            self.h.run(10)
            if number == 1:
                self.h.press("A", hold = 4, wait = 90)
                self.shot("esper_card")
                self.h.press("A", hold = 4, wait = 90)
                self.shot("esper_choice")
                self.h.press("DOWN", hold = 4, wait = 20)
                self.talk()                     # "No": nothing is taken
                assert self.espers() == before, "declining a magicite took it"
            self.talk()                         # the card, "Yes", "received", and after the last pick the promoter's word
            assert self.espers() == before + number, f"esper {number} was not taken"
        self.h.run(60)
        self.shot("espers_drafted")
        # every pedestal is gone: nothing more to take
        for x, _ in ESPER_PEDESTALS[1:3]:
            self.walk_to(x, UPPER_FLOOR_Y)
            self.h.hold("UP", frames = 8)
            self.talk()
            self.walk_to(x, UPPER_FLOOR_Y)      # (with no pedestal in the way, "facing it" was a step)
        assert self.espers() == before + ESPER_PICKS, "a fourth esper could be taken"
        self.walk_to(*PROMOTER_FRONT)
        print(f"drafted {ESPER_PICKS} espers")

    def collect_awards(self, number, skills = None, known_before = None):
        """After a chunk: dialogs until the party menu opens, fill the party's fourth place, back in the hall."""
        roster_before = bin(self.core.read_u16(RECRUITED) & 0x3fff).count("1")
        espers_before = self.espers()
        frames = 0
        while self.h.program != "menu":
            assert frames < 60 * 60, f"awards {number}: the party menu never opened"
            self.h.press("A", hold = 4, wait = 20)
            frames += 24
        self.h.run(180)
        self.shot(f"awards{number}_lineup")
        if len(self.party()) < 4:
            # the newcomer is first on the bench: pick them up, carry them down to the party's free place
            self.keys("A,DOWN,DOWN,DOWN,RIGHT,A")
        for _ in range(5):
            self.keys("START")
            self.h.run(60)
            self.keys("A")
            self.h.run(120)
            if self.h.program != "menu":
                break
        assert self.h.program == "field", f"awards {number}: still in the {self.h.program}"
        self.h.run(300)

        recruited = self.core.read_u16(RECRUITED) & 0x3fff
        roster = bin(recruited).count("1")
        assert roster == roster_before + 1, f"awards {number}: roster went from {roster_before} to {roster}"
        assert self.core.read_u16(AVAILABLE) & 0x3fff == recruited
        assert self.h.event_word(CHARACTERS_AVAILABLE_WORD) == roster
        assert self.espers() == espers_before + 1, f"awards {number}: espers {espers_before} -> {self.espers()}"
        assert self.h.map_id == COLISEUM
        assert len(self.party()) == 4, f"awards {number}: party {self.party()}"
        self.check_sprites(f"awards {number}")
        if skills is not None:
            known = self.skills_known()
            capacity = {name : 8 * size for name, (_, size) in SKILLS_KNOWN.items()}
            assert known[MAGITEK_TEXT] == known_before[MAGITEK_TEXT] + skills.pop(MAGITEK_TEXT, 0), \
                   f"awards {number}: the magitek upgrade is {known[MAGITEK_TEXT]}"
            for name, count in skills.items():
                # (swdtechs and blitzes also come with levels: at least the grant, unless all are known)
                assert known[name] >= min(known_before[name] + count, capacity[name] - 1), \
                       f"awards {number}: {name} known {known_before[name]} -> {known[name]}, granted {count}"
            print(f"  skills known {known_before} -> {known}")
        levels = {character : self.core.read_u8(0x1608 + 37 * character)
                  for character in range(14) if recruited >> character & 1}
        print(f"  awards: roster {roster} (levels {levels}), espers {self.espers()}, party {self.party()}")
        return levels

    def check_sprites(self, when):
        """Everybody on the map is drawn: the game draws 23 objects, and the ones after that are there unseen."""
        there = [index for index in range(OBJECTS) if self.core.read_u8(OBJECT_FLAGS + OBJECT_SIZE * index) & OBJECT_EXISTS]
        assert len(there) <= SPRITES_DRAWN, f"{when}: {len(there)} objects on map {self.h.map_id:#x}, {SPRITES_DRAWN} are drawn"

    def fell_monsters(self):
        # some bosses outlast 1 hp and a mashed A button (Wrexsoul's SoulSavers revive for as long
        # as he stands, and Fight never picks him): hand every monster a death to be applied
        for slot in range(4, 10):
            if 0 < self.core.read_u16(HP + 2 * slot) < 0xffff:
                self.core.write_u8(STATUS_TO_SET + 2 * slot, self.core.read_u8(STATUS_TO_SET + 2 * slot) | WOUND)

    def upstairs(self):
        """From anywhere in the hall to the aisle of its upper floor (vendors stand in the other ways)."""
        x, y = self.h.party_xy
        if y > HEAD_ROW:
            self.walk_to(x, LOWER_ROW)
            self.walk_to(STAIRS_X, LOWER_ROW)
            self.walk_to(STAIRS_X, UPPER_ROW)
        elif y == BACK_ROW:
            self.walk_to(AISLE_X, BACK_ROW)
        self.walk_to(self.h.party_xy[0], UPPER_ROW)
        self.walk_to(AISLE_X, UPPER_ROW)

    def downstairs(self):
        if self.h.party_xy[1] > HEAD_ROW:
            self.walk_to(self.h.party_xy[0], LOWER_ROW)
            return
        self.upstairs()
        self.walk_to(STAIRS_X, UPPER_ROW)
        self.walk_to(STAIRS_X, LOWER_ROW)

    def through_door(self, key, to_map):
        for _ in range(6):
            if self.h.map_id == to_map:
                break
            self.h.hold(key, frames = 5)
            self.h.run(30)
        assert self.h.map_id == to_map, f"the door did not lead to map {to_map:#x}"
        self.h.run(200)

    def to_backstage(self):
        if self.h.map_id == BACKSTAGE:
            return
        self.upstairs()
        self.walk_to(AISLE_X, BACK_ROW)
        self.walk_to(*BACK_DOOR_FRONT)
        self.through_door("UP", BACKSTAGE)
        assert self.h.party_xy == BACKSTAGE_DOOR, f"backstage at {self.h.party_xy}"

    def to_hall(self):
        if self.h.map_id == COLISEUM:
            return
        self.walk_to(self.h.party_xy[0], BACKSTAGE_ROW)
        self.walk_to(BACKSTAGE_DOOR[0], BACKSTAGE_ROW)
        self.through_door("DOWN", COLISEUM)
        assert self.h.party_xy == BACK_DOOR_FRONT, f"back in the hall at {self.h.party_xy}"

    def walk_to_promoter(self, loot = True):
        self.to_hall()
        if loot and not self.h.event_bit(LOOTED):
            self.loot()     # he starts nothing before the party has been to the treasure room
        if self.h.party_xy[0] != PROMOTER_FRONT[0] or self.h.party_xy[1] < PROMOTER_FRONT[1]:
            self.upstairs()
            self.walk_to(*PROMOTER_FRONT)
        for _ in range(600):
            if self.h.party_xy[1] <= PROMOTER_FRONT[1]:
                break
            self.h.hold("UP", frames = 4)
        self.h.run(30)
        self.h.hold("UP", frames = 8)   # he is in the way: this only turns the party to face him
        self.h.run(10)
        assert self.h.party_xy == PROMOTER_FRONT, f"party at {self.h.party_xy}, not in front of the promoter"

    def mash(self, until, timeout):
        """Press A (pinning HP in battle) until until() holds; False on timeout."""
        was_in_battle = self.in_battle()
        frames = 0
        battle_frames = 0
        while frames < timeout:
            if until():
                return True
            now_in_battle = self.in_battle()
            if now_in_battle and not was_in_battle:
                self.battles.append(self.core.read_u16(FORMATION))
                print(f"  battle {len(self.battles)}: formation {self.battles[-1]}")
                battle_frames = 0
            if was_in_battle and not now_in_battle and len(self.scales) < len(self.battles):
                self.scales.append((None, []))      # over before its scale levels were read
                self.snapshots.append(None)
            was_in_battle = now_in_battle
            if now_in_battle:
                self.pin_hp()
                battle_frames += 8
                if len(self.scales) < len(self.battles) and battle_frames >= SCALES_READ_AT:
                    scales = tuple(self.core.read_u8(SCALE_LEVELS + i) for i in range(3))
                    levels = [self.core.read_u8(LEVEL + 2 * slot) for slot in range(4, 10)
                              if 0 < self.core.read_u16(MAX_HP + 2 * slot) < 0xffff]
                    self.scales.append((scales, levels))
                    self.snapshots.append(affixes.snapshot(self))
                if battle_frames > LONG_BATTLE:
                    self.fell_monsters()
            assert self.h.map_id != GAME_OVER_MAP, f"game over in battle {len(self.battles)}"
            self.h.press("A", hold = 4, wait = 4)
            frames += 8
        return False

def main():
    rom_path = sys.argv[1]
    shots = sys.argv[2] if len(sys.argv) > 2 else None
    plan = planned_packs(os.path.splitext(rom_path)[0] + ".txt")
    assert plan, "no Boss Rush section in the spoiler log: build the seed with -rush -sl"
    levels = planned_levels(os.path.splitext(rom_path)[0] + ".txt")
    starting_spells, skills = planned_roster(os.path.splitext(rom_path)[0] + ".txt")
    planned_affixes = affixes.planned(os.path.splitext(rom_path)[0] + ".txt")
    affixes_seen = 0

    run = Run(rom_path, shots)
    company = planned_marshal(os.path.splitext(rom_path)[0] + ".txt")
    if company is not None:
        from constants.rages import rage_id     # (an enemy's id is its rage's)
        start = FORMATION_ENEMIES + FORMATION_SIZE * MARSHAL_FORMATION + 2
        assert list(run.rom[start : start + 2]) == [rage_id[company]] * 2, \
               f"Marshal's company is {list(run.rom[start : start + 2])}, planned {company} ({rage_id[company]})"
        print(f"Marshal brings {company} x2, as planned")
    run.h.boot_to_game_start()
    run.h.run(600)
    assert run.h.map_id == COLISEUM, f"the game starts on map {run.h.map_id:#x}, not in the coliseum"
    run.check_starting_spells(starting_spells)
    run.draft()
    run.draft_espers()
    run.loot(planned = planned_treasure(os.path.splitext(rom_path)[0] + ".txt"))
    run.walk_to_promoter()

    for index, packs in enumerate(plan):
        final = index == len(plan) - 1
        print(f"chunk {index + 1}{' (final)' if final else ''}")
        met_before = len(run.battles)
        known_before = run.skills_known()
        if final:
            # the last battle leads into the ending: wait for the third battle to end
            done = lambda: len(run.battles) == met_before + len(packs) and not run.in_battle()
        else:
            done = lambda: run.chunk() == index + 1 and not run.in_battle()
        assert run.mash(done, timeout = 60 * 60 * 20), f"chunk {index + 1} did not finish"

        met = run.battles[met_before:]
        assert len(met) == len(packs), f"chunk {index + 1}: {len(met)} battles, expected {len(packs)}"
        for formation, pack in zip(met, packs):
            assert formation in pack_formations(run.rom, pack), \
                   f"chunk {index + 1}: met formation {formation}, expected pack {pack} {pack_formations(run.rom, pack)}"
        if levels is not None:
            # the level distortion (-1 to +2) is added to each monster after the scale level is set
            for number, ((scales, monsters), pack) in enumerate(zip(run.scales[met_before:], packs), 1):
                if pack == FINAL_KEFKA_PACK or scales is None:
                    continue    # final battles are not scaled
                assert scales == (levels[index],) * 3, \
                       f"chunk {index + 1} fight {number}: scale levels {scales}, expected {levels[index]}"
                veteran = planned_affixes[index][number - 1] is not None and "levels" in planned_affixes[index][number - 1].effect
                assert veteran or all(levels[index] - 1 <= level <= levels[index] + 2 for level in monsters), \
                       f"chunk {index + 1} fight {number}: monster levels {monsters} around {levels[index]}"
            print(f"  scale level {levels[index]}; monster levels",
                  [monsters for _, monsters in run.scales[met_before:]])
        # each fight's affix is what the log says of it, and a fight without one has none to be seen
        for number, (affix, battle, pack, formation) in enumerate(zip(planned_affixes[index], run.snapshots[met_before:], packs, met), 1):
            if battle is None:
                assert affix is None, f"chunk {index + 1} fight {number}: over before its affix could be checked"
                continue
            try:
                seen = affixes.check(affix, battle, run.rom, levels[index] if levels is not None else None, formation,
                                     scaled = levels is not None and pack != FINAL_KEFKA_PACK)
            except AssertionError as error:
                raise AssertionError(f"chunk {index + 1} fight {number}: {error}") from None
            if affix is not None:
                affixes_seen += 1
                print(f"  fight {number}: {affix.title} ({affix.effect}): {seen}")
        run.shot(f"chunk{index + 1}")
        if not final:
            run.collect_awards(index + 1, skills[index], known_before)
            run.walk_to_promoter()

    # the ending's first scene plays where the final battle was fought
    run.h.run(1200)
    run.shot("ending")
    assert run.h.map_id == FINAL_ROOM, f"after the final battle: map {run.h.map_id:#x}, not the ending"
    assert affixes_seen == sum(1 for chunk in planned_affixes for affix in chunk if affix is not None)
    print(f"OK: {len(run.battles)} battles in {len(plan)} chunks, as planned" +
          (f", {affixes_seen} of them with the affix the log gives it" if affixes_seen else ""))

if __name__ == "__main__":
    main()
