import sys, zlib, struct, random
from png import read_png
src, out_py, out_png, px_x, ph_x, px_y, ph_y = sys.argv[1:8]
px_x, ph_x, px_y, ph_y = float(px_x), float(ph_x), float(px_y), float(ph_y)
w, h, px = read_png(src)
def cell(cx, cy):
    # median of the middle of the cell
    r = []; x0, y0 = int(cx - px_x * 0.25), int(cy - px_y * 0.25); x1, y1 = int(cx + px_x * 0.25), int(cy + px_y * 0.25)
    for y in range(max(0, y0), min(h, y1 + 1)):
        for x in range(max(0, x0), min(w, x1 + 1)): r.append(px[y][x][:3])
    if not r: return (0, 0, 0)
    return tuple(sorted(c[i] for c in r)[len(r) // 2] for i in range(3))
cols = int((w - ph_x) / px_x) + 2; rows = int((h - ph_y) / px_y) + 2
grid = [[cell(ph_x + (i - 0.5) * px_x, ph_y + (j - 0.5) * px_y) for i in range(cols)] for j in range(rows)]
BG = 30
pts = [c for row in grid for c in row if sum(c) > BG]
random.seed(1)
# k-means, 15 colors, started from the most spread-out points
cent = [max(pts, key = sum)]
while len(cent) < 15:
    cent.append(max(pts, key = lambda p: min(sum((p[i] - c[i]) ** 2 for i in range(3)) for c in cent)))
for _ in range(30):
    groups = [[] for _ in cent]
    for p in pts:
        groups[min(range(len(cent)), key = lambda k: sum((p[i] - cent[k][i]) ** 2 for i in range(3)))].append(p)
    cent = [tuple(sum(p[i] for p in g) / len(g) for i in range(3)) if g else cent[k] for k, g in enumerate(groups)]
cent.sort(key = sum)
def index(c):
    if sum(c) <= BG: return 0
    return 1 + min(range(15), key = lambda k: sum((c[i] - cent[k][i]) ** 2 for i in range(3)))
pix = [[index(c) for c in row] for row in grid]
# crop
ys = [j for j, row in enumerate(pix) if any(row)]; xs = [i for row in pix for i, v in enumerate(row) if v]
pix = [row[min(xs): max(xs) + 1] for row in pix[min(ys): max(ys) + 1]]
pal5 = [tuple(min(31, round(v / 255 * 31)) for v in c) for c in cent]
print(len(pix[0]), 'x', len(pix), pal5)
with open(out_py, 'w') as f:
    f.write("PIXELS = [\n" + "".join('    "%s",\n' % "".join("." if v == 0 else "%x" % v for v in row) for row in pix) + "]\n\nPALETTE = [\n"
            + "".join("    (%2d, %2d, %2d),        # %x\n" % (c + (k + 1,)) for k, c in enumerate(pal5)) + "]\n")
# preview png at 4x
S = 4; W, H = len(pix[0]) * S, len(pix) * S; raw = b""
rgb = [(0, 0, 0)] + [tuple(v * 255 // 31 for v in c) for c in pal5]
for row in pix:
    line = b"\x00" + b"".join(bytes(rgb[v]) * S for v in row); raw += line * S
def chunk(t, c): return struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c) & 0xffffffff)
open(out_png, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
