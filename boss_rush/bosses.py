"""The Boss Rush pool: every boss pack and what it costs the difficulty budget.

Points follow the design document: 1 = easy, 2 = moderate, 3 = hard, and
"when in doubt, 2 - with enough in 3 to create endgame variety".  This table
is a first draft for review; it is the only place the ratings live.
"""
from dataclasses import dataclass

from data.bosses import normal_pack_name, dragon_pack_name

EASY, MODERATE, HARD = 1, 2, 3

# kinds
NORMAL, DRAGON, STATUE, FINAL_TIER, FINAL = "normal", "dragon", "statue", "final tier", "final"

# how the party meets a boss
FRONT, PINCER = "front", "pincer"

@dataclass(frozen = True)
class Boss:
    pack: int       # event pack id (256-511)
    name: str
    points: int     # difficulty points (final bosses: 0, they are outside the budget)
    kind: str
    battle_type: str = FRONT

# difficulty of the forty normal packs (data/bosses.py normal_pack_name), by name
_NORMAL_POINTS = {
    "Rizopas"        : EASY,
    "Leader"         : EASY,
    "Kefka (Narshe)" : EASY,
    "Whelk"          : EASY,
    "Vargas"         : EASY,
    "TunnelArmr"     : EASY,
    "GhostTrain"     : EASY,
    "Dadaluma"       : EASY,
    "Nerapa"         : EASY,
    "Ultros 1"       : EASY,
    "Ultros 2"       : EASY,
    "Ultros 3"       : EASY,

    "Marshal"        : MODERATE,
    "Ifrit/Shiva"    : MODERATE,
    "Cranes"         : MODERATE,
    "Number 024"     : MODERATE,
    "Number 128"     : MODERATE,
    "FlameEater"     : MODERATE,
    "AtmaWeapon"     : MODERATE,
    "SrBehemoth"     : MODERATE,
    "Tentacles"      : MODERATE,
    "Dullahan"       : MODERATE,
    "Air Force"      : MODERATE,
    "Wrexsoul"       : MODERATE,
    "Hidon"          : MODERATE,
    "Ultros/Chupon"  : MODERATE,
    "Umaro"          : MODERATE,
    "Tritoch"        : MODERATE,
    "Phunbaba 3"     : MODERATE,
    "Phunbaba 4"     : MODERATE,

    "Chadarnook"     : HARD,
    "Stooges"        : HARD,
    "Doom Gaze"      : HARD,
    "Doom"           : HARD,
    "Goddess"        : HARD,
    "Poltrgeist"     : HARD,
    "Atma"           : HARD,
    "Inferno"        : HARD,
    "Guardian"       : HARD,
    "MagiMaster"     : HARD,
}

_STATUES = ("Doom", "Goddess", "Poltrgeist")

# Every boss is met head on, as shuffled bosses are everywhere else in the game,
# except the one whose fight is its formation: the Cranes close in from both sides
_BATTLE_TYPE = {
    "Cranes" : PINCER,
}

# BabaBreath blows characters out of the party: out unless asked for (like -srp3)
PHUNBABA_3 = "Phunbaba 3"

def _build_pool():
    pool = []
    for pack, name in normal_pack_name.items():
        kind = STATUE if name in _STATUES else NORMAL
        pool.append(Boss(pack, name, _NORMAL_POINTS[name], kind, _BATTLE_TYPE.get(name, FRONT)))
    for pack, name in dragon_pack_name.items():
        pool.append(Boss(pack, name, MODERATE, DRAGON))
    return pool

POOL = _build_pool()
BY_NAME = {boss.name : boss for boss in POOL}

def pool(dragons = True, phunbaba3 = False):
    """The bosses a seed may draw for its normal chunks."""
    result = []
    for boss in POOL:
        if boss.kind == DRAGON and not dragons:
            continue
        if boss.name == PHUNBABA_3 and not phunbaba3:
            continue
        result.append(boss)
    return result
