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

    python3 wc.py -i vanilla.smc -o seed.smc -brush -sl
    python3 tools/playtest/boss_rush_run.py seed.smc [shot_dir]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.playtest.harness import Harness
from data.bosses import name_pack

COLISEUM = 0x19d
FINAL_ROOM = 0x164          # the final battle is fought, and the ending begins, here
GAME_OVER_MAP = 0x003
PROMOTER_FRONT = (23, 6)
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

    def fell_monsters(self):
        # some bosses outlast 1 hp and a mashed A button (Wrexsoul's SoulSavers revive for as long
        # as he stands, and Fight never picks him): hand every monster a death to be applied
        for slot in range(4, 10):
            if 0 < self.core.read_u16(HP + 2 * slot) < 0xffff:
                self.core.write_u8(STATUS_TO_SET + 2 * slot, self.core.read_u8(STATUS_TO_SET + 2 * slot) | WOUND)

    def walk_to_promoter(self):
        for _ in range(600):
            if self.h.party_xy[1] <= PROMOTER_FRONT[1]:
                break
            self.h.hold("UP", frames = 4)
        self.h.run(30)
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
            was_in_battle = now_in_battle
            if now_in_battle:
                self.pin_hp()
                battle_frames += 8
                if len(self.scales) < len(self.battles) and battle_frames >= SCALES_READ_AT:
                    scales = tuple(self.core.read_u8(SCALE_LEVELS + i) for i in range(3))
                    levels = [self.core.read_u8(LEVEL + 2 * slot) for slot in range(4, 10)
                              if 0 < self.core.read_u16(MAX_HP + 2 * slot) < 0xffff]
                    self.scales.append((scales, levels))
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
    assert plan, "no Boss Rush section in the spoiler log: build the seed with -brush -sl"
    levels = planned_levels(os.path.splitext(rom_path)[0] + ".txt")

    run = Run(rom_path, shots)
    run.h.boot_to_game_start()
    run.h.run(600)
    assert run.h.map_id == COLISEUM, f"the game starts on map {run.h.map_id:#x}, not in the coliseum"
    run.draft()
    run.walk_to_promoter()

    for index, packs in enumerate(plan):
        final = index == len(plan) - 1
        print(f"chunk {index + 1}{' (final)' if final else ''}")
        met_before = len(run.battles)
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
                assert all(levels[index] - 1 <= level <= levels[index] + 2 for level in monsters), \
                       f"chunk {index + 1} fight {number}: monster levels {monsters} around {levels[index]}"
            print(f"  scale level {levels[index]}; monster levels",
                  [monsters for _, monsters in run.scales[met_before:]])
        run.shot(f"chunk{index + 1}")

    # the ending's first scene plays where the final battle was fought
    run.h.run(1200)
    run.shot("ending")
    assert run.h.map_id == FINAL_ROOM, f"after the final battle: map {run.h.map_id:#x}, not the ending"
    print(f"OK: {len(run.battles)} battles in {len(plan)} chunks, as planned")

if __name__ == "__main__":
    main()
