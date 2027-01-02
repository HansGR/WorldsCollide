"""Plan a Boss Rush: options in, the whole run out.

plan(rng, options) is the only entry point.  `rng` is anything with the
`random` module's interface (the module itself in a seed build, a seeded
random.Random in tests and simulations).  The plan it returns is everything
the ROM-writing side needs; nothing random is left for the game to decide.
"""
from dataclasses import dataclass, field

from boss_rush import bosses, budget

class PlanError(Exception):
    pass

EASY_MODE, NORMAL_MODE, HARD_MODE = "easy", "normal", "hard"
DIFFICULTIES = (EASY_MODE, NORMAL_MODE, HARD_MODE)

FINAL_KEFKA = "Kefka (Final)"

@dataclass
class BossRushOptions:
    chunks: int = budget.DEFAULT_CHUNKS     # combat chunks, the final gauntlet included
    difficulty: str = NORMAL_MODE
    dragons: bool = True                    # dragons join the pool
    phunbaba3: bool = False                 # Phunbaba 3 (BabaBreath) joins the pool
    marshal_lobos: bool = False             # Marshal keeps his Lobos (-bmkl)
    affix_chance: int = None                # percent of bosses with an affix; None: by the difficulty (boss_rush/affixes.py)
    final_affixes: bool = False             # the final chunk's bosses may have affixes too

@dataclass
class Fight:
    name: str
    points: int             # 0 for a final boss
    kind: str
    pack: int = None        # event pack id; None for a boss the ROM side has to build a pack for
    battle_type: str = bosses.FRONT
    affix: object = None    # its affix (boss_rush/affixes.py), given by the ROM side: it takes the enemies' records
    affixed: list = None    # ... and the enemies it changed, as affixes.apply() returned them

@dataclass
class Chunk:
    number: int             # 1-based
    fights: list
    budget: tuple = None    # (lowest, highest) points allowed; None for the final gauntlet
    final: bool = False

    @property
    def points(self):
        return sum(fight.points for fight in self.fights)

DRAFT_CANDIDATES = 5    # characters offered at the start
DRAFT_PICKS = 3         # of which the player takes this many

@dataclass
class BossRushPlan:
    options: BossRushOptions
    chunks: list = field(default_factory = list)
    candidates: list = field(default_factory = list)    # character ids offered in the opening draft
    marshal_company: str = None             # the monster Marshal brings two of; his points follow from it

    @property
    def fights(self):
        return [fight for chunk in self.chunks for fight in chunk.fights]

    def log_lines(self, character_names = None):
        lines = []
        if self.candidates:
            names = [character_names[candidate] if character_names else str(candidate)
                     for candidate in self.candidates]
            lines.append(f"{'Draft (' + str(DRAFT_PICKS) + ' of ' + str(len(names)) + ')':<40} {', '.join(names)}")
        for chunk in self.chunks:
            if chunk.final:
                title = f"Chunk {chunk.number} (final)"
            else:
                title = f"Chunk {chunk.number} ({chunk.points} points, budget {chunk.budget[0]}-{chunk.budget[1]})"
            names = ", ".join(f"{fight.name} [{fight.points}]" if fight.points else fight.name
                              for fight in chunk.fights)
            lines.append(f"{title:<40} {names}")
        if any(fight.name == bosses.MARSHAL for fight in self.fights):
            lines.append(f"{'Marshal brings':<40} {self.marshal_company} x2")
        return lines

def _fight(boss):
    return Fight(boss.name, boss.points, boss.kind, boss.pack, boss.battle_type)

def _draw_chunk(rng, number, limits, remaining):
    """Three bosses whose points add up to a total within `limits`, taken out of `remaining`.

    `remaining` maps points -> the bosses of that rating not yet fought.  Every
    (total, composition) the remaining bosses can still fill is equally likely
    to be chosen from the totals; then one composition of that total.
    """
    lowest, highest = limits
    affordable = {}
    for total in range(lowest, highest + 1):
        possible = [composition for composition in budget.compositions(total)
                    if all(composition.count(points) <= len(remaining[points]) for points in set(composition))]
        if possible:
            affordable[total] = possible
    if not affordable:
        raise PlanError(f"chunk {number}: no bosses left to fill a budget of {lowest}-{highest} points")

    total = rng.choice(sorted(affordable))
    composition = rng.choice(affordable[total])

    fights = []
    for points in composition:
        boss = rng.choice(remaining[points])
        remaining[points].remove(boss)      # no boss is fought twice
        fights.append(_fight(boss))
    rng.shuffle(fights)                     # the order inside a chunk is not by difficulty
    return Chunk(number, fights, limits)

def _draw_final(rng, number, remaining):
    """The final gauntlet.

    Provisional, until the final boss roster is brought over: two hard
    bosses that were not fought earlier, then final Kefka alone.
    """
    if len(remaining[bosses.HARD]) < budget.FIGHTS_PER_CHUNK - 1:
        raise PlanError("final chunk: not enough hard bosses left")
    openers = rng.sample(remaining[bosses.HARD], budget.FIGHTS_PER_CHUNK - 1)
    for boss in openers:
        remaining[bosses.HARD].remove(boss)
    fights = [_fight(boss) for boss in openers]
    fights.append(Fight(FINAL_KEFKA, 0, bosses.FINAL))
    return Chunk(number, fights, final = True)

def draft_candidates(rng, characters, seeded = ()):
    """The characters offered in the opening draft.

    characters: every character id that may be drafted
    seeded:     characters that must be among the candidates (the seed's starting party)
    """
    candidates = list(seeded)[:DRAFT_CANDIDATES]
    others = [character for character in characters if character not in candidates]
    candidates += rng.sample(others, DRAFT_CANDIDATES - len(candidates))
    return candidates

def plan(rng, options = None):
    if options is None:
        options = BossRushOptions()
    if options.difficulty not in DIFFICULTIES:
        raise ValueError(f"unknown difficulty {options.difficulty!r}")

    limits = budget.budgets(options.chunks)

    # Marshal's company first: it decides which third of the pool he is in (one monster in
    # eleven each, as WC rolls it: 4 in 11 easy, 4 in 11 moderate, 3 in 11 hard)
    if options.marshal_lobos:
        marshal_company = bosses.MARSHAL_LOBOS
    else:
        marshal_company = rng.choice([name for names in bosses.MARSHAL_COMPANY.values() for name in names])

    remaining = {points : [] for points in (bosses.EASY, bosses.MODERATE, bosses.HARD)}
    for boss in bosses.pool(dragons = options.dragons, phunbaba3 = options.phunbaba3,
                            marshal_company = marshal_company):
        remaining[boss.points].append(boss)

    # the final gauntlet opens with two hard bosses: hold them back from the normal chunks
    reserved = rng.sample(remaining[bosses.HARD], budget.FIGHTS_PER_CHUNK - 1)
    for boss in reserved:
        remaining[bosses.HARD].remove(boss)

    result = BossRushPlan(options, marshal_company = marshal_company)
    for index, chunk_limits in enumerate(limits):
        result.chunks.append(_draw_chunk(rng, index + 1, chunk_limits, remaining))

    remaining[bosses.HARD] = reserved
    result.chunks.append(_draw_final(rng, len(limits) + 1, remaining))
    return result
