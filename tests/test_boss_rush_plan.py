import random
import unittest

from boss_rush import BossRushOptions, PlanError, bosses, budget, draft_candidates, plan
from boss_rush.plan import DRAFT_CANDIDATES
from boss_rush.plan import FINAL_KEFKA
from data.bosses import normal_pack_name, dragon_pack_name

class TestPool(unittest.TestCase):
    def test_every_boss_pack_is_rated(self):
        packs = {boss.pack for boss in bosses.POOL}
        self.assertEqual(packs, set(normal_pack_name) | set(dragon_pack_name))
        for boss in bosses.POOL:
            self.assertIn(boss.points, (bosses.EASY, bosses.MODERATE, bosses.HARD))

    def test_battle_types(self):
        self.assertEqual(bosses.BY_NAME["Cranes"].battle_type, bosses.PINCER)
        others = {boss.battle_type for boss in bosses.POOL if boss.name != "Cranes"}
        self.assertEqual(others, {bosses.FRONT})
        # ... and the plan passes it on
        for seed in range(100):
            for fight in plan(random.Random(seed)).fights:
                if fight.name in bosses.BY_NAME:
                    self.assertEqual(fight.battle_type, bosses.BY_NAME[fight.name].battle_type)

    def test_pool_options(self):
        names = lambda **options: {boss.name for boss in bosses.pool(**options)}
        self.assertNotIn(bosses.PHUNBABA_3, names())
        self.assertIn(bosses.PHUNBABA_3, names(phunbaba3 = True))
        self.assertIn("Red Dragon", names())
        self.assertNotIn("Red Dragon", names(dragons = False))

class TestBudget(unittest.TestCase):
    def test_default_run_is_the_design_table(self):
        self.assertEqual(budget.budgets(7), budget.DESIGN_BUDGETS)

    def test_other_lengths_keep_the_ends_and_never_get_easier(self):
        for chunks in range(budget.MIN_CHUNKS, budget.MAX_CHUNKS + 1):
            limits = budget.budgets(chunks)
            self.assertEqual(len(limits), chunks - 1)
            self.assertEqual(limits[0], budget.DESIGN_BUDGETS[0])
            self.assertEqual(limits[-1], budget.DESIGN_BUDGETS[-1])
            for earlier, later in zip(limits, limits[1:]):
                self.assertLessEqual(earlier[0], later[0])
                self.assertLessEqual(earlier[1], later[1])

    def test_out_of_range(self):
        for chunks in (budget.MIN_CHUNKS - 1, budget.MAX_CHUNKS + 1):
            with self.assertRaises(ValueError):
                budget.budgets(chunks)

    def test_compositions(self):
        self.assertEqual(budget.compositions(3), [(1, 1, 1)])
        self.assertEqual(budget.compositions(6), [(1, 2, 3), (2, 2, 2)])
        self.assertEqual(budget.compositions(9), [(3, 3, 3)])
        self.assertEqual(budget.compositions(10), [])
        for total in range(3, 10):
            for composition in budget.compositions(total):
                self.assertEqual(sum(composition), total)

class TestScaling(unittest.TestCase):
    def test_design_table(self):
        from boss_rush.scaling import chunk_levels
        self.assertEqual(chunk_levels(7, 15, 40), [15, 20, 25, 30, 35, 40, 40])

    def test_other_lengths_span_the_same_range(self):
        from boss_rush.scaling import chunk_levels
        self.assertEqual(chunk_levels(5, 15, 40), [15, 23, 32, 40, 40])     # 23.3, 31.7
        self.assertEqual(chunk_levels(9, 15, 40), [15, 19, 22, 26, 29, 33, 36, 40, 40])
        for chunks in range(budget.MIN_CHUNKS, budget.MAX_CHUNKS + 1):
            levels = chunk_levels(chunks, 15, 40)
            self.assertEqual(len(levels), chunks)
            self.assertEqual((levels[0], levels[-2], levels[-1]), (15, 40, 40))
            self.assertEqual(levels, sorted(levels))

    def test_flat_and_falling(self):
        from boss_rush.scaling import chunk_levels
        self.assertEqual(chunk_levels(7, 30, 30), [30] * 7)
        self.assertEqual(chunk_levels(5, 40, 10), [40, 30, 20, 10, 10])

class TestFights(unittest.TestCase):
    def test_codes(self):
        from boss_rush.fights import fight_codes, NOT_IN_CHUNK, FIRST_FIGHT, MIDDLE_FIGHT, LAST_FIGHT
        self.assertEqual(fight_codes(3), [FIRST_FIGHT, MIDDLE_FIGHT, LAST_FIGHT])
        self.assertEqual(fight_codes(2), [FIRST_FIGHT, LAST_FIGHT])
        self.assertEqual(fight_codes(5), [FIRST_FIGHT, MIDDLE_FIGHT, MIDDLE_FIGHT, MIDDLE_FIGHT, LAST_FIGHT])
        self.assertEqual(fight_codes(1), [NOT_IN_CHUNK])
        # the battle code tests "has a fight before it" as code >= MIDDLE_FIGHT
        self.assertLess(FIRST_FIGHT, MIDDLE_FIGHT)
        self.assertLess(MIDDLE_FIGHT, LAST_FIGHT)
        self.assertEqual(NOT_IN_CHUNK, 0)

class TestDraft(unittest.TestCase):
    def test_five_distinct_candidates(self):
        for seed in range(200):
            candidates = draft_candidates(random.Random(seed), list(range(14)))
            self.assertEqual(len(candidates), DRAFT_CANDIDATES)
            self.assertEqual(len(set(candidates)), DRAFT_CANDIDATES)

    def test_seeded_characters_are_offered_first(self):
        for seed in range(200):
            candidates = draft_candidates(random.Random(seed), list(range(14)), seeded = [7, 2, 11])
            self.assertEqual(candidates[:3], [7, 2, 11])
            self.assertEqual(len(set(candidates)), DRAFT_CANDIDATES)

    def test_more_seeded_than_places(self):
        candidates = draft_candidates(random.Random(0), list(range(14)), seeded = [0, 1, 2, 3, 4, 5])
        self.assertEqual(candidates, [0, 1, 2, 3, 4])

class TestPlan(unittest.TestCase):
    def plans(self, seeds = 300, **options):
        for seed in range(seeds):
            for chunks in range(budget.MIN_CHUNKS, budget.MAX_CHUNKS + 1):
                yield plan(random.Random(seed), BossRushOptions(chunks = chunks, **options))

    def test_shape(self):
        for result in self.plans():
            self.assertEqual(len(result.chunks), result.options.chunks)
            self.assertEqual([chunk.number for chunk in result.chunks],
                             list(range(1, result.options.chunks + 1)))
            for chunk in result.chunks:
                self.assertEqual(len(chunk.fights), budget.FIGHTS_PER_CHUNK)
                self.assertEqual(chunk.final, chunk is result.chunks[-1])

    def test_budgets_are_respected(self):
        for result in self.plans():
            for chunk in result.chunks[:-1]:
                self.assertLessEqual(chunk.budget[0], chunk.points)
                self.assertLessEqual(chunk.points, chunk.budget[1])

    def test_no_boss_twice(self):
        for result in self.plans():
            names = [fight.name for fight in result.fights]
            self.assertEqual(len(names), len(set(names)))

    def test_final_chunk_ends_with_kefka(self):
        for result in self.plans(seeds = 50):
            final = result.chunks[-1]
            self.assertEqual(final.fights[-1].name, FINAL_KEFKA)
            for opener in final.fights[:-1]:
                self.assertEqual(opener.points, bosses.HARD)

    def test_pool_options_reach_the_plan(self):
        for result in self.plans(seeds = 100, dragons = False):
            for fight in result.fights:
                self.assertNotEqual(fight.kind, bosses.DRAGON)
                self.assertNotEqual(fight.name, bosses.PHUNBABA_3)

    def test_same_seed_same_plan(self):
        first = plan(random.Random("rush"))
        second = plan(random.Random("rush"))
        self.assertEqual(first.log_lines(), second.log_lines())

    def test_bad_options(self):
        with self.assertRaises(ValueError):
            plan(random.Random(0), BossRushOptions(difficulty = "impossible"))

    def test_log_has_a_line_per_chunk(self):
        result = plan(random.Random(0))
        lines = result.log_lines()
        self.assertEqual(len(lines), len(result.chunks))
        self.assertIn("(final)", lines[-1])

if __name__ == "__main__":
    unittest.main()
