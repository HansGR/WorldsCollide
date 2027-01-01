"""Check the Boss Rush trainer's lessons: the field commands GrantExperience and GrantMagicPoints.

Buys lessons with a party whose experience, relics and espers are set up by
hand, and compares the result with what the seed's own tables say:

- sparring: a character exactly at level 15's experience reaches exactly level
  16 with one level's worth; one short by a single point does not; an Exp. Egg
  doubles the amount; the level brings the esper's bonus and more max HP;
  nobody outside the party gains anything; the price is taken;
- without the gold nothing is given and nothing is taken;
- the trainer has only so many lessons to give in a run;
- the experience cap holds, and a character carried to it is level 99;
- study: the spells of the equipped esper and of equipment progress by
  learn rate x magic points, and are learned at 100;
- a grant of more than ten magic points (a copy of the seed patched to give
  26) is not wrapped by the battle's 8 bit arithmetic;
- the game goes on afterwards: the party wins the first chunk.

    python3 wc.py -i vanilla.smc -o seed.smc -rush -sl
    python3 tools/playtest/boss_rush_lessons.py seed.smc
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.playtest import boss_rush_run as rush
from tools.playtest import boss_rush_staff as staff
from tools.playtest import harness

# rom tables
EXP_TABLE, EXP_ENTRIES = 0x2d8220, 98           # experience from level i + 1 to i + 2, divided by 8
EXP_CAP = 0x026276                              # 3 bytes
ESPERS, ESPER_SIZE, ESPER_COUNT = 0x186e00, 11, 27      # 5 x (learn rate, spell), level up bonus
ITEMS, ITEM_SIZE, ITEM_COUNT = 0x185000, 30, 255        # +3 learn rate, +4 spell taught
HP_GAIN = 0x26f49e                              # max hp gained on reaching level i

# ram, per character (37 bytes apart)
BLOCK = 37
LEVEL, MAX_HP, EXPERIENCE, STATS, ESPER, RELICS = 0x1608, 0x160b, 0x1611, 0x161a, 0x161e, (0x1623, 0x1624)
SPELLS, SPELL_COUNT = 0x1a6e, 54
KNOWN = 0xff
GP = 0x1860                                     # 3 bytes

NO_ESPER = 0xff
EXP_EGG = 228
STUDY_MAGIC_POINTS = 10                         # boss_rush.economy
SPARRING_LESSONS = 8                            # all there are in a run
SPARRING_WORD = 5                               # data.event_word.BOSS_RUSH_SPARRING
YES = 0
SOUND_EFFECT = 0xf4                             # field command; 141 is played after a lesson
FIRST_CHUNK_LEVEL = 15                          # args.boss_rush
BIG_STUDY = 26                                  # x a learn rate of 10 = 260: 4 in 8 bits

class Lessons(staff.Staff):
    def __init__(self, rom_path, log_path = None):
        super().__init__(rom_path)
        self.to_next = [8 * int.from_bytes(self.rom[EXP_TABLE + 2 * index : EXP_TABLE + 2 * index + 2], "little")
                        for index in range(EXP_ENTRIES)]
        self.cap = int.from_bytes(self.rom[EXP_CAP : EXP_CAP + 3], "little")
        first = rush.planned_economy(log_path or os.path.splitext(rom_path)[0] + ".txt")["rounds"][0]
        self.price = {staff.SPARRING : first["sparring"], staff.STUDY : first["study"]}
        self.sparring_experience = first["sparring experience"]

    # the seed's tables
    def total(self, level):
        """Experience a character of this level has at least."""
        return sum(self.to_next[:level - 1])

    def level_for(self, experience):
        level = 1
        while level < 99 and self.total(level + 1) <= experience:
            level += 1
        return level

    def esper(self, esper):
        """([(learn rate, spell)], level up bonus) of an esper."""
        data = self.rom[ESPERS + ESPER_SIZE * esper : ESPERS + ESPER_SIZE * (esper + 1)]
        taught = [(data[2 * index], data[2 * index + 1]) for index in range(5)]
        return [(rate, spell) for rate, spell in taught if spell < SPELL_COUNT and rate], data[10]

    def teaching_item(self):
        """(item, learn rate, spell) of some piece of equipment that teaches a spell."""
        for item in range(ITEM_COUNT):
            rate, spell = self.rom[ITEMS + ITEM_SIZE * item + 3], self.rom[ITEMS + ITEM_SIZE * item + 4]
            if rate and spell < SPELL_COUNT and item != EXP_EGG:
                return item, rate, spell
        raise AssertionError("no equipment teaches a spell in this seed")

    # ram
    def get(self, address, character, size = 1):
        address += BLOCK * character
        return sum(self.core.read_u8(address + index) << (8 * index) for index in range(size))

    def put(self, address, character, value, size = 1):
        address += BLOCK * character
        for index in range(size):
            self.core.write_u8(address + index, value >> (8 * index) & 0xff)

    def spell(self, character, spell):
        return self.core.read_u8(SPELLS + SPELL_COUNT * character + spell)

    def set_spell(self, character, spell, value):
        self.core.write_u8(SPELLS + SPELL_COUNT * character + spell, value)

    def gp(self):
        return sum(self.core.read_u8(GP + index) << (8 * index) for index in range(3))

    def set_gp(self, value):
        for index in range(3):
            self.core.write_u8(GP + index, value >> (8 * index) & 0xff)

    def lesson(self, which):
        self.face_trainer()
        self.answer(which, YES)
        self.finish()

    def open(self):
        self.h.boot_to_game_start()
        self.h.run(600)
        self.draft()
        self.draft_espers()

def progress(before, rate, points):
    """A spell's learned byte after `points` magic points at a learn rate."""
    if before == KNOWN:
        return KNOWN
    return KNOWN if before + rate * points >= 100 else before + rate * points

def check_sparring(run):
    party = run.party()
    exact, short, egg = party[:3]
    level = FIRST_CHUNK_LEVEL
    amount = run.to_next[level - 1]
    price = run.price[staff.SPARRING]
    assert run.sparring_experience == amount, \
           f"a bout before round 1 gives {run.sparring_experience}: a level at {level} is {amount}"

    # an esper whose level up bonus is a stat: bonus 9-16 = vigor, speed, stamina, mag.pwr, +1 (odd) or +2
    bonus_esper = next((esper for esper in range(ESPER_COUNT) if 9 <= run.esper(esper)[1] <= 16), None)
    for character in party:
        run.put(LEVEL, character, level)
        run.put(EXPERIENCE, character, run.total(level), 3)
        run.put(ESPER, character, NO_ESPER)
        for relic in RELICS:
            if run.get(relic, character) == EXP_EGG:
                run.put(relic, character, 0xff)
    run.put(EXPERIENCE, short, run.total(level) - 1, 3)
    run.put(RELICS[0], egg, EXP_EGG)
    if bonus_esper is not None:
        bonus = run.esper(bonus_esper)[1]
        stat, gain = (bonus - 9) // 2, 1 if bonus % 2 else 2
        run.put(ESPER, exact, bonus_esper)
        stat_before = run.get(STATS + stat, exact)
    max_hp_before = run.get(MAX_HP, exact, 2) & 0x3fff
    others = {character : (run.get(LEVEL, character), run.get(EXPERIENCE, character, 3))
              for character in range(14) if character not in party}
    run.set_gp(3 * price)

    run.lesson(staff.SPARRING)

    assert run.gp() == 2 * price, f"gp {run.gp()} after a lesson of {price}"
    got = {character : (run.get(LEVEL, character), run.get(EXPERIENCE, character, 3)) for character in party}
    assert got[exact] == (level + 1, run.total(level + 1)), f"exactly enough for a level: {got[exact]}"
    assert got[short] == (level, run.total(level + 1) - 1), f"one point short of a level: {got[short]}"
    doubled = run.total(level) + 2 * amount
    assert got[egg] == (run.level_for(doubled), doubled), f"with an Exp. Egg: {got[egg]}, expected experience {doubled}"
    print(f"sparring at level {level}: {amount} experience; exact {got[exact]}, a point short {got[short]}, "
          f"Exp. Egg {got[egg]}")

    gain_hp = run.rom[HP_GAIN + level + 1]
    max_hp = run.get(MAX_HP, exact, 2) & 0x3fff
    assert max_hp >= max_hp_before + gain_hp, f"max hp {max_hp_before} -> {max_hp}, the level alone gives {gain_hp}"
    if bonus_esper is not None:
        stat_after = run.get(STATS + stat, exact)
        assert stat_after == min(stat_before + gain, 128), f"esper bonus: stat {stat} {stat_before} -> {stat_after}"
        print(f"  max hp {max_hp_before} -> {max_hp}; esper {bonus_esper}'s bonus: stat {stat} {stat_before} -> {stat_after}")
    for character, before in others.items():
        assert (run.get(LEVEL, character), run.get(EXPERIENCE, character, 3)) == before, \
               f"character {character} is not in the party and gained something"

    # no gold, no lesson
    run.set_gp(price - 1)
    run.lesson(staff.SPARRING)
    assert run.gp() == price - 1, "gold was taken for a lesson not given"
    assert {character : (run.get(LEVEL, character), run.get(EXPERIENCE, character, 3)) for character in party} == got, \
           "a lesson was given for nothing"
    print("  no gold, no lesson")

    # nor once the trainer has given them all
    given = run.h.event_word(SPARRING_WORD)
    assert given == 1, f"{given} sparring lessons counted after one"
    run.core.write_u16(harness.EVENT_WORD_BASE + 2 * SPARRING_WORD, SPARRING_LESSONS)
    run.set_gp(price)
    run.face_trainer()
    run.answer(staff.SPARRING)
    run.finish()
    assert run.gp() == price, "gold was taken by a trainer with nothing left to teach"
    assert {character : (run.get(LEVEL, character), run.get(EXPERIENCE, character, 3)) for character in party} == got
    run.core.write_u16(harness.EVENT_WORD_BASE + 2 * SPARRING_WORD, given)
    print(f"  and no more than {SPARRING_LESSONS} lessons")

def check_cap(run):
    character = run.party()[0]
    run.put(EXPERIENCE, character, run.cap - 100, 3)
    run.set_gp(run.price[staff.SPARRING])
    run.lesson(staff.SPARRING)
    experience, level = run.get(EXPERIENCE, character, 3), run.get(LEVEL, character)
    max_hp = run.get(MAX_HP, character, 2) & 0x3fff
    assert experience == run.cap, f"experience {experience}, the cap is {run.cap}"
    assert level == run.level_for(run.cap), f"level {level} at the cap, expected {run.level_for(run.cap)}"
    assert max_hp <= 9999
    print(f"experience cap: {experience}, level {level}, max hp {max_hp}")

def study_setup(run, want_rate = None):
    """Equip an esper and a teaching relic on two characters with a spell list; forget their spells.
    Returns [(character, rate, spell)]."""
    learners = [character for character in run.party() if character < 12]
    assert len(learners) >= 2, "fewer than two of the party can learn spells: try another seed"
    with_esper, with_relic = learners[:2]

    espers = [esper for esper in range(ESPER_COUNT) if len(run.esper(esper)[0]) >= 2]
    if want_rate:
        espers = [esper for esper in espers if any(rate in want_rate for rate, _ in run.esper(esper)[0])]
    assert espers, "no esper with the learn rates wanted: try another seed"
    esper = espers[0]
    item, item_rate, item_spell = run.teaching_item()

    for character in run.party():
        run.put(ESPER, character, NO_ESPER)
    run.put(ESPER, with_esper, esper)
    run.put(RELICS[1], with_relic, item)
    taught = [(with_esper, rate, spell) for rate, spell in run.esper(esper)[0]] + [(with_relic, item_rate, item_spell)]
    for character, rate, spell in taught:
        run.set_spell(character, spell, 0)
    return taught

def check_study(run):
    taught = study_setup(run)
    known = (taught[0][0], taught[0][2])            # one of the esper's spells is known already
    run.set_spell(*known, KNOWN)
    untaught = {(character, spell) : run.spell(character, spell)
                for character in range(12) for spell in range(SPELL_COUNT)
                if (character, spell) not in [(who, what) for who, _, what in taught]}
    run.set_gp(2 * run.price[staff.STUDY])

    expected = {(character, spell) : (KNOWN if (character, spell) == known else 0) for character, _, spell in taught}
    for lessons in (1, 2):
        run.lesson(staff.STUDY)
        for character, rate, spell in taught:
            expected[character, spell] = progress(expected[character, spell], rate, STUDY_MAGIC_POINTS)
            got = run.spell(character, spell)
            assert got == expected[character, spell], \
                   f"lesson {lessons}: character {character} spell {spell} at rate {rate} is {got}, " \
                   f"expected {expected[character, spell]}"
        print(f"study {lessons}: " + ", ".join(f"x{rate} -> {'learned' if expected[who, what] == KNOWN else expected[who, what]}"
                                               for who, rate, what in taught))
    assert run.gp() == 0
    for (character, spell), before in untaught.items():
        assert run.spell(character, spell) == before, f"character {character} spell {spell} changed untaught"

def check_big_study(rom_path):
    """On a copy of the seed whose study lesson gives BIG_STUDY points."""
    rom = bytearray(open(rom_path, "rb").read())
    # (the only grant of so many points that is followed by the lesson's sound)
    lesson = bytes([0x67, STUDY_MAGIC_POINTS, SOUND_EFFECT, 141])
    places = [index for index in range(len(rom) - len(lesson)) if rom[index : index + len(lesson)] == lesson]
    assert len(places) == 1, f"the study lesson's command was found {len(places)} times in the rom"
    rom[places[0] + 1] = BIG_STUDY

    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "big_study.smc")
        open(path, "wb").write(rom)
        run = Lessons(path, os.path.splitext(rom_path)[0] + ".txt")
        run.open()
        taught = study_setup(run, want_rate = (10, 20))
        run.set_gp(run.price[staff.STUDY])
        run.lesson(staff.STUDY)
        for character, rate, spell in taught:
            got, expected = run.spell(character, spell), progress(0, rate, BIG_STUDY)
            assert got == expected, f"{BIG_STUDY} magic points at rate {rate}: {got}, expected {expected}" \
                                    f" (8 bit arithmetic would give {rate * BIG_STUDY % 256})"
        print(f"{BIG_STUDY} magic points at once: " + ", ".join(
              f"x{rate} -> {'learned' if progress(0, rate, BIG_STUDY) == KNOWN else rate * BIG_STUDY}"
              for _, rate, _ in taught))

def main():
    rom_path = sys.argv[1]
    run = Lessons(rom_path)
    run.open()
    check_sparring(run)
    check_study(run)
    check_cap(run)

    # and the game goes on
    run.walk_to_promoter()
    assert run.mash(lambda: run.chunk() == 1 and not run.in_battle(), timeout = 60 * 60 * 20), \
           "the first chunk did not finish after the lessons"
    print("the party went on to win the first chunk")

    check_big_study(rom_path)
    print("OK")

if __name__ == "__main__":
    main()
