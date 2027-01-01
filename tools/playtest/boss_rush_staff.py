"""Check the Boss Rush hall's staff: the trainer's level sync switch and the manager's lineup menu.

Plays four chunks of a seed with the cheating party of boss_rush_run.py.  A
character on the bench is set back to level 5 by hand, twice:

- with the trainer told to leave the reserves be, they are still level 5
  after the next chunk;
- with the trainer back at work, the next chunk's awards raise them to about
  the roster's average, without filling their hp and mp.

In between the manager is asked for the lineup menu, which has to open and
hand the same party back.

    python3 wc.py -i vanilla.smc -o seed.smc -brush -sl
    python3 tools/playtest/boss_rush_staff.py seed.smc
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.playtest import boss_rush_run as rush

MANAGER_FRONT = (20, 12)        # event/boss_rush.py: the staff stand one row up
TRAINER_FRONT = (26, 12)
HALL_ROW = 12                   # a row of the lower hall that is clear from wall to wall
LEVEL_SYNC_OFF = 0x6d8          # data.npc_bit.BOSS_RUSH_LEVEL_SYNC_OFF
LEVEL = 0x1608                  # per character, 37 bytes apart
HP, MP = 0x1609, 0x160d         # current, per character, 37 bytes apart
SET_BACK_TO = 5
TIRED_HP, TIRED_MP = 7, 3

class Staff(rush.Run):
    def level(self, character):
        return self.core.read_u8(LEVEL + 37 * character)

    def roster(self):
        recruited = self.core.read_u16(rush.RECRUITED) & 0x3fff
        return [character for character in range(14) if recruited >> character & 1]

    def bench(self):
        return [character for character in self.roster() if character not in self.party()]

    def face(self, front):
        self.walk_to(self.h.party_xy[0], HALL_ROW)
        self.walk_to(*front)
        self.h.hold("UP", frames = 8)
        self.h.run(10)

    def answer(self, second):
        """Talk to whoever the party faces and pick the first or the second choice."""
        self.h.press("A", hold = 4, wait = 60)
        assert self.h.dialog_open, "nobody answered"
        for _ in range(20):             # page on until the choices are up
            self.h.run(60)
            if self.h.dialog_choice[1] > 0:
                break
            self.h.press("A", hold = 4, wait = 20)
        assert self.h.dialog_choice[1] > 0, "the dialog offered no choice"
        if second:
            self.h.press("DOWN", hold = 4, wait = 20)
            assert self.h.dialog_choice[0] == 1
        self.h.press("A", hold = 4, wait = 30)

    def fight_chunk(self, number):
        assert self.mash(lambda: self.chunk() == number and not self.in_battle(), timeout = 60 * 60 * 20), \
               f"chunk {number} did not finish"
        self.collect_awards(number)

def main():
    run = Staff(sys.argv[1])
    run.h.boot_to_game_start()
    run.h.run(600)
    run.draft()
    run.draft_espers()
    run.walk_to_promoter()
    run.fight_chunk(1)
    run.walk_to_promoter()
    run.fight_chunk(2)
    assert len(run.bench()) == 1
    reserve = run.bench()[0]

    # the trainer is told to stop
    run.face(TRAINER_FRONT)
    run.answer(second = True)
    run.talk()
    assert run.h.event_bit(LEVEL_SYNC_OFF), "the trainer did not switch the level sync off"
    run.core.write_u8(LEVEL + 37 * reserve, SET_BACK_TO)
    run.core.write_u16(HP + 37 * reserve, TIRED_HP)
    run.core.write_u16(MP + 37 * reserve, TIRED_MP)
    run.walk_to(rush.PROMOTER_FRONT[0], HALL_ROW)
    run.walk_to_promoter()
    run.fight_chunk(3)
    assert run.level(reserve) == SET_BACK_TO, f"sync off, but the reserve went to level {run.level(reserve)}"
    print(f"level sync off: the reserve stayed at level {SET_BACK_TO}")

    # ... and to start again (the second choice of the other dialog)
    run.face(TRAINER_FRONT)
    run.answer(second = True)
    run.talk()
    assert not run.h.event_bit(LEVEL_SYNC_OFF), "the trainer did not switch the level sync back on"

    # the manager: the lineup menu opens, and leaving it as it is changes nothing
    party = run.party()
    run.face(MANAGER_FRONT)
    run.answer(second = False)
    assert run.core.run_until(lambda core: run.h.program == "menu", timeout = 600) is not None
    run.h.run(180)
    run.keys("START")
    run.h.run(60)
    run.keys("A")
    assert run.core.run_until(lambda core: run.h.program == "field", timeout = 600) is not None
    run.h.run(300)
    assert run.party() == party and run.h.map_id == rush.COLISEUM
    print("manager: lineup menu opened and closed, party unchanged")

    party_levels = [run.level(character) for character in run.party()]
    run.walk_to(rush.PROMOTER_FRONT[0], HALL_ROW)
    run.walk_to_promoter()
    run.fight_chunk(4)
    level = run.level(reserve)
    assert min(party_levels) - 2 <= level <= max(run.level(character) for character in run.party()), \
           f"sync on: the reserve is level {level}, the party was {party_levels}"
    print(f"level sync on: the reserve went from level {SET_BACK_TO} to {level} (party {party_levels})")
    hp, mp = run.core.read_u16(HP + 37 * reserve), run.core.read_u16(MP + 37 * reserve)
    assert (hp, mp) == (TIRED_HP, TIRED_MP), f"the bench rested: hp {TIRED_HP} -> {hp}, mp {TIRED_MP} -> {mp}"
    print(f"... and is as tired as before: hp {hp}, mp {mp}")
    print("OK")

if __name__ == "__main__":
    main()
