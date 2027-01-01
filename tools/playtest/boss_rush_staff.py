"""Check the Boss Rush staff: the trainer's level sync switch (backstage) and the manager's lineup menu.

Plays four chunks of a seed with the cheating party of boss_rush_run.py.  A
character on the bench is set back to level 5 by hand, twice:

- with the trainer told to leave the reserves be, they are still level 5
  after the next chunk;
- with the trainer back at work, the next chunk's awards raise them to about
  the roster's average, without filling their hp and mp.

In between the manager is asked for the lineup menu, which has to open and
hand the same party back.

    python3 wc.py -i vanilla.smc -o seed.smc -rush -sl
    python3 tools/playtest/boss_rush_staff.py seed.smc
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.playtest import boss_rush_run as rush
from tools.playtest import harness

MANAGER_FRONT = (20, 12)        # event/boss_rush.py: the manager stands one row up, in the counter's notch
TRAINER_FRONT = (54, 18)        # backstage: the trainer stands one column to the right
LEVEL_SYNC_OFF = 0x6d8          # data.npc_bit.BOSS_RUSH_LEVEL_SYNC_OFF
LEVEL = 0x1608                  # per character, 37 bytes apart
HP, MP = 0x1609, 0x160d         # current, per character, 37 bytes apart
SET_BACK_TO = 5
SPARRING, STUDY, ABOUT_THE_RESERVES = range(3)     # the trainer's menu
TIRED_HP, TIRED_MP = 7, 3

class Staff(rush.Run):
    def level(self, character):
        return self.core.read_u8(LEVEL + 37 * character)

    def roster(self):
        recruited = self.core.read_u16(rush.RECRUITED) & 0x3fff
        return [character for character in range(14) if recruited >> character & 1]

    def bench(self):
        return [character for character in self.roster() if character not in self.party()]

    def face(self, front, facing = "UP"):
        """Stand on a tile of the hall or of the back room (whichever the party is in), turned to whoever is there."""
        if self.h.map_id == rush.BACKSTAGE:
            row = rush.BACKSTAGE_ROW
            self.walk_to(self.h.party_xy[0], row)
        elif front[1] > rush.HEAD_ROW:
            row = rush.LOWER_ROW
            self.downstairs()
        else:
            row = rush.UPPER_ROW
            self.upstairs()
        self.walk_to(front[0], row)
        self.walk_to(*front)
        self.h.hold(facing, frames = 8)
        self.h.run(10)

    def face_trainer(self):
        self.to_backstage()
        self.face(TRAINER_FRONT, "RIGHT")

    def choose(self, choice):
        """Page through the dialog that is up until its choices show, then pick one (from 0)."""
        assert self.h.dialog_open, "no dialog to answer"
        for _ in range(20):
            self.h.run(60)
            if self.h.dialog_choice[1] > 0:
                break
            self.h.press("A", hold = 4, wait = 20)
        assert self.h.dialog_choice[1] >= choice > -1 and self.h.dialog_choice[1] > 0, "the dialog offered no such choice"
        for _ in range(40):             # the cursor does not move while the text is still being written
            if self.h.dialog_choice[0] == choice:
                break
            self.h.press("DOWN", hold = 4, wait = 20)
        assert self.h.dialog_choice[0] == choice, f"the cursor is on choice {self.h.dialog_choice[0]}, not {choice}"
        self.h.press("A", hold = 4, wait = 30)
        # the game leaves the count of choices standing: clear it, or a dialog that follows
        # would seem to show its choices before it has
        self.core.write_u8(harness.DIALOG_CHOICE + 1, 0)

    def answer(self, *choices):
        """Talk to whoever the party faces and pick a choice (from 0) in each dialog that follows."""
        self.h.press("A", hold = 4, wait = 60)
        assert self.h.dialog_open, "nobody answered"
        for choice in choices:
            self.choose(choice)

    def finish(self, quiet = 45):
        """Page through the dialogs that are up, and those that follow, without starting a conversation."""
        closed = 0
        for _ in range(3600):
            if self.h.dialog_open:
                closed = 0
                self.h.press("A", hold = 4, wait = 20)
            else:
                closed += 1
                self.h.run(1)
            if closed > quiet:
                return
        raise AssertionError("the dialogs never ended")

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
    run.face_trainer()
    run.answer(ABOUT_THE_RESERVES, 1)
    run.finish()
    assert run.h.event_bit(LEVEL_SYNC_OFF), "the trainer did not switch the level sync off"
    run.core.write_u8(LEVEL + 37 * reserve, SET_BACK_TO)
    run.core.write_u16(HP + 37 * reserve, TIRED_HP)
    run.core.write_u16(MP + 37 * reserve, TIRED_MP)
    run.walk_to_promoter()
    run.fight_chunk(3)
    assert run.level(reserve) == SET_BACK_TO, f"sync off, but the reserve went to level {run.level(reserve)}"
    print(f"level sync off: the reserve stayed at level {SET_BACK_TO}")

    # ... and to start again (the second choice of the other dialog)
    run.face_trainer()
    run.answer(ABOUT_THE_RESERVES, 1)
    run.finish()
    assert not run.h.event_bit(LEVEL_SYNC_OFF), "the trainer did not switch the level sync back on"

    # the manager: the lineup menu opens, and leaving it as it is changes nothing
    party = run.party()
    run.to_hall()
    run.face(MANAGER_FRONT)
    run.answer(0)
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
    benched = len(run.bench())
    run.walk_to_promoter()
    run.fight_chunk(4)
    level = run.level(reserve)
    # the roster's average counts the reserve itself: at least what it is if every reserve were as far back
    least = (len(party_levels) * min(party_levels) + benched * SET_BACK_TO) // (len(party_levels) + benched)
    assert least <= level <= max(run.level(character) for character in run.party()), \
           f"sync on: the reserve is level {level}, the party was {party_levels} with {benched} in reserve"
    print(f"level sync on: the reserve went from level {SET_BACK_TO} to {level} (party {party_levels})")
    hp, mp = run.core.read_u16(HP + 37 * reserve), run.core.read_u16(MP + 37 * reserve)
    assert (hp, mp) == (TIRED_HP, TIRED_MP), f"the bench rested: hp {TIRED_HP} -> {hp}, mp {TIRED_MP} -> {mp}"
    print(f"... and is as tired as before: hp {hp}, mp {mp}")
    print("OK")

if __name__ == "__main__":
    main()
