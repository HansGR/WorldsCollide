"""Difficulty budgets: how many points each chunk may spend on its three bosses.

The table is the design document's, for the default run of seven chunks
(six normal chunks and the final gauntlet).  Other lengths stretch or
squeeze it: the first and last normal chunks keep their budgets and the ones
between are read off the same curve by position.
"""
FIGHTS_PER_CHUNK = 3

MIN_CHUNKS, DEFAULT_CHUNKS, MAX_CHUNKS = 5, 7, 9

# (lowest, highest) point total of each normal chunk of a seven chunk run
DESIGN_BUDGETS = [(3, 4), (4, 6), (5, 7), (5, 8), (6, 8), (6, 9)]

def compositions(total):
    """Every way to spend `total` points on three bosses, easiest boss first.

    compositions(6) -> [(1, 2, 3), (2, 2, 2)]
    """
    result = []
    for a in (1, 2, 3):
        for b in range(a, 4):
            c = total - a - b
            if b <= c <= 3:
                result.append((a, b, c))
    return result

def budgets(chunks = DEFAULT_CHUNKS):
    """The (lowest, highest) budget of each normal chunk of a run of `chunks` chunks."""
    if not MIN_CHUNKS <= chunks <= MAX_CHUNKS:
        raise ValueError(f"a boss rush has {MIN_CHUNKS} to {MAX_CHUNKS} chunks, not {chunks}")

    normal = chunks - 1         # the last chunk is the final gauntlet
    last = len(DESIGN_BUDGETS) - 1
    result = []
    for index in range(normal):
        position = index * last / (normal - 1)      # 0 .. last, on the design's curve
        below = int(position)
        above = min(below + 1, last)
        fraction = position - below
        result.append(tuple(
            round(DESIGN_BUDGETS[below][side] * (1 - fraction) + DESIGN_BUDGETS[above][side] * fraction)
            for side in (0, 1)
        ))
    return result
