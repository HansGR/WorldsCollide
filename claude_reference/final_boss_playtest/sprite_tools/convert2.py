"""a picture of pixel art (upscaled, on black or white) to a sprite: usage SRC OUT_PY OUT_PNG CELLS BG(black|white) COLORS
CELLS: how many art pixels the picture is wide. the background is flood filled from the edges"""
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-WorldsCollide/a6572125-b3ee-50f8-b839-ef37c942113d/scratchpad/tools')
import zlib, struct, random
from png import read_png
src, out_py, out_png, cells, bg, ncol = sys.argv[1:7]
cells, ncol = int(cells), int(ncol)
w, h, px = read_png(src)
pitch = w / cells
def cell(i, j):
    r = []
    for y in range(int((j + 0.3) * pitch), int((j + 0.7) * pitch) + 1):
        for x in range(int((i + 0.3) * pitch), int((i + 0.7) * pitch) + 1):
            if y < h and x < w: r.append(px[y][x][:3])
    return tuple(sorted(c[k] for c in r)[len(r) // 2] for k in range(3))
rows = int(h / pitch)
grid = [[cell(i, j) for i in range(cells)] for j in range(rows)]
isbg = (lambda c: sum(c) < 40) if bg == 'black' else (lambda c: min(c) > 236)
# background: connected to the edge
back = [[False] * cells for _ in range(rows)]
stack = [(i, j) for i in range(cells) for j in (0, rows - 1)] + [(i, j) for j in range(rows) for i in (0, cells - 1)]
while stack:
    i, j = stack.pop()
    if 0 <= i < cells and 0 <= j < rows and not back[j][i] and isbg(grid[j][i]):
        back[j][i] = True
        stack += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
pts = [grid[j][i] for j in range(rows) for i in range(cells) if not back[j][i]]
cent = [max(pts, key = sum)]
while len(cent) < ncol:
    cent.append(max(pts, key = lambda p: min(sum((p[k] - c[k]) ** 2 for k in range(3)) for c in cent)))
for _ in range(40):
    groups = [[] for _ in cent]
    for p in pts:
        groups[min(range(len(cent)), key = lambda k: sum((p[i] - cent[k][i]) ** 2 for i in range(3)))].append(p)
    cent = [tuple(sum(p[i] for p in g) / len(g) for i in range(3)) if g else cent[k] for k, g in enumerate(groups)]
cent.sort(key = sum)
def index(c): return 1 + min(range(ncol), key = lambda k: sum((c[i] - cent[k][i]) ** 2 for i in range(3)))
pix = [[0 if back[j][i] else index(grid[j][i]) for i in range(cells)] for j in range(rows)]
ys = [j for j, row in enumerate(pix) if any(row)]; xs = [i for row in pix for i, v in enumerate(row) if v]
pix = [row[min(xs): max(xs) + 1] for row in pix[min(ys): max(ys) + 1]]
pal5 = [tuple(min(31, round(v / 255 * 31)) for v in c) for c in cent]
print(len(pix[0]), 'x', len(pix), pal5)
with open(out_py, 'w') as f:
    f.write("PIXELS = [\n" + "".join('    "%s",\n' % "".join("." if v == 0 else "%x" % v for v in row) for row in pix) + "]\n\nPALETTE = [\n"
            + "".join("    (%2d, %2d, %2d),        # %x\n" % (c + (k + 1,)) for k, c in enumerate(pal5)) + "]\n")
S = 6; W, H = len(pix[0]) * S, len(pix) * S
raw = b''
for row in pix:
    line = b'\x00' + b''.join(bytes((60, 60, 90) if v == 0 else tuple(int(c * 255 / 31) for c in pal5[v - 1])) * S for v in row)
    raw += line * S
def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
open(out_png, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))
