"""Affixes: one random buff on a boss, decided with the seed.

A fight has at most one.  An affix is offered to a fight only where it would
change something (no "Goddess now nullifies Pearl" when she absorbs it), and
it touches no script: it edits the enemies' records, or what the battle sets up
for them as it loads them (levels, HP and starting statuses, which the records
cannot say: see `Affix.hook`), or the way the party meets them.

Nothing here reads the ROM.  The fights come as `Subject`s, which hold the
enemy records of a formation (data/enemy.py's, or anything with their
attributes), and `roll` gives each an affix or none.

The numbers are a first draft for review: the multiplier, the levels and the
weights of the kinds are the constants below.
"""
from dataclasses import dataclass, field

from boss_rush import bosses
from boss_rush.plan import EASY_MODE, NORMAL_MODE, HARD_MODE

# how likely a boss is to have one, in percent
CHANCE = {EASY_MODE : 10, NORMAL_MODE : 33, HARD_MODE : 100}

MULTIPLIER = (3, 2)     # "x1.5", as a fraction
LEVELS = 5
BYTE = 255
EVASION_CAP = 100       # (the game doubles an evasion before it takes it from 255)

ELEMENTS = ("Fire", "Ice", "Bolt", "Poison", "Wind", "Pearl", "Earth", "Water")    # in the order of their bits

# the kinds, and how often each is drawn where a fight could have several
BACK_ATTACK, NULLIFY, ABSORB, STAT, TOUGHNESS, HEALTH, VETERAN, STARTS_WITH, IMMUNITY = (
    "back attack", "nullify", "absorb", "stat", "toughness", "health", "levels", "starts with", "immunity")
WEIGHTS = {
    BACK_ATTACK : 2,
    NULLIFY     : 3,
    ABSORB      : 1,
    STAT        : 3,
    TOUGHNESS   : 2,
    HEALTH      : 2,
    VETERAN     : 2,
    STARTS_WITH : 3,
    IMMUNITY    : 2,
}

# bosses an affix cannot be told of truthfully
# (nor is it offered where the formation has its own way to meet the party: GhostTrain comes
# from behind as it is, the Cranes close in from both sides, and Tentacles, Goddess and the
# opera's Ultros are surrounded)
NO_BACK_ATTACK = ("Chadarnook",     # the painting hangs on its wall
                  "SrBehemoth")     # the second one comes from behind by himself
NO_ELEMENTS = ("MagiMaster",)       # WallChange rewrites them every turn

@dataclass
class Subject:
    """A fight as the affixes see it."""
    name: str
    leaders: list                   # the records of its bosses: what an affix has to change
    enemies: list = None            # every record of its formation, the leaders among them: what it is applied to
    battle_type: str = bosses.FRONT # how its formation has the party meet it

    def __post_init__(self):
        if self.enemies is None:
            self.enemies = list(self.leaders)

@dataclass(frozen = True)
class Hook:
    """What the battle adds to an enemy as it loads it (the enemy's record has no place for these)."""
    levels: int = 0
    statuses: tuple = ()            # status names (data/status_effects.py) set as the battle starts, and no more lasting than a spell's
    hp: tuple = None                # (numerator, denominator) of its HP after scaling

@dataclass(frozen = True)
class Affix:
    kind: str
    title: str                      # "Grounded"
    effect: str                     # "nullifies Bolt"

    @property
    def text(self):
        return f"{self.title} ({self.effect})"

    # the three ways an affix takes effect; each kind overrides what it needs
    battle_type = None              # how the party meets the fight
    hook = None                     # a Hook for every enemy it changes

    def changes(self, enemy):
        """Whether this enemy would be any different for it."""
        return True

    def apply(self, enemy):
        """Edit the enemy's record.  May return a note for the log ("55 > 82")."""

    def fits(self, subject):
        """Whether the fight can have it: it has to change at least half of its bosses."""
        changed = sum(1 for leader in subject.leaders if self.changes(leader))
        return changed > 0 and 2 * changed >= len(subject.leaders)

@dataclass(frozen = True)
class BackAttack(Affix):
    battle_type = bosses.BACK

    def fits(self, subject):
        return subject.battle_type == bosses.FRONT and subject.name not in NO_BACK_ATTACK

@dataclass(frozen = True)
class Nullify(Affix):
    element: int = 0                # bit

    def changes(self, enemy):
        return not (enemy.immune_elements | enemy.absorb_elements) & self.element

    def apply(self, enemy):
        enemy.immune_elements |= self.element
        enemy.weak_elements &= ~self.element

    def fits(self, subject):
        return subject.name not in NO_ELEMENTS and super().fits(subject)

@dataclass(frozen = True)
class Absorb(Affix):
    element: int = 0

    def changes(self, enemy):
        return not enemy.absorb_elements & self.element

    def apply(self, enemy):
        enemy.absorb_elements |= self.element
        enemy.weak_elements &= ~self.element

    def fits(self, subject):
        return subject.name not in NO_ELEMENTS and super().fits(subject)

def multiplied(value, cap):
    return min(value * MULTIPLIER[0] // MULTIPLIER[1], cap)

@dataclass(frozen = True)
class Stat(Affix):
    attribute: str = ""
    cap: int = BYTE

    def changes(self, enemy):
        # (a capped stat that gains next to nothing is no affix: at least a tenth more)
        value = getattr(enemy, self.attribute)
        return 10 * multiplied(value, self.cap) >= 11 * value and value > 0

    def apply(self, enemy):
        before = getattr(enemy, self.attribute)
        setattr(enemy, self.attribute, multiplied(before, self.cap))
        return f"{before} > {getattr(enemy, self.attribute)}"

def toughened(value):
    # the game lets (255 - defense) / 256 of a hit through: this lets 1 / 1.5 of that through
    return BYTE - (BYTE - value) * MULTIPLIER[1] // MULTIPLIER[0]

@dataclass(frozen = True)
class Toughness(Affix):
    """A defense raised so that a third less damage gets through, whatever the defense was.

    (Defense x1.5 would be nothing for a low one and everything for a high one: from 170 up
    it is 255, and nothing physical does more than 1.)
    """
    attribute: str = ""

    def changes(self, enemy):
        return toughened(getattr(enemy, self.attribute)) > getattr(enemy, self.attribute)

    def apply(self, enemy):
        before = getattr(enemy, self.attribute)
        setattr(enemy, self.attribute, toughened(before))
        return f"{before} > {getattr(enemy, self.attribute)}"

@dataclass(frozen = True)
class Health(Affix):
    hook = Hook(hp = MULTIPLIER)

@dataclass(frozen = True)
class Veteran(Affix):
    hook = Hook(levels = LEVELS)

@dataclass(frozen = True)
class StartsWith(Affix):
    status: str = ""

    @property
    def hook(self):
        return Hook(statuses = (self.status,))

    def changes(self, enemy):
        return not getattr(enemy.status_effects, self.status) and not getattr(enemy.status_immunities, self.status)

@dataclass(frozen = True)
class Immunity(Affix):
    status: str = ""

    def changes(self, enemy):
        return not getattr(enemy.status_immunities, self.status)

    def apply(self, enemy):
        setattr(enemy.status_immunities, self.status, 1)

_NULLIFIES = ("Fireproof", "Antifreeze", "Grounded", "Inoculated", "Aerodynamic", "Shady", "Surefooted", "Waterproof")
_ABSORBS = ("Furnace", "Icebox", "Capacitor", "Acquired Taste", "Windmill", "Sunbather", "Deep Roots", "Sponge")
_STATS = (
    ("speed",         "Caffeinated",  "Speed",        BYTE),
    ("vigor",         "Heavy Hitter", "Battle Power", BYTE),
    ("magic",         "Arcane",       "Magic Power",  BYTE),
    ("evasion",       "Slippery",     "Evade",        EVASION_CAP),
    ("magic_evasion", "Elusive",      "MBlock",       EVASION_CAP),
)
_TOUGHNESSES = (
    ("defense",       "Armored",      "physical"),
    ("magic_defense", "Warded",       "magic"),
)
_STARTS = (
    ("haste",   "Head Start",  "Haste"),
    ("safe",    "Guarded",     "Safe"),
    ("shell",   "Hard-Shelled", "Shell"),
    ("reflect", "Mirrored",    "Reflect"),
    ("clear",   "Unseen",      "Clear"),
)
_IMMUNITIES = (
    ("poison",  "Iron Stomach",  "Poison"),
    ("imp",     "Impervious",    "Imp"),
    ("petrify", "Rolling Stone", "Petrify"),
    ("death",   "Deathless",     "instant death"),
    ("condemn", "Pardoned",      "Condemned"),
    ("mute",    "Loudmouth",     "Mute"),
    ("berserk", "Level-Headed",  "Berserk"),
    ("muddle",  "Clear-Headed",  "Muddle"),
    ("seizure", "Steady",        "Seizure"),
    ("sleep",   "Insomniac",     "Sleep"),
    ("slow",    "Punctual",      "Slow"),
    ("stop",    "Unstoppable",   "Stop"),
)

def _times():
    whole, tenths = divmod(10 * MULTIPLIER[0] // MULTIPLIER[1], 10)
    return f"x{whole}.{tenths}"

def _less():
    # what no longer gets through, as the fraction it is
    return f"{MULTIPLIER[0] - MULTIPLIER[1]}/{MULTIPLIER[0]}"

def _catalogue():
    affixes = [BackAttack(BACK_ATTACK, "Backstabber", "attacks from behind")]
    for index, element in enumerate(ELEMENTS):
        affixes.append(Nullify(NULLIFY, _NULLIFIES[index], f"nullifies {element}", 1 << index))
        affixes.append(Absorb(ABSORB, _ABSORBS[index], f"absorbs {element}", 1 << index))
    for attribute, title, name, cap in _STATS:
        affixes.append(Stat(STAT, title, f"{name} {_times()}", attribute, cap))
    for attribute, title, damage in _TOUGHNESSES:
        affixes.append(Toughness(TOUGHNESS, title, f"takes {_less()} less {damage} damage", attribute))
    affixes.append(Health(HEALTH, "Stout", f"HP {_times()}"))
    affixes.append(Veteran(VETERAN, "Veteran", f"+{LEVELS} levels"))
    for status, title, name in _STARTS:
        affixes.append(StartsWith(STARTS_WITH, title, f"starts with {name}", status))
    for status, title, name in _IMMUNITIES:
        affixes.append(Immunity(IMMUNITY, title, f"immune to {name}", status))
    return affixes

CATALOGUE = _catalogue()

def options(subject):
    """The affixes a fight could have, by kind."""
    result = {}
    for affix in CATALOGUE:
        if affix.fits(subject):
            result.setdefault(affix.kind, []).append(affix)
    return result

def pick(rng, subject):
    """An affix for the fight: a kind by its weight, then one of that kind.  None if nothing fits."""
    possible = options(subject)
    if not possible:
        return None
    kinds = sorted(possible, key = list(WEIGHTS).index)
    kind = rng.choices(kinds, weights = [WEIGHTS[kind] for kind in kinds])[0]
    return rng.choice(possible[kind])

def chance(options):
    """The percent of bosses with an affix in a run of these options."""
    return CHANCE[options.difficulty] if options.affix_chance is None else options.affix_chance

def roll(rng, subjects, percent):
    """An affix or None for each fight, in order: each has `percent` chances in a hundred of one."""
    return [pick(rng, subject) if rng.randrange(100) < percent else None for subject in subjects]

def apply(affix, subject):
    """Give the fight its affix: edit its enemies' records.

    Returns the enemies it changed, each with the record's note of it (or None).  What the
    records cannot hold is the affix's `hook` and `battle_type`, for the caller to put into
    the ROM for those enemies and that fight.
    """
    if affix.battle_type is not None:
        return []       # (it is the fight that changes)
    changed = [enemy for enemy in subject.enemies if affix.changes(enemy)]
    return [(enemy, affix.apply(enemy)) for enemy in changed]

def log_lines(chunks):
    """chunks: for each chunk, its fights as (name, affix or None, what apply() returned)."""
    lines = []
    for number, fights in enumerate(chunks, 1):
        for name, affix, changed in fights:
            if affix is None:
                continue
            line = f"{'Affix (chunk ' + str(number) + ')':<40} {name}: {affix.text}"
            if changed:
                # who has it (not everybody of a formation needs to), and the record's numbers
                line += " - " + ", ".join(enemy.name + (f" {note}" if note else "") for enemy, note in changed)
            lines.append(line)
    if not lines:
        lines.append(f"{'Affixes':<40} none")
    return lines
