"""a playtest seed: wc.py with every character recruited from the start and an npc on the airship deck (map 0x06, at 15, 4) who heals the party
and starts the final boss's fight (the last tier alone, its own background, no game over).
run from a WorldsCollide checkout with wc.py's arguments"""
import sys, os
sys.path.insert(0, os.getcwd())
PACK, FORMATION, BACKGROUND = 0x1ff, 0x202, 0x36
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
open(args.output_file, "wb").write(rom)
