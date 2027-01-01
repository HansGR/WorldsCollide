"""What the Coliseum's staff sell.  ROM-free, like the rest of the planner.

Only the trainer's lessons so far, and their prices are placeholders: the
economy (what a chunk pays, what a vendor asks) is yet to be planned.
"""

LESSON_PRICE = 1000         # GP, either kind of lesson.  Provisional.
STUDY_MAGIC_POINTS = 10     # a study lesson: as much as a generous battle.  Provisional.

def lesson_experience(levels, experience_to_next_level):
    """Experience a sparring lesson gives, by chunks won: what one level costs at that chunk's boss level.

    levels: the boss level of each chunk (boss_rush.scaling.chunk_levels)
    experience_to_next_level: level -> experience from that level to the next

    A party that keeps up with the bosses buys about a level a lesson; one that
    has fallen behind, more.
    """
    return [experience_to_next_level(level) for level in levels]
