"""The affixes of a Boss Rush seed, checked in battle (used by boss_rush_run.py; not a scenario by itself).

The spoiler log says which fight has which affix and whom of its formation it changed:

    Affix (chunk 3)      Rizopas: Heavy Hitter (Battle Power x1.5) - Piranha 13 > 19, Rizopas 14 > 21

planned() reads those lines, snapshot() takes what the battle has made of its monsters a few
seconds in, and check() holds one against the other: the record's numbers as the battle loaded
them, the levels and HP the battle added over its scaling, the statuses, and the side the party
is met from.  A fight without an affix is checked for having none of the last kind.
"""
import re
from collections import namedtuple

Planned = namedtuple("Planned", "title effect changed")     # changed: [(enemy name, the log's note or None)]

def planned(log_path):
    """[[Planned or None per fight] per chunk], from the spoiler log."""
    chunks, affixes = [], {}
    for line in open(log_path):
        match = re.match(r"Chunk \d+ \(.*?\)\s+(.*)", line)
        if match:
            chunks.append([re.sub(r" \[\d\]$", "", name) for name in match.group(1).strip().split(", ")])
            continue
        match = re.match(r"Affix \(chunk (\d+)\)\s+(.*?): (.*?) \((.*?)\)(?: - (.*))?$", line.rstrip("\n"))
        if match:
            number, name, title, effect, changed = match.groups()
            enemies = []
            for text in (changed or "").split(", "):
                note = re.match(r"(.*) (\d+) > (\d+)$", text)
                if note:
                    enemies.append((note.group(1), (int(note.group(2)), int(note.group(3)))))
                elif text:
                    enemies.append((text, None))
            affixes[int(number), name] = Planned(title, effect, enemies)
    return [[affixes.get((number, name)) for name in names] for number, names in enumerate(chunks, 1)]

# battle ram, per entity two bytes apart; monsters are entities 4 to 9
ENEMY_ID, LEVEL, SPEED, BATTLE_POWER, MAGIC_POWER = 0x33a8, 0x3b18, 0x3b19, 0x3b68, 0x3b41
EVADE, MBLOCK, DEFENSE, MAGIC_DEFENSE, MAX_HP = 0x3b54, 0x3b55, 0x3bb8, 0x3bb9, 0x3c1c
STATUSES_1, STATUSES_3, NOT_BLOCKED_1, NOT_BLOCKED_3 = 0x3ee4, 0x3ef8, 0x331c, 0x3330
LASTING_STATUSES_2 = 0x3c6c     # statuses 2 and 3 that nothing takes off (a record's own, a relic's)
ABSORBED, NULLIFIED, WEAK = 0x3bcc, 0x3bcd, 0x3be0
BATTLE_TYPE = 0x201f
FRONT, BACK = 0, 1
PRESENT = 0x3aa0            # bit 0: in the battle now (not one of a formation's who come later)
HP_MP_SCALE = 0x3ecd        # constants/battle_addresses.py

# the rom: an enemy's record, and its name in the game's text
RECORDS, RECORD_SIZE, RECORD_HP, RECORD_LEVEL = 0xf0000, 32, 8, 16
RECORD_STATUSES = 27        # the three status bytes it starts with; the last two last
NAMES, NAME_SIZE = 0xfc050, 10

ELEMENTS = ("Fire", "Ice", "Bolt", "Poison", "Wind", "Pearl", "Earth", "Water")
# status name in the log : (which of the three status bytes, bit)
STATUSES = {
    "Clear" : (1, 0x10), "Poison" : (1, 0x04), "Imp" : (1, 0x20), "Petrify" : (1, 0x40), "instant death" : (1, 0x80),
    "Condemned" : (2, 0x01), "Mute" : (2, 0x08), "Berserk" : (2, 0x10), "Muddle" : (2, 0x20), "Seizure" : (2, 0x40),
    "Sleep" : (2, 0x80),
    "Slow" : (3, 0x04), "Haste" : (3, 0x08), "Stop" : (3, 0x10), "Shell" : (3, 0x20), "Safe" : (3, 0x40), "Reflect" : (3, 0x80),
}
LEVEL_DISTORTION = (-1, 2)  # added to each monster's level after the scale level is set

def enemy_name(rom, enemy):
    from data.text import get_string, TEXT2
    start = NAMES + NAME_SIZE * enemy
    return get_string(list(rom[start : start + NAME_SIZE]), TEXT2).rstrip("\0")

def snapshot(run):
    """The battle as it stands: its type, its hp scale level and a dict for each monster there."""
    read_u8, read_u16 = run.core.read_u8, run.core.read_u16
    monsters = []
    for entity in range(4, 10):
        at = 2 * entity
        enemy, max_hp = read_u16(ENEMY_ID + at), read_u16(MAX_HP + at)
        if enemy == 0xffff or not 0 < max_hp < 0xffff:
            continue
        monsters.append({
            "id" : enemy, "name" : enemy_name(run.rom, enemy), "max hp" : max_hp,
            "present" : bool(read_u8(PRESENT + at) & 0x01),
            "level" : read_u8(LEVEL + at), "Speed" : read_u8(SPEED + at),
            "Battle Power" : read_u8(BATTLE_POWER + at), "Magic Power" : read_u8(MAGIC_POWER + at),
            "Evade" : read_u8(EVADE + at), "MBlock" : read_u8(MBLOCK + at),
            "physical" : read_u8(DEFENSE + at), "magic" : read_u8(MAGIC_DEFENSE + at),
            "statuses" : {1 : read_u8(STATUSES_1 + at), 2 : read_u8(STATUSES_1 + 1 + at), 3 : read_u8(STATUSES_3 + at)},
            "lasting" : {1 : 0, 2 : read_u8(LASTING_STATUSES_2 + at), 3 : read_u8(LASTING_STATUSES_2 + 1 + at)},
            "not blocked" : {1 : read_u8(NOT_BLOCKED_1 + at), 2 : read_u8(NOT_BLOCKED_1 + 1 + at),
                             3 : read_u8(NOT_BLOCKED_3 + at)},
            "absorbed" : read_u8(ABSORBED + at), "nullified" : read_u8(NULLIFIED + at), "weak" : read_u8(WEAK + at),
        })
    return {"type" : read_u8(BATTLE_TYPE), "hp scale" : read_u8(HP_MP_SCALE), "monsters" : monsters}

def scaled_hp(rom, enemy, scale_level):
    """An enemy's HP as the battle scales it (battle/scaling.py scale_value_mod)."""
    record = RECORDS + RECORD_SIZE * enemy
    hp = int.from_bytes(rom[record + RECORD_HP : record + RECORD_HP + 2], "little")
    level = rom[record + RECORD_LEVEL]
    if level >= hp:
        return hp
    return min(hp // level * scale_level, 0xffff)

# how the battle holds a record's number
def _as_loaded(stat, value):
    if stat == "Magic Power":
        return min(value + value // 2, 255)
    if stat in ("Evade", "MBlock"):
        return 255 - 2 * value + 1
    return value

# the rom: a formation's flags; the first byte's upper bits each take a way to meet the party from it
FORMATION_FLAGS, FORMATION_FLAGS_SIZE, NO_BACK_ATTACKS = 0xf5900, 4, 0x20

def check(affix, battle, rom, scale_level, formation, scaled = True):
    """Hold a battle's snapshot against the fight's Planned affix (None: it has none).  Returns what was seen."""
    monsters = battle["monsters"]
    if affix is None or affix.effect != "attacks from behind":
        # (GhostTrain's formation comes from behind by itself)
        if rom[FORMATION_FLAGS + FORMATION_FLAGS_SIZE * formation] & NO_BACK_ATTACKS:
            assert battle["type"] != BACK, "a back attack, and no affix says so"
        if affix is None:
            return None
    effect = affix.effect
    if effect == "attacks from behind":
        assert battle["type"] == BACK, f"{affix.title}: battle type {battle['type']}, not a back attack"
        return "met from behind"

    # whom the log says it changed, of those in the battle
    notes = {}
    for name, note in affix.changed:
        notes.setdefault(name, []).append(note)
    changed = [monster for monster in monsters if monster["name"] in notes]
    assert changed, f"{affix.title}: none of {sorted(notes)} among {[monster['name'] for monster in monsters]}"

    seen = []
    for monster in changed:
        name = monster["name"]
        if effect.endswith("levels"):
            levels = int(re.match(r"\+(\d+) levels", effect).group(1))
            if scaled:
                low, high = (scale_level + levels + distortion for distortion in LEVEL_DISTORTION)
                assert low <= monster["level"] <= high, \
                       f"{affix.title}: {name} is level {monster['level']}, scale level {scale_level} + {levels}"
            seen.append(f"{name} level {monster['level']}")
        elif effect.startswith("HP x"):
            plain = scaled_hp(rom, monster["id"], battle["hp scale"])
            expected = min(plain + plain // 2, 0xffff)
            assert effect == "HP x1.5" and monster["max hp"] == expected, \
                   f"{affix.title}: {name} has {monster['max hp']} HP, expected {expected} ({plain} x1.5)"
            seen.append(f"{name} {plain} > {monster['max hp']} HP")
        elif effect.startswith("starts with "):
            byte, bit = STATUSES[effect[len("starts with "):]]
            if rom[RECORDS + RECORD_SIZE * monster["id"] + RECORD_STATUSES + byte - 1] & bit:
                # (a namesake the affix had nothing to give: one of Hidon's Hidonites has Safe for good)
                seen.append(f"{name} always had it")
                continue
            assert not monster["lasting"][byte] & bit, f"{affix.title}: {name} has it for good, not as a spell gives it"
            if not monster["present"]:
                # (whoever comes later has it waiting, and starts with it then)
                seen.append(f"{name} is yet to come")
                continue
            assert monster["statuses"][byte] & bit, f"{affix.title}: {name} does not {effect[:-1]}"
            seen.append(f"{name} has it")
        elif effect.startswith("immune to "):
            byte, bit = STATUSES[effect[len("immune to "):]]
            assert not monster["not blocked"][byte] & bit, f"{affix.title}: {name} is not {effect}"
            seen.append(f"{name} is")
        elif effect.startswith(("nullifies ", "absorbs ")):
            verb, element = effect.split(" ")
            bit = 1 << ELEMENTS.index(element)
            held = monster["nullified" if verb == "nullifies" else "absorbed"]
            assert held & bit and not monster["weak"] & bit, \
                   f"{affix.title}: {name} {verb} {held:#04x}, weak to {monster['weak']:#04x}"
            seen.append(f"{name} does")
        else:
            match = re.match(r"(.*) x1\.5$", effect) or re.match(r"takes 1/3 less (.*) damage$", effect)
            assert match, f"{affix.title}: no check for “{effect}”"
            stat = match.group(1)
            # (two enemies of a formation can share a name: any of their notes will do)
            expected = {_as_loaded(stat, after) for before, after in notes[name]}
            assert monster[stat] in expected, \
                   f"{affix.title}: {name}'s {stat} is loaded as {monster[stat]}, expected {sorted(expected)}"
            for before, after in notes[name]:
                if "x1.5" in effect:
                    assert after == before * 3 // 2 or after in (100, 255), f"{affix.title}: {before} > {after}"
                else:
                    # a third less gets through
                    assert 255 - after == (255 - before) * 2 // 3, f"{affix.title}: {before} > {after}"
            seen.append(f"{name} {monster[stat]}")
    return ", ".join(seen)
