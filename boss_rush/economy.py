"""The Boss Rush economy: what a chunk pays, what the staff charge, what the vault offers.

Every number a player can feel is a constant of this module (and of vendors.py, for the
shelves); tools/boss_rush_sim.py reports what they add up to over many seeds.  Nothing
here reads the rom: the caller passes the tables (experience per level, what a fight pays,
the catalog of items).

The bosses themselves pay little: next to no gp, a tenth of the experience a chunk should
be worth, a few magic points.  So a chunk is given a target for each of the three, and the
promoter's purse makes up what its bosses are expected to leave short.  A seed of stingy
bosses is as rich as one of generous bosses; only what is won beyond the target is luck.
"""
from dataclasses import dataclass, field
from boss_rush import vendors as shelves
from boss_rush.vendors import EQUIPMENT

STARTING_GP = 20000

# ---- the worth of a chunk: its bosses' own rewards and the purse together
PURSE_GP = (15000, 40000)   # the first chunk, and the last before the final; those between lie between
MAGIC_POINTS = 50           # each chunk
FINAL_LEVEL = 42            # the level the purses alone take a party to, by the final chunk
GUARANTEED = 0.5            # the share of a chunk's worth the purse holds however much the bosses paid

LEVEL_ROLL = 0.5            # a scaled monster's level is the chunk's -1 to +2: half a level up, on average
PARTY_SIZE = 4

# ---- the staff: prices are shares of the purse last won (of the first, before any is)
SCOUTING_SHARE = 0.15       # the bookie: the next three bosses by name
SPARRING_SHARE = 0.25       # the trainer: experience for the party, one level's worth at the next bosses' level
STUDY_SHARE = 0.10          # the trainer: magic points for the party
STUDY_MAGIC_POINTS = 10
SPARRING_LESSONS = 8        # in a whole run
STUDY_LESSONS = 12
INN_TENTS = 4               # a night costs this many tents before the final, and evenly less before that

# ---- the prize vault: three offers after every chunk but the last, rolled apart from each other
EQUIPMENT_PRIZE, EXPERIENCE_PRIZE, GP_PRIZE, MAGIC_POINTS_PRIZE, RESTORATIVES_PRIZE = \
    "equipment", "experience", "gp", "magic points", "restoratives"
PRIZE_WEIGHTS = {
    EQUIPMENT_PRIZE     : 40,
    EXPERIENCE_PRIZE    : 20,
    GP_PRIZE            : 20,
    MAGIC_POINTS_PRIZE  : 15,
    RESTORATIVES_PRIZE  : 5,
}
PRIZES = 3
PRIZE_LEVELS = 2            # experience: so many levels' worth at the next bosses' level
PRIZE_GP_SHARE = 0.5        # gp: of the purse the chunk was worth
PRIZE_MAGIC_POINTS = 40
# equipment: nothing plain; the best is rare at first and a third of the offers at the end
PRIZE_FIRST_TIERS = (0, 0, 60, 30, 10)
PRIZE_LAST_TIERS = (0, 0, 20, 50, 30)
# restoratives: what a third of the run calls for
RESTORATIVES = (
    (("Potion", 5), ("Fenix Down", 3), ("Tincture", 3), ("Tent", 1)),
    (("X-Potion", 3), ("Fenix Down", 4), ("Ether", 2), ("Tent", 2)),
    (("X-Potion", 5), ("Fenix Down", 5), ("X-Ether", 2), ("Elixir", 1), ("Tent", 2)),
)

class Experience:
    """The game's experience table.  to_next[level]: experience from that level to the one above."""
    MAX_LEVEL = 99

    def __init__(self, to_next):
        self.to_next = dict(to_next)
        self.totals = {1 : 0}
        for level in range(1, self.MAX_LEVEL):
            self.totals[level + 1] = self.totals[level] + self.to_next[level]

    def total(self, level):
        """Experience of a character of a level; a level and a half is halfway to the next."""
        level = max(1, min(level, self.MAX_LEVEL))
        whole = int(level)
        if whole == self.MAX_LEVEL:
            return self.totals[whole]
        return self.totals[whole] + round((level - whole) * self.to_next[whole])

    def level(self, total):
        """The level, with the fraction of the way to the next, of a character with so much experience."""
        level = 1
        while level < self.MAX_LEVEL and self.totals[level + 1] <= total:
            level += 1
        if level == self.MAX_LEVEL:
            return float(level)
        return level + (total - self.totals[level]) / self.to_next[level]

@dataclass
class Rewards:
    experience: int = 0     # each member of the party
    gp: int = 0
    magic_points: int = 0

    def __add__(self, other):
        return Rewards(self.experience + other.experience, self.gp + other.gp,
                       self.magic_points + other.magic_points)

    def text(self):
        return f"{self.gp} GP, {self.experience} Exp., {self.magic_points} magic points"

@dataclass
class Prices:
    inn: int
    scouting: int
    sparring: int
    study: int

@dataclass
class Prize:
    kind: str
    amount: int = 0         # experience (each member), gp or magic points
    ware: object = None     # equipment
    items: tuple = ()       # restoratives: (ware, how many)

    def text(self):
        if self.kind == EQUIPMENT_PRIZE:
            return self.ware.name
        if self.kind == EXPERIENCE_PRIZE:
            return f"{self.amount} Exp. each"
        if self.kind == GP_PRIZE:
            return f"{self.amount} GP"
        if self.kind == MAGIC_POINTS_PRIZE:
            return f"{self.amount} magic points"
        return "Supplies"

    def contents(self):
        return ", ".join(f"{ware.name} x{count}" for ware, count in self.items)

    def log_text(self):
        return f"Supplies ({self.contents()})" if self.items else self.text()

@dataclass
class ChunkEconomy:
    level: int                      # of its bosses
    prices: Prices                  # in the break before it
    sparring_experience: int        # what a sparring lesson gives each member in that break
    target: Rewards = None          # what it is worth; none of this for the final chunk
    natural: Rewards = None         # what its bosses are expected to pay of that
    purse: Rewards = None           # what the promoter adds
    prizes: list = field(default_factory = list)

@dataclass
class Economy:
    starting_gp: int
    chunks: list
    vendors: list

    def log_lines(self):
        lines = [f"Starting GP: {self.starting_gp}", ""]
        for number, chunk in enumerate(self.chunks, 1):
            prices = chunk.prices
            lines.append(f"Round {number}: inn {prices.inn}, scouting {prices.scouting}, "
                         f"sparring {prices.sparring} ({chunk.sparring_experience} Exp. each), study {prices.study}")
            if chunk.purse is not None:
                lines.append(f"    Bosses (expected): {chunk.natural.text()}")
                lines.append(f"    Purse: {chunk.purse.text()}")
                lines.append(f"    Vault: " + " / ".join(prize.log_text() for prize in chunk.prizes))
        lines += ["", "Vendors"]
        lines += ["    " + vendor.log_line() for vendor in self.vendors]
        return lines

def round_to(value, step):
    return int(value / step + 0.5) * step

def top_up(target, natural):
    """What the promoter adds to what the bosses paid.

    Sample check: a chunk worth 20000 gp whose bosses pay 800 has a purse of 19200;
    one whose bosses pay 15000 still has one of 10000.
    """
    return max(target - natural, target * GUARANTEED)

def level_targets(chunks, start_level):
    """The level the purses alone hold a party at, entering each chunk.

    Sample check, 7 chunks from level 15: 15, 19.5, 24, 28.5, 33, 37.5, 42.
    """
    return [start_level + (FINAL_LEVEL - start_level) * chunk / (chunks - 1) for chunk in range(chunks)]

def gp_targets(chunks):
    """The gp each chunk but the final is worth.  Sample check, 7 chunks: 15000, 20000 ... 40000."""
    first, last = PURSE_GP
    steps = max(chunks - 2, 1)
    return [round_to(first + (last - first) * min(chunk, steps) / steps, 100) for chunk in range(chunks - 1)]

def prices(chunks, tent):
    """What the staff charge in the break before each chunk.

    Sample check, 7 chunks, a tent at 1200: the inn asks 4800 * 1/7 = 700 gp before the
    first chunk and 4800 before the final; scouting the second chunk is 15% of the
    first purse, 2250 gp.
    """
    purses = gp_targets(chunks)
    result = []
    for chunk in range(chunks):
        purse = purses[max(chunk - 1, 0)]
        result.append(Prices(
            inn = round_to(INN_TENTS * tent * (chunk + 1) / chunks, 100),
            scouting = round_to(purse * SCOUTING_SHARE, 50),
            sparring = round_to(purse * SPARRING_SHARE, 50),
            study = round_to(purse * STUDY_SHARE, 50),
        ))
    return result

def natural(fights, level, party_size, pay):
    """What a chunk's bosses are expected to pay, all three fights won.

    pay(fight, level) -> Rewards of the whole fight at that monster level
    (experience there is the fight's total: the party shares it).
    """
    total = Rewards()
    for fight in fights:
        total += pay(fight, level + LEVEL_ROLL)
    return Rewards(int(total.experience / party_size), int(total.gp), int(total.magic_points))

def prize(rng, progress, next_level_experience, purse_gp, wares):
    """One offer of the vault."""
    kinds = list(PRIZE_WEIGHTS)
    kind = rng.choices(kinds, [PRIZE_WEIGHTS[kind] for kind in kinds])[0]
    if kind == EQUIPMENT_PRIZE:
        weights = shelves.tier_weights(progress, PRIZE_FIRST_TIERS, PRIZE_LAST_TIERS)
        ware = shelves.pick(rng, [ware for ware in wares if ware.kind in EQUIPMENT], weights)
        if ware is not None:
            return Prize(kind, ware = ware)
        kind = GP_PRIZE     # a seed with no equipment to give
    if kind == EXPERIENCE_PRIZE:
        return Prize(kind, amount = PRIZE_LEVELS * next_level_experience)
    if kind == GP_PRIZE:
        return Prize(kind, amount = round_to(purse_gp * PRIZE_GP_SHARE, 100))
    if kind == MAGIC_POINTS_PRIZE:
        return Prize(kind, amount = PRIZE_MAGIC_POINTS)
    by_name = {ware.name : ware for ware in wares}
    package = RESTORATIVES[min(int(progress * len(RESTORATIVES)), len(RESTORATIVES) - 1)]
    return Prize(kind, items = tuple((by_name[name], count) for name, count in package if name in by_name))

def economy(rng, plan, levels, start_level, experience, pay, catalog):
    """The economy of a planned run.

    plan: the BossRushPlan
    levels: the level of each chunk's bosses (boss_rush.scaling.chunk_levels)
    start_level: of the party
    experience: the Experience table
    pay(fight, level) -> Rewards of a whole fight at a monster level
    catalog: every Ware of the seed
    """
    chunks = len(plan.chunks)
    wares = shelves.on_sale(catalog)
    tent = next((ware.price for ware in catalog if ware.name == "Tent"), 1200)

    party_levels = level_targets(chunks, start_level)
    gp = gp_targets(chunks)
    result = []
    for index, (chunk, charge) in enumerate(zip(plan.chunks, prices(chunks, tent))):
        chunk_economy = ChunkEconomy(levels[index], charge, experience.to_next[levels[index]])
        if not chunk.final:
            chunk_economy.target = Rewards(
                experience.total(party_levels[index + 1]) - experience.total(party_levels[index]),
                gp[index], MAGIC_POINTS)
            party_size = min(PARTY_SIZE, plan_party_size(index))
            chunk_economy.natural = natural(chunk.fights, levels[index], party_size, pay)
            target, paid = chunk_economy.target, chunk_economy.natural
            chunk_economy.purse = Rewards(
                int(top_up(target.experience, paid.experience)),
                round_to(top_up(target.gp, paid.gp), 100),
                int(top_up(target.magic_points, paid.magic_points) + 0.5))
            progress = index / max(chunks - 2, 1)
            chunk_economy.prizes = [
                prize(rng, progress, experience.to_next[levels[index + 1]], gp[index], wares)
                for _ in range(PRIZES)]
        result.append(chunk_economy)

    return Economy(STARTING_GP, result, shelves.vendors(rng, chunks, catalog))

def plan_party_size(chunk_index):
    # three are drafted, and one more joins after every chunk
    from boss_rush.plan import DRAFT_PICKS
    return DRAFT_PICKS + chunk_index
