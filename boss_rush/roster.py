"""Who and what joins a Boss Rush party, and when.

Everything here is decided by the seed: the espers offered in the opening
draft and the order the others are handed out in, the order new characters
join in, the spells each character starts with, and the skills (SwdTechs,
Blitzes, Lores, Rages, Dances) unlocked after each chunk, which in a normal
game are learned in places this mode never visits.

What the seed cannot decide is what the player drafts.  So the characters are
an *order*: after each chunk the first character of it who is not yet on the
roster joins, which passes over the three who were drafted wherever they stand.
"""
from dataclasses import dataclass, field

ESPER_CANDIDATES = 8    # espers offered at the start
ESPER_PICKS = 3         # of which the player takes this many; the others are gone for the seed

STARTING_SPELLS = (2, 5)    # spells each character starts with, natural magic aside: fewest, most

# Skills unlocked over a whole run, spread evenly over its chunks (the final one aside).
# Numbers to tune.
#
# SwdTechs and Blitzes come with levels as usual, but the last of each are learned at levels
# a run does not reach (44 and 70; 42 and 70, the latter from Duncan): those are the ones
# unlocked here, the lower first.  Unlocking "the next one" instead would be wasted whenever
# the specialist joins later, at a level that teaches the same techniques anyway.
SKILL_TOTALS = {
    "swdtechs" : 2,
    "blitzes"  : 2,
    "lores"    : 18,
    "rages"    : 150,
    "dances"   : 6,
}
TOP_SKILLS = ("swdtechs", "blitzes")    # unlocked from the top of their list of 8
SKILL_LIST_SIZE = 8

def top_skill_bits(grants, skill, index):
    """The list positions (0-7) of the `skill` techniques unlocked by award `index` of `grants`."""
    total = sum(grant[skill] for grant in grants)
    before = sum(grant[skill] for grant in grants[:index])
    first = SKILL_LIST_SIZE - total + before
    return list(range(first, first + grants[index][skill]))

SKILL_NAMES = {"swdtechs" : ("SwdTech", "SwdTechs"), "blitzes" : ("Blitz", "Blitzes"), "lores" : ("Lore", "Lores"),
               "rages" : ("Rage", "Rages"), "dances" : ("Dance", "Dances")}

# The MagiTek command's advanced abilities (Bio Blast, Confuser, X-fer, TekMissile) are one
# switch in WC, the one its "Magitek Upgrade" objective result throws: a milestone, half way.
MAGITEK = "magitek"
MAGITEK_TEXT = "MagiTek upgrade"

def magitek_award(grants):
    """The award (from 0) that brings the MagiTek upgrade: the middle one, the earlier of two."""
    return (grants - 1) // 2

def skill_text(skill, count):
    """'1 Blitz', '3 Lores', 'MagiTek upgrade'"""
    if skill == MAGITEK:
        return MAGITEK_TEXT
    return f"{count} {SKILL_NAMES[skill][count != 1]}"

@dataclass
class Roster:
    recruits: list = field(default_factory = list)          # every character, in the order they join
    esper_candidates: list = field(default_factory = list)  # offered in the opening draft
    espers: list = field(default_factory = list)            # awarded after chunk 1, 2, ...
    starting_spells: dict = field(default_factory = dict)   # character -> spell ids
    skills: list = field(default_factory = list)            # after chunk 1, 2, ...: {skill : count}

    def log_lines(self, character_names, esper_names, spell_names):
        width = 40
        lines = [
            f"{'Esper draft (' + str(ESPER_PICKS) + ' of ' + str(len(self.esper_candidates)) + ')':<{width}} "
            + ", ".join(esper_names[esper] for esper in self.esper_candidates),
            f"{'Recruits, first not yet on the roster':<{width}} "
            + ", ".join(character_names[character] for character in self.recruits),
        ]
        for index, esper in enumerate(self.espers):
            skills = ", ".join(skill_text(skill, count) for skill, count in self.skills[index].items() if count)
            lines.append(f"{'After chunk ' + str(index + 1):<{width}} {esper_names[esper]}; {skills}")
        lines.append("")
        lines.append("Starting spells")
        for character, spells in self.starting_spells.items():
            lines.append(f"    {character_names[character]:<{width - 4}} "
                         + ", ".join(spell_names[spell] for spell in spells))
        return lines

def esper_draft(rng, espers):
    """(the espers offered in the draft, the others in the order they are awarded)"""
    order = list(espers)
    rng.shuffle(order)
    return sorted(order[:ESPER_CANDIDATES]), order[ESPER_CANDIDATES:]

def recruit_order(rng, characters):
    order = list(characters)
    rng.shuffle(order)
    return order

def starting_spells(rng, characters, spells):
    """character -> the spells they start with, a few each, drawn one character at a time."""
    result = {}
    for character in characters:
        count = min(rng.randint(*STARTING_SPELLS), len(spells))
        result[character] = sorted(rng.sample(spells, count))
    return result

def skill_grants(grants, totals = None):
    """Each total spread as evenly as whole numbers allow over `grants` awards.

    The running total after award i is total * i / grants, rounded down, so what
    does not divide comes late and the last award completes the total:
    18 over 6 awards is 3 each; 2 over 6 is one at the third and one at the sixth.
    The MagiTek upgrade (no total: it is one switch) comes with the middle award.
    """
    totals = SKILL_TOTALS if totals is None else totals
    result = [{} for _ in range(grants)]
    for skill, total in totals.items():
        given = 0
        for index in range(grants):
            due = total * (index + 1) // grants
            result[index][skill] = due - given
            given = due
    for index in range(grants):
        result[index][MAGITEK] = int(index == magitek_award(grants))
    return result

def roster(rng, chunks, characters, espers, spells, spell_learners = None):
    """
    chunks:         combat chunks of the run, the final one included
    characters:     every character id
    espers:         every esper that may be handed out (starting espers are not among them)
    spells:         the spells a character may start with
    spell_learners: the characters who can learn spells (default: all of `characters`)
    """
    awards = chunks - 1     # one after each chunk but the last
    candidates, others = esper_draft(rng, espers)
    return Roster(
        recruits = recruit_order(rng, characters),
        esper_candidates = candidates,
        espers = others[:awards],
        starting_spells = starting_spells(rng, characters if spell_learners is None else spell_learners, spells),
        skills = skill_grants(awards),
    )
