import random
import unittest

from boss_rush import BossRushOptions, economy, plan, vendors
from boss_rush.economy import Experience, Rewards
from boss_rush.scaling import chunk_levels
from boss_rush.vendors import Ware

def catalog():
    """A small shop's worth of every kind and tier, with the supplies the planners name."""
    wares = []
    def add(name, kind, tier, price):
        wares.append(Ware(len(wares), name, kind, tier, price))
    for kind in vendors.EQUIPMENT + (vendors.TOOL,):
        for tier in range(5):
            for number in range(4):
                add(f"{kind} {tier}.{number}", kind, tier, 1000 * (tier + 1) ** 2 + 100 * number)
    supplies = {"Potion" : 300, "Fenix Down" : 500, "Tincture" : 1500, "Tent" : 1200, "X-Potion" : 5000,
                "Ether" : 5000, "X-Ether" : 12000, "Elixir" : 20000, "Shuriken" : 30, "Antidote" : 50}
    for name, price in supplies.items():
        add(name, vendors.ITEM, 0 if price < 2000 else 2, price)
    never = next(iter(vendors.NEVER_SOLD))
    add(never, vendors.RELIC, 4, 100)       # one of the design's "no vendor carries it"
    add("Free Sample", vendors.ITEM, 0, 0)  # and something without a price
    return wares

def experience():
    # not the game's table, but shaped like it: each level costs more than the last
    return Experience({level : 8 * (level * level + 10) for level in range(1, Experience.MAX_LEVEL)})

def pay_nothing(fight, level):
    return Rewards()

class TestVendors(unittest.TestCase):
    def test_count_is_the_designs(self):
        self.assertEqual(vendors.vendor_count(7), 20)
        for chunks in range(5, 10):
            self.assertEqual(len(vendors.vendors(random.Random(1), chunks, catalog())), vendors.vendor_count(chunks))

    def test_who_comes_when(self):
        for chunks in range(5, 10):
            stalls = vendors.vendors(random.Random(chunks), chunks, catalog())
            start = len(vendors.STARTING_VENDORS)
            self.assertEqual([vendor.kind for vendor in stalls[:start]], list(vendors.STARTING_VENDORS))
            self.assertTrue(all(vendor.opens == 0 for vendor in stalls[:start]))
            arrivals = [vendor.opens for vendor in stalls[start:]]
            # two after each chunk won, the last before the final: never after it
            self.assertEqual(arrivals, [won for won in range(1, chunks) for _ in range(vendors.ARRIVALS)])
            self.assertTrue(all(vendor.kind == vendors.MIXED for vendor in stalls[start:]))

    def test_shelves(self):
        for seed in range(50):
            for vendor in vendors.vendors(random.Random(seed), 7, catalog()):
                wares = [ware for ware, count in vendor.stock]
                self.assertEqual(len(wares), vendors.SHELF)
                self.assertEqual(len(set(wares)), len(wares), "the same ware twice on a shelf")
                for ware, kinds in zip(wares, vendors.SHELVES[vendor.kind]):
                    self.assertIn(ware.kind, kinds)
                    self.assertNotIn(ware.name, vendors.NEVER_SOLD)
                    self.assertGreater(ware.price, 0)
                for ware, count in vendor.stock:
                    self.assertGreaterEqual(count, 1)
                    if ware.kind != vendors.ITEM and ware.name not in vendors.THROWN:
                        self.assertEqual(count, 1)

    def test_starting_item_vendors_have_the_staples(self):
        for seed in range(20):
            stalls = vendors.vendors(random.Random(seed), 7, catalog())
            for vendor in stalls:
                names = [ware.name for ware, count in vendor.stock]
                if vendor.kind == vendors.ITEMS:
                    self.assertEqual(tuple(names[:len(vendors.STAPLES)]), vendors.STAPLES)

    def test_lots(self):
        rng = random.Random(3)
        shuriken = Ware(0, "Shuriken", vendors.ITEM, 0, 30)
        potion = Ware(1, "Potion", vendors.ITEM, 0, 300)
        elixir = Ware(2, "Elixir", vendors.ITEM, 3, 20000)
        sword = Ware(3, "Sword", vendors.WEAPON, 0, 300)
        for _ in range(200):
            self.assertIn(vendors.lot(rng, shuriken), range(10, 21))
            self.assertIn(vendors.lot(rng, potion), range(3, 7))
            self.assertEqual(vendors.lot(rng, elixir), 1)
            self.assertEqual(vendors.lot(rng, sword), 1)

    def test_tier_weights(self):
        self.assertEqual(tuple(vendors.tier_weights(0)), vendors.FIRST_TIERS)
        self.assertEqual(tuple(vendors.tier_weights(1)), vendors.LAST_TIERS)
        halfway = vendors.tier_weights(0.5)
        for weight, first, last in zip(halfway, vendors.FIRST_TIERS, vendors.LAST_TIERS):
            self.assertEqual(weight, (first + last) / 2)

    def test_pick(self):
        rng = random.Random(5)
        wares = [Ware(tier, f"tier {tier}", vendors.RELIC, tier, 100) for tier in range(5)]
        self.assertIsNone(vendors.pick(rng, [], vendors.FIRST_TIERS))
        self.assertIsNone(vendors.pick(rng, wares[:1], vendors.FIRST_TIERS, taken = wares[:1]))
        for _ in range(200):
            # a tier of no weight is not picked while another has something
            self.assertGreaterEqual(vendors.pick(rng, wares, (0, 0, 1, 1, 1)).tier, 2)
            self.assertNotIn(vendors.pick(rng, wares, vendors.FIRST_TIERS, taken = wares[1:3]), wares[1:3])
        # ... but is when it is all there is
        self.assertEqual(vendors.pick(rng, wares[:1], (0, 0, 1, 1, 1)), wares[0])

    def test_the_best_comes_late(self):
        first, last = [], []
        for seed in range(200):
            stalls = vendors.vendors(random.Random(seed), 7, catalog())
            tiers = lambda some: [ware.tier for vendor in some for ware, count in vendor.stock
                                  if ware.kind in vendors.EQUIPMENT]
            first += tiers(stalls[:len(vendors.STARTING_VENDORS)])
            last += tiers(stalls[-vendors.ARRIVALS:])
        mean = lambda values: sum(values) / len(values)
        self.assertLess(mean(first) + 1, mean(last))

    def test_same_seed_same_vendors(self):
        self.assertEqual(vendors.vendors(random.Random(7), 7, catalog()), vendors.vendors(random.Random(7), 7, catalog()))

class TestEconomyTables(unittest.TestCase):
    def test_experience(self):
        table = experience()
        self.assertEqual(table.total(1), 0)
        self.assertEqual(table.total(3), table.to_next[1] + table.to_next[2])
        self.assertEqual(table.total(15.5), table.total(15) + table.to_next[15] // 2)
        self.assertEqual(table.total(200), table.total(99))
        for level in (1, 15, 42, 98, 99):
            self.assertEqual(table.level(table.total(level)), level)
        self.assertAlmostEqual(table.level(table.total(20) + table.to_next[20] / 4), 20.25)

    def test_top_up(self):
        self.assertEqual(economy.top_up(20000, 800), 19200)
        self.assertEqual(economy.top_up(20000, 15000), 10000)
        self.assertEqual(economy.top_up(20000, 90000), 10000)

    def test_level_targets(self):
        self.assertEqual(economy.level_targets(7, 15), [15, 19.5, 24, 28.5, 33, 37.5, 42])
        for chunks in range(5, 10):
            targets = economy.level_targets(chunks, 15)
            self.assertEqual((targets[0], targets[-1]), (15, economy.FINAL_LEVEL))
            self.assertEqual(targets, sorted(targets))

    def test_gp_targets(self):
        self.assertEqual(economy.gp_targets(7), [15000, 20000, 25000, 30000, 35000, 40000])
        for chunks in range(5, 10):
            targets = economy.gp_targets(chunks)
            self.assertEqual(len(targets), chunks - 1)
            self.assertEqual((targets[0], targets[-1]), economy.PURSE_GP)
            self.assertEqual(targets, sorted(targets))

    def test_prices(self):
        charged = economy.prices(7, 1200)
        self.assertEqual((charged[0].inn, charged[-1].inn), (700, 4800))
        self.assertEqual(charged[1].scouting, 2250)
        self.assertEqual(charged[0].scouting, charged[1].scouting)  # before any purse is won: the first's share
        self.assertEqual(charged[-1].sparring, 10000)
        for chunks in range(5, 10):
            charged = economy.prices(chunks, 1200)
            self.assertEqual(len(charged), chunks)
            for service in ("inn", "scouting", "sparring", "study"):
                asked = [getattr(price, service) for price in charged]
                self.assertEqual(asked, sorted(asked))
                self.assertGreater(asked[0], 0)
                self.assertLess(asked[-1], 1 << 24, "the price table holds three bytes")

    def test_natural(self):
        levels = []
        def pay(fight, level):
            levels.append(level)
            return Rewards(experience = 400 * fight, gp = 10 * fight, magic_points = fight)
        paid = economy.natural([1, 2, 3], 20, 3, pay)
        self.assertEqual(levels, [20 + economy.LEVEL_ROLL] * 3)
        self.assertEqual(paid, Rewards(experience = 800, gp = 60, magic_points = 6))    # experience is shared

class TestEconomy(unittest.TestCase):
    def run_of(self, seed, chunks = 7, pay = pay_nothing):
        rng = random.Random(seed)
        planned = plan(rng, BossRushOptions(chunks = chunks))
        levels = chunk_levels(chunks, 15, 40)
        return planned, economy.economy(rng, planned, levels, 15, experience(), pay, catalog())

    def test_shape(self):
        for chunks in range(5, 10):
            planned, money = self.run_of(chunks, chunks)
            self.assertEqual(money.starting_gp, economy.STARTING_GP)
            self.assertEqual(len(money.chunks), chunks)
            self.assertEqual(len(money.vendors), vendors.vendor_count(chunks))
            for chunk in money.chunks[:-1]:
                self.assertEqual(len(chunk.prizes), economy.PRIZES)
                self.assertIsNotNone(chunk.purse)
            final = money.chunks[-1]
            self.assertEqual((final.purse, final.target, final.prizes), (None, None, []))
            self.assertGreater(final.prices.inn, 0)     # there is a break before the final too

    def test_stingy_bosses_the_purse_is_the_whole_target(self):
        planned, money = self.run_of(1)
        for chunk in money.chunks[:-1]:
            self.assertEqual(chunk.natural, Rewards())
            self.assertEqual((chunk.purse.experience, chunk.purse.magic_points),
                             (chunk.target.experience, chunk.target.magic_points))
            self.assertEqual(chunk.purse.gp, chunk.target.gp)

    def test_purses_alone_reach_the_final_level(self):
        table = experience()
        for chunks in range(5, 10):
            planned, money = self.run_of(chunks, chunks)
            total = table.total(15) + sum(chunk.purse.experience for chunk in money.chunks[:-1])
            self.assertAlmostEqual(table.level(total), economy.FINAL_LEVEL, delta = 0.01)

    def test_generous_bosses_the_purse_keeps_its_guaranteed_share(self):
        rich = lambda fight, level: Rewards(experience = 10 ** 7, gp = 10 ** 6, magic_points = 200)
        planned, money = self.run_of(2, pay = rich)
        for chunk in money.chunks[:-1]:
            self.assertEqual(chunk.purse.gp, economy.round_to(chunk.target.gp * economy.GUARANTEED, 100))
            self.assertEqual(chunk.purse.experience, int(chunk.target.experience * economy.GUARANTEED))
            self.assertEqual(chunk.purse.magic_points, economy.MAGIC_POINTS * economy.GUARANTEED)

    def test_what_bosses_pay_comes_off_the_purse(self):
        some = lambda fight, level: Rewards(experience = 400, gp = 1000, magic_points = 5)
        planned, money = self.run_of(3, pay = some)
        for index, chunk in enumerate(money.chunks[:-1]):
            party = min(economy.PARTY_SIZE, 3 + index)
            self.assertEqual(chunk.natural, Rewards(experience = 1200 // party, gp = 3000, magic_points = 15))
            self.assertEqual(chunk.purse.gp + chunk.natural.gp, chunk.target.gp)
            self.assertEqual(chunk.purse.experience + chunk.natural.experience, chunk.target.experience)
            self.assertEqual(chunk.purse.magic_points + chunk.natural.magic_points, chunk.target.magic_points)

    def test_everything_fits_the_game(self):
        # gp is given 16 bits at a time, experience three bytes, magic points a byte
        for seed in range(30):
            planned, money = self.run_of(seed, 5 + seed % 5)
            for chunk in money.chunks[:-1]:
                self.assertLess(chunk.purse.gp, 1 << 16)
                self.assertLess(chunk.purse.experience, 1 << 24)
                self.assertLess(chunk.purse.magic_points, 256)
                for prize in chunk.prizes:
                    self.assertLess(prize.amount, 1 << 16 if prize.kind == economy.GP_PRIZE else 1 << 24)
                    if prize.kind == economy.MAGIC_POINTS_PRIZE:
                        self.assertLess(prize.amount, 256)
            for chunk in money.chunks:
                self.assertLess(chunk.sparring_experience, 1 << 24)

    def test_log(self):
        planned, money = self.run_of(4)
        lines = money.log_lines()
        self.assertEqual(lines[0], f"Starting GP: {economy.STARTING_GP}")
        self.assertEqual(sum(line.startswith("Round ") for line in lines), 7)
        self.assertEqual(sum(line.startswith("    Vault: ") for line in lines), 6)
        self.assertEqual(len(lines) - lines.index("Vendors") - 1, 20)

class TestPrizes(unittest.TestCase):
    def test_weights(self):
        rng = random.Random(11)
        wares = vendors.on_sale(catalog())
        rolls = 20000
        kinds = [economy.prize(rng, 0.5, 5000, 20000, wares).kind for _ in range(rolls)]
        for kind, weight in economy.PRIZE_WEIGHTS.items():
            self.assertAlmostEqual(kinds.count(kind) / rolls, weight / 100, delta = 0.015)

    def test_amounts(self):
        rng = random.Random(12)
        wares = vendors.on_sale(catalog())
        for _ in range(500):
            prize = economy.prize(rng, 0, 5000, 20000, wares)
            if prize.kind == economy.EQUIPMENT_PRIZE:
                self.assertIn(prize.ware.kind, vendors.EQUIPMENT)
                self.assertGreaterEqual(prize.ware.tier, 2, "the vault gives nothing plain")
                self.assertEqual(prize.text(), prize.ware.name)
            elif prize.kind == economy.EXPERIENCE_PRIZE:
                self.assertEqual(prize.amount, economy.PRIZE_LEVELS * 5000)
            elif prize.kind == economy.GP_PRIZE:
                self.assertEqual(prize.amount, 10000)
            elif prize.kind == economy.MAGIC_POINTS_PRIZE:
                self.assertEqual(prize.amount, economy.PRIZE_MAGIC_POINTS)
            else:
                self.assertEqual([(ware.name, count) for ware, count in prize.items], list(economy.RESTORATIVES[0]))
                self.assertIn("Potion x5", prize.log_text())

    def test_restoratives_grow(self):
        wares = vendors.on_sale(catalog())
        def package(progress):
            rng = random.Random(0)
            while True:
                prize = economy.prize(rng, progress, 5000, 20000, wares)
                if prize.kind == economy.RESTORATIVES_PRIZE:
                    return tuple((ware.name, count) for ware, count in prize.items)
        self.assertEqual(package(0), economy.RESTORATIVES[0])
        self.assertEqual(package(0.5), economy.RESTORATIVES[1])
        self.assertEqual(package(1), economy.RESTORATIVES[-1])

    def test_no_equipment_to_give(self):
        rng = random.Random(13)
        supplies = [ware for ware in vendors.on_sale(catalog()) if ware.kind == vendors.ITEM]
        kinds = {economy.prize(rng, 0.5, 5000, 20000, supplies).kind for _ in range(500)}
        self.assertNotIn(economy.EQUIPMENT_PRIZE, kinds)

if __name__ == "__main__":
    unittest.main()
