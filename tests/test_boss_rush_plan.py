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

class TestMarshal(unittest.TestCase):
    COMPANIES = [name for names in bosses.MARSHAL_COMPANY.values() for name in names]

    def test_company_is_the_randomizers_list_in_thirds(self):
        # (read from the source: importing data.enemy_formations needs a rom)
        import os, re
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "enemy_formations.py")
        with open(path) as file:
            source = file.read()
        body = source[source.index("def randomize_marshal_minion") : source.index("def set_marshal_minion")]
        randomized = re.findall(r'rage_id\["(.*?)"\]', body)
        self.assertEqual(len(randomized), 11)
        self.assertEqual(sorted(self.COMPANIES), sorted(randomized))
        self.assertEqual([len(bosses.MARSHAL_COMPANY[points]) for points in (bosses.EASY, bosses.MODERATE, bosses.HARD)],
                         [4, 4, 3])

    def test_points_follow_the_company(self):
        self.assertEqual(bosses.marshal_points("Red Wolf"), bosses.EASY)
        self.assertEqual(bosses.marshal_points("Covert"), bosses.MODERATE)
        self.assertEqual(bosses.marshal_points("Tyranosaur"), bosses.HARD)
        self.assertEqual(bosses.marshal_points(bosses.MARSHAL_LOBOS), bosses.EASY)
        rated = {boss.name : boss.points for boss in bosses.pool(marshal_company = "Retainer")}
        self.assertEqual(rated[bosses.MARSHAL], bosses.HARD)
        self.assertEqual(len(rated), len(bosses.pool()))

    def test_plans(self):
        thirds = {bosses.EASY : 0, bosses.MODERATE : 0, bosses.HARD : 0}
        met = 0
        seeds = 2200
        for seed in range(seeds):
            planned = plan(random.Random(seed))
            self.assertIn(planned.marshal_company, self.COMPANIES)
            thirds[bosses.marshal_points(planned.marshal_company)] += 1
            fights = [fight for fight in planned.fights if fight.name == bosses.MARSHAL]
            self.assertLessEqual(len(fights), 1)
            for fight in fights:
                met += 1
                self.assertEqual(fight.points, bosses.marshal_points(planned.marshal_company))
            self.assertEqual(any("Marshal brings" in line for line in planned.log_lines()), bool(fights))
        # one monster in eleven each: 4, 4 and 3 elevenths
        for points, share in ((bosses.EASY, 4 / 11), (bosses.MODERATE, 4 / 11), (bosses.HARD, 3 / 11)):
            self.assertAlmostEqual(thirds[points] / seeds, share, delta = 0.04)
        self.assertGreater(met, seeds / 5)

    def test_lobos_kept(self):
        for seed in range(200):
            planned = plan(random.Random(seed), BossRushOptions(marshal_lobos = True))
            self.assertEqual(planned.marshal_company, bosses.MARSHAL_LOBOS)
            for fight in planned.fights:
                if fight.name == bosses.MARSHAL:
                    self.assertEqual(fight.points, bosses.EASY)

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

class TestRoster(unittest.TestCase):
    def make(self, seed = 0, chunks = 7):
        from boss_rush.roster import roster
        return roster(random.Random(seed), chunks, list(range(14)), list(range(27)), list(range(100, 130)),
                      spell_learners = list(range(12)))

    def test_esper_draft(self):
        from boss_rush.roster import ESPER_CANDIDATES
        for seed in range(50):
            result = self.make(seed)
            self.assertEqual(len(result.esper_candidates), ESPER_CANDIDATES)
            # one esper after each chunk but the last, none of them offered in the draft, none twice
            self.assertEqual(len(result.espers), 6)
            self.assertEqual(len(set(result.espers) | set(result.esper_candidates)), 6 + ESPER_CANDIDATES)

    def test_esper_pool_leaves_out_what_is_not_given(self):
        from boss_rush.roster import roster
        espers = [esper for esper in range(27) if esper not in (3, 4)]
        for seed in range(50):
            result = roster(random.Random(seed), 9, list(range(14)), espers, [1, 2, 3])
            self.assertFalse({3, 4} & (set(result.espers) | set(result.esper_candidates)))
            self.assertEqual(len(result.espers), 8)

    def test_recruit_order_is_everyone_once(self):
        self.assertEqual(sorted(self.make(3).recruits), list(range(14)))

    def test_starting_spells(self):
        from boss_rush.roster import STARTING_SPELLS
        counts = set()
        for seed in range(50):
            spells = self.make(seed).starting_spells
            self.assertEqual(sorted(spells), list(range(12)))       # gogo and umaro learn none
            for learned in spells.values():
                self.assertEqual(len(learned), len(set(learned)))
                self.assertTrue(all(100 <= spell < 130 for spell in learned))
                counts.add(len(learned))
        self.assertEqual(counts, set(range(STARTING_SPELLS[0], STARTING_SPELLS[1] + 1)))

    def test_skill_grants(self):
        from boss_rush.roster import skill_grants, SKILL_TOTALS, top_skill_bits
        for awards in range(budget.MIN_CHUNKS - 1, budget.MAX_CHUNKS):
            grants = skill_grants(awards)
            self.assertEqual(len(grants), awards)
            for skill, total in SKILL_TOTALS.items():
                counts = [grant[skill] for grant in grants]
                self.assertEqual(sum(counts), total)
                self.assertLessEqual(max(counts) - min(counts), 1)  # as even as whole numbers allow
            self.assertEqual(sum(grant["magitek"] for grant in grants), 1)
        grants = skill_grants(6)
        self.assertEqual([grant["magitek"] for grant in grants], [0, 0, 1, 0, 0, 0])
        self.assertEqual([grant["lores"] for grant in grants], [3] * 6)
        self.assertEqual([grant["swdtechs"] for grant in grants], [0, 0, 1, 0, 0, 1])
        # the two techniques levels do not reach, the lower first
        self.assertEqual([top_skill_bits(grants, "swdtechs", index) for index in range(6)],
                         [[], [], [6], [], [], [7]])

    def test_log(self):
        result = self.make()
        lines = result.log_lines([f"C{index}" for index in range(14)], [f"E{index}" for index in range(27)],
                                 {spell : f"S{spell}" for spell in range(100, 130)})
        self.assertEqual(sum(line.startswith("After chunk") for line in lines), 6)
        self.assertTrue(any("1 SwdTech," in line for line in lines))    # singular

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
        lines = [line for line in result.log_lines() if line.startswith("Chunk ")]
        self.assertEqual(len(lines), len(result.chunks))
        self.assertIn("(final)", lines[-1])

if __name__ == "__main__":
    unittest.main()
