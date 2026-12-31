"""Where a fight stands in its chunk.

The event script writes one of these to an event word before each battle; the
battle code reads it to decide what the party carries in and out
(battle/chunk_carryover.py).
"""
NOT_IN_CHUNK, FIRST_FIGHT, MIDDLE_FIGHT, LAST_FIGHT = range(4)

def fight_codes(count):
    """The code of each of a chunk's `count` fights, in order."""
    if count == 1:
        return [NOT_IN_CHUNK]   # nothing to carry from or to
    return [FIRST_FIGHT] + [MIDDLE_FIGHT] * (count - 2) + [LAST_FIGHT]
