import random
import unittest

from boss_rush import treasure, treasure_room as room, vendors
from boss_rush.vendors import Ware
from tests.test_boss_rush_economy import catalog

def full_catalog():
    wares = catalog()
    def add(name, kind, tier, price):
        wares.append(Ware(len(wares), name, kind, tier, price))
    add("Fire Rod", vendors.WEAPON, 2, 3000)
    add("Gravity Rod", vendors.WEAPON, 1, 13000)    # no vendor carries it
    add("Ninja Star", vendors.WEAPON, 1, 500)
    add("Megalixir", vendors.ITEM, 4, 30000)
    return wares

class TestTreasure(unittest.TestCase):
    def test_rows(self):
        for seed in range(50):
            rows = treasure.treasure(random.Random(seed), full_catalog())
            self.assertEqual([row.kind for row in rows], list(treasure.ROWS))
            for row in rows:
                self.assertEqual(len(row.chests), treasure.CHESTS)
                for ware in row.chests:
                    self.assertEqual(treasure.row_of(ware), row.kind)
                    self.assertNotIn(ware.name, vendors.NEVER_SOLD)

    def test_sample_numbers(self):
        self.assertEqual(len(treasure.ROWS) * treasure.CHESTS, 50)
        self.assertEqual(treasure.PICKS, 15)
        share = sum(treasure.TIERS[3:]) / sum(treasure.TIERS)
        self.assertAlmostEqual(treasure.PICKS * share, 1.8)

    def test_what_is_a_supply(self):
        by_name = {ware.name : ware for ware in full_catalog()}
        for name in ("Fire Rod", "Ninja Star", "Shuriken", "Potion", f"{vendors.TOOL} 1.0"):
            self.assertEqual(treasure.row_of(by_name[name]), treasure.SUPPLIES, name)
        self.assertEqual(treasure.row_of(by_name[f"{vendors.WEAPON} 1.0"]), treasure.WEAPONS)
        self.assertEqual(treasure.row_of(by_name[f"{vendors.HELMET} 1.0"]), treasure.ARMOR)
        self.assertEqual(treasure.row_of(by_name[f"{vendors.ARMOR} 1.0"]), treasure.ARMOR)

    def test_lots(self):
        by_name = {ware.name : ware for ware in full_catalog()}
        self.assertEqual(treasure.lot(by_name["Potion"]), 3)        # 300 gp
        self.assertEqual(treasure.lot(by_name["Fenix Down"]), 3)    # 500 gp
        self.assertEqual(treasure.lot(by_name["Tent"]), 2)          # 1200 gp
        self.assertEqual(treasure.lot(by_name["Elixir"]), 1)
        self.assertEqual(treasure.lot(by_name["Shuriken"]), vendors.THROWN["Shuriken"][0])
        self.assertEqual(treasure.lot(by_name["Fire Rod"]), 1)
        self.assertEqual(treasure.lot(by_name[f"{vendors.RELIC} 0.0"]), 1)

    def test_tiers(self):
        # the relics of the test catalog: four to a tier, so the shares are the weights'
        counts = [0] * len(treasure.TIERS)
        seeds = 400
        for seed in range(seeds):
            rows = treasure.treasure(random.Random(seed), full_catalog())
            for ware in rows[treasure.ROWS.index(treasure.RELICS)].chests:
                counts[ware.tier] += 1
        total = seeds * treasure.CHESTS
        for tier, weight in enumerate(treasure.TIERS):
            self.assertAlmostEqual(counts[tier] / total, weight / sum(treasure.TIERS), delta = 0.025)

    def test_log(self):
        rows = treasure.treasure(random.Random(1), full_catalog())
        lines = treasure.log_lines(rows)
        self.assertEqual(len(lines), 1 + len(treasure.ROWS))
        self.assertIn("15 of 50", lines[0])
        for row, line in zip(rows, lines[1:]):
            self.assertEqual(len(line.split(":", 1)[1].split(", ")), treasure.CHESTS)
            self.assertTrue(line.strip().startswith(row.kind))

class TestRoom(unittest.TestCase):
    WALKABLE = (room.FLOOR, room.FLOOR_BY_WALL)

    def setUp(self):
        self.bg1, self.bg2 = room.layers()
        self.chests = [room.chest(row, number) for row in range(len(treasure.ROWS)) for number in range(treasure.CHESTS)]
        self.attendants = [room.attendant(row) for row in range(len(treasure.ROWS))]

    def tile(self, x, y):
        return self.bg1[x + y * room.WIDTH]

    def test_layers(self):
        for layer in (self.bg1, self.bg2):
            self.assertEqual(len(layer), room.WIDTH * room.HEIGHT)
            self.assertTrue(all(0 <= tile <= 0xff for tile in layer))

    def test_chests(self):
        self.assertEqual(len(set(self.chests)), 50)
        found = [(index % room.WIDTH, index // room.WIDTH) for index, tile in enumerate(self.bg1) if tile == room.CHEST]
        self.assertEqual(sorted(found), sorted(self.chests))
        for x, y in self.chests:
            # an aisle on both sides, which is no other row's chest
            self.assertIn(self.tile(x - 1, y), self.WALKABLE)
            self.assertIn(self.tile(x + 1, y), self.WALKABLE)

    def test_every_chest_can_be_reached(self):
        blocked = set(self.attendants)
        reached, frontier = {room.ARRIVAL}, [room.ARRIVAL]
        while frontier:
            x, y = frontier.pop()
            for step in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if step not in reached and step not in blocked and self.tile(*step) in self.WALKABLE:
                    reached.add(step)
                    frontier.append(step)
        for x, y in self.chests:
            self.assertIn((x - 1, y), reached)
        for x, y in self.attendants:
            self.assertIn(self.tile(x, y), self.WALKABLE)
            self.assertIn((x, y + 1), reached)      # to be spoken to from below
        self.assertIn(room.EXIT, reached)
        # ... and nowhere else: the room is closed, but for the step out
        for x, y in reached:
            self.assertTrue(room.X0 < x <= room.X0 + room.INNER and room.HEAD_ROW <= y <= room.EXIT[1], (x, y))

    def test_door(self):
        self.assertEqual(room.EXIT, (room.ARRIVAL[0], room.ARRIVAL[1] + 1))
        self.assertEqual(self.bg2[room.ARRIVAL[0] + (room.ARRIVAL[1] - 1) * room.WIDTH], room.NOTHING)

if __name__ == "__main__":
    unittest.main()
