"""The starting treasure room: five rows of ten chests, of which a party opens fifteen.

Each row holds one kind of thing, so a player can aim for what the draft left them
short of; what a chest holds is rolled for each by itself, with the vendors' tiers
(boss_rush.vendors) and weights of its own.  Nothing promises a row its best piece,
and nothing keeps a row from holding it twice.
"""
from dataclasses import dataclass, field

from boss_rush import vendors

WEAPONS, SHIELDS, ARMOR, RELICS, SUPPLIES = "Weapons", "Shields", "Armor & helmets", "Relics", "Supplies"
ROWS = (WEAPONS, SHIELDS, ARMOR, RELICS, SUPPLIES)
CHESTS = 10             # in each row
PICKS = 15              # chests a party may open: 30% of the room

# many moderately useful pieces, a small chance of the best: of 15 chests about two
# of the fourth tier or better (15 * 0.12 = 1.8), and one run in three sees a fifth
# tier piece (1 - 0.97 ** 15 = 0.37) - if its player opens the right chests
TIERS = (15, 45, 28, 9, 3)

# what breaks when used, or is thrown away, is a supply
RODS = ("Fire Rod", "Ice Rod", "Thunder Rod", "Poison Rod", "Pearl Rod", "Gravity Rod")
# a chest of cheap supplies holds a few: up to 500 gp three, up to 2000 gp two
LOTS = ((500, 3), (2000, 2))

@dataclass
class Row:
    kind: str
    chests: list = field(default_factory = list)    # the wares, from the head of the row down

    def log_line(self):
        def text(ware):
            count = lot(ware)
            return ware.name + (f" x{count}" if count > 1 else "")
        return f"{self.kind + ':':<17}" + ", ".join(text(ware) for ware in self.chests)

def row_of(ware):
    """The row a ware may turn up in."""
    if ware.name in RODS or ware.name in vendors.THROWN or ware.kind in (vendors.ITEM, vendors.TOOL):
        return SUPPLIES
    return {
        vendors.WEAPON : WEAPONS, vendors.SHIELD : SHIELDS,
        vendors.ARMOR : ARMOR, vendors.HELMET : ARMOR, vendors.RELIC : RELICS,
    }[ware.kind]

def lot(ware):
    """How many of a ware its chest holds (the same for every chest of it)."""
    if ware.name in vendors.THROWN:
        return vendors.THROWN[ware.name][0]
    if ware.kind == vendors.ITEM:
        for price, count in LOTS:
            if ware.price <= price:
                return count
    return 1

def treasure(rng, catalog):
    """The five rows of a seed's treasure room.

    catalog: every Ware of the seed (what no vendor carries, no chest holds either)
    """
    wares = {kind : [] for kind in ROWS}
    for ware in vendors.on_sale(catalog):
        wares[row_of(ware)].append(ware)

    rows = []
    for kind in ROWS:
        row = Row(kind)
        for _ in range(CHESTS):
            ware = vendors.pick(rng, wares[kind], TIERS)
            if ware is None:
                raise ValueError(f"treasure room: nothing to put in the {kind.lower()} row")
            row.chests.append(ware)
        rows.append(row)
    return rows

def log_lines(rows):
    return [f"Treasure room ({PICKS} of {len(rows) * CHESTS} chests)"] + ["    " + row.log_line() for row in rows]
