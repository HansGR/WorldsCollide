import sys, glob
from PIL import Image
d, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
f = [n for n in sorted(glob.glob(d + "/e*.png")) if a <= int(n[-9:-4]) <= b][::step][:20]
c = Image.new("RGB", (256 * 5, 224 * 4))
for i, n in enumerate(f): c.paste(Image.open(n).convert("RGB"), ((i % 5) * 256, (i // 5) * 224))
c.save(out); print([int(n[-9:-4]) for n in f])
