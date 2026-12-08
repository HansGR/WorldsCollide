import sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[3])
from uc_common import boot
h, nav = boot(sys.argv[1], sys.argv[2], {})
w = h.core.wram
h.run(200)
print('recruited $1EDC/D', hex(w[0x1edc] | w[0x1edd] << 8), 'available $1EDE/F', hex(w[0x1ede] | w[0x1edf] << 8))
print('levels', [w[0x1608 + 37 * c] for c in range(14)])
print('actor ids', [w[0x1600 + 37 * c] for c in range(14)])
print('party bytes', [hex(w[0x1850 + c]) for c in range(14)])
print('map', hex(w[0x1f64] | w[0x1f65] << 8))
h.screenshot(sys.argv[4])
