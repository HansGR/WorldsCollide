"""The layout of the treasure room: two tile layers and where things stand in it.

Drawn with the Coliseum's own tiles (the stone of its side rooms), so the room needs
no graphics the game does not have.  The walls copy Siegfried's room, stretched:
three rows of wall at the back, and a front wall that the second layer draws over
the last two rows of floor, open where the door is.

    #################      # wall     a attendant (names the row)
    #.a..a..a..a..a.#      c chest    . floor
    #...............#      D the door, and the way out
    #.c..c..c..c..c.#
          (ten rows of chests)
    #...............#
    ########D########
"""
from boss_rush.treasure import ROWS, CHESTS

WIDTH, HEIGHT = 64, 32      # the map's size in tiles, as the Coliseum's
X0, Y0 = 8, 4               # the room's top left corner (its wall)
SPACING = 3                 # from one row of chests to the next: an aisle on both sides of each
INNER = SPACING * len(ROWS) # tiles of floor between the side walls
HEAD_ROW = Y0 + 4           # the attendants', under the back wall
FIRST_CHEST_ROW = HEAD_ROW + 2
LAST_ROW = FIRST_CHEST_ROW + CHESTS     # the aisle below the chests
DOOR_X = X0 + 1 + INNER // 2

ARRIVAL = (DOOR_X, LAST_ROW + 2)        # in the doorway
EXIT = (DOOR_X, LAST_ROW + 3)           # the step out of it

# tiles of the first layer
VOID, FLOOR, FLOOR_BY_WALL, CHEST, EDGE = 0x01, 0x6b, 0x7b, 0x13, 0x0f
WALL_TOP, WALL_ROWS = 0x41, (0x51, 0x61, 0x71)
CORNER_LEFT, CORNER_RIGHT, SIDE_LEFT, SIDE_RIGHT, END_LEFT, END_RIGHT = 0x23, 0x24, 0x32, 0x30, 0x33, 0x34
# ... and of the second, which draws the front wall over the floor
NOTHING, FRONT_TOP, FRONT_TOP_LEFT, FRONT_TOP_RIGHT = 0x00, 0x21, 0x22, 0x20
FRONT, FRONT_DOOR_LEFT, FRONT_DOOR_RIGHT = 0x01, 0x33, 0x34

def column(row):
    """The x of a row of chests (rows run down the room: the design's vertical lines)."""
    return X0 + 2 + SPACING * row

def attendant(row):
    return (column(row), HEAD_ROW)

def chest(row, number):
    return (column(row), FIRST_CHEST_ROW + number)

def layers():
    """(first layer, second layer) as lists of WIDTH * HEIGHT tiles."""
    bg1 = [VOID] * (WIDTH * HEIGHT)
    bg2 = [NOTHING] * (WIDTH * HEIGHT)
    def put(layer, x, y, tile):
        layer[x + y * WIDTH] = tile

    left, right = X0, X0 + INNER + 1
    inside = range(left + 1, right)

    put(bg1, left, Y0, CORNER_LEFT)
    put(bg1, right, Y0, CORNER_RIGHT)
    for x in inside:
        put(bg1, x, Y0, WALL_TOP)
        for y, tile in enumerate(WALL_ROWS, Y0 + 1):
            put(bg1, x, y, tile)

    for y in range(Y0 + 1, LAST_ROW + 1):
        put(bg1, left, y, SIDE_LEFT)
        put(bg1, right, y, SIDE_RIGHT)
    for y in range(HEAD_ROW, LAST_ROW + 1):
        for x in inside:
            put(bg1, x, y, FLOOR_BY_WALL if x == left + 1 else FLOOR)

    # the front wall: the second layer covers two rows, of which the first is still floor
    top, bottom = LAST_ROW + 1, LAST_ROW + 2
    put(bg1, left, top, END_LEFT)
    put(bg1, right, top, END_RIGHT)
    put(bg1, left, bottom, EDGE)
    put(bg1, right, bottom, EDGE)
    for x in inside:
        put(bg1, x, top, FLOOR_BY_WALL if x == left + 1 else FLOOR)
        put(bg1, x, bottom, EDGE)       # (nobody walks where nobody is seen)
        put(bg1, x, bottom + 1, EDGE)
        put(bg2, x, top, FRONT_TOP)
    for x in range(left, right + 1):
        put(bg2, x, bottom, FRONT)
    for x, above, below in ((DOOR_X - 1, FRONT_TOP_LEFT, FRONT_DOOR_LEFT), (DOOR_X, NOTHING, FRONT_TOP),
                            (DOOR_X + 1, FRONT_TOP_RIGHT, FRONT_DOOR_RIGHT)):
        put(bg2, x, top, above)
        put(bg2, x, bottom, below)
    put(bg1, *ARRIVAL, FLOOR)
    put(bg1, *EXIT, FLOOR)
    put(bg1, EXIT[0], EXIT[1] + 1, EDGE)

    for row in range(len(ROWS)):
        for number in range(CHESTS):
            put(bg1, *chest(row, number), CHEST)
    return bg1, bg2
