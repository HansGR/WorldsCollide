import sys
sys.path.insert(0, '.')
import graphics.monster_sprite as ms
d = open('../rom/vanilla.smc', 'rb').read()
def sprite(e):
    s = d[0x127000 + e * 5: 0x127000 + e * 5 + 5]; ptr = s[0] | s[1] << 8; three = bool(ptr & 0x8000); ptr &= 0x7fff
    large = s[2] & 0x80; tiles = ms.LARGE_MOLD_TILES if large else ms.SMALL_MOLD_TILES
    ma = (0x12ac24 if large else 0x12a824) + s[4] * ms.mold_size(tiles); mold = list(d[ma: ma + ms.mold_size(tiles)])
    size = ms.mold_tile_count(mold) * (24 if three else 32)
    g = list(d[0x297000 + ptr * 8: 0x297000 + ptr * 8 + size])
    px = ms.bounds(ms.sprite_pixels(mold, tiles, g, three))
    pa = 0x127820 + (((s[2] & 0x03) << 8) | s[3]) * 16; pal = [d[pa + 2 * i] | d[pa + 2 * i + 1] << 8 for i in range(16)]
    return px, [(c & 31, c >> 5 & 31, c >> 10 & 31) for c in pal], three
if __name__ == "__main__":
    for e in range(384, 412):
        try:
            px, pal, three = sprite(e); print(e, len(px[0]), 'x', len(px), '3bpp' if three else '4bpp', len({p for r in px for p in r}))
        except Exception as x: print(e, 'err', x)
