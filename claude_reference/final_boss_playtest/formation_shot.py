"""a screenshot of a formation's battle: usage HOME ROM OUT.png FORMATION [BACKGROUND] [FRAMES]"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, out, formation = sys.argv[1:5]
background = int(sys.argv[5], 0) if len(sys.argv) > 5 else 0x05
frames = int(sys.argv[6]) if len(sys.argv) > 6 else 700
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = int(formation, 0).to_bytes(2, "little") * 2
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | background] + IDLE})
start(h, "battle"); h.run(frames)
h.screenshot(out)
