"""negarapa: do the condemned counts start again when last rites hits the condemned? usage: HOME ROM FRAMES
her hp is set to half at frame 700 (last rites follows); the party is kept alive. prints each count that goes up"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, frames = sys.argv[1:4]
sys.path.insert(0, os.environ.get('WC', '.'))
from data.spell_names import id_name
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(300)
w = h.core.wram
prev = None; shown = None
for frame in range(0, int(frames), 2):
    if frame >= 700: h.core.write_u16(0x3bf4 + 8, h.core.read_u16(0x3c1c + 8) // 2)
    for c in range(4):
        if w[0x3ed8 + 2 * c] != 0xff: h.core.write_u16(0x3c1c + 2 * c, 9999); h.core.write_u16(0x3bf4 + 2 * c, 9999); w[0x3ee4 + 2 * c] &= 0x3d
    h.run(2)
    counts = tuple(w[0x3b05 + 2 * c] for c in range(4)); status = tuple(w[0x3ee5 + 2 * c] & 1 for c in range(4))
    if w[0xb6] != shown: shown = w[0xb6]; print(frame, "shown:", id_name.get(shown, shown), "| counts", counts, "| condemned", status)
    if prev and any(n > p for n, p in zip(counts, prev)): print(frame, "a count went up:", prev, "->", counts, "| condemned", status)
    prev = counts
