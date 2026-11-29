"""Builds christmas_data.json for christmas_final_battle.py from the two pictures.

usage (from the repository, for its compression):
    python3 tools/christmas_final_battle/build_data.py TREE SANTA VANILLA_ROM OUT.json [PREVIEW_DIR]

TREE (895x1200) is a christmas tree with three rows of reindeer, in a storm. It is cut into what
the final battle shows, at half its size:
  - tiers 1 to 3 are battle backgrounds 0x33 to 0x35: a slice of the tree each
  - tier 4's background (0x36) is the top of the tree
SANTA (1024x1024) is santa in his sleigh with his whip, on white: pixel art shown large. Its own
pixels are found and taken as they are (they are the size the tree's are on the screen), and are
final kefka's sprite, placed on the top of the tree.
Needs PIL and numpy.
"""
import sys, json
import numpy as np
from PIL import Image, ImageFilter
from utils.compression import decompress
import utils.compression

def compress(data):
    # the repository's, without the flag byte it ends with when the last group of 8 is full: a flag
    # byte with nothing after it. the game stops when it has read as many bytes as the size says,
    # which it checks after each literal or reference, never after a flag byte: it would read on
    # past such an end and not stop (the battle does not start)
    result = utils.compression.compress(data)
    at = 2
    while at < len(result):
        flags, at = result[at], at + 1
        if at == len(result):
            result = result[:-1]
            result[0:2] = list(len(result).to_bytes(2, "little"))
            break
        for bit in range(8):
            if at >= len(result): break
            at += 1 if flags & (1 << bit) else 2
    assert decompress(result) == list(data)
    return result

picture, santa_picture, vanilla, out = sys.argv[1:5]
preview = sys.argv[5] if len(sys.argv) > 5 else None
rom = open(vanilla, "rb").read()
# the tree's picture is soft: it is sharpened before it is made small (and a little after), so that
# its edges are still there at half the size
SHARPEN, SHARPEN_SMALL = (2, 110, 2), (1, 50, 2)        # unsharp masks: radius, percent, threshold
source = np.asarray(Image.open(picture).convert("RGB").filter(ImageFilter.UnsharpMask(*SHARPEN))).astype(int)

W, H, T = 256, 152, 8                       # a battle background on the screen, and a tile
# the game scrolls from one tier to the next with the next one's picture right on top of the last
# one's: for the tree to be whole as the screen climbs it, the four tiers are one picture, 4 screens
# high, cut into 4 (santa's is its top). the rows of reindeer are not a screen apart in the tree's
# picture, so it is not shown at one scale from top to bottom: these rows of it are at these rows of
# the tall picture, and what is between two of them is stretched to fit. the reindeer and the
# candelabras are at 0.57 to 0.6 (as the width is); the 10 rows of plain tree between two rows of
# reindeer are 1.4x as high, and the top of the tree is a little flatter (0.47)
ROWS = [(60, 0), (295, 110), (425, 192), (600, 292), (610, 306), (840, 444), (850, 458), (1060, 578), (1115, 608)]
SCALE = 1 / 0.57                            # picture columns to one of the screen
LEFT = 271                                  # the picture's column at the left of the screen: the whole tree, left of the middle and clear of the party
TIERS = [0x36, 0x35, 0x34, 0x33]            # the backgrounds, from the top of the tall picture
def screen_row(row):
    # where a row of the tree's picture is in the tall picture
    return float(np.interp(row, [a for a, b in ROWS], [b for a, b in ROWS]))
# what a background can have: different tiles (sets of 128), and palettes of 15 colors. the tiers
# scroll into one another (santa's as well), and the game shows the one that comes with its tiles
# and its palettes in another place, which has room for 2 sets and 2 palettes only: a third set or
# palette is drawn over the menus and as garbage while it scrolls
LIMITS = {0x33: (256, 2), 0x34: (256, 2), 0x35: (256, 2), 0x36: (256, 2)}
SKY_BLUR = 3.5                              # the sky is blurred first: its tiles are then more alike, and are the ones that are made one
TREE_AXIS, TREE_TOP, TREE_TOP_HALF_WIDTH, TREE_SLOPE = 446, 80, 16, 0.18       # the tree in its picture: its column, its top row, and how it widens
KEFKA_TILES = 149                           # tiles final kefka's sprite has room for

def kmeans(data, k, rounds = 25):
    centers = [data[data.sum(axis = 1).argmin()]]
    while len(centers) < k:
        d = np.min([((data - c) ** 2).sum(axis = 1) for c in centers], axis = 0)
        centers.append(data[d.argmax()])
    centers = np.array(centers, dtype = float)
    for _ in range(rounds):
        label = ((data[:, None, :] - centers[None]) ** 2).sum(axis = 2).argmin(axis = 1)
        for j in range(k):
            if (label == j).any(): centers[j] = data[label == j].mean(axis = 0)
    return centers

def snes(c):
    return np.clip(np.round(c / 8), 0, 31) * 8

def parts(mask):
    # the connected parts of a mask: lists of (y, x)
    h, w = mask.shape
    seen, found = np.zeros((h, w), bool), []
    for y0, x0 in np.argwhere(mask):
        if seen[y0, x0]: continue
        part, stack = [], [(y0, x0)]
        while stack:
            y, x = stack.pop()
            if not (0 <= y < h and 0 <= x < w) or seen[y, x] or not mask[y, x]: continue
            seen[y, x] = True; part.append((y, x))
            stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
        found.append(part)
    return found

def tall(pixels):
    # the tall picture (4 screens high), its sky blurred, and what of it is not sky. the sky is
    # what is blue or a speck (the snow in the wind: no more than 40 pixels), and not within the
    # tree's outline, whose dark green is as blue as the sky's
    image = Image.fromarray(pixels.astype("uint8"))
    bands = [image.crop((LEFT, a, round(LEFT + W * SCALE), c)).resize((W, d - b), Image.LANCZOS) for (a, b), (c, d) in zip(ROWS, ROWS[1:])]
    whole = Image.new("RGB", (W, ROWS[-1][1]))
    for band, (a, b) in zip(bands, ROWS): whole.paste(band, (0, b))
    px = np.asarray(whole.filter(ImageFilter.UnsharpMask(*SHARPEN_SMALL)), dtype = float)
    blurred = np.asarray(Image.fromarray(px.astype("uint8")).filter(ImageFilter.GaussianBlur(SKY_BLUR)), dtype = float)
    things = ~((px[..., 2] - px[..., 0] > 14) & (px[..., 2] >= px[..., 1]))
    for part in parts(things):
        if len(part) <= 40:
            for y, x in part: things[y, x] = False
    ys, xs = np.mgrid[0:px.shape[0], 0:W]
    column = LEFT + xs * SCALE
    row = np.interp(ys, [b for a, b in ROWS], [a for a, b in ROWS])
    things |= np.abs(column - TREE_AXIS) < TREE_TOP_HALF_WIDTH + (row - TREE_TOP) * TREE_SLOPE
    sky = np.asarray(Image.fromarray((~things * 255).astype("uint8")).filter(ImageFilter.MinFilter(3))) > 127     # not at the edges of what is not sky
    return np.where(sky[..., None], blurred, px), things

def background(px, things, palettes, TILES):
    # 32x19 tiles, no more than TILES different (also used flipped), each in one of the two palettes:
    # the first is for the tree and the reindeer, the second for the sky and the snow. a tile is
    # of the first if a fifth of it is not sky (by the tree's outline, not by its colors: the dark
    # of the tree is as near the sky's blues as its own greens)
    tiles = px.reshape(H // T, T, W // T, T, 3).transpose(0, 2, 1, 3, 4).reshape(-1, T * T, 3)
    N = len(tiles)
    part = things.reshape(H // T, T, W // T, T).transpose(0, 2, 1, 3).reshape(N, -1).mean(axis = 1)
    group = np.where(part >= 0.2, 0, 1)
    index = np.stack([((tiles[i][:, None, :] - palettes[group[i]][None]) ** 2).sum(axis = 2).argmin(axis = 1) for i in range(N)])
    shown = np.stack([palettes[group[i]][index[i]] for i in range(N)])
    # the sky's tiles are the first to be made one: the others cost 6x as much
    weight = np.where(group == 0, 6.0, 1.0)

    rep, flip, uniq = list(range(N)), [0] * N, {}
    def flips(t):
        g = t.reshape(T, T)
        return [g.reshape(-1), g[:, ::-1].reshape(-1), g[::-1].reshape(-1), g[::-1, ::-1].reshape(-1)]
    for i in range(N):
        for f, v in enumerate(flips(index[i])):
            key = (group[i], v.tobytes())
            if key in uniq: rep[i], flip[i] = uniq[key], f; break
        else:
            uniq[(group[i], index[i].tobytes())] = i
    alive = sorted(set(rep))
    if len(alive) > TILES:
        rgbt = {i: shown[i].reshape(T, T, 3) for i in alive}
        count = {i: rep.count(i) for i in alive}
        def dist(a, b):
            best = None
            for f, v in enumerate((rgbt[b], rgbt[b][:, ::-1], rgbt[b][::-1], rgbt[b][::-1, ::-1])):
                d = ((rgbt[a] - v) ** 2).sum()
                if best is None or d < best[0]: best = (d, f)
            return best
        pairs = {(a, b): dist(a, b) for a in alive for b in alive if a < b and group[a] == group[b]}
        while len(alive) > TILES:
            (a, b), (d, f) = min(pairs.items(), key = lambda kv: kv[1][0] * max(weight[kv[0][0]], weight[kv[0][1]]) * min(count[kv[0][0]], count[kv[0][1]]))
            keep, drop = (a, b) if count[a] >= count[b] else (b, a)
            for i in range(N):
                if rep[i] == drop: rep[i] = keep; flip[i] ^= f
            count[keep] += count[drop]
            alive.remove(drop)
            pairs = {k: v for k, v in pairs.items() if drop not in k}
    number = {t: n for n, t in enumerate(alive)}
    cells = [(number[rep[i]], int(group[rep[i]]), flip[i]) for i in range(N)]
    result = np.zeros((H, W, 3))
    for i, (n, g, f) in enumerate(cells):
        t = index[alive[n]].reshape(T, T)
        if f & 1: t = t[:, ::-1]
        if f & 2: t = t[::-1]
        y, x = divmod(i, W // T)
        result[y * T:(y + 1) * T, x * T:(x + 1) * T] = palettes[g][t]
    return [index[t] for t in alive], cells, palettes, result

def tile_4bpp(t, first_color = 1):
    data = [0] * 32
    for y in range(8):
        for x in range(8):
            v = int(t[y * 8 + x]) + first_color
            for plane in range(4):
                if v & (1 << plane):
                    data[y * 2 + (plane & 1) + (16 if plane >= 2 else 0)] |= 0x80 >> x
    return data

def color(c):
    return (int(c[0]) >> 3) | ((int(c[1]) >> 3) << 5) | ((int(c[2]) >> 3) << 10)

def vanilla_tail(bg):
    # the rows of a tilemap under the 19 that are seen, as the game has them
    PROPS, MAP_POINTERS = 0x270000, 0x271848
    pointer = MAP_POINTERS + rom[PROPS + bg * 6 + 3] * 2
    at = 0x270000 + (rom[pointer] | (rom[pointer + 1] << 8))
    return decompress(list(rom[at:at + (rom[at] | (rom[at + 1] << 8))]))[(W // T) * (H // T) * 2:]

def background_data(bg, px, things, palettes):
    TILES, PALETTES = LIMITS[bg]
    tiles, cells, palettes, result = background(px, things, palettes, TILES)
    tiles = tiles + [np.zeros(64, int)] * (TILES - len(tiles))
    sets = [compress(sum((tile_4bpp(t) for t in tiles[s * 128:(s + 1) * 128]), [])) for s in range(TILES // 128)]
    palettes = list(palettes) + [np.zeros((15, 3))] * (3 - PALETTES)
    words = [(n if n < 256 else 0x380 + n - 256) | ((5 + g) << 10) | (0x4000 if f & 1 else 0) | (0x8000 if f & 2 else 0)
             for n, g, f in cells]
    tilemap = compress(sum(([w & 0xff, w >> 8] for w in words), []) + vanilla_tail(bg))
    palette = []
    for p in palettes:
        palette += [0, 0] + sum(([color(c) & 0xff, color(c) >> 8] for c in p), [])
    print("background", hex(bg), "sets", [hex(len(s)) for s in sets], "tilemap", hex(len(tilemap)))
    if preview: Image.fromarray(result.astype("uint8")).save(f"{preview}/bg_{bg:02x}.png")
    return {"sets": [bytes(s).hex() for s in sets], "tilemap": bytes(tilemap).hex(), "palette": bytes(palette).hex()}

# santa: the picture is pixel art shown large. where the lines between its pixels are (the pitch and
# the start that the most edges fall on), and the color in the middle of each
big = np.asarray(Image.open(santa_picture).convert("RGB")).astype(float)
def pixel_centers(axis):
    edges = np.abs(np.diff(big.sum(axis = 2), axis = axis)).sum(axis = 1 - axis)
    best = None
    for pitch in np.arange(7.0, 8.0, 0.004):
        for start in np.arange(0, pitch, 0.25):
            at = np.round(start + np.arange(0, (len(edges) - start) / pitch - 1) * pitch).astype(int)
            score = edges[at[at < len(edges)]].mean()
            if best is None or score > best[0]: best = (score, pitch, start)
    _, pitch, start = best
    centers = start + 1 + pitch / 2 + np.arange(-1, len(edges) / pitch + 1) * pitch
    return centers[(centers >= 1) & (centers < len(edges))]
columns, rows = pixel_centers(1), pixel_centers(0)
art = np.array([[np.median(big[int(y) - 1:int(y) + 2, int(x) - 1:int(x) + 2].reshape(-1, 3), axis = 0) for x in columns] for y in rows])
# he is what is not the white around him
white = art.min(axis = 2) > 225
h, w = white.shape
seen = np.zeros((h, w), bool)
stack = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
while stack:
    y, x = stack.pop()
    if not (0 <= y < h and 0 <= x < w) or seen[y, x] or not white[y, x]: continue
    seen[y, x] = True
    stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
# nor the white that he closes in (between the runners of his sleigh): parts that are all pure white
for part in parts(white & ~seen):
    if np.median([art[y, x].min() for y, x in part]) >= 250:
        for y, x in part: seen[y, x] = True
ys, xs = np.nonzero(~seen)
rgb, opaque = art[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ~seen[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
sh, sw = opaque.shape
SIZE = 128
assert sw <= SIZE and sh <= SIZE
santa_palette = snes(kmeans(rgb[opaque], 15))
pixels = np.zeros((SIZE, SIZE), int)
for y, x in np.argwhere(opaque):
    pixels[y, x] = ((santa_palette - rgb[y, x]) ** 2).sum(axis = 1).argmin() + 1
mold, graphics, count = [0] * 32, [], 0
for row in range(16):
    for column in range(16):
        t = pixels[row * 8:row * 8 + 8, column * 8:column * 8 + 8].reshape(-1)
        if t.any():
            bit = row * 16 + column
            mold[bit // 8] |= 0x80 >> (bit % 8)
            graphics += tile_4bpp(t, first_color = 0); count += 1
assert count <= KEFKA_TILES, f"santa has {count} tiles"
# his place: the runners of his sleigh (the last rows of his sprite) on the tree, their middle on its
# axis. a sprite is at 8 * its position + 1 on the screen
SLEIGH_BOTTOM = 295                         # in the tree's picture: the row his runners are on
runners = np.nonzero(opaque[-12:].any(axis = 0))[0]
sleigh_middle = (runners.min() + runners.max()) / 2
POSITION = (round(((TREE_AXIS - LEFT) / SCALE - sleigh_middle - 1) / 8),
            max(0, round((screen_row(SLEIGH_BOTTOM) - sh - 1) / 8)))
print("santa", sw, "x", sh, "tiles", count, "position", POSITION)

# where the enemies of each tier are: the middle of a reindeer each, in the picture, in the order of
# the formation's slots that are used. the hand points at about 16 pixels right of and 12 below an
# enemy's sprite, which is at 8 * its position; a position is 15 at the most, so for one further
# right the sprite's one tile (which is not seen) is that many more tiles into its mold
REINDEER = {
    # short arm (who hits hard) is the one nearest the party, long arm the one furthest, face the one behind them
    0x1d7: (0x33, [(555, 1000), (345, 1000), (450, 930)]),
    # of the three in a row, hit is the nearest, tools the middle one and magic the furthest; tiger is the one under hit
    0x200: (0x34, [(555, 768), (560, 812), (440, 775), (335, 775)]),
    # girl is the left one, sleep is rudolph
    0x201: (0x35, [(405, 520), (510, 520)]),
}
def where(top, column, row):
    x, y = (column - LEFT) / SCALE - 16, screen_row(row) - top - 12
    step = min(15, max(0, round(x / 8)))
    return [step, min(15, max(0, round(y / 8))), min(7, max(0, round(x / 8) - step))]

# the four slices of the tall picture, and the two palettes they all have (so that the tree has the same colors from
# one tier to the next): 15 colors of what is not sky in any of them, and 15 of their skies
whole, whole_things = tall(source)
slices = {bg: (whole[n * H:(n + 1) * H], whole_things[n * H:(n + 1) * H]) for n, bg in enumerate(TIERS)}
rng = np.random.default_rng(1)
def some(pixels, count): return pixels[rng.choice(len(pixels), min(count, len(pixels)), replace = False)]
everything = np.concatenate([px[things] for px, things in slices.values()])
skies = np.concatenate([px[~things] for px, things in slices.values()])
# of the first palette's 15: 6 for the tree's greens (what is no more red than green), 8 for the
# reindeer, the gold and the candles, and the red of rudolph's nose, which is too little of the
# picture to get a color of its own otherwise
greens = everything[everything[:, 1] >= everything[:, 0]]
warm = everything[everything[:, 1] < everything[:, 0]]
reds = warm[(warm[:, 0] > 170) & (warm[:, 1] < 90) & (warm[:, 2] < 90)]
PALETTES = [np.concatenate([snes(kmeans(some(greens, 8000), 6)), snes(kmeans(some(warm, 8000), 8)), snes(reds.mean(axis = 0, keepdims = True))]),
            snes(kmeans(some(skies, 12000), 15))]

data = {
    "backgrounds": {str(bg): background_data(bg, *slices[bg], PALETTES) for bg in TIERS},
    "santa": {
        "graphics": bytes(graphics).hex(), "mold": bytes(mold).hex(), "position": POSITION,
        "palette": bytes([0, 0] + sum(([color(c) & 0xff, color(c) >> 8] for c in santa_palette), [])).hex(),
    },
    "positions": {str(formation): [where(TIERS.index(bg) * H, *point) for point in points] for formation, (bg, points) in REINDEER.items()},
}

# santa's attacks: what they are named, said and shown as. nothing of what they do
import data.text as text
ABILITY_NAMES, FIRST_NAMED_ABILITY, NAME_SIZE = 0x26f7b9, 81, 10
SPECIAL_NAMES, KEFKA = 0xfd0d0, 298
GONER, HYPERDRIVE, REVENGER, TRAIN, FALLEN_ONE = 222, 209, 224, 210, 192
def name(string):
    letters = text.get_bytes(string, text.TEXT2)
    return bytes(letters + [0xff] * (NAME_SIZE - len(letters)))
def named(address, was):
    assert text.get_string(list(rom[address:address + NAME_SIZE]), text.TEXT2).strip(" \x00") == was
    return address
patches = [        # (where, what is written): the tool checks nothing of what was there (a rom may have other names)
    (named(ABILITY_NAMES + (GONER - FIRST_NAMED_ABILITY) * NAME_SIZE, "Goner"), name("Ho Ho Ho")),
    (named(ABILITY_NAMES + (HYPERDRIVE - FIRST_NAMED_ABILITY) * NAME_SIZE, "HyperDrive"), name("Coal")),
    (named(ABILITY_NAMES + (REVENGER - FIRST_NAMED_ABILITY) * NAME_SIZE, "Revenger"), name("Nice List")),
    (named(ABILITY_NAMES + (TRAIN - FIRST_NAMED_ABILITY) * NAME_SIZE, "Train"), name("Polar Xprs")),
    (named(ABILITY_NAMES + (FALLEN_ONE - FIRST_NAMED_ABILITY) * NAME_SIZE, "Fallen One"), name("Angel Host")),
    (named(SPECIAL_NAMES + KEFKA * NAME_SIZE, "Havoc Wing"), name("Havoc Whip")),
]
# what is said before goner (ho ho ho): as long as the game's text, in whose place it is written
GONER_TEXT = bytes(text.get_bytes("...and to all a good night!<wait 60 frames><end>", text.TEXT3))
# what he says before the ultima he counters with when he is nearly dead
JINGLE_TEXT = bytes(text.get_bytes("Jingle this!<wait 60 frames><end>", text.TEXT3))

# havoc whip is shown as a whip's blow: the blows that specials are shown with are a table of 8
# bytes each (byte 3 the picture of the hit, byte 4 its palette, byte 6 its sound). one that no
# monster has (the tool checks) becomes a line across the target, in red, with the sound of the flail
WHIP = {"graphic": 29, "data": bytes([0x41, 0x41, 0x00, 0x00, 0x35, 0x00, 0x5b, 0x00]).hex()}

# battle animations: an attack's (D0/7FB2, 14 bytes: an animation for each of 3 layers, then their
# palettes) and the palettes (D2/6000, 8 colors each). palettes 0xFC to 0xFE are not used by the game
ANIMATIONS, ANIMATION_SIZE, ANIMATION_PALETTES = 0x107fb2, 14, 0x126000
def palette_at(number): return ANIMATION_PALETTES + number * 16
def colors_bytes(colors): return bytes(sum(([c & 0xff, c >> 8] for c in colors), []))
for free in (0xfc, 0xfd, 0xfe):
    assert rom[palette_at(free):palette_at(free) + 16] == bytes([0xff] * 16)

# coal: hyperdrive as it is, in black. its two palettes, each color as dark a grey as it was bright
hyperdrive = ANIMATIONS + HYPERDRIVE * ANIMATION_SIZE
for layer, free in ((0, 0xfc), (1, 0xfd)):
    old = rom[hyperdrive + 6 + layer]
    coal = []
    for i in range(8):
        c = rom[palette_at(old) + i * 2] | (rom[palette_at(old) + i * 2 + 1] << 8)
        grey = round((0.30 * (c & 31) + 0.59 * ((c >> 5) & 31) + 0.11 * ((c >> 10) & 31)) * 0.42)
        coal.append(grey | (grey << 5) | (min(31, grey + 1) << 10))
    patches += [(palette_at(free), colors_bytes(coal)), (hyperdrive + 6 + layer, bytes([free]))]

# ho ho ho's colors. goner turns the screen red, then blue, then red again as final kefka darkens,
# and ends in red and white streaks. its animation script (D0/0083) takes from or gives back to
# colors with a byte: 0x80 red, 0x40 green, 0x20 blue; 0x10 gives back, else takes (B6 the screen's;
# B9, BC and 86 the monster's). here it is red, then green, then the blue of a winter storm with
# santa dark in it, and blue and white streaks:
#   - the first two steps: green comes back where blue did, and green goes where blue did
#   - from then on red and blue change places: blue comes back for red, and so on
GONER_SCRIPT = 0x100083
def other(byte, was):
    assert rom[GONER_SCRIPT + byte] == was, hex(byte)
    return (was & 0x5f) | (0x20 if was & 0x80 else 0) | (0x80 if was & 0x20 else 0)     # red for blue, blue for red
patches += [(GONER_SCRIPT + 0x10, bytes([0x51])), (GONER_SCRIPT + 0x21, bytes([0x41]))]
assert rom[GONER_SCRIPT + 0x10] == 0x31 and rom[GONER_SCRIPT + 0x21] == 0x21
for byte, was in ((0x1f, 0x91), (0x27, 0x60), (0x2b, 0x61), (0x2d, 0x81), (0x30, 0x61), (0x33, 0x81), (0x36, 0x61), (0x39, 0x81), (0x3c, 0x61), (0x51, 0x8f), (0x53, 0x8f)):
    patches.append((GONER_SCRIPT + byte, bytes([other(byte, was)])))
# and the streaks' two palettes, red for blue, in palettes the game does not use
goner = ANIMATIONS + GONER * ANIMATION_SIZE
for layer, free in ((1, 0xfb), (2, 0xfa)):
    assert rom[palette_at(free):palette_at(free) + 16] == bytes([0xff] * 16)
    old = rom[goner + 6 + layer]
    blue = []
    for i in range(8):
        c = rom[palette_at(old) + i * 2] | (rom[palette_at(old) + i * 2 + 1] << 8)
        blue.append(((c >> 10) & 31) | (c & 0x03e0) | ((c & 31) << 10))
    patches += [(palette_at(free), colors_bytes(blue)), (goner + 6 + layer, bytes([free]))]

# the present, in the place of final kefka's laughing head before goner (battle animation 399): a
# red box with a green ribbon and bow, seen from above its corner. 32x32 pixels in 7 colors
S = 32
present = [[0] * S for _ in range(S)]
TOP, RIGHT_CORNER, LEFT_CORNER, DEPTH = (16.0, 9.0), (29.0, 15.0), (3.0, 15.0), 10
e1 = (RIGHT_CORNER[0] - TOP[0], RIGHT_CORNER[1] - TOP[1]); e2 = (LEFT_CORNER[0] - TOP[0], LEFT_CORNER[1] - TOP[1])
RIBBON = 0.09
for y in range(S):
    for x in range(S):
        px_, py_ = x + 0.5 - TOP[0], y + 0.5 - TOP[1]
        a_ = (px_ * e2[1] - py_ * e2[0]) / (e1[0] * e2[1] - e1[1] * e2[0])     # along the top's right edge
        b_ = (py_ * e1[0] - px_ * e1[1]) / (e1[0] * e2[1] - e1[1] * e2[0])     # along its left edge
        if 0 <= a_ <= 1 and 0 <= b_ <= 1:                                      # the top: red, lit
            present[y][x] = 5 if abs(a_ - 0.5) < RIBBON or abs(b_ - 0.5) < RIBBON else 2
            continue
        for face, red, green in (("left", 3, 5), ("right", 4, 6)):             # the sides, under the top's lower edges
            if face == "left": along = (x + 0.5 - LEFT_CORNER[0]) / e1[0]; edge = LEFT_CORNER[1] + along * e1[1]
            else: along = (x + 0.5 - TOP[0]) / e1[0]; edge = TOP[1] + 2 * e1[1] - along * e1[1]
            if 0 <= along <= 1 and edge <= y + 0.5 <= edge + DEPTH:
                present[y][x] = green if abs(along - 0.5) < RIBBON else red
# the bow: two loops that rise from the middle of the top (each with the dark of its inside), and its knot
MIDDLE = (TOP[0], TOP[1] + e1[1])
for side in (-1, 1):
    cx, cy = MIDDLE[0] + side * 4.5, MIDDLE[1] - 5.0
    for y in range(S):
        for x in range(S):
            d = ((x + 0.5 - cx) / 3.6) ** 2 + ((y + 0.5 - cy) / 2.6) ** 2
            if d <= 1: present[y][x] = 6 if d < 0.22 else 5
    present[int(cy - 1.5)][int(cx - side * 1.5)] = 7                           # a light on each loop
for y in range(int(MIDDLE[1]) - 4, int(MIDDLE[1]) - 1):
    for x in range(15, 17): present[y][x] = 6
outlined = [row[:] for row in present]
for y in range(S):
    for x in range(S):
        if not present[y][x] and any(0 <= y + j < S and 0 <= x + i < S and present[y + j][x + i] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            outlined[y][x] = 1
present = outlined
PRESENT_COLORS = [(16, 8, 8), (240, 64, 56), (192, 32, 40), (128, 16, 32), (72, 200, 88), (24, 120, 56), (248, 240, 216)]

# the laughing head's 16 tiles of 8x8 (2 of them the empty one) are its own, and so is their part of
# the tile layout: the present's tiles are written over them, with 4 more in the room after the last
# of the graphics, and its palette is one the game does not use
LAYER_ANIMATIONS, TILE_LAYOUTS, ANIMATION_GRAPHICS, EMPTY_TILE = 0x14d000, 0x120000, 0x130000, 0x0015
FREE_GRAPHICS = range(0x14c998, 0x14ca00, 24)
assert all(byte == 0xff for byte in rom[FREE_GRAPHICS.start:FREE_GRAPHICS.stop])
def word(address): return rom[address] | (rom[address + 1] << 8)
head = ANIMATIONS + 399 * ANIMATION_SIZE
layer_animation = LAYER_ANIMATIONS + word(head + 2) * 6
layout = TILE_LAYOUTS + ((rom[layer_animation] & 0x40) << 2 | rom[layer_animation + 1]) * 0x40
rows_at = [layout + ((4 + row) * 16) * 2 for row in range(4)]
own = [t for t in (word(at + column * 2) for at in rows_at for column in range(4)) if t != EMPTY_TILE]
own += [(address - ANIMATION_GRAPHICS) // 24 for address in FREE_GRAPHICS]
for row, at in enumerate(rows_at):
    words = []
    for column in range(4):
        tile = [present[row * 8 + y][column * 8:column * 8 + 8] for y in range(8)]
        if not any(map(any, tile)):
            words.append(EMPTY_TILE); continue
        number = own.pop(0); words.append(number)
        planes = [0] * 24
        for y in range(8):
            for x in range(8):
                for plane in range(3):
                    if tile[y][x] & (1 << plane):
                        planes[(y * 2 + plane) if plane < 2 else 16 + y] |= 0x80 >> x
        patches.append((ANIMATION_GRAPHICS + number * 24, bytes(planes)))
    patches.append((at, colors_bytes(words)))
patches += [(palette_at(0xfe), colors_bytes([0] + [(r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10) for r, g, b in PRESENT_COLORS])),
            (head + 6 + 1, bytes([0xfe]))]

data["patches"] = [[address, new.hex()] for address, new in patches]
data["goner_text"] = GONER_TEXT.hex()
data["jingle"] = {"text": JINGLE_TEXT.hex(), "text_id": 142}     # a text no script has: the game's last is 141
data["whip"] = WHIP
if preview:
    image = Image.new("RGB", (S, S), (255, 0, 255))
    for y in range(S):
        for x in range(S):
            if present[y][x]: image.putpixel((x, y), PRESENT_COLORS[present[y][x] - 1])
    image.resize((S * 8, S * 8), Image.NEAREST).save(f"{preview}/present.png")

json.dump(data, open(out, "w"))
if preview:
    image = Image.new("RGB", (SIZE, SIZE), (255, 0, 255))
    for y in range(SIZE):
        for x in range(SIZE):
            if pixels[y, x]: image.putpixel((x, y), tuple(int(v) for v in santa_palette[pixels[y, x] - 1]))
    image.save(f"{preview}/santa.png")
