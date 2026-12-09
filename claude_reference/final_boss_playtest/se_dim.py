"""the battle's palettes in star eater's fight: usage HOME ROM OUTDIR. dumps them, then halves rows and takes screenshots"""
import sys, os, tempfile
from common import IDLE
from uc_common import boot, start
home, rom_path, out = sys.argv[1:4]
rom = bytearray(open(rom_path, "rb").read())
a = 0xf5000 + (0x165 - 256) * 4
rom[a:a+4] = bytes([0x02, 0x02, 0x02, 0x02])
patched = os.path.join(tempfile.mkdtemp(), "t4.smc"); open(patched, "wb").write(rom)
h, nav = boot(home, patched, {"battle": [0x4d, 0x65, 0x40 | 0x36] + IDLE})
start(h, "battle"); h.run(1500)
w = h.core.wram
def row(base, r): return [w[base + r * 32 + 2 * i] | w[base + r * 32 + 2 * i + 1] << 8 for i in range(16)]
for r in range(16):
    c = row(0x7c00, r); k = row(0x7e00, r)
    print(r, ' '.join('%04x' % v for v in c), '| kept same' if c == k else '| kept differs')
h.screenshot(out + '/dim_before.png')
rows = [int(v) for v in os.environ.get('ROWS', '').split(',') if v]
for base in (0x7c00, 0x7e00):
    for r in rows:
        for i in range(16):
            v = w[base + r * 32 + 2 * i] | w[base + r * 32 + 2 * i + 1] << 8
            v = (v >> 1) & 0x3def
            w[base + r * 32 + 2 * i] = v & 0xff; w[base + r * 32 + 2 * i + 1] = v >> 8
h.run(120); h.screenshot(out + '/dim_after.png')
h.run(int(os.environ.get('MORE', 0))); h.screenshot(out + '/dim_later.png')
