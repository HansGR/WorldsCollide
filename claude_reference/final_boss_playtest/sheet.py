"""a contact sheet. usage: OUT COLUMNS FILES..."""
import sys, os
from PIL import Image, ImageDraw
out, cols = sys.argv[1], int(sys.argv[2]); files = sys.argv[3:]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 10)), "white"); d = ImageDraw.Draw(sheet)
for i, im in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * (h + 10)
    d.text((x + 2, y), os.path.basename(files[i]), fill = "black"); sheet.paste(im, (x, y + 10))
sheet.save(out)
