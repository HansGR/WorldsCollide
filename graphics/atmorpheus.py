# atmorpheus's colors (final_boss/atmorpheus.py): atmaweapon's sprite, as it is, in a palette of
# its own. atmaweapon is stone and gold with blue, atma stone and violet with red

def palette(atma_weapon):
    # atmaweapon's 16 colors (r, g, b), 0 to 31 each, as his: its stone (3 to 7) is the blue of
    # midnight, its gold (8 to 10, and 13) silver, and its blue (11, 12) amber
    STONE, GOLD, BLUE = range(3, 8), [8, 9, 10, 13], [11, 12]
    STONE_TINT, GOLD_TINT, BLUE_TINT = (0.62, 0.70, 1.45), (1.05, 1.12, 1.30), (1.75, 1.05, 0.25)
    colors = list(atma_weapon)
    for index, (red, green, blue) in enumerate(atma_weapon):
        tint = STONE_TINT if index in STONE else GOLD_TINT if index in GOLD else BLUE_TINT if index in BLUE else None
        if tint:
            brightness = 0.30 * red + 0.59 * green + 0.11 * blue
            colors[index] = tuple(min(max(round(brightness * value), 0), 31) for value in tint)
    return colors
