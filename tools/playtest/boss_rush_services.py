"""Check the Boss Rush services: the vendors, the inn, the bookie, the prize vault and the purses.

Plays three chunks of a seed with the cheating party of boss_rush_run.py,
and compares what happens with the seed's spoiler log:

- the party starts with the log's gp;
- a vendor sells each lot of their stock for the log's price, once;
- the inn takes its price and restores hp, mp and status of the whole
  roster, whoever is in the party; without the gold it does nothing;
- the bookie is paid once a round; the payment is forgotten with the round;
- the vault has nothing before a round is won; after it, one of three prizes,
  once; a prize not taken is gone when the next round begins;
- winning a round pays the log's purse: gp, and experience to the party;
- the vendors of a round are not there before it is won; with every round
  won (the bits set by hand), every stall of the hall and of the back room
  can be walked up to and opens a shop.

    python3 wc.py -i vanilla.smc -o seed.smc -rush -sl
    python3 tools/playtest/boss_rush_services.py seed.smc [screenshot folder]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.playtest import boss_rush_run as rush
from tools.playtest import boss_rush_staff as staff
from tools.playtest import harness
from constants.items import id_name

# event/boss_rush.py: where the vendors stand, in the order they arrive
UP, RIGHT, DOWN, LEFT = "UP", "RIGHT", "DOWN", "LEFT"
HALL_STALLS = [
    (18, 10, DOWN), (19, 10, DOWN), (27, 10, DOWN), (28, 10, DOWN),
    (17, 13, RIGHT), (29, 13, LEFT), (17, 7, RIGHT), (29, 7, LEFT),
    (21, 13, RIGHT), (25, 13, LEFT), (21, 7, RIGHT), (25, 7, LEFT),
    (17, 5, DOWN), (29, 5, DOWN), (19, 5, DOWN), (27, 5, DOWN),
]
BACKSTAGE_STALLS = [(49, 16, DOWN), (45, 16, DOWN), (47, 16, DOWN), (44, 18, RIGHT),
                    (39, 10, RIGHT), (39, 11, RIGHT), (39, 13, RIGHT), (39, 19, RIGHT)]
# who stands there is spoken to across a counter
COUNTER_STALLS = [(18, 10), (19, 10), (27, 10), (28, 10), (39, 10), (39, 11)]
STARTING_VENDORS = 8
BEDROOM_ROW = 12                # the back room above this row, reached by the corridor of the door's column
# the bar and the lounge under it, down the bedroom's stairs: to the bedroom's row at the door's
# column, to the head of the stairs, down them (a step left is a step down), and along the corridor
STAIRS_ROW, STAIRS_HEAD, STAIRS_FOOT, LOUNGE_X = 11, (46, 9), (42, 11), 42
INN_FRONT, BOOKIE_FRONT, VAULT_FRONT = (52, 18), (45, 17), (46, 17)

VENDORS, PRIZE_WAITING, SCOUTED = 0x6da, 0x6e2, 0x6e3      # data.npc_bit.BOSS_RUSH_...
YES, NO = 0, 1
NOT_YET = 3                     # the vault's last choice

# ram
INVENTORY, QUANTITIES, INVENTORY_SIZE = 0x1869, 0x1969, 256
BLOCK = 37                      # per character
STATUS, HP, MAX_HP, MP, MAX_MP, EXPERIENCE = 0x1614, 0x1609, 0x160b, 0x160d, 0x160f, 0x1611
POISON, DEATH = 0x04, 0x80
item_id = {name : item for item, name in id_name.items()}

STEP = {UP : (0, -1), RIGHT : (1, 0), DOWN : (0, 1), LEFT : (-1, 0)}
BACK = {UP : DOWN, DOWN : UP, LEFT : RIGHT, RIGHT : LEFT}

def customer(stall):
    """Where a stall's customer stands, and the way they look."""
    x, y, facing = stall
    reach = 2 if (x, y) in COUNTER_STALLS else 1
    return (x + reach * STEP[facing][0], y + reach * STEP[facing][1]), BACK[facing]

class Services(staff.Staff):
    def __init__(self, rom_path, shots = None):
        super().__init__(rom_path)
        self.shots = shots
        self.economy = rush.planned_economy(os.path.splitext(rom_path)[0] + ".txt")
        assert self.economy["gp"] is not None, "no economy in the spoiler log: build the seed with -rush -sl"

    def set_gp(self, value):
        for index in range(3):
            self.core.write_u8(harness.GP_ADDR + index, value >> (8 * index) & 0xff)

    def owned(self, item):
        return sum(self.core.read_u8(QUANTITIES + slot) for slot in range(INVENTORY_SIZE)
                   if self.core.read_u8(INVENTORY + slot) == item)

    def experience(self, character):
        return sum(self.core.read_u8(EXPERIENCE + BLOCK * character + index) << (8 * index) for index in range(3))

    def face_stall(self, index):
        """Walk up to the vendor of this number (from 0, in the order they arrive)."""
        backstage = index >= len(HALL_STALLS)
        stall = BACKSTAGE_STALLS[index - len(HALL_STALLS)] if backstage else HALL_STALLS[index]
        front, facing = customer(stall)
        if backstage:
            self.to_backstage()
        else:
            self.to_hall()
        if backstage and front[0] < LOUNGE_X:
            self.to_lounge()
            self.walk_to(LOUNGE_X, front[1])
            self.walk_to(*front)
            self.h.hold(facing, frames = 8)
            self.h.run(10)
        elif backstage and front[1] < BEDROOM_ROW:
            self.walk_to(self.h.party_xy[0], rush.BACKSTAGE_ROW)
            self.walk_to(rush.BACKSTAGE_DOOR[0], rush.BACKSTAGE_ROW)
            self.walk_to(rush.BACKSTAGE_DOOR[0], front[1])
            self.walk_to(*front)
            self.h.hold(facing, frames = 8)
            self.h.run(10)
        else:
            self.face(front, facing)

    def stairs(self, key, to):
        for _ in range(8):
            if self.h.party_xy == to:
                break
            self.h.hold(key, frames = 4)
            self.h.run(20)
        assert self.h.party_xy == to, f"the stairs led to {self.h.party_xy}, not to {to}"

    def to_lounge(self):
        """From the back room to the foot of the stairs to its bar."""
        if self.h.party_xy[0] <= LOUNGE_X:
            self.walk_to(LOUNGE_X, self.h.party_xy[1])
            self.walk_to(*STAIRS_FOOT)
            return
        self.walk_to(self.h.party_xy[0], rush.BACKSTAGE_ROW)
        self.walk_to(rush.BACKSTAGE_DOOR[0], rush.BACKSTAGE_ROW)
        self.walk_to(rush.BACKSTAGE_DOOR[0], STAIRS_ROW)
        self.walk_to(STAIRS_HEAD[0], STAIRS_ROW)
        self.walk_to(*STAIRS_HEAD)
        self.stairs(LEFT, STAIRS_FOOT)

    def leave_bedroom(self):
        if self.h.map_id == rush.BACKSTAGE and self.h.party_xy[0] <= LOUNGE_X:
            self.walk_to(LOUNGE_X, self.h.party_xy[1])
            self.walk_to(*STAIRS_FOOT)
            self.stairs(RIGHT, STAIRS_HEAD)
            self.walk_to(STAIRS_HEAD[0], STAIRS_ROW)
            self.walk_to(rush.BACKSTAGE_DOOR[0], STAIRS_ROW)
            self.walk_to(rush.BACKSTAGE_DOOR[0], rush.BACKSTAGE_ROW)
            return
        if self.h.map_id == rush.BACKSTAGE and self.h.party_xy[1] < BEDROOM_ROW:
            self.walk_to(rush.BACKSTAGE_DOOR[0], self.h.party_xy[1])
            self.walk_to(rush.BACKSTAGE_DOOR[0], rush.BACKSTAGE_ROW)

    def open_shop(self):
        """Talk to the vendor the party faces: True if their shop opens."""
        self.h.press("A", hold = 4, wait = 20)
        for _ in range(240):
            if self.h.program == "menu":
                return True
            self.h.run(1)
        return False

    def close_shop(self):
        for _ in range(6):
            if self.h.program == "field":
                break
            self.h.press("B", hold = 4, wait = 60)
        assert self.h.program == "field", "the shop did not close"
        self.h.run(120)

    def buy_first(self):
        """In a shop that has just opened: buy the first lot on the shelf."""
        self.h.run(120)
        for _ in range(3):      # buy, the first lot, as many as offered
            self.h.press("A", hold = 4, wait = 60)
        self.h.press("B", hold = 4, wait = 60)      # back to the shelf

    def fight_chunk(self, number):
        super().fight_chunk(number)

def check_vendor(run):
    assert run.h.gp == run.economy["gp"], f"the party starts with {run.h.gp} gp, the log says {run.economy['gp']}"
    print(f"starting gp: {run.h.gp}")

    arrives, stock = run.economy["vendors"][0]
    name, count, price = stock[0]
    item = item_id[name]
    before = run.owned(item)
    next_name, next_count, next_price = stock[1]
    next_item, next_before = item_id[next_name], run.owned(item_id[next_name])
    run.set_gp(price + next_price + 5)
    run.face_stall(0)
    assert run.open_shop(), "the first vendor's shop did not open"
    run.buy_first()
    run.shot("shop_bought")
    assert run.h.gp == next_price + 5, f"{name} x{count} for {price}: gp went from {price + next_price + 5} to {run.h.gp}"
    assert run.owned(item) == before + count, f"{name}: had {before}, bought {count}, have {run.owned(item)}"
    run.close_shop()
    # a lot that is sold is off the shelf: the same keys buy the next one, also when the shop is opened again
    assert run.open_shop()
    run.buy_first()
    assert run.owned(item) == before + count, f"{name} was sold twice"
    from constants.items import TOOLS
    if next_item in TOOLS and next_before:
        # (no shop sells a tool to who has one: a party that started with it, -sto)
        assert run.h.gp == next_price + 5 and run.owned(next_item) == next_before, \
               f"a second {next_name}: gp {run.h.gp}, {run.owned(next_item)} owned"
        run.set_gp(5)
    else:
        assert run.h.gp == 5 and run.owned(next_item) == next_before + next_count, \
               f"the next lot, {next_name} x{next_count} for {next_price}: gp {run.h.gp}, {run.owned(next_item)} owned"
    run.close_shop()
    run.set_gp(run.economy["gp"])
    print(f"vendor 1: {name} x{count} for {price}, once; then {next_name} x{next_count} for {next_price}")

    # nobody at an arrival's stall yet
    run.face_stall(STARTING_VENDORS)
    assert not run.open_shop() and not run.h.dialog_open, "a vendor of round 1 is there before it is won"
    print("no arrivals before a round is won")

def check_inn(run, round_index):
    price = run.economy["rounds"][round_index]["inn"]
    roster = run.roster()
    reserve = run.bench()[0] if run.bench() else None
    def tire():
        for character in roster:
            run.core.write_u16(HP + BLOCK * character, 1)
            run.core.write_u16(MP + BLOCK * character, 0)
            run.core.write_u8(STATUS + BLOCK * character, POISON)
        if reserve is not None:
            run.core.write_u16(HP + BLOCK * reserve, 0)
            run.core.write_u8(STATUS + BLOCK * reserve, DEATH)
    def state():
        return [(run.core.read_u16(HP + BLOCK * character), run.core.read_u16(MP + BLOCK * character),
                 run.core.read_u8(STATUS + BLOCK * character)) for character in roster]

    run.to_backstage()
    tire()
    tired = state()
    gp = run.h.gp
    run.set_gp(price - 1)
    run.face(INN_FRONT)
    run.answer(YES)
    run.finish()
    assert run.h.gp == price - 1 and state() == tired, "a night at the inn for less than its price"

    run.set_gp(gp)
    run.face(INN_FRONT)
    run.answer(YES)
    run.h.run(1500)             # the lullaby, and the room again
    run.finish()
    assert run.h.gp == gp - price, f"the inn costs {price}: gp went from {gp} to {run.h.gp}"
    assert run.h.map_id == rush.BACKSTAGE and run.h.party_xy == INN_FRONT, \
           f"after the night: map {run.h.map_id:#x} at {run.h.party_xy}"
    for character in roster:
        hp, max_hp = (run.core.read_u16(address + BLOCK * character) & harness.MAX_HP_MASK for address in (HP, MAX_HP))
        mp, max_mp = (run.core.read_u16(address + BLOCK * character) & harness.MAX_HP_MASK for address in (MP, MAX_MP))
        status = run.core.read_u8(STATUS + BLOCK * character)
        assert (hp, mp, status) == (max_hp, max_mp, 0), \
               f"character {character} after the night: hp {hp}/{max_hp}, mp {mp}/{max_mp}, status {status:#x}"
    run.shot("inn")
    print(f"inn: {price} gp, the roster of {len(roster)} rested" + (" (a fallen reserve too)" if reserve is not None else ""))

def check_bookie(run, round_index):
    price = run.economy["rounds"][round_index]["scouting"]
    run.to_backstage()
    gp = run.h.gp
    assert not run.h.event_bit(SCOUTED)
    run.face(BOOKIE_FRONT, LEFT)
    run.answer(NO)
    run.finish()
    assert run.h.gp == gp and not run.h.event_bit(SCOUTED), "the bookie was paid for nothing"
    run.face(BOOKIE_FRONT, LEFT)
    run.answer(YES)
    run.h.run(90)
    run.shot(f"bookie{round_index + 1}")
    run.finish()
    assert run.h.gp == gp - price and run.h.event_bit(SCOUTED), f"scouting costs {price}: gp {gp} -> {run.h.gp}"
    run.face(BOOKIE_FRONT, LEFT)
    run.talk()                  # the card again, for nothing
    assert run.h.gp == gp - price
    print(f"bookie: {price} gp, once")

def prize_check(run, text):
    """(description, a function that says whether this prize was given) for a prize of the log."""
    party = run.party()
    match = re.match(r"(\d+) (GP|Exp. each|magic points)$", text)
    if match and match.group(2) == "GP":
        gp = run.h.gp
        return text, lambda: run.h.gp == gp + int(match.group(1))
    if match and match.group(2) == "Exp. each":
        before = {character : run.experience(character) for character in party}
        # (an Exp. Egg doubles it)
        return text, lambda: all(run.experience(character) - before[character] in
                                 (int(match.group(1)), 2 * int(match.group(1))) for character in party)
    if match:
        return text, None       # magic points: boss_rush_lessons.py checks the command
    match = re.match(r"Supplies \((.*)\)$", text)
    if match:
        items = [(item_id[name], int(count)) for name, count in
                 (re.match(r"(.*) x(\d+)$", supply).groups() for supply in match.group(1).split(", "))]
        before = {item : run.owned(item) for item, count in items}
        return text, lambda: all(run.owned(item) == before[item] + count for item, count in items)
    before = run.owned(item_id[text])
    return text, lambda: run.owned(item_id[text]) == before + 1

def check_vault_closed(run):
    run.to_backstage()
    gp = run.h.gp
    assert not run.h.event_bit(PRIZE_WAITING)
    run.face(VAULT_FRONT)
    run.talk()
    assert run.h.gp == gp
    print("vault: nothing before a round is won")

def is_equipment(text):
    return text in item_id

def check_vault(run, round_index, equipment):
    """Take a prize of the round: a piece of equipment if it offers one and that is asked for, else another."""
    prizes = run.economy["rounds"][round_index]["vault"]
    assert run.h.event_bit(PRIZE_WAITING), f"no prize waits after round {round_index + 1}"
    run.to_backstage()
    run.face(VAULT_FRONT)
    run.answer(NOT_YET)
    run.finish()
    assert run.h.event_bit(PRIZE_WAITING), "the prize went without being chosen"

    # one of the kind asked for, if there is one; else one that can be checked, if there is one
    checks = [prize_check(run, text) for text in prizes]
    order = sorted(range(len(prizes)), key = lambda index: (is_equipment(prizes[index]) != equipment, checks[index][1] is None))
    choice = order[0]
    text, check = checks[choice]
    run.face(VAULT_FRONT)
    run.h.press("A", hold = 4, wait = 60)
    run.shot(f"vault{round_index + 1}")
    run.choose(choice)
    run.h.run(90)
    run.shot(f"vault{round_index + 1}_taken")
    run.finish()
    assert not run.h.event_bit(PRIZE_WAITING), "the prize is still waiting after it was taken"
    assert check is None or check(), f"the vault's prize {text} was not given"
    gp, owned = run.h.gp, [run.core.read_u8(QUANTITIES + slot) for slot in range(INVENTORY_SIZE)]
    run.face(VAULT_FRONT)
    run.talk()
    assert (run.h.gp, [run.core.read_u8(QUANTITIES + slot) for slot in range(INVENTORY_SIZE)]) == (gp, owned)
    print(f"vault after round {round_index + 1}: {' / '.join(prizes)}; took {text}, once")

def win_round(run, number):
    """Win a round; check its purse."""
    gp, experience, magic_points = run.economy["rounds"][number - 1]["purse"]
    run.walk_to_promoter()
    before_gp = run.h.gp
    party = run.party()
    before = {character : run.experience(character) for character in party}
    assert run.mash(lambda: run.chunk() == number and not run.in_battle(), timeout = 60 * 60 * 20), \
           f"round {number} did not finish"
    run.collect_awards(number)
    assert not run.h.event_bit(SCOUTED), "the bookie's card of the round outlived it"
    earned = run.h.gp - before_gp
    assert gp <= earned <= gp + 20000, f"round {number}: the purse is {gp} gp, the party earned {earned}"
    for character in party:
        got = run.experience(character) - before[character]
        assert got >= experience, f"round {number}: character {character} got {got} experience, the purse is {experience}"
    assert run.h.event_bit(PRIZE_WAITING) and run.h.event_bit(VENDORS + number - 1)
    print(f"round {number}: purse {gp} gp (earned {earned}), {experience} experience each "
          f"(party got {[run.experience(character) - before[character] for character in party]})")

def check_forfeit(run, number):
    """Start a round with a prize in the vault: it is gone."""
    assert run.h.event_bit(PRIZE_WAITING)
    run.walk_to_promoter()
    assert run.mash(lambda: run.in_battle(), timeout = 60 * 60), f"round {number} did not start"
    assert not run.h.event_bit(PRIZE_WAITING), "a prize left in the vault outlived the start of the next round"
    print(f"the prize left in the vault was gone when round {number} began")

def check_stalls(run):
    """With every round's vendors there: each stall is reached, and opens the shop of its vendor."""
    vendors = run.economy["vendors"]
    for bit in range(8):
        run.h.set_event_bit(VENDORS + bit)
    run.to_backstage()          # (who is there is decided when a map is loaded)
    run.to_hall()
    for index in range(len(vendors)):
        run.face_stall(index)
        assert run.open_shop(), f"vendor {index + 1} of {len(vendors)} (stall {index}): no shop"
        run.h.run(60)
        if index in (STARTING_VENDORS, len(HALL_STALLS), len(HALL_STALLS) + 4, len(vendors) - 1):
            run.shot(f"stall{index + 1}")
        run.close_shop()
        run.leave_bedroom()
    run.check_sprites("backstage with every vendor")
    run.to_hall()
    run.check_sprites("the hall with every vendor")
    run.downstairs()
    run.shot("hall_lower")
    run.upstairs()
    run.shot("hall_upper")
    print(f"all {len(vendors)} vendors are at their stalls: {min(len(vendors), len(HALL_STALLS))} in the hall, "
          f"{max(len(vendors) - len(HALL_STALLS), 0)} backstage")

def main():
    run = Services(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    run.h.boot_to_game_start()
    run.h.run(600)
    run.draft()
    run.draft_espers()

    check_vendor(run)
    check_vault_closed(run)
    check_bookie(run, 0)
    check_inn(run, 0)
    win_round(run, 1)

    run.face_stall(STARTING_VENDORS)
    assert run.open_shop(), "the first vendor of round 1 did not come"
    run.close_shop()
    print("a vendor of round 1 has set up shop")
    check_vault(run, 0, equipment = True)
    check_bookie(run, 1)
    win_round(run, 2)

    check_inn(run, 2)           # with somebody in reserve
    check_forfeit(run, 3)
    assert run.mash(lambda: run.chunk() == 3 and not run.in_battle(), timeout = 60 * 60 * 20), "round 3 did not finish"
    run.collect_awards(3)
    check_vault(run, 2, equipment = False)

    check_stalls(run)
    print("OK")

if __name__ == "__main__":
    main()
