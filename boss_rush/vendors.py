"""The Boss Rush vendors: who sets up shop in the hall, when, and what they carry.

Nothing here reads the rom: the caller passes the catalog (what exists this seed and what it costs).
"""
from dataclasses import dataclass, field

# kinds of ware
WEAPON, SHIELD, HELMET, ARMOR, RELIC, TOOL, ITEM = "weapon", "shield", "helmet", "armor", "relic", "tool", "item"
EQUIPMENT = (WEAPON, SHIELD, HELMET, ARMOR, RELIC)

# kinds of vendor
WEAPONS, ARMORS, RELICS, ITEMS, MIXED = "weapons", "armor", "relics", "items", "mixed"

SHELF = 8               # wares a vendor shows (the shop menu's limit)
STARTING_VENDORS = (WEAPONS, WEAPONS, ARMORS, ARMORS, RELICS, RELICS, ITEMS, ITEMS)
ARRIVALS = 2            # mixed vendors who arrive after each chunk won

# what a vendor of each kind puts on the shelf
SHELVES = {
    WEAPONS : ((WEAPON, TOOL),) * SHELF,
    ARMORS  : ((ARMOR,), (ARMOR,), (ARMOR,), (SHIELD,), (SHIELD,), (HELMET,), (HELMET,), (HELMET,)),
    RELICS  : ((RELIC,),) * SHELF,
    ITEMS   : ((ITEM,),) * SHELF,
    MIXED   : ((WEAPON, TOOL), (WEAPON, TOOL), (ARMOR,), (SHIELD, HELMET), (RELIC,), (RELIC,), (ITEM,), (ITEM,)),
}
# the supplies no run can do without: every vendor of items who is there from the start has them
STAPLES = ("Potion", "Fenix Down", "Tincture", "Tent")

# how likely a ware of each tier (0 the plainest, 4 the best) is to be on a shelf:
# at the start of the run, and on the shelves of the last vendors to arrive; those between lie between
FIRST_TIERS = (20, 48, 24, 6, 2)    # an endgame piece may show up early, out of reach or an all-in bet
LAST_TIERS = (0, 10, 30, 35, 25)

# how many of a ware a vendor has; sold as one lot, and never restocked
THROWN = {"Shuriken" : (10, 20), "Ninja Star" : (5, 10), "Tack Star" : (3, 6)}
LOTS = ((500, (3, 6)), (2000, (2, 4)), (6000, (1, 2)))   # consumables, by price: up to 500 gp 3-6, ...

# the design's "rarely to never" list: what no vendor bothers to carry
NEVER_SOLD = frozenset((
    "Dirk", "MithrilKnife", "Guardian", "Air Lancet", "Graedus", "MithrilBlade", "RegalCutlass", "Rune Edge",
    "Epee", "Crystal", "Ogre Nix", "Mithril Pike", "Trident", "Stout Spear", "Imperial", "Kodachi", "Hardened",
    "Ashura", "Kotetsu", "Forged", "Mithril Rod", "Gravity Rod", "Punisher", "Chocobo Brsh", "DaVinci Brsh",
    "Flail", "Full Moon", "Boomerang", "Rising Sun", "Cards", "Darts", "Dice", "MetalKnuckle", "Mithril Claw",
    "Kaiser", "Poison Claw", "Buckler", "Heavy Shld", "Cursed Shld", "Paladin Shld", "Leather Hat", "Hair Band",
    "Plumed Hat", "Bandana", "Iron Helmet", "Head Band", "LeatherArmor", "Cotton Robe", "Kung Fu Suit",
    "Iron Armor", "Silk Robe", "Goggles", "Star Pendant", "Jewel Ring", "Barrier Ring", "MithrilGlove",
    "Guard Ring", "Cherub Down", "Cure Ring", "Czarina Ring", "Coin Toss", "FakeMustache", "Relic Ring",
    "Moogle Charm", "Charm Bangle", "Back Guard", "Gale Hairpin", "Tintinabar", "Sprint Shoes", "Rename Card",
    "Tonic", "Magicite", "Warp Stone", "Dried Meat", "Empty",
))

@dataclass(frozen = True)
class Ware:
    id: int
    name: str
    kind: str
    tier: int       # 0-4, as the tiered shops of the ordinary game rank it
    price: int

@dataclass
class Vendor:
    kind: str
    opens: int      # chunks won before they arrive: 0 is there from the start
    stock: list = field(default_factory = list)    # (ware, how many)

    def value(self):
        return sum(ware.price * count for ware, count in self.stock)

    def log_line(self):
        when = "start" if self.opens == 0 else f"after round {self.opens}"
        wares = ", ".join(f"{ware.name}{f' x{count}' if count > 1 else ''} {ware.price * count}"
                          for ware, count in self.stock)
        return f"{self.kind.capitalize():7} ({when}): {wares}"

def on_sale(catalog):
    """The wares of a catalog a vendor may carry."""
    return [ware for ware in catalog if ware.name not in NEVER_SOLD and ware.price > 0]

def tier_weights(progress, first = FIRST_TIERS, last = LAST_TIERS):
    """The tier weights at a point of the run, from 0 (its start) to 1 (its last arrivals)."""
    return [low + (high - low) * progress for low, high in zip(first, last)]

def pick(rng, wares, weights, taken = ()):
    """One ware out of wares: a tier by weight (of the tiers that have one to offer), then any ware of it."""
    by_tier = {}
    for ware in wares:
        if ware not in taken:
            by_tier.setdefault(ware.tier, []).append(ware)
    tiers = [tier for tier in sorted(by_tier) if weights[tier] > 0] or sorted(by_tier)
    if not tiers:
        return None
    tier = rng.choices(tiers, [weights[tier] or 1 for tier in tiers])[0]
    return rng.choice(by_tier[tier])

def lot(rng, ware):
    """How many of a ware a vendor has."""
    if ware.name in THROWN:
        return rng.randint(*THROWN[ware.name])
    if ware.kind != ITEM:
        return 1
    for price, count in LOTS:
        if ware.price <= price:
            return rng.randint(*count)
    return 1

def vendor_count(chunks):
    return len(STARTING_VENDORS) + ARRIVALS * (chunks - 1)

def vendors(rng, chunks, catalog):
    """Every vendor of a run of so many chunks, in the order they set up shop.

    Sample check, the standard 7 chunks: 8 at the start and 2 after each of the 6 chunks
    before the final make 20, as the design counts them.
    """
    wares = on_sale(catalog)
    by_name = {ware.name : ware for ware in wares}

    kinds = [(kind, 0) for kind in STARTING_VENDORS]
    for won in range(1, chunks):
        kinds += [(MIXED, won)] * ARRIVALS

    result = []
    for kind, opens in kinds:
        weights = tier_weights(opens / (chunks - 1))
        shelf = []
        if kind == ITEMS and opens == 0:
            shelf = [by_name[name] for name in STAPLES if name in by_name]
        for ware_kinds in SHELVES[kind][len(shelf):]:
            ware = pick(rng, [ware for ware in wares if ware.kind in ware_kinds], weights, shelf)
            if ware is not None:
                shelf.append(ware)
        result.append(Vendor(kind, opens, [(ware, lot(rng, ware)) for ware in shelf]))
    return result
