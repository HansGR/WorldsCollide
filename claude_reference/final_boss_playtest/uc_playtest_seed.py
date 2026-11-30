"""a playtest seed: wc.py with an npc on the airship deck (map 0x06, at 15, 4) who heals the party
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



# wc.py's main, with the patch once the rom is loaded (modules write to it as they are imported)
import args
import log
from memory.memory import Memory
memory = Memory()
from data.data import Data
data = Data(memory.rom, args)
patch()
from event.events import Events
events = Events(memory.rom, args, data)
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
