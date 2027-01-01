"""Check the Boss Rush treasure room: its chests, its limit of fifteen, and its door.

The promoter has to send the party there first.  Then, from one saved state:
- a visit cut short: two chests (one with several of a supply in it, if the seed
  has one), each holding what the spoiler log says; the way out asks first, and
  "Not yet" puts the party back in the room; "Leave" puts it in the hall;
- a full visit: fifteen chests, after which the party is shown out.
Either way the door stays shut afterwards, and the promoter starts the round.

    python3 wc.py -i vanilla.smc -o seed.smc -rush -sl
    python3 tools/playtest/boss_rush_treasure.py seed.smc [shot_dir]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from boss_rush import treasure, treasure_room as room
from tools.playtest import boss_rush_run as rush
from tools.playtest.boss_rush_staff import Staff

NOT_YET, LEAVE = range(2)       # the choices at the way out

class Looter(Staff):
    def step_out(self):
        """From anywhere in the room onto the step out of it, where the party is asked."""
        if self.h.party_xy[0] != room.DOOR_X or self.h.party_xy[1] < room.LAST_ROW:
            self.walk_to(self.h.party_xy[0], room.LAST_ROW)
            self.walk_to(room.DOOR_X, room.LAST_ROW)
        for _ in range(8):
            if self.h.dialog_open:
                break
            self.h.hold("DOWN", frames = 5)
            self.h.run(30)
        assert self.h.dialog_open and self.h.party_xy == room.EXIT, f"nobody asks at the way out ({self.h.party_xy})"

    def check_shut(self):
        """The door in the hall says no, and the promoter no longer sends the party to it."""
        self.check_looted()
        for _ in range(4):
            if self.h.dialog_open:
                break
            self.h.hold("UP", frames = 5)
            self.h.run(30)
        assert self.h.dialog_open, "the shut door says nothing"
        self.finish()
        self.h.run(120)
        assert self.h.map_id == rush.COLISEUM, f"the shut door led to map {self.h.map_id:#x}"
        self.walk_to(self.h.party_xy[0], rush.BACK_ROW)

        self.walk_to_promoter(loot = False)
        self.h.press("A", hold = 4, wait = 60)
        self.choose(1)          # "Not yet": a question only the round's own dialog asks
        self.finish()

def main():
    rom_path = sys.argv[1]
    shots = sys.argv[2] if len(sys.argv) > 2 else None
    planned = rush.planned_treasure(os.path.splitext(rom_path)[0] + ".txt")
    assert [len(row) for row in planned] == [treasure.CHESTS] * len(treasure.ROWS), \
           "no treasure room in the spoiler log: build the seed with -rush -sl"

    run = Looter(rom_path, shots)
    run.h.boot_to_game_start()
    run.h.run(600)
    run.draft()
    run.draft_espers()

    run.walk_to_promoter(loot = False)
    run.talk()
    run.h.run(300)
    assert not run.in_battle() and run.chunk() == 0, "the promoter started the round before the treasure room"
    print("the promoter sends the party to the treasure room")
    before = run.h.save_state()

    # a short visit
    several = [(row, number) for row, chests in enumerate(planned) for number, (_, count) in enumerate(chests) if count > 1]
    chests = [(0, 0)] + (several[:1] or [(4, 9)])
    run.loot(chests, planned)
    run.shot("treasure_room")
    run.step_out()
    run.choose(NOT_YET)
    run.finish()
    assert run.h.map_id == rush.TREASURE_ROOM and run.h.party_xy == room.ARRIVAL, \
           f"'Not yet' left the party on map {run.h.map_id:#x} at {run.h.party_xy}"
    run.loot([(2, 9)], planned)     # (the room still counts)
    run.step_out()
    run.choose(LEAVE)
    run.h.run(300)
    run.check_shut()
    print(f"left after {len(chests) + 1} chests: the door is shut")

    # a full visit
    run.h.load_state(before)
    run.loot(planned = planned)
    run.check_shut()
    print(f"shown out after {treasure.PICKS} chests: the door is shut")
    print("OK: the treasure room holds what the log says, and lets a party open no more than its share")

if __name__ == "__main__":
    main()
