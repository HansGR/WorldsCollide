#!/usr/bin/env python3
"""Ultros in a santa hat with bells, Chupon in a coat with presents, Phunbaba in a santa hat and
Madam in green with a candy cane and a poinsettia, for christmas_data.json.

usage: python3 build_costumes.py VANILLA.smc pictures/costumes.webp christmas_data.json [PREVIEW.png]
(pictures/phunbaba.png is taken from beside the first picture)

The game's own sprites in costume. Ultros 2 to 4 have one sprite and so do the two Chupons.
Ultros's hat and bells are drawn here, and he stays in the 64x64 pixels his fights give him. Chupon's
coat and presents are the picture's, pixel for pixel; with the presents beside him he is 80 pixels
wide, and the fight he shares with Ultros gets a mold of its own for it. The sprites have more
tiles than fit where the game's are: christmas_final_battle.py writes them to the empty bank.

Phunbaba is a picture drawn for this, enlarged pixel art: its pixels are read back from the
middle of each cell and brought to 15 colors. It is the size of the game's (80x80) and has his
mold; Steroidite, who has his graphics, keeps the game's.

Madam is the game's sprite, changed here by hand: her dress and gloves green, with white fur at
its top, a candy cane in the place of her wand and a poinsettia in the place of her flame.
Dahling, Barb-e and L.80 Magic have her sprite, and all four get her colors.
"""
import json, sys
from PIL import Image, ImageDraw

SPECS, GRAPHICS, SMALL_MOLDS, LARGE_MOLDS, PALETTES = 0x127000, 0x297000, 0x12a824, 0x12ac24, 0x127820
ULTROS, CHUPON = [301, 302, 360], [64, 303]
PHUNBABA, MADAM = [362, 363, 364, 365], [106, 9, 190, 355]     # (madam, dahling, barb-e and l.80 magic have one sprite)

# ---- sprites of the rom, and back
def tile_pixels(tile):
    return [[sum(((tile[plane_byte + y * 2] >> (7 - x)) & 1) << plane for plane, plane_byte in enumerate((0, 1, 16, 17))) for x in range(8)] for y in range(8)]

def tile_bytes(pixels):
    out = bytearray(32)
    for y in range(8):
        for x in range(8):
            for plane, plane_byte in enumerate((0, 1, 16, 17)):
                if pixels[y][x] & (1 << plane):
                    out[plane_byte + y * 2] |= 0x80 >> x
    return bytes(out)

def sprite(rom, enemy):
    # its pixels (palette indices, without the empty rest of its mold) and its 16 colors
    spec = rom[SPECS + enemy * 5:SPECS + enemy * 5 + 5]
    size = 16 if spec[2] & 0x80 else 8
    mold = LARGE_MOLDS + spec[4] * 32 if spec[2] & 0x80 else SMALL_MOLDS + spec[4] * 8
    at = GRAPHICS + ((spec[0] | (spec[1] << 8)) & 0x7fff) * 8
    pixels = [[0] * (size * 8) for _ in range(size * 8)]
    for row in range(size):
        bits = int.from_bytes(rom[mold + row * size // 8:mold + (row + 1) * size // 8], "big")
        for column in range(size):
            if bits & (1 << (size - 1 - column)):
                for y, line in enumerate(tile_pixels(rom[at:at + 32])):
                    pixels[row * 8 + y][column * 8:column * 8 + 8] = line
                at += 32
    rows = [y for y, line in enumerate(pixels) if any(line)]
    columns = [x for x in range(size * 8) if any(line[x] for line in pixels)]
    pixels = [line[columns[0]:columns[-1] + 1] for line in pixels[rows[0]:rows[-1] + 1]]
    palette = PALETTES + (((spec[2] & 3) << 8) | spec[3]) * 16
    colors = [rom[palette + n * 2] | (rom[palette + n * 2 + 1] << 8) for n in range(16)]
    return pixels, [(color & 31, (color >> 5) & 31, (color >> 10) & 31) for color in colors], spec

def sprite_data(pixels, size):
    # the mold (size x size tiles) and the tiles of a sprite at the top left of it
    mold, graphics = bytearray(), bytearray()
    for row in range(size):
        bits = 0
        for column in range(size):
            tile = [line[column * 8:column * 8 + 8] for line in pixels[row * 8:row * 8 + 8]]
            tile = [line + [0] * (8 - len(line)) for line in tile] + [[0] * 8] * (8 - len(tile))
            if any(any(line) for line in tile):
                bits |= 1 << (size - 1 - column)
                graphics += tile_bytes(tile)
        mold += bits.to_bytes(size // 8, "big")
    return bytes(mold), bytes(graphics)

# ---- drawing
def canvas(width, height):
    return [[0] * width for _ in range(height)]

def paste(to, pixels, left, top, over = True):
    for y, line in enumerate(pixels):
        for x, pixel in enumerate(line):
            if pixel and 0 <= y + top < len(to) and 0 <= x + left < len(to[0]) and (over or not to[y + top][x + left]):
                to[y + top][x + left] = pixel

def stamp(to, picture, key, left, top):
    for y, line in enumerate(picture):
        for x, letter in enumerate(line):
            if letter != "." and 0 <= y + top < len(to) and 0 <= x + left < len(to[0]):
                to[y + top][x + left] = key[letter]

def inside(width, height, polygon):
    image = Image.new("1", (width, height))
    ImageDraw.Draw(image).polygon(polygon, fill = 1)
    return image

def outline(layer, color):
    height, width = len(layer), len(layer[0])
    around = [(x, y) for y in range(height) for x in range(width) if not layer[y][x] and any(
        0 <= y + dy < height and 0 <= x + dx < width and layer[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in around:
        layer[y][x] = color

OUTLINE, WHITE = 1, 2       # the same in both palettes

# ---- ultros: a santa hat on his head, bells at the ends of his arms
ULTROS_RAISE = 17           # rows above his sprite for the hat: his formations have him this much higher (in steps of 8)
ULTROS_RED, ULTROS_DARK_RED, ULTROS_GOLD, ULTROS_FUR = 12, 13, 14, 15
ULTROS_COLORS = {ULTROS_RED: (28, 4, 4), ULTROS_DARK_RED: (18, 1, 3), ULTROS_GOLD: (29, 20, 3), ULTROS_FUR: (21, 22, 27)}
ULTROS_MERGED = {13: 3, 15: 14, 14: 11}     # colors of his that are near another, for the costume's (12, his eyes' red, is the hat's)
BELL = ["...KK...",
        "..KabK..",
        ".KaWbbK.",
        ".KaabbK.",
        ".KaabcK.",
        "KaaabbcK",
        "KbbbbccK",
        ".KKddKK.",
        "...KK..."]
BELL_KEY = {"K": OUTLINE, "W": WHITE, "a": 9, "b": ULTROS_GOLD, "c": 11, "d": 9}
BELLS = [(45, 2), (56, 27), (0, 31), (30, 38), (49, 36)]      # in his sprite
HAT_BAND = {6: 18, 7: 16, 8: 15, 9: 14, 10: 13, 11: 12, 12: 11, 13: 11, 14: 10, 15: 10, 16: 10, 17: 9, 18: 9, 19: 9, 20: 9, 21: 9, 22: 9, 23: 9}  # column: the top of his head

def ultros(rom):
    pixels, palette, spec = sprite(rom, ULTROS[0])
    assert (len(pixels[0]), len(pixels)) == (64, 47)
    for index, color in ULTROS_COLORS.items():
        palette[index] = color
    pixels = [[ULTROS_MERGED.get(pixel, pixel) for pixel in line] for line in pixels]
    size = 64
    out = canvas(size, size)
    paste(out, pixels, 0, ULTROS_RAISE)

    hat = canvas(size, size)
    cone = inside(size, size, [(7, 33), (22, 25), (21, 19), (17, 13), (12, 10), (7, 11), (3, 15), (1, 21), (4, 22), (6, 18), (9, 18)])
    shade = inside(size, size, [(14, 30), (23, 25), (21, 18), (17, 13), (15, 14), (17, 20), (15, 26)])
    fold = inside(size, size, [(3, 16), (1, 21), (4, 22), (6, 18), (8, 17), (6, 14)])
    for y in range(size):
        for x in range(size):
            if cone.getpixel((x, y)):
                hat[y][x] = ULTROS_DARK_RED if shade.getpixel((x, y)) or fold.getpixel((x, y)) else ULTROS_RED
    for x, top in HAT_BAND.items():
        for y in range(top - 1, top + 3):
            hat[y + ULTROS_RAISE][x] = ULTROS_FUR if y == top + 2 else WHITE
    for y in range(size):
        for x in range(size):
            if (x - 2.5) ** 2 + (y - 24.5) ** 2 <= 2.6 ** 2:    # the ball at its tip
                hat[y][x] = ULTROS_FUR if y >= 26 and x >= 2 else WHITE
    outline(hat, OUTLINE)
    paste(out, hat, 0, 0)
    for x, y in BELLS:
        stamp(out, BELL, BELL_KEY, x, y + ULTROS_RAISE)
    return out, palette, spec

# ---- chupon: the coat and the presents of the picture, on the game's sprite
# the picture is pixel art of 240x184 pixels, larger. its Chupon is the size of the game's, with
# his tail where the game's is: the coat is taken as it is there, and the presents as they are
# beside him, which makes him 78 pixels wide
PICTURE_SIZE = (240, 184)
PICTURE_LEFT, PICTURE_TOP = 17, 26          # of the picture's Chupon, with the presents' top
CHUPON_DOWN = 2                             # the presents are 2 rows higher than he is: the picture's row of his first
CHUPON_SIZE = (80, 80)
CHUPON_RED, CHUPON_DARK_RED, CHUPON_BLUE = 15, 11, 13
CHUPON_GREEN, CHUPON_DARK_GREEN, CHUPON_GREY = 9, 10, 12
CHUPON_COLORS = {CHUPON_RED: (27, 4, 5), CHUPON_DARK_RED: (17, 1, 3), CHUPON_BLUE: (5, 11, 26), CHUPON_GREEN: (8, 21, 6), CHUPON_DARK_GREEN: (3, 12, 5)}
ARM_ROWS, ARM_RIGHT, ARM_TOP_ROWS, ARM_RIGHT_AT_TOP = 20, 24, 8, 28      # the arm: left of a column in his first rows (its hand, in the first of them, is wider)
COAT = [(16, 37), (24, 37), (31, 47), (33, 56), (46, 56), (48, 62), (46, 70), (42, 75), (25, 75), (12, 68), (3, 60), (3, 52), (9, 44)]   # its outline in the picture
PRESENTS = [(54, 0, 78, 21), (51, 17, 74, 37), (52, 30, 79, 53), (48, 46, 71, 66)]     # left, top, right, bottom of each in the picture

def picture_pixels(path):
    # the picture at its own size: the middle of each of its pixels
    import numpy
    image = numpy.asarray(Image.open(path).convert("RGB")).astype(int)
    width, height = PICTURE_SIZE
    out = numpy.zeros((height, width, 3), dtype = int)
    for y in range(height):
        for x in range(width):
            at_y, at_x = int((y + 0.5) * image.shape[0] / height), int((x + 0.5) * image.shape[1] / width)
            out[y, x] = numpy.median(image[at_y - 1:at_y + 2, at_x - 1:at_x + 2].reshape(-1, 3), axis = 0)
    out = out[PICTURE_TOP:PICTURE_TOP + CHUPON_SIZE[1], PICTURE_LEFT:PICTURE_LEFT + CHUPON_SIZE[0]]
    # what is not the picture's white ground: the white around it, from its edges in, is
    height, width = out.shape[:2]
    light = out.sum(axis = 2) > 690
    ground = numpy.zeros((height, width), dtype = bool)
    stack = [(x, y) for x in range(width) for y in (0, height - 1)] + [(x, y) for y in range(height) for x in (0, width - 1)]
    while stack:
        x, y = stack.pop()
        if 0 <= x < width and 0 <= y < height and light[y, x] and not ground[y, x]:
            ground[y, x] = True
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return out, ~ground

def nearest(color, palette, among):
    return min(among, key = lambda index: sum((value * 8.2 - other) ** 2 for value, other in zip(palette[index], color)))

def chupon(rom, picture):
    import numpy
    pixels, palette, spec = sprite(rom, CHUPON[0])
    assert (len(pixels[0]), len(pixels)) == (64, 79)
    for index, color in CHUPON_COLORS.items():
        palette[index] = color
    # three of his colors are the costume's: his horns have a grey less (13, 15), his pink (11) is his rose
    new = [[{11: 14, 13: CHUPON_GREY}.get(pixel, pixel) for pixel in line] for line in pixels]
    for y, line in enumerate(pixels):
        for x, pixel in enumerate(line):
            if pixel == 15:
                new[y][x] = CHUPON_GREY if WHITE in line[max(0, x - 1):x + 2] else 8
    # his raised arm beside his ear is not there: in the picture that arm is in the coat's sleeve
    for y, line in enumerate(new[:ARM_ROWS]):
        for x in range(ARM_RIGHT_AT_TOP if y < ARM_TOP_ROWS else ARM_RIGHT):
            line[x] = 0
    width, height = CHUPON_SIZE
    out = canvas(width, height)
    paste(out, new, 0, 0)
    colors, drawn = picture
    red, green, blue = colors[..., 0], colors[..., 1], colors[..., 2]

    # the coat: the picture as it is inside the coat's outline, and nothing of him where the
    # picture has nothing there (the coat is his outline). its reds are the coat's two
    coat = inside(width, height, COAT)
    reddish = (red > 110) & (red - green > 65) & (red - blue > 55)
    for y in range(CHUPON_DOWN, height):
        for x in range(width):
            if coat.getpixel((x, y)):
                among = (CHUPON_RED, CHUPON_DARK_RED) if reddish[y, x] else range(1, 16)
                out[y - CHUPON_DOWN][x] = nearest(colors[y, x], palette, among) if drawn[y, x] else 0

    # the presents, as they are in the picture (2 rows lower, his top is the sprite's)
    for left, top, right, bottom in PRESENTS:
        for y in range(top, bottom):
            for x in range(left, right):
                if drawn[y, x]:
                    out[y][x] = nearest(colors[y, x], palette, range(1, 16))
    return out, palette, spec

# ---- phunbaba: a picture of enlarged pixel art
PHUNBABA_PITCH, PHUNBABA_SIZE = 4.5, (80, 80)       # the picture is 360x360: the game's sprite, 4.5 times as large
COLORS = 15

def cells(path, pitch, phase, ground):
    # the picture's art, a pixel for each cell (the median of its middle), and which are drawn:
    # not the transparent ("alpha") or black ground
    import numpy
    image = numpy.asarray(Image.open(path).convert("RGBA")).astype(int)
    columns, rows = int((image.shape[1] - phase[0]) / pitch), int((image.shape[0] - phase[1]) / pitch)
    out = numpy.zeros((rows, columns, 4), dtype = int)
    for y in range(rows):
        for x in range(columns):
            top, bottom = int(phase[1] + (y + 0.3) * pitch), int(phase[1] + (y + 0.7) * pitch) + 1
            left, right = int(phase[0] + (x + 0.3) * pitch), int(phase[0] + (x + 0.7) * pitch) + 1
            out[y, x] = numpy.median(image[top:bottom, left:right].reshape(-1, 4), axis = 0)
    drawn = out[..., 3] >= 128 if ground == "alpha" else out[..., :3].sum(axis = 2) >= 45
    return out[..., :3], drawn

def in_colors(colors, drawn, count = COLORS):
    # the art in this many colors (k-means, started from the colors furthest from each other):
    # palette indices (0 where nothing is drawn) and the palette, darkest first
    import numpy
    points = colors[drawn].astype(float)
    centers = [points[points.sum(axis = 1).argmax()]]
    while len(centers) < count:
        distance = numpy.min([((points - center) ** 2).sum(axis = 1) for center in centers], axis = 0)
        centers.append(points[distance.argmax()])
    centers = numpy.array(centers)
    for _ in range(40):
        nearest_center = ((points[:, None, :] - centers[None, :, :]) ** 2).sum(axis = 2).argmin(axis = 1)
        centers = numpy.array([points[nearest_center == index].mean(axis = 0) if (nearest_center == index).any() else centers[index]
                               for index in range(count)])
    centers = centers[centers.sum(axis = 1).argsort()]
    pixels = [[0] * colors.shape[1] for _ in range(colors.shape[0])]
    for y in range(colors.shape[0]):
        for x in range(colors.shape[1]):
            if drawn[y, x]:
                pixels[y][x] = 1 + int(((centers - colors[y, x]) ** 2).sum(axis = 1).argmin())
    palette = [(0, 0, 0)] + [tuple(min(31, int(round(value / 255 * 31))) for value in center) for center in centers]
    return pixels, palette

def phunbaba(rom, path):
    # the picture in the game's mold: its few pixels in tiles the game's sprite does not have are left out
    game, _, spec = sprite(rom, PHUNBABA[0])
    assert (len(game[0]), len(game)) == PHUNBABA_SIZE
    colors, drawn = cells(path, PHUNBABA_PITCH, (0, 0), "alpha")
    assert drawn.shape == PHUNBABA_SIZE[::-1]
    mold = rom[LARGE_MOLDS + spec[4] * 32:LARGE_MOLDS + spec[4] * 32 + 32]
    for row in range(16):
        bits = int.from_bytes(mold[row * 2:row * 2 + 2], "big")
        for column in range(16):
            if not bits & (1 << (15 - column)):
                drawn[row * 8:row * 8 + 8, column * 8:column * 8 + 8] = False
    pixels, palette = in_colors(colors, drawn)
    return pixels, palette, spec, mold

# ---- madam: the game's sprite with a green dress, fur at its top, a candy cane for her wand and a poinsettia for her flame
MADAM_GREENS = {13: (18, 27, 10), 9: (9, 22, 5), 10: (5, 15, 4), 11: (3, 9, 3)}     # her dress's four purples, lightest first
MADAM_YELLOW, MADAM_DARK_RED, MADAM_RED, MADAM_GREY = 12, 14, 15, 8                   # the flame's three colors; 8 was a brown next to 7
MADAM_COLORS = {MADAM_YELLOW: (30, 26, 3), MADAM_DARK_RED: (18, 2, 4), MADAM_RED: (29, 6, 7), MADAM_GREY: (20, 23, 27)}
MADAM_TIE = [(18, 3), (18, 4)]              # her hair tie, red now
MADAM_HAND = (36, 39)                       # the columns of the hand on her wand (row 9)
MADAM_FLAME = (12, 33, 46)                  # the flame: left of this column, in these rows
MADAM_KEY = {"W": WHITE, "s": MADAM_GREY, "R": MADAM_RED, "r": MADAM_DARK_RED, "Y": MADAM_YELLOW, "G": 9, "g": 10, "d": 11, "K": OUTLINE}
CANE = ["WWRRWWR.",
        "WRRWWRRW",
        "......WR",
        "......RW"]
CANE_AT = (40, 8)
FUR = ["WWsWWW.",
       "sWWsWWs"]
FUR_AT = (22, 15)
POINSETTIA = ["....rR.....",
              "....RRr.rR.",
              ".rR.RRr.RRr",
              "rRRr.Rr.Rr.",
              ".rRRr.YrR.g",
              "g..rRYYR.gG",
              "Gg.rRrYRRrg",
              ".gRRr.rRRRr",
              ".rRRr.Rr.RR",
              ".rRr.rRRr.r",
              "..r.g.RRr..",
              "...gGg.r..."]
POINSETTIA_AT = (0, 34)

def madam(rom):
    pixels, palette, _ = sprite(rom, MADAM[0])
    assert (len(pixels[0]), len(pixels)) == (48, 56)
    pixels = [[7 if pixel == 8 else pixel for pixel in line] for line in pixels]
    for x, y in MADAM_TIE:
        assert pixels[y][x] == 13
        pixels[y][x] = MADAM_RED
    # the wand, on both sides of her hand, and the flame; her hand under it is no longer lit
    for y in (8, 9):
        for x in range(30, 48):
            if not (MADAM_HAND[0] <= x <= MADAM_HAND[1] or (y == 8 and x < 46)):
                pixels[y][x] = 0
    left, top, bottom = MADAM_FLAME
    for y in range(top, bottom):
        for x in range(left):
            if pixels[y][x] in (2, 12, 15) or x < 4:
                pixels[y][x] = 0
    pixels = [[5 if pixel == 14 else pixel for pixel in line] for line in pixels]
    for picture, (x, y) in ((CANE, CANE_AT), (FUR, FUR_AT), (POINSETTIA, POINSETTIA_AT)):
        stamp(pixels, picture, MADAM_KEY, x, y)
    palette = [MADAM_GREENS.get(index, MADAM_COLORS.get(index, color)) for index, color in enumerate(palette)]
    return pixels, [(0, 0, 0)] + palette[1:]

def mold_data(pixels, mold):
    # the tiles of a sprite in a mold it is given (16x16 tiles)
    graphics = bytearray()
    for row in range(16):
        bits = int.from_bytes(mold[row * 2:row * 2 + 2], "big")
        for column in range(16):
            if bits & (1 << (15 - column)):
                tile = [line[column * 8:column * 8 + 8] for line in pixels[row * 8:row * 8 + 8]]
                tile = [line + [0] * (8 - len(line)) for line in tile] + [[0] * 8] * (8 - len(tile))
                graphics += tile_bytes(tile)
    return bytes(graphics)

def main():
    rom = open(sys.argv[1], "rb").read()
    costumes, pictures = [], []
    picture = picture_pixels(sys.argv[2])
    for name, enemies, draw, size, above in (("Ultros", ULTROS, ultros, 8, ULTROS_RAISE), ("Chupon", CHUPON, lambda rom: chupon(rom, picture), 16, 0)):
        pixels, palette, spec = draw(rom)
        while not any(any(line) for line in pixels[:8]):    # (a mold with nothing in its first row hangs the battle)
            pixels, above = pixels[8:], above - 8
        raise_by = (above + 4) // 8                         # the sprite is this much higher in its formations: its body is where it was
        mold, graphics = sprite_data(pixels, size)
        assert mold[0], "nothing in the first row"
        costumes.append({
            "name": name, "enemies": enemies, "spec": bytes(spec).hex(), "large": size == 16,
            "mold": mold.hex(), "graphics": graphics.hex(), "raise": raise_by,
            "palette": b"".join((red | (green << 5) | (blue << 10)).to_bytes(2, "little") for red, green, blue in palette).hex(),
        })
        pictures.append((pixels, palette))
        print(f"{name}: {len(pixels[0])}x{len(pixels)}, {len(graphics) // 32} tiles")
    import os
    folder = os.path.dirname(sys.argv[2])
    as_bytes = lambda palette: b"".join((red | (green << 5) | (blue << 10)).to_bytes(2, "little") for red, green, blue in palette).hex()
    specs = lambda enemies: [bytes(rom[SPECS + enemy * 5:SPECS + enemy * 5 + 5]).hex() for enemy in enemies]

    pixels, palette, spec, mold = phunbaba(rom, os.path.join(folder, "phunbaba.png"))
    graphics = mold_data(pixels, mold)
    costumes.append({"name": "Phunbaba", "enemies": PHUNBABA, "spec": bytes(spec).hex(), "large": True,
                     "mold": bytes(mold).hex(), "graphics": graphics.hex(), "raise": 0, "palette": as_bytes(palette)})
    pictures.append((pixels, palette))
    print(f"Phunbaba: {len(pixels[0])}x{len(pixels)}, {len(graphics) // 32} tiles")

    pixels, palette = madam(rom)
    mold, graphics = sprite_data(pixels, 8)
    assert mold[0], "nothing in the first row"
    # (her sprite's enemies have palettes of their own: "specs" are theirs, and each palette gets hers)
    costumes.append({"name": "Madam", "enemies": MADAM, "specs": specs(MADAM), "large": False, "every_palette": True,
                     "mold": mold.hex(), "graphics": graphics.hex(), "raise": 0, "palette": as_bytes(palette)})
    pictures.append((pixels, palette))
    print(f"Madam: {len(pixels[0])}x{len(pixels)}, {len(graphics) // 32} tiles")

    data = json.load(open(sys.argv[3]))
    data["costumes"] = costumes
    # the fight ultros and chupon share (formation 0x1dd, chupon then ultros): a mold of its own.
    # chupon has the first 12x12 tiles, ultros the last 8x8: they have 4x4 in common, where
    # chupon's sprite has nothing (only the tiles a sprite has are loaded)
    chupon_pixels = pictures[1][0]
    assert not any(any(line[64:]) for line in chupon_pixels[64:]), "chupon has pixels where ultros's tiles are"
    data["layout"] = {
        "formation": 0x1dd, "enemies": [CHUPON[1], ULTROS[2]],
        "mold": (bytes([0x00, 0x00, 12, 12]) + bytes([0x00, 0x11, 8, 8]) + bytes(16)).hex(),      # where its tiles start ((row * 16 + column) * 0x20), width, height
        # which of the 16 sprites of 4x4 tiles are whose (row * 4 + column), after where its first is: chupon's
        # are the first three columns of the first three rows without the last, ultros's the last 2x2
        "sprites": (bytes([0, 0, 0, 1, 2, 4, 5, 6, 8, 9, 0xff]) + bytes([0x40, 0x40, 10, 11, 14, 15, 0xff]) + bytes([0, 0, 0xff]) * 4).hex(),
        "columns": [2, 12],
    }
    json.dump(data, open(sys.argv[3], "w"))
    if len(sys.argv) > 4:
        scale = 4
        image = Image.new("RGB", (sum(len(pixels[0]) + 8 for pixels, _ in pictures), max(len(pixels) for pixels, _ in pictures)), (40, 60, 110))
        left = 0
        for pixels, palette in reversed(pictures):
            for y, line in enumerate(pixels):
                for x, pixel in enumerate(line):
                    if pixel:
                        image.putpixel((left + x, y), tuple(value * 8 + value // 4 for value in palette[pixel]))
            left += len(pixels[0]) + 8
        image.resize((image.width * scale, image.height * scale), Image.NEAREST).save(sys.argv[4])

if __name__ == "__main__":
    main()
