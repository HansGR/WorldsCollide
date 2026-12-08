# the dark unicorn's looks (final_boss/dark_unicorn.py): the unicorn esper's own sprite, 64x64
# pixels, in other colors. the picture it was asked for with is that sprite enlarged and recolored:
# silver with a dark violet mane and tail, strands of gold in them, and a red eye.
#
# the esper's sprite has all 15 colors of its palette in use, and its eye is one pixel of the
# brightest gold of its mane. so that the eye has a color of its own (which the battle can change),
# the lightest color of the horn and hooves, 12 pixels, is drawn with one of the body's instead.

UNICORN_GRAPHICS = 407                  # among the monsters' graphics, after the 384 monsters: the espers'
EYE = (16, 13)                          # the pixel (x, y) of its eye
EYE_COLOR = 8                           # the palette index it is given
RECOLOR = {8 : 4}                       # the horn's and hooves' lightest color: a light one of the body's

PALETTE = [
    ( 2,  1,  3),        # 1    the outline
    (24, 25, 28),        # 2    the body, from its lightest
    (18, 19, 23),        # 3
    (15, 15, 19),        # 4
    (12, 11, 15),        # 5
    (10,  9, 13),        # 6
    ( 8,  6, 10),        # 7
    (24,  1, 14),        # 8    the eye
    ( 9,  3, 13),        # 9    the horn and hooves
    ( 6,  1,  9),        # a
    ( 5,  3,  7),        # b    the body's darkest
    (21, 18,  8),        # c    the mane and tail: strands of gold,
    (10,  7, 15),        # d    and violet from its lightest
    ( 7,  4, 11),        # e
    ( 4,  2,  6),        # f
]

def pixels(sprite):
    # the esper's sprite (rows of palette indices) with the eye and the horn's color as above
    rows = [[RECOLOR.get(pixel, pixel) for pixel in row] for row in sprite]
    x, y = EYE
    rows[y][x] = EYE_COLOR
    return rows

def palette():
    # the 16 colors of a monster's palette (the first is not seen)
    return [(0, 0, 0)] + PALETTE

def aegis_color(color):
    # a color (15 bit) of the spell shown as deathaegis goes up, in dark red: as bright as it was
    red, green, blue = color & 0x1f, (color >> 5) & 0x1f, (color >> 10) & 0x1f
    bright = max(red, green, blue)
    return (bright * 7 // 8) | ((bright // 8) << 5) | ((bright // 6) << 10)
