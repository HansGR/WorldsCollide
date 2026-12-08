import sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[4])
from uc_common import boot
h, nav = boot(sys.argv[1], sys.argv[2], {})
w = h.core.wram
h.run(120)
print('rare bits', hex(w[0x1eba]), hex(w[0x1ebb]), hex(w[0x1ebc]))
out = sys.argv[3]
h.press('A', hold = 4, wait = 120); h.press('A', hold = 4, wait = 120)
h.press("X", hold = 4, wait = 90); h.screenshot(out + '/m1.png')
h.press("A", hold = 4, wait = 60); h.screenshot(out + '/m2.png')
h.press('B', hold = 4, wait = 40)
h.press("RIGHT", hold = 8, wait = 40); h.press("RIGHT", hold = 8, wait = 40); h.screenshot(out + '/m3.png')
h.press("A", hold = 4, wait = 60); h.screenshot(out + '/m4.png')
