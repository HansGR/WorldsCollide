"""levels at game start, then after a later recruit (terra, by the recruit opcode). usage: HOME ROM"""
import sys
from uc_common import boot, start
from common import IDLE
h, nav = boot(sys.argv[1], sys.argv[2], {"recruit": [0x3d, 0x00, 0x76, 0x00] + IDLE})
w = h.core.wram
names = "Terra Locke Cyan Shadow Edgar Sabin Celes Strago Relm Setzer Mog Gau Gogo Umaro".split()
def show(label):
    av = w[0x1ede] | w[0x1edf] << 8
    print(label, {names[c]: w[0x1608 + 37 * c] for c in range(14) if av >> c & 1}, "| terra's level", w[0x1608])
show("start:")
start(h, "recruit"); h.run(120)
show("after recruiting terra:")
