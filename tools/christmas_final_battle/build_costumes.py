#!/usr/bin/env python3
"""Ultros in a santa hat with bells and Chupon in a coat with presents, for christmas_data.json.

usage: python3 build_costumes.py VANILLA.smc christmas_data.json [PREVIEW.png]

The game's own sprites, with the costumes drawn on them here. Ultros 2 to 4 have one sprite and so
do the two Chupons. Each stays in the part of the monsters' graphics its formations give it now
(64x64 for Ultros, 64 wide and up to 128 high for Chupon): the hat is above Ultros, the presents
are under Chupon, and no formation is laid out anew. They have more tiles than fit where the
game's are: christmas_final_battle.py writes them to the empty bank.
"""
import json, sys
from PIL import Image, ImageDraw

SPECS, GRAPHICS, SMALL_MOLDS, LARGE_MOLDS, PALETTES = 0x127000, 0x297000, 0x12a824, 0x12ac24, 0x127820
ULTROS, CHUPON = [301, 302, 360], [64, 303]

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

# ---- chupon: a coat on his body, presents under his claw
CHUPON_RED, CHUPON_DARK_RED, CHUPON_BLUE = 15, 11, 13
CHUPON_GREEN, CHUPON_DARK_GREEN, CHUPON_GOLD, CHUPON_DARK_GOLD, CHUPON_PURPLE, CHUPON_NAVY, CHUPON_GREY = 9, 10, 3, 4, 7, 8, 12
CHUPON_COLORS = {CHUPON_RED: (28, 5, 4), CHUPON_DARK_RED: (18, 1, 3), CHUPON_BLUE: (6, 11, 27), CHUPON_GREEN: (13, 23, 3), CHUPON_DARK_GREEN: (7, 14, 5)}
CHUPON_HEIGHT = 96
COAT = [(4, 50), (17, 48), (30, 49), (34, 52), (41, 58), (41, 65), (24, 68), (6, 65), (4, 60)]
COAT_COLORS = {3: CHUPON_RED, 4: CHUPON_RED, 14: CHUPON_RED, 5: CHUPON_RED, 6: CHUPON_DARK_RED, 7: CHUPON_PURPLE, 9: CHUPON_RED, 10: CHUPON_DARK_RED}
FUR = [[(6, 51), (17, 49), (29, 50)], [(8, 64), (24, 67), (39, 64)], [(27, 53), (28, 64)]]      # collar, hem, front
PRESENTS = [    # left, top, width, height, box, its dark side, ribbon, its dark side
    (27, 78, 18, 16, CHUPON_RED, CHUPON_DARK_RED, CHUPON_GREEN, CHUPON_DARK_GREEN),
    (45, 80, 17, 14, CHUPON_BLUE, CHUPON_NAVY, CHUPON_GOLD, CHUPON_DARK_GOLD),
    (38, 64, 17, 14, CHUPON_GREEN, CHUPON_DARK_GREEN, CHUPON_GOLD, CHUPON_DARK_GOLD),
]
BOW = [".KK.KK.", "KrrKrrK", "KrsrsrK", ".KKrKK."]
LID = 4

def present(to, left, top, width, height, box, dark, ribbon, dark_ribbon):
    for y in range(height):
        for x in range(width):
            side = x >= width * 0.6 and y > LID
            if x in (0, width - 1) or y in (0, height - 1, LID):
                color = OUTLINE
            elif abs(x - (width - 1) / 2) < 1.6:
                color = dark_ribbon if side else ribbon
            else:
                color = dark if side else box
            to[top + y][left + x] = color
    stamp(to, BOW, {"K": OUTLINE, "r": ribbon, "s": dark_ribbon}, left + (width - 1) // 2 - 3 + (width % 2 == 0), top - 3)

def fur(to, line):
    image = Image.new("1", (len(to[0]), len(to)))
    ImageDraw.Draw(image).line(line, fill = 1, width = 3)
    points = {(x, y) for y in range(len(to)) for x in range(len(to[0])) if image.getpixel((x, y))}
    for x, y in points:
        to[y][x] = WHITE if (x, y + 1) in points else CHUPON_GREY
    for x, y in points:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < len(to[0]) and 0 <= y + dy < len(to) and not to[y + dy][x + dx]:
                to[y + dy][x + dx] = OUTLINE

def chupon(rom):
    pixels, palette, spec = sprite(rom, CHUPON[0])
    assert (len(pixels[0]), len(pixels)) == (64, 79)
    for index, color in CHUPON_COLORS.items():
        palette[index] = color
    # three of his colors are the costume's: his horns have a grey less (13, 15), his pink (11) is his rose
    new = [[{11: 14, 13: CHUPON_GREY}.get(pixel, pixel) for pixel in line] for line in pixels]
    for y, line in enumerate(pixels):
        for x, pixel in enumerate(line):
            if pixel == 15:
                new[y][x] = CHUPON_GREY if WHITE in line[max(0, x - 1):x + 2] else CHUPON_NAVY
    out = canvas(64, CHUPON_HEIGHT)
    paste(out, new, 0, 0)
    coat = inside(64, CHUPON_HEIGHT, COAT)
    for y in range(CHUPON_HEIGHT):
        for x in range(64):
            if coat.getpixel((x, y)):
                out[y][x] = COAT_COLORS.get(out[y][x], out[y][x])
                if out[y][x] == CHUPON_RED and (y >= 61 or (y >= 58 and (x + y) % 2) or x >= 36 or x <= 6):    # its folds
                    out[y][x] = CHUPON_DARK_RED
    for line in FUR:
        fur(out, line)
    behind = canvas(64, CHUPON_HEIGHT)
    for box in PRESENTS:
        present(behind, *box)
    paste(out, behind, 0, 0, over = False)
    return out, palette, spec

def main():
    rom = open(sys.argv[1], "rb").read()
    costumes, pictures = [], []
    for name, enemies, draw, size, above in (("Ultros", ULTROS, ultros, 8, ULTROS_RAISE), ("Chupon", CHUPON, chupon, 16, 0)):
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
    data = json.load(open(sys.argv[2]))
    data["costumes"] = costumes
    json.dump(data, open(sys.argv[2], "w"))
    if len(sys.argv) > 3:
        scale = 4
        image = Image.new("RGB", (sum(len(pixels[0]) for pixels, _ in pictures) + 8, max(len(pixels) for pixels, _ in pictures)), (40, 60, 110))
        left = 0
        for pixels, palette in reversed(pictures):
            for y, line in enumerate(pixels):
                for x, pixel in enumerate(line):
                    if pixel:
                        image.putpixel((left + x, y), tuple(value * 8 + value // 4 for value in palette[pixel]))
            left += len(pixels[0]) + 8
        image.resize((image.width * scale, image.height * scale), Image.NEAREST).save(sys.argv[3])

if __name__ == "__main__":
    main()
