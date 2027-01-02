"""Boss Rush planner.

Everything random about a Boss Rush seed is decided here, before any ROM
byte is written: which bosses are fought, in what order, and (later) with
which affixes, drafts, prizes and vendor stock.  The package is pure Python:
it imports no ROM, no `args` and no `memory`, so it can be unit tested and
simulated in bulk (see BOSS_RUSH_PLAN.md).

Layers:
    bosses.py   the pool: every boss pack with its difficulty points
    budget.py   per-chunk difficulty budgets and compositions
    fights.py   where a fight stands in its chunk (what carries between battles)
    scaling.py  boss level by chunk
    roster.py   esper draft, recruit order, starting spells, skills by chunk (roster())
    economy.py  what a chunk pays, what the staff charge, what the vault offers (economy())
    vendors.py  who sets up shop, when, and what they carry
    treasure.py the starting treasure room's fifty chests (treasure())
    treasure_room.py    ... and its layout, tile by tile
    affixes.py  the one buff a boss may come with: what fits whom, the roll (roll(), apply())
    plan.py     BossRushOptions -> BossRushPlan (the one entry point: plan())
"""
from boss_rush.plan import BossRushOptions, BossRushPlan, Chunk, Fight, PlanError, plan, draft_candidates
from boss_rush.roster import Roster, roster
