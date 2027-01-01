"""Check that a Boss Rush party's condition carries between the fights of a chunk.

In the first fight statuses are handed out the engine's own way (as "status to
set"), one character is marked as having summoned, and one as blown out of the
party (BabaBreath).  Then:

- the statuses and the spent esper are there at the start of fights 2 and 3,
- nobody has left the party after the chunk,
- the first fight of the next chunk starts clean.

    python3 wc.py -i vanilla.smc -o seed.smc -brush -sl
    python3 tools/playtest/boss_rush_carry.py seed.smc
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.playtest import boss_rush_run as rush

STATUS = (0x3ee4, 0x3ee5, 0x3ef8, 0x3ef9)       # in-battle status bytes 1-4, per entity, two bytes apart
TO_SET = (0x3dd4, 0x3dd5, 0x3de8, 0x3de9)       # statuses the engine applies next
ESPER_USED = 0x3f2e                             # battle slot bits
LEAVES_PARTY = 0x3a88                           # battle slot bits: out of the party after this battle
FIGHT_WORD = 0                                  # data.event_word.BOSS_RUSH_FIGHT

WOUND = 0x80                                    # status byte 1
MUTE, IMAGE = 0x08, 0x04                        # status byte 2
REGEN, SLOW, HASTE, SHELL, SAFE, REFLECT = 0x02, 0x04, 0x08, 0x20, 0x40, 0x80   # status byte 3
LIFE_3 = 0x04                                   # status byte 4

# (battle slot, status byte index, bits) handed out in the first fight
GIVEN = [
    (0, 1, MUTE), (0, 2, SHELL | SAFE),
    (1, 2, REFLECT), (1, 3, LIFE_3),
    (2, 2, REGEN),
]
# statuses a fight may well change by itself (Whelk slows; Image goes when it makes an attack miss):
# given, not asserted
GIVEN_UNCHECKED = [(0, 2, HASTE), (2, 2, SLOW), (2, 1, IMAGE)]
SUMMONER = 0x01                                 # slot 0
BLOWN_AWAY = 0x02                               # slot 1

class Carry(rush.Run):
    def status(self, slot, byte):
        return self.core.read_u8(STATUS[byte] + 2 * slot)

    def start_fight(self):
        for _ in range(400):
            if self.in_battle():
                break
            self.h.press("A", hold = 4, wait = 20)
        assert self.in_battle(), "no battle started"
        self.h.run(60)      # the statuses a battle starts with are on by now, and no enemy has acted

    def win(self):
        # pin hp only: the full run's cheat keeps Life 3 on, which is one of the things under test
        frames = 0
        while self.in_battle():
            assert frames < 60 * 180, "battle did not end"
            for slot in range(4):
                max_hp = self.core.read_u16(rush.MAX_HP + 2 * slot)
                if 0 < max_hp < 0xffff:
                    self.core.write_u16(rush.HP + 2 * slot, max_hp)
            for slot in range(4, 10):
                if 1 < self.core.read_u16(rush.HP + 2 * slot) < 0xffff:
                    self.core.write_u16(rush.HP + 2 * slot, 1)
            self.h.press("A", hold = 4, wait = 4)
            frames += 8
            if self.in_battle():
                self.left_with = {slot : [self.status(slot, byte) for byte in range(4)] for slot in range(3)}

    def check_carried(self, fight):
        # what a character still had when the last fight ended is what has to be back:
        # a boss may have taken a status off, and being killed takes off all of them
        checked = 0
        for slot, byte, bits in GIVEN:
            expected = self.left_with[slot][byte] & bits
            have = self.status(slot, byte)
            assert have & expected == expected, \
                   f"fight {fight}: slot {slot} status byte {byte + 1} is {have:02x}, expected {expected:02x} carried"
            checked += bin(expected).count("1")
        assert checked >= 3, f"fight {fight}: only {checked} statuses were left to carry: try another seed"
        for slot in range(3):
            if self.left_with[slot][0] & WOUND:
                assert self.status(slot, 0) & WOUND, f"fight {fight}: slot {slot} was dead and is not"
        assert self.core.read_u8(ESPER_USED) & SUMMONER, f"fight {fight}: the spent esper is available again"
        print(f"fight {fight}: {checked} statuses and the spent esper carried")

def main():
    run = Carry(sys.argv[1])
    run.h.boot_to_game_start()
    run.h.run(600)
    run.draft()
    run.draft_espers()
    run.walk_to_promoter()
    party = run.party()

    run.start_fight()
    assert run.h.event_word(FIGHT_WORD) == 1
    for slot, byte, bits in GIVEN + GIVEN_UNCHECKED:
        address = TO_SET[byte] + 2 * slot
        run.core.write_u8(address, run.core.read_u8(address) | bits)
    run.core.write_u8(ESPER_USED, run.core.read_u8(ESPER_USED) | SUMMONER)
    run.core.write_u8(LEAVES_PARTY, run.core.read_u8(LEAVES_PARTY) | BLOWN_AWAY)
    run.win()

    for fight in (2, 3):
        run.start_fight()
        assert run.h.event_word(FIGHT_WORD) == fight
        run.check_carried(fight)
        run.win()

    assert run.core.run_until(lambda core: run.chunk() == 1, timeout = 1200) is not None
    assert run.h.event_word(FIGHT_WORD) == 0, "the chunk is over but the fight word is still set"
    assert run.party() == party, f"party was {party}, is {run.party()} after the chunk"
    print("after the chunk: nobody left the party")
    run.collect_awards(1)
    run.walk_to_promoter()

    run.start_fight()
    for slot in range(3):
        for byte in (1, 2, 3):
            assert run.status(slot, byte) == 0, \
                   f"next chunk: slot {slot} starts with status byte {byte + 1} = {run.status(slot, byte):02x}"
    assert run.core.read_u8(ESPER_USED) == 0, "next chunk: an esper is still spent"
    print("next chunk: starts clean")
    print("OK")

if __name__ == "__main__":
    main()
