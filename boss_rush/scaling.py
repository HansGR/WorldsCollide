"""Boss levels by chunk.

The level a chunk's bosses are scaled to is fixed by the seed, not computed
from the party: it rises evenly from `first` in the first chunk to `last` in
the last chunk before the final one, whatever the number of chunks.  The final
chunk stays at `last` (its own final bosses are not scaled at all, unless
asked for with -sfb).

    7 chunks, 15 -> 40:   15 20 25 30 35 40 | 40
    5 chunks, 15 -> 40:   15 23 32 40 | 40           (23.3, 31.7 rounded)
"""

def chunk_levels(chunks, first, last):
    """The scale level of each chunk, the final chunk included."""
    steps = chunks - 2                  # level steps between the first and last normal chunk
    if steps < 1:
        return [last] * chunks
    levels = []
    for chunk in range(chunks - 1):
        # first + (last - first) * chunk / steps, rounded half up, in integers
        levels.append((2 * first * steps + 2 * (last - first) * chunk + steps) // (2 * steps))
    return levels + [last]
