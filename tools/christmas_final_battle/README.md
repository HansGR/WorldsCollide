# Christmas final battle

A one-off patch for a ROM that Worlds Collide has already made. The three tiers of the Statue of
the Gods become three stories of a christmas tree with reindeer, and final Kefka becomes Santa in
his sleigh on top of it.

![the four tiers](preview.png)

Only looks change. Every enemy keeps its stats and its script (Santa's has one text more); the enemies of the tiers are moved
onto the reindeer, and final Kefka is named Santa.

Ultros (his second to fourth fights) wears a santa hat and bells, and Chupon a coat, with a
stack of presents on his claw. Phunbaba (all four of his fights) wears a santa hat, beard and
belt, and Madam, Dahling, Barb-e and L.80 Magic, who are one sprite, wear green with white fur
and hold a candy cane and a poinsettia.

![Ultros, Chupon, Phunbaba and Madam](costumes.png)

## Use

```sh
python3 tools/christmas_final_battle/christmas_final_battle.py IN.smc OUT.smc
```

It needs only python, and `christmas_data.json` beside it.

### Where the costumed bosses are

So that everyone in a race meets them, roll the seed on this branch with `WC_CHRISTMAS_SPECIAL`
set in the environment:

```sh
WC_CHRISTMAS_SPECIAL=1 python3 wc.py -i ffiii.smc -o IN.smc <flags>
```

The flags need `-bbs` and `-stloc mix`. After the boss shuffle, Ultros/Chupon is swapped into
Guardian's place in Kefka's Tower and Phunbaba 4 into the place of one of the three statues
(which one is random); the bosses that were there go where those two were. It is not a flag, so
the flags in the ROM and its log are the race's own, but the same seed and flags rolled without
the variable give another ROM. (Phunbaba 3 stays in Mobliz unless the flags shuffle him.)

The ROM has to be one Worlds Collide made (4 MB) with the default final boss. If anything is not
as the tool expects (another final boss, a ROM that is already patched, no empty bank), it says
why and writes nothing.

## What it changes

- **Tiers 1 to 3** are battle backgrounds 0x33 to 0x35, and tier 4's is 0x36. Each gets 2 sets of
  128 tiles, a tilemap and 2 palettes of 15 colors: what the scroll from one tier to the next has
  room for.
- **The enemies of the tiers** all have the same sprite, a beast that was part of the statue. They
  get one that is not seen, and their positions are points on the reindeer: the hand that points
  at an enemy is where its sprite is. A position is in steps of 8 pixels and 15 of them at the
  most, so for a reindeer further right its one tile is some tiles into its mold.
- **Santa** is final Kefka's sprite: his tiles, mold and palette are written over Kefka's own, and
  his name.
- **Santa's attacks** are themed in looks only; what they do is not changed. Goner is "Ho Ho Ho",
  with "...and to all a good night!" said before it and a wrapped present where Kefka's laughing
  head was. The screen turns red, then green, then the blue of a winter storm, and it ends in blue and white streaks (Goner's is red, blue, red, and red and white streaks). Havoc Wing is "Havoc Whip", shown as a whip's blow (a red line, the flail's sound).
  HyperDrive is "Coal", the same beam in black (for any enemy that uses it). Revenger is
  "Nice List", Train is "Polar Xprs" and Fallen One is "Angel Host".
- **"Jingle this!"** is said before the Ultima that Santa counters with when he is nearly dead.
  That counter is one of nothing / Battle / Ultima at random, and a script cannot say something
  before only one of the three. It becomes three counters under the same conditions: 1 time in
  3 the text and Ultima, else 1 time in 2 Battle, else nothing, which are the same odds. "1
  time in 3" is a script condition the game does not have (0x0A: true n times in 256), 12 bytes
  of code in bank C2. The longer script and the text go to room the game does not use that the
  script pointers reach (CF/CF50). If his script or that room is not as expected, the text is
  left out and the rest is written.
- **Which reindeer is which.** Tier 1: Short Arm is the one nearest the party, Long Arm the one
  furthest, Face the one behind them. Tier 2: of the three in a row, Hit is the nearest, Tools the
  middle one and Magic the furthest; Tiger is the one under Hit. Tier 3: Girl is the left one,
  Sleep is Rudolph.
- **Ultros and Chupon** are the game's sprites in costume. Ultros 2 to 4 have one sprite between
  them, and so do the two Chupons (the airship's and the Colosseum's).
  - Ultros's hat and bells are drawn in `build_costumes.py`. He stays 64 pixels wide, which is
    what his fights give him (the opera loads four of him): the hat is in the room above him,
    and he is 8 pixels higher in his fights, which keeps his body where it was.
  - Chupon's coat and presents are taken from `pictures/costumes.webp` pixel for pixel (the
    picture is pixel art of 240x184 pixels, made larger; its Chupon is the size of the game's).
    The presents beside him make him 80 pixels wide.
  - In the fight they share (formation 0x1DD) Chupon had 64 pixels of width. A formation's
    monsters share 16x16 tiles of graphics, which its mold divides between them, and no mold of
    the game has room for both as they are now. The formation gets a mold of its own, the 14th:
    Chupon has the first 12x12 tiles and Ultros the last 8x8. They have 4x4 tiles in common,
    where Chupon's sprite is empty (only the tiles a sprite has are loaded). The molds, each
    mold's lists of sprites and the pointers to both move to the empty bank to make room for
    one more. Chupon is a column further left and Ultros one further right, side by side.
  - The sprites have more tiles than fit where the game's were, and a monster's graphics pointer
    does not reach the empty bank: they get pointers no monster has (0x7FF0, 0x7FF1), which the
    graphics loader (C1/210B) takes from a table of its own.
  - Three colors of each palette are the costume's, in the place of ones that were near another.
- **Phunbaba** is a redrawn sprite, read back from `pictures/phunbaba.png` (pixel art made
  larger: one pixel is 4.5 of the picture's) and brought to 15 colors. He is 80x80 as in the
  game and keeps the game's mold, so nothing moves in his fights. Steroidite has the same
  graphics in the game: only the four Phunbabas get the new pointer, and their palette is theirs
  alone, so Steroidite is as he was.
- **Madam** is the game's sprite with a few changes made by hand in `build_costumes.py` (the
  shapes and colors are at `MADAM_GREENS`), so she is the size she was and stands where she did.
  - The four purples of her dress and gloves are greens.
  - Her wand is a candy cane, from her hand to the right; the half of the wand behind her hand
    is gone.
  - Her flame is a poinsettia, in the flame's three colors (now two reds and a yellow), and her
    hand is no longer lit by it.
  - The top of her dress has two rows of white fur. Its shadow is a cool grey, in the place of
    a brown that was next to another, so it does not read as skin.
  - Her hair tie had the dress's lightest purple, which is a green now: it is red.
  - Madam, Dahling, Barb-e and L.80 Magic had three palettes between them. All three become
    hers, so the four look the same now.
- Phunbaba and Madam go through the same pointers as Ultros and Chupon (0x7FF2, 0x7FF3).
- The new tiles and tilemaps go to an empty bank of the ROM (F1 and F3 to FF are empty in a
  rolled ROM). The game takes tilemaps from bank E7 only, so its loader (C1/1C85) is sent to a
  small routine there that reads a pointer table of its own.

## Rebuilding the data

`christmas_data.json` is made from the two pictures in `pictures/`:

```sh
python3 tools/christmas_final_battle/build_data.py \
    tools/christmas_final_battle/pictures/tree.webp \
    tools/christmas_final_battle/pictures/santa.webp \
    VANILLA.smc tools/christmas_final_battle/christmas_data.json [PREVIEW_DIR]
```

Run it from the repository (it uses `utils/compression.py`); it needs PIL and numpy.

It writes the whole file, so the costumes are added after it. `build_costumes.py` draws
Ultros's hat and bells (shapes and colors at its top) and takes Chupon's coat and presents from
the picture. Phunbaba comes from `phunbaba.png`, which it looks for beside that picture, and
Madam is drawn from the game's sprite:

```sh
python3 tools/christmas_final_battle/build_costumes.py VANILLA.smc \
    tools/christmas_final_battle/pictures/costumes.webp \
    tools/christmas_final_battle/christmas_data.json [PREVIEW.png]
```

It needs PIL and numpy too.

- The game scrolls from one tier to the next with the next one's picture right on top of the last
  one's. So the four tiers are one picture, 4 screens high, cut into 4: the tree is whole as the
  screen climbs it. The rows of reindeer are not a screen apart in the tree's picture, so it is
  not at one scale from top to bottom: the reindeer and candelabras are at about 0.57x, the few
  rows of plain tree between two rows of reindeer are stretched, and the top is a little flatter
  (`ROWS` in `build_data.py` says which row of the picture is where).
- All four slices have the same two palettes, so the tree has the same colors from tier to tier:
  one for the tree and the reindeer (6 greens, 8 browns and golds, and the red of Rudolph's
  nose), one for the sky and the snow.
- The limit is not room in the ROM: it is the 256 tiles and 2 palettes a tier can have while it
  scrolls. Within it the sky is blurred and its tiles are the first to be merged, so the tree and
  the reindeer keep their detail and the sky takes the loss.
- Santa's picture is pixel art shown large. Its own pixels are found and used as they are.
- The compressed blocks never end with a flag byte that has nothing after it. The game's loader
  does not stop at such an end, and the battle would not start.
