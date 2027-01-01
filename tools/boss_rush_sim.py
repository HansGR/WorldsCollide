"""Boss Rush economy simulator: what the numbers of boss_rush/economy.py and vendors.py add up to.

Builds a seed's tables once, the way wc.py does (nothing is written), then rolls the
planners for many runs and plays each by a few ways of spending:

    python3 tools/boss_rush_sim.py -i vanilla.smc [-n 300] [-rush hard] [-brc 9] [other flags]

and reports, next to the design's targets:

- the level a founding member enters the final chunk at (target: 42 for who ignores
  experience, 42 to 46 for most, about 50 and no more than +10 for who chases it);
- where the gp comes from and goes, and how much of what the vendors carry it buys;
- what the vault offers, and how often each boss is met.

The players are simple: nobody sells anything, nobody wears an Exp. Egg, every boss
pays what boss_rush.economy expects of it (Marshal with the company of the one seed
whose tables were built, whatever a simulated run rolls for him).
"""
import contextlib
import io
import os
import random
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def seed_tables(flags):
    """Run the randomizer up to the end of its events; (the Boss Rush event's tables, the plan's options)."""
    sys.argv = ["wc.py"] + flags
    found = {}
    with contextlib.redirect_stdout(io.StringIO()):
        import args
        from memory.memory import Memory
        memory = Memory()
        from data.data import Data
        data = Data(memory.rom, args)

        import event.boss_rush as arena
        build = arena.BossRush.arena_mod
        def arena_mod(self):
            build(self)
            found["event"] = self
        arena.BossRush.arena_mod = arena_mod
        from event.events import Events
        Events(memory.rom, args, data)
    event = found["event"]
    return event.economy_tables(), event.options

# ---- ways of spending: bouts(break, breaks, left) -> sparring lessons wanted in a break (0 = before the
# first chunk, breaks - 1 = before the final); prize(prizes, rng) -> the vault's offer taken
def kind_order(*kinds):
    def choose(prizes, rng):
        return min(prizes, key = lambda prize: kinds.index(prize.kind))
    return choose

def make_policies(economy):
    equipment, experience, gp, magic, supplies = (economy.EQUIPMENT_PRIZE, economy.EXPERIENCE_PRIZE, economy.GP_PRIZE,
                                                  economy.MAGIC_POINTS_PRIZE, economy.RESTORATIVES_PRIZE)
    return [
        # never a bout, and experience only if the vault has nothing else
        ("ignores experience", lambda index, breaks, left: 0, kind_order(equipment, gp, magic, supplies, experience)),
        # a bout in each of the last three breaks, and whatever the vault shows first
        ("most players", lambda index, breaks, left: 1 if index >= breaks - 3 else 0,
         lambda prizes, rng: rng.choice(prizes)),
        # saves for every bout the trainer has, bought when they are worth the most, and always the vault's experience
        ("chases experience", lambda index, breaks, left: left if index == breaks - 1 else 0,
         kind_order(experience, equipment, gp, magic, supplies)),
    ]

def play(money, economy, experience, start_level, bouts, choose, rng):
    """One run by one way of spending; what came of it."""
    total = experience.total(start_level)
    gp = money.starting_gp
    result = Counter()
    breaks = len(money.chunks)
    for index, chunk in enumerate(money.chunks):
        wanted = min(bouts(index, breaks, economy.SPARRING_LESSONS - result["bouts"]),
                     economy.SPARRING_LESSONS - result["bouts"], gp // chunk.prices.sparring)
        result["bouts"] += wanted
        result["spent on bouts"] += wanted * chunk.prices.sparring
        gp -= wanted * chunk.prices.sparring
        total += wanted * chunk.sparring_experience
        if chunk.purse is None:
            break
        total += chunk.natural.experience + chunk.purse.experience
        gp += chunk.natural.gp + chunk.purse.gp
        result["magic points"] += chunk.natural.magic_points + chunk.purse.magic_points
        prize = choose(chunk.prizes, rng)
        result[prize.kind] += 1
        if prize.kind == economy.EXPERIENCE_PRIZE:
            total += prize.amount
        elif prize.kind == economy.GP_PRIZE:
            gp += prize.amount
        elif prize.kind == economy.MAGIC_POINTS_PRIZE:
            result["magic points"] += prize.amount
    result["level"] = experience.level(total)
    result["gp"] = gp
    return result

def spread(values):
    values = sorted(values)
    low, high = values[len(values) * 5 // 100], values[min(len(values) * 95 // 100, len(values) - 1)]
    return f"{statistics.mean(values):8.1f}   ({low:.1f} to {high:.1f})"

def main():
    flags = sys.argv[1:]
    runs = 300
    if "-n" in flags:
        at = flags.index("-n")
        runs = int(flags[at + 1])
        del flags[at : at + 2]
    if "-rush" not in flags:
        flags.append("-rush")
    tables, options = seed_tables(flags)

    import boss_rush
    from boss_rush import economy, vendors
    experience, start_level = tables["experience"], tables["start_level"]
    policies = make_policies(economy)

    played = {name : [] for name, bouts, choose in policies}
    rolled = []
    met = Counter()
    offers = Counter()
    offered_equipment = offered_twice = chunks_won = 0
    for run in range(runs):
        rng = random.Random(f"boss rush sim {run}")
        plan = boss_rush.plan(rng, options)
        money = economy.economy(rng, plan, **tables)
        rolled.append(money)
        met.update(fight.name for fight in plan.fights)
        for chunk in money.chunks[:-1]:
            kinds = [prize.kind for prize in chunk.prizes]
            offers.update(kinds)
            chunks_won += 1
            offered_equipment += economy.EQUIPMENT_PRIZE in kinds
            offered_twice += len({prize.log_text() for prize in chunk.prizes}) < len(kinds)
        for name, bouts, choose in policies:
            played[name].append(play(money, economy, experience, start_level, bouts, choose, rng))

    chunks = len(rolled[0].chunks)
    levels = tables["levels"]
    print(f"{runs} runs of {chunks} chunks ({options.difficulty}); bosses at levels {levels}; the party starts at {start_level}")

    # ---- levels
    print("\nLevel entering the final chunk       mean   (5% to 95% of runs)    bouts   gp left for the vendors")
    mean_level = {}
    for name, bouts, choose in policies:
        results = played[name]
        mean_level[name] = statistics.mean(result["level"] for result in results)
        print(f"    {name:24} {spread([result['level'] for result in results])}"
              f"    {statistics.mean(result['bouts'] for result in results):8.1f}"
              f"   {statistics.mean(result['gp'] for result in results):10.0f}")
    ignores, most, chases = (mean_level[name] for name, bouts, choose in policies)

    # ---- gp
    mean = lambda values: statistics.mean(values)
    purses = mean(sum(chunk.purse.gp for chunk in money.chunks[:-1]) for money in rolled)
    bosses = mean(sum(chunk.natural.gp for chunk in money.chunks[:-1]) for money in rolled)
    vault = mean(sum(max([prize.amount for prize in chunk.prizes if prize.kind == economy.GP_PRIZE], default = 0)
                     for chunk in money.chunks[:-1]) for money in rolled)
    income = economy.STARTING_GP + purses + bosses
    first = rolled[0]
    staff = {
        "the inn, every break" : sum(chunk.prices.inn for chunk in first.chunks),
        "the bookie, every chunk" : sum(chunk.prices.scouting for chunk in first.chunks),
        f"all {economy.STUDY_LESSONS} study lessons, in the first breaks" : economy.STUDY_LESSONS * first.chunks[0].prices.study,
        f"all {economy.SPARRING_LESSONS} bouts, in the last break" : economy.SPARRING_LESSONS * first.chunks[-1].prices.sparring,
    }
    print(f"\nGp in a run: {economy.STARTING_GP} to start, {purses:.0f} in purses, {bosses:.0f} from bosses: {income:.0f}"
          f"   (up to {vault:.0f} more from the vault)")
    for what, cost in staff.items():
        print(f"    {what:44} {cost:7}   {100 * cost / income:3.0f}% of it")
    stock = mean(sum(vendor.value() for vendor in money.vendors) for money in rolled)
    print(f"    {'everything every vendor carries':44} {stock:7.0f}   {100 * stock / income:3.0f}% of it")

    print("\nBy the break before chunk:      " + "".join(f"{number:>9}" for number in range(1, chunks + 1)))
    earned, on_sale, lots, within_reach = [], [], [], []
    for index in range(chunks):
        earned.append(mean(money.starting_gp + sum(chunk.purse.gp + chunk.natural.gp for chunk in money.chunks[:index])
                           for money in rolled))
        on_sale.append(mean(sum(vendor.value() for vendor in money.vendors if vendor.opens <= index) for money in rolled))
        shelf = [ware.price * count for money in rolled for vendor in money.vendors if vendor.opens == index
                 for ware, count in vendor.stock]
        purse = economy.STARTING_GP if index == 0 else mean(money.chunks[index - 1].purse.gp for money in rolled)
        lots.append(statistics.median(shelf))
        within_reach.append(100 * sum(price <= purse for price in shelf) / len(shelf))
    print("    gp earned so far            " + "".join(f"{value:9.0f}" for value in earned))
    print("    worth of all stalls open    " + "".join(f"{value:9.0f}" for value in on_sale))
    print("    new stalls: median lot      " + "".join(f"{value:9.0f}" for value in lots))
    print("    ... lots the last purse buys" + "".join(f"{value:8.0f}%" for value in within_reach))

    # ---- magic points
    print("\nMagic points by the final: " + ", ".join(
          f"{name} {mean(result['magic points'] for result in played[name]):.0f}" for name, bouts, choose in policies)
          + f"   (+{economy.STUDY_LESSONS * economy.STUDY_MAGIC_POINTS} for every study lesson)")

    # ---- the vault
    total = sum(offers.values())
    print("\nVault offers: " + ", ".join(f"{kind} {100 * count / total:.0f}%" for kind, count in offers.most_common()))
    print(f"    a chunk's three offers include equipment {100 * offered_equipment / chunks_won:.0f}% of the time,"
          f" and the same offer twice {100 * offered_twice / chunks_won:.0f}%")

    # ---- the bosses
    common = met.most_common()
    print(f"\nBosses met in {runs} runs: " + ", ".join(f"{name} {count}" for name, count in common[:5])
          + " ... " + ", ".join(f"{name} {count}" for name, count in common[-5:]))
    unmet = [boss.name for boss in boss_rush.bosses.pool(phunbaba3 = options.phunbaba3) if boss.name not in met]
    if unmet:
        print(f"    never met: {', '.join(unmet)}")

    # ---- the design's targets
    final = economy.FINAL_LEVEL
    targets = [
        (f"who ignores experience enters the final at about {final}", final - 1 <= ignores <= final + 1.5),
        (f"most enter it at {final} to {final + 4}", final <= most <= final + 4),
        ("who chases experience reaches about 50", 48 <= chases <= 52),
        ("... and gains no more than 10 levels by it", chases - ignores <= 10),
        ("the vendors carry far more than a run can buy", stock >= 3 * income),
        ("the staff's whole menu does not fit one run's gp", sum(staff.values()) > 0.5 * income),
    ]
    print("\nThe design's targets")
    for what, met_target in targets:
        print(f"    {'ok ' if met_target else 'OFF'}  {what}")
    return 0 if all(met_target for what, met_target in targets) else 1

if __name__ == "__main__":
    sys.exit(main())
