"""a playtest seed: wc.py with every character recruited from the start and an npc on the airship deck (map 0x06, at 15, 4) who heals the party
and starts the final boss's fight (the last tier alone, its own background, no game over), and a second (at 17, 4) who asks for the
final battle's order of the party and starts it at its third tier (Girl and Sleep), from where it goes on to the final boss.
run from a WorldsCollide checkout with wc.py's arguments"""
import sys, os
sys.path.insert(0, os.getcwd())
PACK, FORMATION, BACKGROUND = 0x1ff, 0x202, 0x36
TIER3_PACK, TIER3_FORMATION, TIER3_BACKGROUND = 0x1fe, 0x201, 0x35
TIERS_SONG, AIRSHIP_SONG = 0x3b, 0x35
EVENT_PACKS = 0xf5000

def patch():
    from event.events import Events
    original_mod = Events.mod
    def mod(self):
        events = original_mod(self)
        from memory.space import Bank, Write
        from data.npc import NPC
        import instruction.field as field
        from instruction.field.functions import HEAL_PARTY_HP_MP_STATUS
        import data.direction as direction
        src = [
            field.Call(HEAL_PARTY_HP_MP_STATUS),
            field.InvokeBattle(PACK, background = BACKGROUND, check_game_over = False),
            field.Call(HEAL_PARTY_HP_MP_STATUS),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "playtest: final boss npc")
        npc = NPC()
        npc.x, npc.y = 15, 4
        npc.sprite, npc.palette = 22, 3
        npc.direction = direction.DOWN
        npc.set_event_address(space.start_address)
        self.maps.append_npc(0x06, npc)

        # the order screen lists the characters who are in a party, twelve at the most (as in
        # kefka's tower, where everyone is in one of three). so up to eight of those who are not
        # in the party are put in the second and third parties for it, lowest first, and taken
        # out again after the battle. (how many have been put: one event bit for each)
        import data.event_bit as event_bit
        OTHERS = 8
        put = [event_bit.multipurpose_map(index) for index in range(OTHERS)]
        room, third = event_bit.multipurpose_map(OTHERS), event_bit.multipurpose_map(OTHERS + 1)
        # (a place for one more: is there room, and is it in the third party)
        place = [field.ClearEventBit(third)]
        for index, bit in enumerate(put):
            place += [field.BranchIfEventBitClear(bit, f"PLACE_{index}")]
        place += [field.ClearEventBit(room), field.Return()]
        for index, bit in enumerate(put):
            place += [f"PLACE_{index}", field.SetEventBit(bit), field.SetEventBit(room)]
            place += [field.SetEventBit(third)] if index >= 4 else []
            place += [field.Return()]
        place = Write(Bank.CC, place, "playtest: a place in the second or third party").start_address

        src = [field.Call(HEAL_PARTY_HP_MP_STATUS)]
        src += [field.ClearEventBit(bit) for bit in put]
        for character in range(self.characters.CHARACTER_COUNT):
            src += [
                field.BranchIfCharacterInParty(character, f"NEXT_{character}"),
                field.Call(place),
                field.BranchIfEventBitClear(room, f"NEXT_{character}"),
                field.CreateEntity(character),              # (the screen lists those who have one)
                field.BranchIfEventBitSet(third, f"THIRD_{character}"),
                field.AddCharacterToParty(character, 2),
                field.Branch(f"NEXT_{character}"),
                f"THIRD_{character}",
                field.AddCharacterToParty(character, 3),
                f"NEXT_{character}",
            ]
        src += [
            field.InvokeFinalLineup(),
            # the tiers' music is one song, which the first tier's formation starts and which goes
            # through its movements by itself, whatever the tier: here it starts with the battle
            field.StartSong(TIERS_SONG),
            field.InvokeBattle(TIER3_PACK, background = TIER3_BACKGROUND, check_game_over = False),
            field.StartSong(AIRSHIP_SONG),
        ]
        for character in range(self.characters.CHARACTER_COUNT):
            src += [
                field.BranchIfCharacterInParty(character, f"KEPT_{character}"),
                field.AddCharacterToParty(character, 0),
                field.DeleteEntity(character),
                f"KEPT_{character}",
            ]
        src += [
            field.Call(HEAL_PARTY_HP_MP_STATUS),
            field.FadeInScreen(),           # (the order screen left the map faded out, and the battle brings it back as it was)
            field.Return(),
        ]
        space = Write(Bank.CC, src, "playtest: final battle from its third tier npc")
        print("playtest: the third tier npc's script is at %06x" % space.start_address)
        npc = NPC()
        npc.x, npc.y = 17, 4
        npc.sprite, npc.palette = 21, 1
        npc.direction = direction.DOWN
        npc.set_event_address(space.start_address)
        self.maps.append_npc(0x06, npc)

        # the battle is the final battle's four tiers (it goes on to the next tier when a tier's
        # monsters are dead, with the party from the order) only when it starts with the first
        # tier's formation: here also when it starts with the third's
        from memory.space import Reserve, Read
        import instruction.asm as asm
        TIERS_START, TIERS_END = 0x22428, 0x22434     # lda $11e0 / cmp #$01d7 / sep #$30 / bne / stz $3ee0
        assert Read(TIERS_START, TIERS_END) == list(bytes.fromhex("ade011c9d701e230d0039ce03e"))
        formation, not_the_tiers, FIRST_TIER = 0x11e0, 0x3ee0, 0x1d7
        tiers = Write(Bank.F0, [
            asm.LDA(formation, asm.ABS),
            asm.CMP(FIRST_TIER, asm.IMM16),
            asm.BEQ("TIERS"),
            asm.CMP(TIER3_FORMATION, asm.IMM16),
            asm.BEQ("TIERS"),
            asm.A8(), asm.XY8(),
            asm.RTL(),
            "TIERS",
            asm.A8(), asm.XY8(),
            asm.STZ(not_the_tiers, asm.ABS),
            asm.RTL(),
        ], "playtest: the final battle's tiers from the third")
        Reserve(TIERS_START, TIERS_END, "playtest: is it the final battle's tiers", asm.NOP()).write(
            asm.JSL(tiers.start_address_snes))
        # and what is drawn asks the same of the formation: in the tiers the monsters' sprites are
        # not shown (the statue is the background), nor the next tier's until it has scrolled in
        SHOWN_START, SHOWN_END = 0x11333, 0x11338       # ldx $11e0 / cpx #$01d7 (then bne)
        assert Read(SHOWN_START, SHOWN_END) == list(bytes.fromhex("aee011e0d701"))
        # (the first tier's also takes the monsters out of what can be aimed at, until its
        # opening has played: not here)
        tiers_drawn, monsters_shown = 0x6282, 0xe9e6
        shown = Write(Bank.F0, [
            asm.LDX(formation, asm.ABS),
            asm.CPX(TIER3_FORMATION, asm.IMM16),
            asm.BNE("NOT_THE_THIRD"),
            asm.INC(tiers_drawn, asm.ABS),
            asm.STZ(monsters_shown, asm.ABS),
            "NOT_THE_THIRD",
            asm.CPX(FIRST_TIER, asm.IMM16),
            asm.RTL(),
        ], "playtest: the final battle's tiers from the third, as drawn")
        Reserve(SHOWN_START, SHOWN_END, "playtest: is it the final battle's tiers, as drawn", asm.NOP()).write(
            asm.JSL(shown.start_address_snes))
        return events
    Events.mod = mod

    # every character recruited from the start (the flags' starting party is the party; the
    # others wait on the airship, at the party's average level with -sal). their own events
    # still offer them: nobody plays these seeds through
    from event.start import Start
    original_start_party_mod = Start.start_party_mod
    def start_party_mod(self):
        original_start_party_mod(self)
        from memory.space import Bank, Write
        import instruction.field as field
        from instruction.field.custom import RecruitCharacter
        from event.event import RewardType
        party = [reward.id for reward in self.rewards if reward.type == RewardType.CHARACTER]
        src = [field.Call(self.start_party)]
        for character in range(self.characters.CHARACTER_COUNT):
            if character not in party:
                src += [RecruitCharacter(character)]
        src += [field.Return()]
        self.start_party = Write(Bank.CC, src, "playtest: everyone recruited").start_address
    Start.start_party_mod = start_party_mod



# wc.py's main, with the patch once the rom is loaded (modules write to it as they are imported)
import args

# more for the party to start with than -si takes (30 kinds): relics, and the best of the rest
EXTRA_ITEMS = {
    # relics
    201: 4, 195: 8, 220: 4, 219: 4, 202: 4,     # hero ring, earrings, safety bit, memento ring, ribbon
    206: 4, 216: 2, 211: 2, 209: 4, 224: 4,     # economizer, gem box, offering, genji glove, marvel shoes
    203: 4, 204: 4, 196: 4, 210: 4, 187: 4,     # muscle belt, crystal orb, atlas armlet, hyper wrist, wall ring
    180: 4, 192: 4, 190: 2, 213: 2, 208: 2,     # white cape, zephyr cape, true knight, black belt, gauntlet
    218: 2, 193: 4, 226: 2, 212: 4, 227: 2,     # merit award, czarina ring, gale hairpin, beads, sniper sight
    191: 2, 186: 4, 188: 4, 225: 2,             # dragoonboots, runningshoes, cherub down, back guard
    # helmets, shields, armor
    129: 4, 120: 4, 128: 2, 122: 4, 121: 4, 127: 4,     # genji helmet, red cap, cat hood, circlet, mystery veil, oath veil
    100: 4, 103: 2, 104: 4, 94: 4, 148: 4,              # genji, paladin, force and aegis shields, force armor
    # weapons
    28: 2, 9: 2, 24: 2, 35: 2, 33: 2, 60: 2, 82: 1, 89: 2, 76: 2, 50: 2,
    # atma weapon, valiantknife, excalibur, aura lance, pearl lance, magus rod, fixed dice, tiger fangs, wing edge, sky render
}
# and every esper (the flag takes 21 at the most)
args.starting_espers_min = args.starting_espers_max = 27
StartingItem = type(args.start_items_list[0])           # (a class of the flags' own, which -si made one of)
flag_items = list(args.start_items_list)
for item, count in EXTRA_ITEMS.items():
    args.start_items_list.append(StartingItem(item, count, count))
import log
from memory.memory import Memory
memory = Memory()
from data.data import Data
data = Data(memory.rom, args)
patch()
from event.events import Events
events = Events(memory.rom, args, data)
args.start_items_list = flag_items      # (the menu that lists the flags has no room for a line for each of the others)
from menus.menus import Menus
menus = Menus(data.characters, data.dances, data.rages, data.enemies)
from battle import Battle
battle = Battle()
from settings import Settings
settings = Settings()
from bug_fixes import BugFixes
bug_fixes = BugFixes()
data.write()
memory.write()


rom = bytearray(open(args.output_file, "rb").read())
at = EVENT_PACKS + (PACK - 0x100) * 4
rom[at:at + 4] = (FORMATION.to_bytes(2, "little")) * 2
at = EVENT_PACKS + (TIER3_PACK - 0x100) * 4
rom[at:at + 4] = (TIER3_FORMATION.to_bytes(2, "little")) * 2
open(args.output_file, "wb").write(rom)
