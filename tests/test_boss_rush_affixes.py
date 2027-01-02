"""Boss Rush affixes (boss_rush/affixes.py): what a fight may have, what it does to the records, how often."""
import random
import types
import unittest

from boss_rush import affixes, bosses
from boss_rush.plan import BossRushOptions, EASY_MODE, NORMAL_MODE, HARD_MODE

FIRE, ICE, BOLT, POISON, WIND, PEARL, EARTH, WATER = (1 << bit for bit in range(8))
STATUSES = ["dark", "zombie", "poison", "magitek", "clear", "imp", "petrify", "death",
            "condemn", "near_fatal", "image", "mute", "berserk", "muddle", "seizure", "sleep",
            "dance", "regen", "slow", "haste", "stop", "shell", "safe", "reflect"]

def enemy(name = "Enemy", immune = (), starts = (), **stats):
    """An enemy's record, as far as affixes look at one (data/enemy.py)."""
    record = types.SimpleNamespace(
        name = name, speed = 40, vigor = 20, magic = 10, evasion = 0, magic_evasion = 0, defense = 100, magic_defense = 150,
        absorb_elements = 0, immune_elements = 0, weak_elements = 0,
        status_immunities = types.SimpleNamespace(**{status : int(status in immune) for status in STATUSES}),
        status_effects = types.SimpleNamespace(**{status : int(status in starts) for status in STATUSES}))
    for stat, value in stats.items():
        setattr(record, stat, value)
    return record

def subject(*leaders, name = "Boss", company = (), battle_type = bosses.FRONT):
    return affixes.Subject(name, list(leaders), list(leaders) + list(company), battle_type)

def titled(title):
    return next(affix for affix in affixes.CATALOGUE if affix.title == title)

class TestCatalogue(unittest.TestCase):
    def test_titles_and_effects_are_unique(self):
        for text in ("title", "effect"):
            texts = [getattr(affix, text) for affix in affixes.CATALOGUE]
            self.assertEqual(len(texts), len(set(texts)))

    def test_every_kind_has_a_weight_and_an_affix(self):
        self.assertEqual({affix.kind for affix in affixes.CATALOGUE}, set(affixes.WEIGHTS))
        self.assertTrue(all(weight > 0 for weight in affixes.WEIGHTS.values()))

    def test_the_design_documents_examples(self):
        self.assertEqual(titled("Veteran").effect, "+5 levels")
        self.assertEqual(titled("Grounded").effect, "nullifies Bolt")

    def test_an_element_for_each_bit(self):
        for kind in (affixes.NULLIFY, affixes.ABSORB):
            self.assertEqual(sorted(affix.element for affix in affixes.CATALOGUE if affix.kind == kind),
                             [1 << bit for bit in range(8)])

class TestRedundancy(unittest.TestCase):
    def test_goddess_does_not_nullify_what_she_absorbs(self):
        goddess = subject(enemy("Goddess", absorb_elements = BOLT | PEARL))
        self.assertFalse(titled("Shady").fits(goddess))         # nullifies Pearl
        self.assertFalse(titled("Sunbather").fits(goddess))     # absorbs Pearl
        self.assertTrue(titled("Fireproof").fits(goddess))

    def test_what_is_nullified_can_still_be_absorbed(self):
        boss = subject(enemy(immune_elements = FIRE))
        self.assertFalse(titled("Fireproof").fits(boss))
        self.assertTrue(titled("Furnace").fits(boss))

    def test_a_weakness_can_be_taken_away(self):
        ultros = enemy("Ultros", weak_elements = FIRE | BOLT)
        boss = subject(ultros)
        self.assertTrue(titled("Grounded").fits(boss))
        affixes.apply(titled("Grounded"), boss)
        self.assertEqual((ultros.immune_elements, ultros.weak_elements), (BOLT, FIRE))

    def test_no_immunity_twice_and_no_status_it_is_immune_to(self):
        boss = subject(enemy(immune = ("stop", "haste"), starts = ("safe",)))
        self.assertFalse(titled("Unstoppable").fits(boss))
        self.assertTrue(titled("Punctual").fits(boss))
        self.assertFalse(titled("Head Start").fits(boss))       # immune to haste
        self.assertFalse(titled("Guarded").fits(boss))          # starts with safe as it is
        self.assertTrue(titled("Mirrored").fits(boss))

    def test_a_stat_at_nothing_or_at_its_cap_is_not_multiplied(self):
        self.assertFalse(titled("Slippery").fits(subject(enemy(evasion = 0))))
        self.assertTrue(titled("Slippery").fits(subject(enemy(evasion = 30))))
        self.assertFalse(titled("Slippery").fits(subject(enemy(evasion = 100))))   # MagiMaster
        self.assertFalse(titled("Caffeinated").fits(subject(enemy(speed = 250))))   # not a tenth more to gain
        self.assertTrue(titled("Caffeinated").fits(subject(enemy(speed = 95))))

    def test_back_attacks_only_where_the_party_is_met_head_on(self):
        backstabber = titled("Backstabber")
        self.assertTrue(backstabber.fits(subject(enemy())))
        for battle_type in (bosses.BACK, bosses.PINCER, bosses.SIDE):
            self.assertFalse(backstabber.fits(subject(enemy(), battle_type = battle_type)))
        for name in affixes.NO_BACK_ATTACK:
            self.assertFalse(backstabber.fits(subject(enemy(), name = name)))

    def test_wallchange_makes_elements_meaningless(self):
        for name in affixes.NO_ELEMENTS:
            kinds = affixes.options(subject(enemy(), name = name))
            self.assertNotIn(affixes.NULLIFY, kinds)
            self.assertNotIn(affixes.ABSORB, kinds)

    def test_half_of_a_fights_bosses_have_to_change(self):
        # three of the four tentacles absorb water
        wet, dry = [enemy(absorb_elements = WATER) for _ in range(3)], enemy()
        self.assertFalse(titled("Waterproof").fits(subject(*wet, dry)))
        self.assertTrue(titled("Waterproof").fits(subject(wet[0], dry)))
        # the company does not count: Marshal's wolves may all be immune
        self.assertTrue(titled("Unstoppable").fits(subject(enemy(), company = [enemy(immune = ("stop",))] * 2)))
        self.assertFalse(titled("Unstoppable").fits(subject(enemy(immune = ("stop",)), company = [enemy()])))

class TestApply(unittest.TestCase):
    def test_stats_are_multiplied_and_capped(self):
        boss = enemy(speed = 40, vigor = 200, evasion = 80)
        for title, stat, after in (("Caffeinated", "speed", 60), ("Heavy Hitter", "vigor", 255), ("Slippery", "evasion", 100)):
            (changed, note), = affixes.apply(titled(title), subject(boss))
            self.assertEqual(getattr(boss, stat), after)
            self.assertTrue(note.endswith(f"> {after}"))

    def test_toughness_lets_two_thirds_through_whatever_the_defense(self):
        for defense in (0, 5, 100, 150, 215, 250):
            boss = enemy(defense = defense, magic_defense = defense)
            affixes.apply(titled("Armored"), subject(boss))
            affixes.apply(titled("Warded"), subject(boss))
            # the game lets (255 - defense) / 256 of a hit through
            for after in (boss.defense, boss.magic_defense):
                self.assertAlmostEqual((255 - after) / (255 - defense), 2 / 3, delta = 1 / (255 - defense))
                self.assertLess(after, 255)     # never to nothing

    def test_who_changes(self):
        boss, immune_already, vulnerable = enemy("Boss"), enemy("Wolf", immune = ("sleep",)), enemy("Pup")
        changed = affixes.apply(titled("Insomniac"), subject(boss, company = [immune_already, vulnerable]))
        self.assertEqual([record.name for record, note in changed], ["Boss", "Pup"])
        self.assertTrue(boss.status_immunities.sleep and vulnerable.status_immunities.sleep)

    def test_what_the_records_cannot_hold_is_left_to_the_battle(self):
        boss = enemy()
        before = vars(boss).copy()
        for title, hook in (("Veteran", affixes.Hook(levels = affixes.LEVELS)), ("Stout", affixes.Hook(hp = affixes.MULTIPLIER)),
                            ("Head Start", affixes.Hook(statuses = ("haste",))), ("Unseen", affixes.Hook(statuses = ("clear",)))):
            affix = titled(title)
            self.assertEqual(affix.hook, hook)
            self.assertEqual([record for record, note in affixes.apply(affix, subject(boss))], [boss])
            # (a status the record starts with could not be dispelled: it is not written there)
            self.assertEqual({key : value for key, value in vars(boss).items()}, before)

    def test_a_back_attack_changes_the_fight_not_its_enemies(self):
        backstabber = titled("Backstabber")
        self.assertEqual(backstabber.battle_type, bosses.BACK)
        self.assertEqual(affixes.apply(backstabber, subject(enemy())), [])
        self.assertIsNone(titled("Veteran").battle_type)

class TestRoll(unittest.TestCase):
    def subjects(self, count = 300):
        return [subject(enemy(evasion = 30, weak_elements = FIRE)) for _ in range(count)]

    def test_chance_by_difficulty(self):
        self.assertEqual([affixes.chance(BossRushOptions(difficulty = mode)) for mode in (EASY_MODE, NORMAL_MODE, HARD_MODE)],
                         [10, 33, 100])
        self.assertEqual(affixes.chance(BossRushOptions(difficulty = HARD_MODE, affix_chance = 0)), 0)
        self.assertEqual(affixes.chance(BossRushOptions(affix_chance = 75)), 75)

    def test_none_all_and_about_a_third(self):
        subjects = self.subjects(3000)
        self.assertEqual(affixes.roll(random.Random(1), subjects, 0), [None] * len(subjects))
        self.assertNotIn(None, affixes.roll(random.Random(1), subjects, 100))
        some = sum(affix is not None for affix in affixes.roll(random.Random(1), subjects, 33))
        self.assertAlmostEqual(some / len(subjects), 0.33, delta = 0.03)    # (one sigma is under 0.01)

    def test_one_each_and_only_what_fits(self):
        subjects = self.subjects()
        rolled = affixes.roll(random.Random(2), subjects, 100)
        self.assertEqual(len(rolled), len(subjects))
        for boss, affix in zip(subjects, rolled):
            self.assertIsInstance(affix, affixes.Affix)
            self.assertTrue(affix.fits(boss))

    def test_the_same_seed_rolls_the_same(self):
        rolls = [affixes.roll(random.Random(3), self.subjects(), 50) for _ in range(2)]
        self.assertEqual(*rolls)

    def test_kinds_come_by_their_weights(self):
        rolled = affixes.roll(random.Random(4), self.subjects(6000), 100)
        total = sum(affixes.WEIGHTS.values())
        for kind, weight in affixes.WEIGHTS.items():
            share = sum(affix.kind == kind for affix in rolled) / len(rolled)
            self.assertAlmostEqual(share, weight / total, delta = 0.02)

    def test_nothing_fits_nothing_rolled(self):
        # (a fight with no enemy to change, met from the side: no kind is left)
        nobody = affixes.Subject("Nobody", [], [], bosses.SIDE)
        self.assertEqual(affixes.options(nobody), {})
        self.assertEqual(affixes.roll(random.Random(5), [nobody] * 20, 100), [None] * 20)

class TestLog(unittest.TestCase):
    def test_lines(self):
        boss = enemy("Rizopas", vigor = 14)
        heavy = titled("Heavy Hitter")
        changed = affixes.apply(heavy, subject(boss, company = [enemy("Piranha", vigor = 13)]))
        lines = affixes.log_lines([[("Whelk", None, None)], [("Rizopas", heavy, changed), ("Leader", titled("Backstabber"), [])]])
        self.assertEqual(len(lines), 2)
        self.assertRegex(lines[0], r"^Affix \(chunk 2\)\s+Rizopas: Heavy Hitter \(Battle Power x1.5\) - Rizopas 14 > 21, Piranha 13 > 19$")
        self.assertRegex(lines[1], r"^Affix \(chunk 2\)\s+Leader: Backstabber \(attacks from behind\)$")
        self.assertEqual(len(affixes.log_lines([[("Whelk", None, None)]])), 1)

if __name__ == "__main__":
    unittest.main()
